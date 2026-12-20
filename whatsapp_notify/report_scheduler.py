"""Render standard Frappe report results to actual document attachments."""
import csv
import html
import json
from io import BytesIO, StringIO
from pathlib import Path
from urllib.parse import quote, urlencode

import frappe
from frappe.utils import add_days, get_url, today
from whatsapp_notify.api import _send_message
from whatsapp_notify.attachments import make_attachment
from whatsapp_notify.transport import require_manager


def _extract_columns(columns):
    visible = []
    for index, column in enumerate(columns):
        if isinstance(column, dict):
            if column.get("hidden"):
                continue
            key = column.get("fieldname")
            label = column.get("label") or key or str(index + 1)
            fieldtype = column.get("fieldtype") or ""
        else:
            parts = str(column).split(":")
            label = parts[0]
            key = frappe.scrub(label)
            fieldtype = parts[1].split("/")[0] if len(parts) > 1 else ""
        visible.append((index, key, label, fieldtype))
    return visible


def report_table(result):
    if not isinstance(result, dict) or not isinstance(result.get("result"), list):
        raise ValueError("Unexpected report result; prepared report data is not available")
    columns = result.get("columns") or []
    if not columns:
        raise ValueError("Report has no exportable columns")
    visible = _extract_columns(columns)
    if not visible:
        raise ValueError("Report has no visible columns")
    rows = []
    for row in result["result"]:
        if row is None:
            continue
        if isinstance(row, dict):
            rows.append([row.get(key) for _, key, _, _ in visible])
        elif isinstance(row, (list, tuple)):
            rows.append([row[i] if i < len(row) else None for i, _, _, _ in visible])
        else:
            raise ValueError("Unsupported report row")
    return [label for _, _, label, _ in visible], rows


def _run_table(report_name, filters):
    from frappe.desk.query_report import run
    result = run(report_name, filters=dict(filters), ignore_prepared_report=True, are_default_filters=False)
    headers, rows = report_table(result)
    fieldtypes = [ft for _, _, _, ft in _extract_columns(result.get("columns") or [])]
    return headers, rows, fieldtypes


def _format_cell(value, fieldtype=""):
    if value is None:
        return ""
    if fieldtype in ("Currency", "Float", "Percent") and isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{value:,.2f}"
    if fieldtype == "Int" and isinstance(value, int) and not isinstance(value, bool):
        return f"{value:,d}"
    return str(value)


def render_html(report_name, filters, headers, rows, letter_head=None, fieldtypes=None):
    def esc(value):
        return html.escape("" if value is None else str(value))
    types = list(fieldtypes) if fieldtypes else [""] * len(headers)
    heading = ""
    if letter_head:
        letter = frappe.get_doc("Letter Head", letter_head)
        letter.check_permission("read")
        heading = letter.content or ""
    cells = "".join(f"<th>{esc(label)}</th>" for label in headers)
    body_rows = []
    for row in rows:
        tds = []
        for idx, value in enumerate(row):
            ft = types[idx] if idx < len(types) else ""
            formatted = _format_cell(value, ft)
            cls = ' class="num"' if ft in ("Currency", "Float", "Int", "Percent") else ""
            tds.append(f"<td{cls}>{esc(formatted)}</td>")
        body_rows.append("<tr>" + "".join(tds) + "</tr>")
    body = "".join(body_rows)
    if not rows:
        body = f'<tr><td colspan="{len(headers)}">لا توجد بيانات</td></tr>'
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
    <style>body{{font-family:'DejaVu Sans','Noto Naskh Arabic','Noto Sans Arabic',Tahoma,Arial,sans-serif;font-size:10pt}}
    table{{width:100%;border-collapse:collapse;table-layout:auto}}
    th,td{{border:1px solid #ccc;padding:5px;word-wrap:break-word;text-align:right}}
    td.num{{direction:ltr;text-align:left;white-space:nowrap}}
    th{{background:#e5eee9}}thead{{display:table-header-group}}tr{{page-break-inside:avoid}}
    </style></head><body>{heading}<h2>{esc(report_name)}</h2>
    <p>{esc(today())} | {esc(json.dumps(filters, ensure_ascii=False, default=str))}</p>
    <table><thead><tr>{cells}</tr></thead><tbody>{body}</tbody></table></body></html>"""


def get_report_html(report_name, filters, letter_head=None):
    headers, rows, fieldtypes = _run_table(report_name, filters)
    return render_html(report_name, filters, headers, rows, letter_head, fieldtypes=fieldtypes)


def get_report_content_frappe_way(report_name, filters, file_format="XLSX", letter_head=None):
    headers, rows, fieldtypes = _run_table(report_name, filters)
    kind = file_format.upper()
    if kind in ("PDF", "HTML"):
        content = render_html(report_name, filters, headers, rows, letter_head, fieldtypes=fieldtypes)
        if kind == "PDF":
            from whatsapp_notify.attachments import html_to_pdf_via_chromium
            chromium_pdf = html_to_pdf_via_chromium(
                content.replace("<style>", "<style>@page{size:A4 landscape;margin:10mm}", 1),
                page_format="A4",
                prefer_css_page_size=True,
            )
            if chromium_pdf:
                return chromium_pdf
            from frappe.utils.pdf import get_pdf
            return get_pdf(content, options={"orientation": "Landscape", "page-size": "A4"})
        return content.encode("utf-8")
    if kind == "CSV":
        output = StringIO()
        writer = csv.writer(output)
        def safe(value):
            if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                return "'" + value
            return value
        writer.writerow([safe(v) for v in headers])
        writer.writerows([safe(v) for v in row] for row in rows)
        return output.getvalue().encode("utf-8-sig")
    if kind in ("XLSX", "EXCEL"):
        import xlsxwriter
        output = BytesIO()
        with xlsxwriter.Workbook(output, {"strings_to_formulas": False, "strings_to_urls": False}) as book:
            sheet = book.add_worksheet()
            for i, row in enumerate([headers] + rows):
                for j, value in enumerate(row):
                    if value is not None:
                        sheet.write(i, j, value if isinstance(value, (str, int, float, bool)) else str(value))
        return output.getvalue()
    raise ValueError("Unsupported report format")


def send_scheduled_report(report_name, phone_number, filters=None, file_format="PDF",
                          custom_message=None, letter_head=None):
    filters = dict(filters or {})
    filters.setdefault("from_date", add_days(today(), -30))
    filters.setdefault("to_date", today())
    kind = "XLSX" if file_format.upper() == "EXCEL" else file_format.upper()
    filename = f"{report_name}_{today()}.{kind.lower()}"
    message = custom_message or f"📊 {report_name}\n📅 {today()}\n📁 {kind}"
    return _send_message(phone_number, message, notification_type="Scheduled Report",
        attachment_factory=lambda: make_attachment(
            get_report_content_frappe_way(report_name, filters, kind, letter_head), filename))


def generate_report(report_name, filters, file_format="PDF"):
    # Return the bytes rather than silently claiming success without a file.
    kind = "XLSX" if file_format.upper() == "EXCEL" else file_format.upper()
    content = get_report_content_frappe_way(report_name, filters, kind)
    return {"data": content, "file_name": f"{report_name}_{today()}.{kind.lower()}"}


def get_report_summary(report_name, filters):
    return f"📌 {report_name}"


def get_report_link(report_name, filters):
    return f"{get_url()}/app/query-report/{quote(report_name, safe='')}?{urlencode(filters)}"


def send_message_with_attachment(phone, message, file_content, file_name, notification_type="Custom"):
    return _send_message(phone, message, notification_type=notification_type,
                         attachment_factory=lambda: make_attachment(file_content, file_name))


def send_message_with_file(phone, message, file_path, notification_type="Custom"):
    # Internal compatibility helper: never read arbitrary filesystem paths.
    path = Path(file_path).resolve()
    allowed = [Path(frappe.get_site_path(scope, "files")).resolve() for scope in ("private", "public")]
    if not any(root in path.parents for root in allowed):
        raise ValueError("File must be within this site's files directory")
    from whatsapp_notify.api import send_message_with_file as send_file
    root = next(root for root in allowed if root in path.parents)
    prefix = "/private/files/" if root == allowed[0] else "/files/"
    return send_file(phone, message, file_url=prefix + path.relative_to(root).as_posix(),
                     notification_type=notification_type)


@frappe.whitelist(methods=["POST"])
def send_report_now(report_name, phone_number, filters=None, file_format="PDF", letter_head=None):
    require_manager()
    if isinstance(filters, str):
        filters = json.loads(filters)
    return send_scheduled_report(report_name, phone_number, filters, file_format, letter_head=letter_head)


# Legacy broad-recipient jobs intentionally disabled. Use explicit scheduled reports.
def get_report_recipients(report_name):
    return []


def send_daily_accounts_payable():
    return None


def send_weekly_accounts_receivable():
    return None


def send_weekly_sales_report():
    return None
