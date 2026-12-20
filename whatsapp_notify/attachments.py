"""Generate and transport attachments without exposing public file URLs."""
import base64
import re
from urllib.parse import parse_qs, urlsplit, unquote

import frappe
from frappe.utils import get_url

MAX_BYTES = 10 * 1024 * 1024
MIMES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "csv": "text/csv",
    "html": "text/html",
}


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


def document_pdf(doctype, name, print_format=None, letter_head=None):
    doc = frappe.get_doc(doctype, name)
    doc.check_permission("read")
    doc.check_permission("print")
    options = {"as_pdf": True, "no_letterhead": 0}
    if print_format:
        if print_format != "Standard":
            pf = frappe.get_doc("Print Format", print_format)
            if pf.doc_type != doctype or pf.disabled:
                raise ValueError("Print format does not belong to this document type or is disabled")
        options["print_format"] = print_format
    if letter_head:
        frappe.get_doc("Letter Head", letter_head).check_permission("read")
        options["letterhead"] = letter_head
    return frappe.get_print(doctype, name, **options)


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
