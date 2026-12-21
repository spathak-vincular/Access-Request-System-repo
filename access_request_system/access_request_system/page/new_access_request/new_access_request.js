frappe.pages['new-access-request'].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __('New Access Request'), single_column: true });
	const root = $('<div class="access-request-page"></div>').appendTo(page.main);
	let groups = [];
	let saving = false;
	const escape = value => frappe.utils.escape_html(String(value));
	const back = () => frappe.set_route('access-dashboard');
	root.html(`<section class="ar-hero"><span>${__('ACCESS REQUEST SYSTEM')}</span><h2>${__('Let’s get your access ready')}</h2><p>${__('Add employee details and the applications they need, then save your request to continue with approvals.')}</p></section><div class="ar-content"><div class="ar-sections"></div><aside class="ar-card ar-guide"><span class="ar-step">${__('YOUR NEXT STEPS')}</span><h3>${__('From request to access')}</h3><ol><li>${__('Enter the employee and request details.')}</li><li>${__('Choose business applications and roles.')}</li><li>${__('Save, then use the request’s available workflow actions to send it for review.')}</li></ol><p>${__('Fields marked with * are required. Your request follows the existing approval process.')}</p><a href="/app/access-dashboard">← ${__('Back to dashboard')}</a></aside></div><div class="ar-actions"><span class="ar-status" role="status" aria-live="polite"></span><button class="btn btn-default ar-cancel">${__('Back to dashboard')}</button><button class="btn btn-primary ar-save" disabled>${__('Save request')}</button></div>`);
	root.on('click', '.ar-cancel', () => {
		if (groups.some(group => group.dirty)) frappe.confirm(__('Leave this page and discard the unsaved request?'), back);
		else back();
	});
	root.on('click', '.ar-save', save);
	initialize();

	async function initialize() {
		try {
			await frappe.model.with_doctype('Access Request');
			await frappe.model.with_doctype('Access Permissions');
			if (!frappe.model.can_create('Access Request')) {
				root.find('.ar-sections').text(__('You do not have permission to create access requests.'));
				return;
			}
			const sections = [
				[__('Request details'), __('Choose the request type, priority and access dates.'), ['request_type', 'priority', 'effective_date', 'access_valid_upto']],
				[__('Employee profile'), __('Tell us who this access is for.'), ['employee_name', 'employee_id', 'personal_email', 'contact_no', 'designation', 'department', 'sub_function', 'require_email_configuration', 'configured_email']],
				[__('Applications & roles'), __('Add a row for each application and the role required.'), ['access_permissions', 'remarks']],
			];
			for (const [title, description, names] of sections) {
				const card = $(`<section class="ar-card"><h3>${escape(title)}</h3><p>${escape(description)}</p><div class="ar-fields"></div></section>`).appendTo(root.find('.ar-sections'));
				const fields = names.map(name => {
					const df = { ...frappe.meta.get_docfield('Access Request', name) };
					if (name === 'access_permissions') {
						df.data = [];
						df.in_place_edit = true;
						df.fields = ['system', 'requested_role', 'description'].map(fieldname => ({
							...frappe.meta.get_docfield('Access Permissions', fieldname), in_list_view: 1,
						}));
					}
					return df;
				});
				const group = new frappe.ui.FieldGroup({ fields, body: card.find('.ar-fields')[0], no_submit_on_enter: true });
				group.make();
				groups.push(group);
			}
			root.find('.ar-save').prop('disabled', false);
		} catch (error) {
			root.find('.ar-status').text(__('Unable to load the form. Reload the page to try again.'));
		}
	}

	async function save() {
		if (saving || !groups.length) return;
		const values = groups.map(group => group.get_values(false, true));
		if (values.some(value => !value)) return;
		const doc = Object.assign({ doctype: 'Access Request' }, ...values);
		// Only request inputs belong in a new application's child row.
		doc.access_permissions = (doc.access_permissions || []).map(row => ({
			doctype: 'Access Permissions', system: row.system,
			requested_role: row.requested_role, description: row.description,
		}));
		doc.created_by = frappe.session.user;
		doc.requested_on = frappe.datetime.get_today();
		saving = true;
		root.find('.ar-save, .ar-cancel').prop('disabled', true);
		root.find('.ar-status').text(__('Saving request…'));
		try {
			const { message } = await frappe.call({ method: 'frappe.client.insert', args: { doc }, freeze: true, freeze_message: __('Saving request…') });
			groups.forEach(group => { group.dirty = false; });
			frappe.show_alert({ message: __('Access request created'), indicator: 'green' });
			// Reset the cached creation page for the next request.
			groups = [];
			root.find('.ar-sections').empty();
			root.find('.ar-status').empty();
			await initialize();
			frappe.set_route('Form', 'Access Request', message.name);
		} catch (error) {
			root.find('.ar-status').text(__('Request was not saved. Review the error and try again.'));
		} finally {
			saving = false;
			root.find('.ar-save, .ar-cancel').prop('disabled', false);
		}
	}
};
