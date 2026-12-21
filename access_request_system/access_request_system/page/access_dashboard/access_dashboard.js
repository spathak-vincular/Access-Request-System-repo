frappe.pages["access-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Access Dashboard"), single_column: true });
	const escape = (value) => frappe.utils.escape_html(String(value ?? ""));
	let revision = 0;
	let bucket = "";
	const root = $('<div class="access-dashboard"></div>').appendTo(page.main);
	root.html(`
		<section class="ad-welcome"><div><span class="ad-eyebrow">${__("ACCESS REQUEST SYSTEM")}</span>
		<h2>${__("Your access, in one place")}</h2><p>${__("Track requests, follow approvals and find the tools you need.")}</p></div>
		<button class="btn btn-primary ad-new" hidden>${__("New access request")}</button></section>
		<div class="ad-stats" aria-label="${__("Request overview")}"></div>
		<section class="ad-panel ad-overview"><div class="ad-section-heading"><div><span class="ad-eyebrow">${__("AT A GLANCE")}</span><h3>${__("Request journey")}</h3><p>${__("Select a stage to explore its requests. Totals reflect your scope and type.")}</p></div><span class="ad-updated"></span></div><div class="ad-chart" aria-label="${__("Requests by workflow stage")}"></div></section>
		<div class="ad-layout"><section class="ad-panel ad-requests"><div class="ad-section-heading"><div>
		<h3>${__("Recent requests")}</h3><p>${__("The 20 most recently updated requests matching your filters.")}</p></div>
		<button class="btn btn-default btn-sm ad-all">${__("View all")}</button></div>
		<div class="ad-filters">
		<label>${__("Search")}<input type="search" class="form-control ad-search" placeholder="${__("Request, employee or department")}"></label>
		<label>${__("Scope")}<select class="form-control ad-scope"><option value="0">${__("All visible requests")}</option><option value="1">${__("Requested by me")}</option></select></label>
		<label>${__("Type")}<select class="form-control ad-type"><option value="">${__("All types")}</option><option>Joiner</option><option>Leaver</option></select></label>
		<label>${__("Status")}<select class="form-control ad-state"><option value="">${__("All statuses")}</option></select></label></div>
		<div class="ad-filter-summary"><span></span><button class="btn btn-default btn-xs ad-clear">${__("Reset filters")}</button></div><div class="ad-results" aria-live="polite"></div></section>
		<aside class="ad-panel"><h3>${__("Quick access")}</h3><p class="text-muted">${__("Applications and administration")}</p><div class="ad-shortcuts"></div>
		<div class="ad-help">${__("Open a request to review its approval history, requested roles and provisioning details.")}</div></aside></div>`);

	const values = () => ({ search: root.find('.ad-search').val(), state: root.find('.ad-state').val(), request_type: root.find('.ad-type').val(), mine: root.find('.ad-scope').val(), bucket });
	root.on('click', '.ad-new', () => frappe.set_route('new-access-request'));
	root.on('click', '.ad-all', () => {
		const args = values();
		const filters = {};
		if (args.state) filters.workflow_state = args.state;
		else if (bucket === 'review') filters.workflow_state = ['in', ['Pending Functional Lead Review', 'Pending Functional Head Review', 'Pending IT Review']];
		else if (bucket === 'provisioning') filters.workflow_state = ['in', ['Approved', 'Work In Progress']];
		if (args.request_type) filters.request_type = args.request_type;
		if (args.mine === '1') filters.created_by = frappe.session.user;
		frappe.set_route('List', 'Access Request', filters);
	});
	let timer;
	root.on('input', '.ad-search', () => { clearTimeout(timer); timer = setTimeout(refresh, 300); });
	root.on('change', 'select', function () {
		if ($(this).hasClass('ad-state')) bucket = '';
		refresh();
	});
	root.on('click', '.ad-stat, .ad-stage', function () {
		bucket = $(this).attr('data-bucket') || '';
		const state = $(this).attr('data-state') || '';
		if (state && !root.find('.ad-state option').toArray().some(option => option.value === state)) {
			root.find('.ad-state').append($('<option>').val(state).text(__(state)));
		}
		root.find('.ad-state').val(state);
		refresh();
	});
	root.on('click', '.ad-clear', () => {
		bucket = '';
		clearTimeout(timer);
		root.find('.ad-search, .ad-type, .ad-state').val('');
		root.find('.ad-scope').val('0');
		refresh();
	});
	page.set_secondary_action(__('Refresh'), refresh, 'refresh');
	wrapper.access_dashboard_refresh = refresh;

	async function refresh() {
		clearTimeout(timer);
		const current = ++revision;
		root.find('.ad-results').attr('aria-busy', 'true').html(`<div class="ad-message">${__('Loading requests…')}</div>`);
		try {
			const { message: data } = await frappe.call({ method: 'access_request_system.access_request_system.page.access_dashboard.access_dashboard.get_dashboard', args: values() });
			if (current !== revision) return;
			root.find('.ad-new').prop('hidden', !data.can_create);
			const counts = data.counts;
			const sum = (test) => counts.filter(row => test(row.workflow_state || 'Draft')).reduce((total, row) => total + Number(row.total), 0);
			const total = sum(() => true);
			const cards = [
				[__('Total requests'), total, 'blue', '', '', '▦'],
				[__('Awaiting review'), sum(state => state.startsWith('Pending ')), 'orange', 'review', '', '◷'],
				[__('Provisioning'), sum(state => ['Approved', 'Work In Progress'].includes(state)), 'purple', 'provisioning', '', '⚙'],
				[__('Completed'), sum(state => state === 'Completed'), 'green', '', 'Completed', '✓']
			];
			root.find('.ad-stats').html(cards.map(([label, count, color, group, state, icon]) => {
				const active = bucket === group && (root.find('.ad-state').val() || '') === state;
				return `<button type="button" class="ad-stat ad-${color}" data-bucket="${group}" data-state="${state}" aria-pressed="${active}"><span class="ad-stat-top"><span>${label}</span><span class="ad-stat-icon" aria-hidden="true">${icon}</span></span><strong>${count}</strong><small>${__('Explore requests')} <span aria-hidden="true">→</span></small></button>`;
			}).join(''));
			const stages = [
				['Draft', 'blue'], ['Pending Functional Lead Review', 'orange'],
				['Pending Functional Head Review', 'orange'], ['Pending IT Review', 'orange'],
				['Approved', 'purple'], ['Work In Progress', 'purple'], ['Completed', 'green'],
				['Rejected', 'red'], ['Cancelled', 'gray']
			];
			// Include custom workflow states so the chart always accounts for the total.
			counts.forEach(row => {
				if (row.workflow_state && !stages.some(([state]) => state === row.workflow_state)) stages.push([row.workflow_state, 'blue']);
			});
			root.find('.ad-chart').html(stages.map(([state, color]) => {
				const count = sum(value => value === state);
				const percent = total ? Math.round(count / total * 100) : 0;
				return `<button type="button" class="ad-stage ad-${color}" data-state="${escape(state)}" aria-pressed="${root.find('.ad-state').val() === state}"><span class="ad-stage-label">${escape(__(state))}</span><span class="ad-bar-track"><span class="ad-bar" style="width:${percent}%"></span></span><span class="ad-stage-count">${count} <small>${percent}%</small></span></button>`;
			}).join(''));
			root.find('.ad-updated').text(__('Updated') + ' ' + new Date().toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}));
			const activeLabel = bucket === 'review' ? __('Awaiting review') : bucket === 'provisioning' ? __('Provisioning') : root.find('.ad-state').val();
			root.find('.ad-filter-summary > span').text((activeLabel || __('All statuses')) + ' · ' + data.requests.length + ' ' + __('shown'));

			const selected = root.find('.ad-state').val();
			root.find('.ad-state').html(`<option value="">${__('All statuses')}</option>` + counts.filter(row => row.workflow_state).map(row => `<option value="${escape(row.workflow_state)}">${escape(__(row.workflow_state))}</option>`).join(''));
			// Keep a selected status available even when a scope has no matching records.
			if (selected && !counts.some(row => row.workflow_state === selected)) root.find('.ad-state').append($('<option>').val(selected).text(__(selected)));
			root.find('.ad-state').val(selected);
			root.find('.ad-shortcuts').html(data.shortcuts.map(item => `<a class="ad-shortcut" href="/app/${frappe.router.slug(item.doctype)}"><strong>${escape(item.title)} <span aria-hidden="true">↗</span></strong><span>${escape(item.description)}</span></a>`).join('') || `<p>${__('No setup shortcuts available for your role.')}</p>`);
			root.find('.ad-results').html(data.requests.length ? `<div class="ad-table-wrap"><table class="ad-table"><thead><tr>${['Request / employee', 'Type', 'Status', 'Priority', 'Effective date'].map(title => `<th>${__(title)}</th>`).join('')}</tr></thead><tbody>${data.requests.map(row => {
				const state = row.workflow_state || 'Draft';
				const color = state === 'Completed' ? 'green' : state === 'Rejected' || state === 'Cancelled' ? 'red' : state.startsWith('Pending') ? 'orange' : 'blue';
				return `<tr><td><a href="/app/access-request/${encodeURIComponent(row.name)}">${escape(row.employee_name || row.name)}</a><small>${escape(row.name)}${row.department ? ' · ' + escape(row.department) : ''}</small></td><td>${escape(__(row.request_type || '—'))}</td><td><span class="ad-badge ad-${color}">${escape(__(state))}</span></td><td><span class="ad-priority ${row.priority === 'High' ? 'ad-priority-high' : ''}">${escape(__(row.priority || '—'))}</span></td><td>${row.effective_date ? escape(frappe.datetime.str_to_user(row.effective_date)) : '—'}</td></tr>`;
			}).join('')}</tbody></table></div>` : `<div class="ad-message"><strong>${__('No requests found')}</strong><p>${__('Try another filter or create your first access request.')}</p></div>`);
		} catch (error) {
			if (current !== revision) return;
			root.find('.ad-stats, .ad-shortcuts, .ad-chart, .ad-updated, .ad-filter-summary > span').empty();
			root.find('.ad-new').prop('hidden', true);
			root.find('.ad-results').html(`<div class="ad-message">${__('Unable to load the dashboard. Check your connection and permissions, then try again.')}<br><button class="btn btn-default btn-sm ad-retry">${__('Try again')}</button></div>`);
		} finally {
			if (current === revision) root.find('.ad-results').attr('aria-busy', 'false');
		}
	}
	root.on('click', '.ad-retry', refresh);
};

frappe.pages['access-dashboard'].on_page_show = function (wrapper) {
	wrapper.access_dashboard_refresh();
};
