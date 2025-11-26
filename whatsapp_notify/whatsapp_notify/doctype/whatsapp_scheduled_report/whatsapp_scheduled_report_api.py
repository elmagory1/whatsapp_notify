import frappe
from frappe import _

@frappe.whitelist()
def get_report_columns(report_name):
	"""جلب أعمدة التقرير للاستخدام في اختيار الأعمدة"""
	try:
		from frappe.desk.query_report import run
		from frappe.utils import today, add_days
		
		default_filters = {
			"from_date": add_days(today(), -30),
			"to_date": today(),
			"company": frappe.defaults.get_user_default("Company"),
		}
		
		try:
			result = run(report_name, filters=default_filters, ignore_prepared_report=True)
		except Exception:
			result = run(report_name, filters={}, ignore_prepared_report=True)
		
		columns = []
		if isinstance(result, dict):
			columns = result.get("columns", [])
		
		formatted = []
		for col in columns:
			if isinstance(col, dict):
				fieldname = col.get("fieldname") or col.get("label") or ""
				label = col.get("label") or fieldname
				formatted.append({"fieldname": fieldname, "label": label})
			elif isinstance(col, str):
				formatted.append({"fieldname": col, "label": col})
		
		return formatted
	except Exception as e:
		frappe.log_error(f"Get Report Columns Error: {str(e)}", "WhatsApp Report Columns")
		return []
