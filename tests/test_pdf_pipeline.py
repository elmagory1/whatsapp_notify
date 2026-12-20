"""Standalone mock tests; no live Frappe site or WhatsApp account needed."""
import base64
import importlib
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

frappe = types.ModuleType("frappe")
frappe._ = lambda text: text
frappe.whitelist = lambda **kwargs: lambda f: f
frappe.get_doc = MagicMock()
frappe.get_single = MagicMock()
frappe.get_print = MagicMock()
frappe.get_list = MagicMock()
frappe.conf = {"whatsapp_api_key": "x" * 32}
frappe.session = types.SimpleNamespace(user="Administrator")
frappe.scrub = lambda v: v.lower().replace(" ", "_")
frappe.log_error = MagicMock()
frappe.only_for = MagicMock()
frappe.throw = MagicMock(side_effect=RuntimeError)
frappe.enqueue = MagicMock()
frappe.set_user = MagicMock()
frappe.db = types.SimpleNamespace(exists=MagicMock(return_value=False), get_value=MagicMock(return_value=1))
utils = types.ModuleType("frappe.utils")
utils.now = utils.today = lambda: "2026-12-20"
utils.add_days = lambda date, days: "2026-11-20"
utils.now_datetime = utils.get_datetime = utils.add_to_date = utils.today
utils.get_url = lambda *args: "https://erp.example"
sys.modules["frappe"] = frappe
sys.modules["frappe.utils"] = utils
model = types.ModuleType("frappe.model")
document = types.ModuleType("frappe.model.document")
document.Document = object
sys.modules["frappe.model"] = model
sys.modules["frappe.model.document"] = document
requests = types.ModuleType("requests")
requests.post = MagicMock()
requests.get = MagicMock()
requests.RequestException = type("RequestException", (Exception,), {})
sys.modules["requests"] = requests
attachments = importlib.import_module("whatsapp_notify.attachments")
api = importlib.import_module("whatsapp_notify.api")
reports = importlib.import_module("whatsapp_notify.report_scheduler")

scheduled = importlib.import_module("whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report")

PDF = b"%PDF-1.4\n%%EOF"


class TestPipeline(unittest.TestCase):
    def setUp(self):
        frappe.get_doc.reset_mock()
        frappe.get_print.reset_mock()
        frappe.get_list.reset_mock()
        frappe.get_single.return_value = types.SimpleNamespace(
            enabled=True, service_url="http://localhost:3000", default_country_code="218",
            get=lambda field: None, max_retries=3)
        self.log = MagicMock()
        self.log.insert.return_value = self.log
        self.log.name = "WA-MSG-TEST"
        self.log.phone_number = "12345@g.us"
        self.log.message = "Report"
        self.log.status = "Pending"
        frappe.get_doc.return_value = self.log
        self.log.check_permission.side_effect = None
        self.log.doc_type = "Sales Invoice"
        self.log.disabled = False
        frappe.get_print.return_value = PDF

    def test_pdf_encoding_and_unsafe_input(self):
        a = attachments.make_attachment(PDF, "فاتورة.pdf")
        self.assertEqual(base64.b64decode(a["data"]), PDF)
        self.assertEqual(a["mimetype"], "application/pdf")
        for invalid in (b"", b"<html>", b"%PDF-"+b"x"*attachments.MAX_BYTES):
            with self.assertRaises(ValueError):
                attachments.make_attachment(invalid, "test.pdf")

    def test_document_permissions_and_options(self):
        self.assertEqual(attachments.document_pdf("Sales Invoice", "INV", "Arabic", "Head"), PDF)
        self.log.check_permission.assert_any_call("read")
        self.log.check_permission.assert_any_call("print")
        frappe.get_print.assert_any_call("Sales Invoice", "INV", as_pdf=False,
                                         no_letterhead=0, print_format="Arabic", letterhead="Head")
        frappe.get_print.assert_any_call("Sales Invoice", "INV", as_pdf=True,
                                         no_letterhead=0, print_format="Arabic", letterhead="Head")
        self.log.check_permission.side_effect = PermissionError
        with self.assertRaises(PermissionError):
            attachments.document_pdf("Sales Invoice", "INV")

    def test_remote_url_is_never_loaded(self):
        with self.assertRaises(ValueError):
            attachments.resolve_file("https://other.example/private/files/x.pdf")

    def test_table_dict_and_array_rows_no_truncation(self):
        columns = [{"fieldname":"item", "label":"الصنف"},{"fieldname":"hidden", "hidden":1},{"fieldname":"qty", "label":"Qty"}]
        headers, rows = reports.report_table({"columns":columns,"result":[{"item":"<script>", "qty":2},["x","secret",0]]*51})
        self.assertEqual(len(rows),102)
        self.assertEqual(rows[1],["x",0])
        rendered = reports.render_html("Test",{},headers,rows)
        self.assertIn("&lt;script&gt;",rendered)
        self.assertNotIn("secret",rendered)

    @patch.object(api.requests,"post")
    def test_attachment_transport(self, post):
        post.return_value.status_code=200
        post.return_value.json.return_value={"success":True,"message_id":"id"}
        result=api._send_message("12345@g.us","Report",attachment_factory=lambda:attachments.make_attachment(PDF,"report.pdf"))
        self.assertTrue(result["success"])
        self.assertEqual(self.log.status,"Sent")
        payload=post.call_args.kwargs["json"]
        self.assertEqual(base64.b64decode(payload["attachment"]["data"]),PDF)
        self.assertEqual(post.call_args.kwargs["headers"]["X-Whatsapp-Key"],"x"*32)
        self.assertNotIn("media_url",payload)

    @patch.object(api.requests,"post")
    def test_failed_generation_does_not_send_text(self, post):
        def bad():
            raise ValueError("wkhtmltopdf failed")
        result=api._send_message("12345@g.us","Report",attachment_factory=bad)
        self.assertFalse(result["success"])
        self.assertEqual(self.log.status,"Failed")
        post.assert_not_called()

    @patch.object(api.requests,"post")
    def test_http_failure_marks_failed(self, post):
        post.return_value.status_code=413
        post.return_value.json.return_value={"success":False,"message":"Request too large"}
        result=api._send_message("12345@g.us","Report",attachment=attachments.make_attachment(PDF,"report.pdf"))
        self.assertFalse(result["success"])
        self.assertIn("413",self.log.error_message)

    @patch.object(reports,"get_report_content_frappe_way",return_value=PDF)
    @patch.object(api.requests,"post")
    def test_pdf_report_really_attached(self,post,generate):
        post.return_value.status_code=200
        post.return_value.json.return_value={"success":True,"message_id":"id"}
        response=reports.send_scheduled_report("Sales Register","12345@g.us",{"company":"A"})
        self.assertTrue(response["success"])
        self.assertEqual(post.call_args.kwargs["json"]["attachment"]["mimetype"],"application/pdf")
        self.assertEqual(generate.call_args.args[1]["company"],"A")

    @patch.object(api.requests,"post")
    def test_auto_invoice_attachment_opt_in(self, post):
        settings=frappe.get_single.return_value
        settings.get=lambda name: {"attach_invoice_pdf":1,"invoice_print_format":"Standard"}.get(name)
        post.return_value.status_code=200
        post.return_value.json.return_value={"success":True,"message_id":"id"}
        response=api._send_message("218911234567","Invoice","Sales Invoice","INV","New Invoice")
        self.assertTrue(response["success"])
        self.assertEqual(post.call_args.kwargs["json"]["attachment"]["filename"],"INV.pdf")

    def test_scheduled_report_does_not_count_false_success(self):
        doc=scheduled.WhatsAppScheduledReport()
        doc.enabled=1
        doc.filters='{"company":"A"}'
        doc.frequency="Daily"
        doc.recipients=[types.SimpleNamespace(recipient_name="A",company=None),types.SimpleNamespace(recipient_name="B",company="B")]
        doc.get_recipient_phone=MagicMock(side_effect=["12345@g.us","218911234567"])
        doc.send_to_recipient=MagicMock(side_effect=[{"success":False,"message":"HTTP 502"},{"success":True}])
        doc.total_sent=2
        doc.calculate_next_scheduled=MagicMock()
        doc.save=MagicMock()
        result=doc.send_report()
        self.assertFalse(result["success"])
        self.assertEqual((result["sent"],result["failed"]),(1,1))
        self.assertEqual(doc.total_sent,3)
        self.assertEqual(doc.send_to_recipient.call_args_list[1].args[2]["company"],"B")

    def test_missing_service_key_is_rejected(self):
        from whatsapp_notify.transport import service_headers
        with patch.dict(frappe.conf,{"whatsapp_api_key":""}):
            with self.assertRaises(ValueError):
                service_headers()

    def test_service_base_url_enforces_loopback(self):
        from whatsapp_notify.transport import service_base_url
        self.assertEqual(service_base_url("http://127.0.0.1:3000/"), "http://127.0.0.1:3000")
        self.assertEqual(service_base_url("http://localhost:3000"), "http://localhost:3000")
        for bad in ("https://evil.example", "http://192.168.1.50:3000", "ftp://127.0.0.1:3000", ""):
            with self.assertRaises(ValueError):
                service_base_url(bad)

    def test_partial_reference_rejected(self):
        with self.assertRaises(ValueError):
            api.send_message("218911234567", "hi", reference_doctype="Sales Invoice")
        with self.assertRaises(ValueError):
            api.send_message_with_file("218911234567", "hi", reference_name="INV-1")

    @patch.object(api.requests, "post")
    def test_purchase_invoice_auto_pdf_uses_custom_format(self, post):
        settings = frappe.get_single.return_value
        settings.get = lambda name: {"attach_invoice_pdf": 1, "purchase_invoice_print_format": "Arabic PI"}.get(name)
        self.log.doc_type = "Purchase Invoice"
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"success": True, "message_id": "pi-id"}
        response = api._send_message("218911234567", "PI", "Purchase Invoice", "PINV-1", "Purchase Invoice")
        self.assertTrue(response["success"])
        frappe.get_print.assert_any_call(
            "Purchase Invoice", "PINV-1", as_pdf=True, no_letterhead=0, print_format="Arabic PI"
        )

    @patch.object(attachments.requests, "post")
    def test_document_pdf_prefers_chromium_when_available(self, post):
        frappe.get_print.side_effect = lambda dt, nm, **kw: "<html><body>فاتورة</body></html>" if not kw.get("as_pdf") else PDF
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"success": True, "data": base64.b64encode(b"%PDF-1.7-chromium").decode("ascii")}
        res = attachments.document_pdf("Sales Invoice", "INV", "Arabic", "Head")
        self.assertEqual(res, b"%PDF-1.7-chromium")
        self.assertEqual(post.call_args[0][0], "http://127.0.0.1:3000/render-pdf")
        frappe.get_print.side_effect = None

    def test_invoice_duplicate_prevention(self):
        notifications = importlib.import_module("whatsapp_notify.notifications")
        frappe.enqueue.reset_mock()
        frappe.get_single.return_value = types.SimpleNamespace(
            enabled=True, enable_invoice_notifications=True, enable_supplier_notifications=True
        )
        inv = types.SimpleNamespace(doctype="Sales Invoice", name="SINV-001", docstatus=1)
        notifications.enqueue_invoice_notification(inv)
        frappe.enqueue.assert_called_once()
        self.assertTrue(frappe.enqueue.call_args.kwargs["enqueue_after_commit"])
        self.assertEqual(frappe.enqueue.call_args.kwargs["job_id"], "whatsapp_invoice:Sales Invoice:SINV-001")

        # Duplicate log already exists -> should skip sending
        inv_doc = MagicMock(docstatus=1)
        frappe.get_doc.return_value = inv_doc
        frappe.db.exists.return_value = True
        with patch.object(notifications, "send_invoice_notification") as send_inv:
            notifications.process_invoice_notification("Sales Invoice", "SINV-001", "Administrator")
            send_inv.assert_not_called()
        frappe.db.exists.return_value = False

    def test_scheduled_report_lock_prevents_concurrent_send(self):
        doc = scheduled.WhatsAppScheduledReport()
        doc.name = "REP-1"
        doc.enabled = 1
        fake_lock = MagicMock()
        fake_lock.acquire.return_value = False
        fake_cache = MagicMock()
        fake_cache.lock.return_value = fake_lock
        frappe.cache = MagicMock(return_value=fake_cache)
        try:
            result = doc.send_report()
            self.assertFalse(result["success"])
            self.assertIn("already in progress", result["error"])
        finally:
            delattr(frappe, "cache")

    def test_scheduled_report_validate_trims_group_and_blocks_role(self):
        doc = scheduled.WhatsAppScheduledReport()
        doc.enabled = 1
        doc.filters = '{"company": "A"}'
        doc.report_name = None
        doc.frequency = "Daily"
        doc.send_time = "09:00:00"
        group_r = types.SimpleNamespace(recipient_type="WhatsApp Group", group_id="  120363000000000000@g.us  ")
        doc.recipients = [group_r]
        doc.validate()
        self.assertEqual(group_r.group_id, "120363000000000000@g.us")

        role_r = types.SimpleNamespace(recipient_type="Role", group_id=None)
        doc.recipients = [role_r]
        with self.assertRaises(RuntimeError):
            doc.validate()

    def test_report_none_rows_and_currency_formatting(self):
        columns = [
            {"fieldname": "customer", "label": "العميل", "fieldtype": "Data"},
            {"fieldname": "amount", "label": "المبلغ", "fieldtype": "Currency"},
            {"fieldname": "qty", "label": "الكمية", "fieldtype": "Int"},
        ]
        headers, rows = reports.report_table({
            "columns": columns,
            "result": [{"customer": "شركة ليبيا", "amount": 12500.5, "qty": 1000}, None],
        })
        self.assertEqual(len(rows), 1)
        rendered = reports.render_html("تقرير المبيعات", {"company": "A"}, headers, rows, fieldtypes=["Data", "Currency", "Int"])
        self.assertIn("12,500.50", rendered)
        self.assertIn("1,000", rendered)
        self.assertIn('dir="rtl"', rendered)

    @patch.object(reports, "get_report_content_frappe_way", return_value=b"PK\x03\x04")
    def test_generate_report_excel_extension(self, _gen):
        out = reports.generate_report("Sales Register", {}, "EXCEL")
        self.assertTrue(out["file_name"].endswith(".xlsx"))

    @patch.object(api.requests, "post")
    def test_retry_message_blocks_attachment_and_uncertain(self, post):
        self.log.status = "Failed"
        self.log.has_attachment = 1
        self.log.retry_count = 0
        self.log.error_message = "HTTP 500"
        res = api.retry_message("WA-MSG-TEST")
        self.assertFalse(res["success"])
        post.assert_not_called()

        self.log.has_attachment = 0
        self.log.error_message = "Connection/timeout: delivery uncertain"
        res = api.retry_message("WA-MSG-TEST")
        self.assertFalse(res["success"])
        post.assert_not_called()

        self.log.error_message = "HTTP 503: WhatsApp not ready"
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"success": True, "message_id": "retry-ok"}
        res = api.retry_message("WA-MSG-TEST")
        self.assertTrue(res["success"])
        self.assertEqual(self.log.retry_count, 1)


if __name__ == "__main__":
    unittest.main()
