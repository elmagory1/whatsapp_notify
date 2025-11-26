// Copyright (c) 2024, Mohamed Almagory and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Scheduled Report', {
	refresh: function(frm) {
		// إضافة زر "إرسال الآن" إذا كان المستند محفوظاً
		if (!frm.is_new()) {
			frm.add_custom_button(__('Send Now'), function() {
				send_report_now(frm);
			}, __('Actions'));
			
			// تلوين الزر
			frm.page.btn_primary.addClass('btn-primary');
		}
		
		// إضافة زر "Test Filters" للتحقق من الفلاتر
		if (!frm.is_new() && frm.doc.filters) {
			frm.add_custom_button(__('Test Filters'), function() {
				test_filters(frm);
			}, __('Actions'));
		}
		
		// عرض معلومات الحالة
		if (frm.doc.last_sent) {
			frm.dashboard.add_indicator(__('Last Sent: {0}', [frm.doc.last_sent]), 'blue');
		}
		
		if (frm.doc.next_scheduled) {
			frm.dashboard.add_indicator(__('Next: {0}', [frm.doc.next_scheduled]), 'green');
		}
		
		if (frm.doc.total_sent) {
			frm.dashboard.add_indicator(__('Total Sent: {0}', [frm.doc.total_sent]), 'orange');
		}
		
		if (frm.doc.last_error) {
			frm.dashboard.add_indicator(__('Last Error'), 'red');
		}
	},
	
	report_name: function(frm) {
		// عند اختيار التقرير، الحصول على نوعه
		if (frm.doc.report_name) {
			frappe.db.get_value('Report', frm.doc.report_name, 'report_type', function(r) {
				if (r && r.report_type) {
					frm.set_value('report_type', r.report_type);
				}
			});
		}
	},
	
	frequency: function(frm) {
		// تحديث الوقت الافتراضي حسب التكرار
		if (!frm.doc.send_time) {
			frm.set_value('send_time', '09:00:00');
		}
	}
});

// دالة إرسال التقرير الآن
function send_report_now(frm) {
	// التحقق من البيانات
	if (!frm.doc.recipients || frm.doc.recipients.length === 0) {
		frappe.msgprint({
			title: __('No Recipients'),
			message: __('Please add at least one recipient before sending.'),
			indicator: 'red'
		});
		return;
	}
	
	// تأكيد الإرسال
	frappe.confirm(
		__('Are you sure you want to send this report now to {0} recipient(s)?', [frm.doc.recipients.length]),
		function() {
			// عرض رسالة الانتظار
			frappe.show_alert({
				message: __('Sending report...'),
				indicator: 'blue'
			}, 3);
			
			// استدعاء الدالة في الخادم
			frappe.call({
				method: 'whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report.send_now',
				args: {
					docname: frm.doc.name
				},
				freeze: true,
				freeze_message: __('Sending WhatsApp Report...'),
				callback: function(r) {
					if (r.message) {
						if (r.message.success) {
							// نجح الإرسال
							frappe.show_alert({
								message: __('Report sent successfully! Sent: {0}, Failed: {1}', 
									[r.message.sent || 0, r.message.failed || 0]),
								indicator: 'green'
							}, 5);
							
							// تحديث النموذج
							frm.reload_doc();
						} else {
							// فشل الإرسال
							frappe.msgprint({
								title: __('Send Failed'),
								message: __('Error: {0}', [r.message.error || 'Unknown error']),
								indicator: 'red'
							});
						}
					}
				},
				error: function(r) {
					frappe.msgprint({
						title: __('Send Failed'),
						message: __('An error occurred while sending the report.'),
						indicator: 'red'
					});
				}
			});
		}
	);
}

// دالة اختبار الفلاتر
function test_filters(frm) {
	if (!frm.doc.filters) {
		frappe.msgprint({
			title: __('No Filters'),
			message: __('No filters defined to test.'),
			indicator: 'orange'
		});
		return;
	}
	
	try {
		// محاولة تحليل JSON
		let filters = JSON.parse(frm.doc.filters);
		
		// عرض الفلاتر
		let filter_html = '<table class="table table-bordered">';
		filter_html += '<thead><tr><th>Field</th><th>Value</th></tr></thead><tbody>';
		
		for (let key in filters) {
			filter_html += `<tr><td><b>${key}</b></td><td>${filters[key]}</td></tr>`;
		}
		
		filter_html += '</tbody></table>';
		
		frappe.msgprint({
			title: __('Filters Preview'),
			message: filter_html,
			indicator: 'blue'
		});
		
	} catch (e) {
		frappe.msgprint({
			title: __('Invalid JSON'),
			message: __('The filters field contains invalid JSON: {0}', [e.message]),
			indicator: 'red'
		});
	}
}

// إضافة زر سريع في List View
frappe.listview_settings['WhatsApp Scheduled Report'] = {
	add_fields: ['enabled', 'frequency', 'last_sent', 'total_sent'],
	
	get_indicator: function(doc) {
		if (doc.enabled) {
			return [__('Enabled'), 'green', 'enabled,=,1'];
		} else {
			return [__('Disabled'), 'red', 'enabled,=,0'];
		}
	},
	
	onload: function(listview) {
		// إضافة زر "Send All Now" في List View
		listview.page.add_inner_button(__('Send All Enabled'), function() {
			send_all_enabled_reports();
		});
	}
};

// دالة إرسال جميع التقارير المفعلة
function send_all_enabled_reports() {
	frappe.confirm(
		__('Are you sure you want to send all enabled reports now?'),
		function() {
			frappe.call({
				method: 'whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report.send_scheduled_reports',
				freeze: true,
				freeze_message: __('Sending all enabled reports...'),
				callback: function(r) {
					frappe.show_alert({
						message: __('All enabled reports have been queued for sending.'),
						indicator: 'green'
					}, 5);
				}
			});
		}
	);
}
