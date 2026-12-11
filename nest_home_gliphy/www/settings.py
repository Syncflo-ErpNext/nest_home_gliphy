import frappe

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/settings"
		raise frappe.Redirect
	# Each installed app adds its own lines: nest_settings = [{label, description, route, icon}] in its hooks.
	context.items = frappe.get_hooks("nest_settings")
