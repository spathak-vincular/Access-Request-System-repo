### Access Request System

To manager access to various systems and applications in the organization.

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app access_request_system
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/access_request_system
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade
### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit

### User dashboard

Open **Access Request System** from the app launcher, or visit
`/app/access-dashboard`. The dashboard includes request totals, the latest
20 requests, employee/department search, status and request type filters,
a "Requested by me" scope, and shortcuts to applications, roles and approver
configuration. Open a request to use the existing approval workflow.

All dashboard queries use Frappe's current-user permissions. "All visible
requests" means records the user can read; "Requested by me" filters the
Requested By field. Totals follow scope and type; search and status narrow
the recent-request table. Setup shortcuts and creation are permission checked.

After updating an existing installation, run `bench --site <site> migrate`
to register the dashboard Page, then reload Desk.

### Custom request page

Select **New access request** on the dashboard to open `/app/new-access-request`.
The page groups request details, employee information, and application roles
in a responsive form matching the dashboard. **Save request** creates the
record using Frappe permissions and validation, then opens it for the existing
approval workflow. Run `bench --site <site> migrate` after updating to register
the new Page, then reload Desk.

The **Access Request System** icon on Desk opens the access dashboard directly.
Its standard Desktop Icon is synced during installation and migration, with
visibility controlled by the app’s Access Request read permission check.

### Access Request assignments

The Access Request controller runs the former **Access request assignment**
Server Script on `on_update` (After Save, including the initial insert).
It assigns the creator in Draft/Rejected, all departmental leads or heads
for their review stages, all IT approvers for IT review, and configurators
for the requested systems when Approved. It retains the supplied ToDo closure
rules and existing document shares, and grants read/write shares to new assignees.

Run `bench --site <site> migrate` to install the ToDo `custom_to_state`
child table. Existing installations keep their existing custom table and rows;
that table must contain the `to_stage` field used by the original script.
Disable the original **Access request assignment** Server Script when enabling
this app version to avoid running the flow twice.

Assignment and completion email calls are temporarily commented out until an
outgoing Email Account is configured. ToDos and document sharing remain active. Work In Progress keeps the Approved
assignments until Completed, following the original script.

Unit checks (from this app directory using the bench Python environment):

```bash
../../env/bin/python -m unittest access_request_system.access_request_system.doctype.access_request.test_assignment
```
