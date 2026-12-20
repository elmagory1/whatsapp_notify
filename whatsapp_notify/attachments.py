"""Generate and transport attachments without exposing public file URLs."""
import base64
import mimetypes
import pathlib
import re
from urllib.parse import parse_qs, urlsplit, unquote

import frappe
import requests
from frappe.utils import get_url
from whatsapp_notify.transport import service_base_url, service_headers

MAX_BYTES = 10 * 1024 * 1024
MIMES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "csv": "text/csv",
    "html": "text/html",
}

_STYLESHEET_LINK_RE = re.compile(
    r'<link\b[^>]*href=["\'](/assets/[^"\']+\.css(?:\?[^"\']*)?)["\'][^>]*>',
    re.IGNORECASE,
)
_LOCAL_SRC_RE = re.compile(
    r'(src=["\'])(/(?:files|private/files|assets)/[^"\']+)(["\'])',
    re.IGNORECASE,
)
_LOCAL_CSS_URL_RE = re.compile(
    r'url\((["\']?)(/(?:files|private/files|assets)/[^)"\']+)\1\)',
    re.IGNORECASE,
)
_ACTION_BANNER_RE = re.compile(
    r'<div\b[^>]*class=["\'][^"\']*\baction-banner\b[^"\']*["\'][^>]*>.*?</div>',
    re.IGNORECASE | re.DOTALL,
)
_PRINT_CLEANUP_STYLE = (
    "<style>"
    ".action-banner,.print-hide,.no-print{display:none!important;}"
    "html,body{margin:0!important;padding:0!important;background:#fff!important;}"
    ".print-format-gutter{padding:0!important;margin:0!important;background:#fff!important;}"
    ".print-format{margin:0!important;box-shadow:none!important;min-height:0!important;height:auto!important;}"
    "</style>"
)


def make_attachment(content, filename):
    filename = re.sub(r"[\\/\x00-\x1f\x7f]", "_", str(filename))[-180:]
    extension = filename.rsplit(".", 1)[-1].lower()
    if extension not in MIMES:
        raise ValueError("Unsupported attachment format")
    if isinstance(content, str):
        content = content.encode("utf-8")
    if not isinstance(content, (bytes, bytearray)) or not 0 < len(content) <= MAX_BYTES:
        raise ValueError("Attachment must be nonempty and no larger than 10 MiB")
    if extension == "pdf" and not content.startswith(b"%PDF-"):
        raise ValueError("PDF generation did not return a PDF")
    return {"filename": filename, "mimetype": MIMES[extension],
            "data": base64.b64encode(content).decode("ascii")}


def _resolve_local_path(web_path):
    clean = unquote(web_path.split("?", 1)[0])
    try:
        if clean.startswith("/assets/"):
            base = pathlib.Path(frappe.utils.get_bench_path(), "sites", "assets").resolve()
            rel = clean[len("/assets/"):]
        elif clean.startswith("/files/"):
            base = pathlib.Path(frappe.get_site_path("public", "files")).resolve()
            rel = clean[len("/files/"):]
        elif clean.startswith("/private/files/"):
            base = pathlib.Path(frappe.get_site_path("private", "files")).resolve()
            rel = clean[len("/private/files/"):]
        else:
            return None
        target = (base / rel).resolve()
        target.relative_to(base)
        return target if target.is_file() else None
    except Exception:
        return None


def _file_to_data_uri(web_path):
    target = _resolve_local_path(web_path)
    if not target:
        return None
    try:
        raw = target.read_bytes()
        if len(raw) > 5 * 1024 * 1024:
            return None
        mime = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"
    except Exception:
        return None


def _inline_local_assets(html):
    def replace_link(match):
        rel_path = match.group(1)
        target = _resolve_local_path(rel_path)
        if not target:
            return match.group(0)
        try:
            css = target.read_text(encoding="utf-8", errors="ignore")
            return f"<style>{css}</style>"
        except Exception:
            return match.group(0)

    def replace_src(match):
        uri = _file_to_data_uri(match.group(2))
        return f"{match.group(1)}{uri}{match.group(3)}" if uri else match.group(0)

    def replace_css_url(match):
        uri = _file_to_data_uri(match.group(2))
        return f"url('{uri}')" if uri else match.group(0)

    html = _STYLESHEET_LINK_RE.sub(replace_link, html)
    html = _LOCAL_SRC_RE.sub(replace_src, html)
    html = _LOCAL_CSS_URL_RE.sub(replace_css_url, html)
    html = _ACTION_BANNER_RE.sub("", html)
    if "</body>" in html:
        html = html.replace("</body>", f"{_PRINT_CLEANUP_STYLE}</body>", 1)
    else:
        html = f"{html}{_PRINT_CLEANUP_STYLE}"
    return html


def html_to_pdf_via_chromium(html, page_format="A4", prefer_css_page_size=True):
    """Render HTML to PDF via the loopback Chromium service (supports Arabic, RTL, Flexbox, Web Fonts)."""
    if not html or not isinstance(html, str):
        return None
    try:
        settings = frappe.get_single("WhatsApp Settings")
        base = service_base_url(getattr(settings, "service_url", None))
        headers = service_headers()
    except Exception:
        return None

    try:
        response = requests.post(
            f"{base}/render-pdf",
            json={
                "html": _inline_local_assets(html),
                "format": page_format,
                "prefer_css_page_size": bool(prefer_css_page_size),
            },
            headers=headers,
            timeout=45,
            allow_redirects=False,
        )
        if response.status_code != 200:
            return None
        payload = response.json()
        if not payload.get("success") or not payload.get("data"):
            return None
        pdf_bytes = base64.b64decode(payload["data"])
        if pdf_bytes.startswith(b"%PDF-"):
            return pdf_bytes
    except Exception:
        return None
    return None


def document_pdf(doctype, name, print_format=None, letter_head=None):
    doc = frappe.get_doc(doctype, name)
    doc.check_permission("read")
    doc.check_permission("print")
    base_options = {"no_letterhead": 0}
    if print_format:
        if print_format != "Standard":
            pf = frappe.get_doc("Print Format", print_format)
            if pf.doc_type != doctype or pf.disabled:
                raise ValueError("Print format does not belong to this document type or is disabled")
        base_options["print_format"] = print_format
    if letter_head:
        frappe.get_doc("Letter Head", letter_head).check_permission("read")
        base_options["letterhead"] = letter_head

    # Prefer Chromium rendering so Arabic, RTL, Flexbox, and Web Fonts match browser Print 100%.
    try:
        html = frappe.get_print(doctype, name, as_pdf=False, **base_options)
        if isinstance(html, str) and html.strip():
            chromium_pdf = html_to_pdf_via_chromium(html)
            if chromium_pdf:
                return chromium_pdf
    except Exception:
        pass

    return frappe.get_print(doctype, name, as_pdf=True, **base_options)


def resolve_file(file_url, filename=None, reference_doctype=None, reference_name=None,
                 print_format=None, letter_head=None):
    """Legacy same-site File URL or document PDF endpoint; never fetch HTTP."""
    if not file_url:
        if not (reference_doctype and reference_name):
            raise ValueError("Provide a file or document reference")
        return make_attachment(document_pdf(reference_doctype, reference_name, print_format, letter_head),
                               filename or reference_name + ".pdf")
    url = urlsplit(file_url)
    site = urlsplit(get_url())
    if url.netloc and (url.scheme, url.netloc) != (site.scheme, site.netloc):
        raise ValueError("Only files from this ERPNext site are supported")
    path = unquote(url.path)
    if path == "/api/method/frappe.utils.print_format.download_pdf":
        query = parse_qs(url.query)
        dt, name = query.get("doctype", [""])[0], query.get("name", [""])[0]
        if not dt or not name or (reference_doctype and reference_doctype != dt) or (reference_name and reference_name != name):
            raise ValueError("Invalid PDF document reference")
        return make_attachment(document_pdf(dt, name, print_format or query.get("format", [None])[0], letter_head),
                               filename or name + ".pdf")
    if not path.startswith(("/files/", "/private/files/")):
        raise ValueError("Only registered ERPNext File records are supported")
    matches = frappe.get_list("File", filters={"file_url": path}, pluck="name")
    if len(matches) != 1:
        raise ValueError("File not found, ambiguous, or not permitted")
    doc = frappe.get_doc("File", matches[0])
    doc.check_permission("read")
    if doc.attached_to_doctype and doc.attached_to_name:
        frappe.get_doc(doc.attached_to_doctype, doc.attached_to_name).check_permission("read")
    return make_attachment(doc.get_content(), filename or doc.file_name)
