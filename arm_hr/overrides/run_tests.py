def execute():
    """Debug test - check what value rounded_total has in DB after save"""
    import frappe
    from frappe.utils import flt

    # Check DB directly
    print('=== DB state before ===')
    rows = frappe.db.sql("SELECT name, net_pay, rounded_total, base_rounded_total FROM `tabSalary Slip` WHERE docstatus=0", as_dict=True)
    for r in rows:
        print(f"  {r.name}: net_pay={r.net_pay}, rounded_total={r.rounded_total}, base_rounded={r.base_rounded_total}")

    # Save all drafts
    drafts = frappe.get_all("Salary Slip", filters={"docstatus": 0}, pluck="name")
    print(f'\nSaving {len(drafts)} drafts...')
    for name in drafts:
        doc = frappe.get_doc("Salary Slip", name)
        before_rt = doc.rounded_total
        doc.save()
        frappe.db.commit()
        # Force DB read
        after_rt = frappe.db.get_value("Salary Slip", name, "rounded_total")
        after_base_rt = frappe.db.get_value("Salary Slip", name, "base_rounded_total")
        print(f"  {name}: rounded_total before={before_rt}, DB after={after_rt}, base_rounded={after_base_rt}")
        print(f"          net_pay={doc.net_pay}, doc.rounded_total (in memory)={doc.rounded_total}")

    print('\n=== DB state after ===')
    rows2 = frappe.db.sql("SELECT name, net_pay, rounded_total, base_rounded_total FROM `tabSalary Slip` WHERE docstatus=0", as_dict=True)
    for r in rows2:
        is_mult_5 = int(r.rounded_total) % 5 == 0 if r.rounded_total else False
        print(f"  {r.name}: net_pay={r.net_pay}, rounded_total={r.rounded_total} (mult_of_5={is_mult_5}), base_rounded={r.base_rounded_total}")
