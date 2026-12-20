// Copyright (c) 2024, Mohamed Almagory and contributors
// For license information, please see license.txt

frappe.ui.form.on('WhatsApp Scheduled Report', {
	refresh: function(frm) {
        frm.add_custom_button(__("Get WhatsApp Groups"), () => {
            frappe.call({
                method: "whatsapp_notify.api.get_groups",
                freeze: true,
                freeze_message: __("Loading WhatsApp groups..."),
                callback(r) {
                    const groups = (r.message || {}).groups || [];
                    show_whatsapp_groups_dialog(frm, groups);
                }
            });
        }, __("Actions"));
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

// عرض نافذة منظمة لمجموعات واتساب مع البحث والإضافة المباشرة والنسخ
function show_whatsapp_groups_dialog(frm, groups) {
	const dialog = new frappe.ui.Dialog({
		title: __('WhatsApp Groups'),
		size: 'large',
		fields: [
			{
				fieldname: 'search',
				label: __('Search Groups'),
				fieldtype: 'Data',
				placeholder: __('Filter by group name or ID...')
			},
			{
				fieldname: 'groups_html',
				fieldtype: 'HTML'
			}
		]
	});

	const existing_ids = new Set(
		(frm.doc.recipients || [])
			.filter(row => row.recipient_type === 'WhatsApp Group' && row.group_id)
			.map(row => String(row.group_id).trim())
	);

	function render_groups(query) {
		const q = (query || '').trim().toLowerCase();
		const filtered = groups.filter(g => {
			const name = (g.name || '').toLowerCase();
			const id = (g.id || '').toLowerCase();
			return !q || name.includes(q) || id.includes(q);
		});

		const $wrapper = dialog.fields_dict.groups_html.$wrapper;
		if (!filtered.length) {
			$wrapper.html(`<div class="text-muted text-center" style="padding: 24px;">${__('No groups found')}</div>`);
			return;
		}

		const rows_html = filtered.map(g => {
			const clean_id = String(g.id || '').trim();
			const raw_name = (g.name && String(g.name).trim()) ? String(g.name).trim() : '';
			const display_name = raw_name
				? `<strong>${frappe.utils.escape_html(raw_name)}</strong>`
				: `<span class="text-muted font-italic">${__('Unnamed Group')}</span>`;
			const already_added = existing_ids.has(clean_id);
			const add_btn_html = already_added
				? `<button type="button" class="btn btn-xs btn-default" disabled>${__('Added')}</button>`
				: `<button type="button" class="btn btn-xs btn-primary wa-add-group" data-id="${frappe.utils.escape_html(clean_id)}" data-name="${frappe.utils.escape_html(raw_name || clean_id)}">${__('Add Recipient')}</button>`;

			return `
				<tr>
					<td style="vertical-align: middle;">${display_name}</td>
					<td style="vertical-align: middle; direction: ltr; text-align: left; font-family: monospace; font-size: 12px; color: #555;">
						${frappe.utils.escape_html(clean_id)}
					</td>
					<td style="vertical-align: middle; white-space: nowrap; text-align: center;">
						${add_btn_html}
						<button type="button" class="btn btn-xs btn-default wa-copy-group" data-id="${frappe.utils.escape_html(clean_id)}" style="margin-inline-start: 4px;">
							${__('Copy')}
						</button>
					</td>
				</tr>
			`;
		}).join('');

		$wrapper.html(`
			<div style="margin-bottom: 8px; font-size: 12px;" class="text-muted">
				${__('Total Groups: {0}', [filtered.length])}
			</div>
			<div style="max-height: 400px; overflow-y: auto; border: 1px solid var(--border-color, #d1d8dd); border-radius: 6px;">
				<table class="table table-hover table-condensed" style="margin: 0;">
					<thead style="position: sticky; top: 0; background: var(--subtle-fg, #f7fafc); z-index: 1;">
						<tr>
							<th>${__('Group Name')}</th>
							<th>${__('WhatsApp Group ID')}</th>
							<th style="text-align: center; width: 170px;">${__('Actions')}</th>
						</tr>
					</thead>
					<tbody>${rows_html}</tbody>
				</table>
			</div>
		`);

		$wrapper.find('.wa-copy-group').on('click', function() {
			const gid = $(this).attr('data-id');
			frappe.utils.copy_to_clipboard(gid);
			frappe.show_alert({message: __('Group ID copied'), indicator: 'green'}, 3);
		});

		$wrapper.find('.wa-add-group').on('click', function() {
			const $btn = $(this);
			const gid = $btn.attr('data-id');
			const gname = $btn.attr('data-name');
			if (existing_ids.has(gid)) return;

			const row = frm.add_child('recipients');
			row.recipient_type = 'WhatsApp Group';
			row.recipient_name = gname;
			row.group_id = gid;
			frm.refresh_field('recipients');
			existing_ids.add(gid);

			$btn.removeClass('btn-primary').addClass('btn-default').prop('disabled', true).text(__('Added'));
			frappe.show_alert({message: __('Group added to recipients'), indicator: 'green'}, 3);
		});
	}

	dialog.fields_dict.search.$input.on('input', function() {
		render_groups($(this).val());
	});

	dialog.show();
	render_groups('');
}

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
								message: __('Error: {0}', [frappe.utils.escape_html(r.message.error || 'Unknown error')]),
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
			filter_html += `<tr><td><b>${frappe.utils.escape_html(String(key))}</b></td><td>${frappe.utils.escape_html(String(filters[key]))}</td></tr>`;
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
    onload(listview) {
        if (!(frappe.user.has_role("System Manager") || frappe.user.has_role("Accounts Manager"))) return;
        listview.page.add_inner_button(__("Send All Enabled"), () => {
            frappe.confirm(__("Queue all enabled reports for their configured recipients?"), () => {
                frappe.call({
                    method: "whatsapp_notify.whatsapp_notify.doctype.whatsapp_scheduled_report.whatsapp_scheduled_report.send_all_now",
                    callback(r) {
                        frappe.show_alert({message: __("Reports queued: {0}", [(r.message || {}).queued || 0]), indicator: "blue"});
                    }
                });
            });
        });
    }
};
