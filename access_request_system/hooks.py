app_name = "access_request_system"
app_title = "Access Request System"
app_publisher = "Vincular"
app_description = "To manager access to various systems and applications in the organization."
app_email = "spathak@vincular.in"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "access_request_system",
# 		"logo": "/assets/access_request_system/logo.png",
# 		"title": "Access Request System",
# 		"route": "/access_request_system",
# 		"has_permission": "access_request_system.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/access_request_system/css/access_request_system.css"
# app_include_js = "/assets/access_request_system/js/access_request_system.js"

# include js, css files in header of web template
# web_include_css = "/assets/access_request_system/css/access_request_system.css"
# web_include_js = "/assets/access_request_system/js/access_request_system.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "access_request_system/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "access_request_system/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "access_request_system.utils.jinja_methods",
# 	"filters": "access_request_system.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "access_request_system.install.before_install"
# after_install = "access_request_system.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "access_request_system.uninstall.before_uninstall"
# after_uninstall = "access_request_system.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "access_request_system.utils.before_app_install"
# after_app_install = "access_request_system.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "access_request_system.utils.before_app_uninstall"
# after_app_uninstall = "access_request_system.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "access_request_system.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "access_request_system.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"access_request_system.tasks.all"
# 	],
# 	"daily": [
# 		"access_request_system.tasks.daily"
# 	],
# 	"hourly": [
# 		"access_request_system.tasks.hourly"
# 	],
# 	"weekly": [
# 		"access_request_system.tasks.weekly"
# 	],
# 	"monthly": [
# 		"access_request_system.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "access_request_system.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "access_request_system.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "access_request_system.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "access_request_system.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["access_request_system.utils.before_request"]
# after_request = ["access_request_system.utils.after_request"]

# Job Events
# ----------
# before_job = ["access_request_system.utils.before_job"]
# after_job = ["access_request_system.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"access_request_system.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


add_to_apps_screen = [
	{
		"name": "access_request_system",
		"logo": "/assets/access_request_system/images/access-request.svg",
		"title": "Access Request System",
		"route": "/app/access-dashboard",
		"has_permission": "access_request_system.access_request_system.page.access_dashboard.access_dashboard.has_app_permission",
	}
]


# Create assignment metadata after standard DocTypes have been synced.
after_install = "access_request_system.setup.assignment.setup_assignment_fields"
after_migrate = "access_request_system.setup.assignment.setup_assignment_fields"
