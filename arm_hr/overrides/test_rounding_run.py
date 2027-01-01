"""
Test script for ARM salary rounding - run via:
bench --site ARMcompany.ly run-script apps/arm_hr/arm_hr/overrides/test_rounding_run.py
"""

print('=== TEST A: ceil_to_multiple ===')
from arm_hr.overrides.salary_slip import ceil_to_multiple
cases = {1189.075: 1190, 1951: 1955, 77.21: 80, 1950: 1950, 1950.0000001: 1950, 0: 0}
all_pass = True
for v, exp in cases.items():
    got = ceil_to_multiple(v)
    ok = 'OK' if got == exp else 'FAIL'
    if ok == 'FAIL': all_pass = False
    print(f'  {v} -> {got} (expected {exp}) [{ok}]')
print('Test A:', 'PASS' if all_pass else 'FAIL')

print()
print('=== TEST B: Override active ===')
import frappe
doc = frappe.new_doc('Salary Slip')
print('type:', type(doc))
from arm_hr.overrides.salary_slip import ARMSalarySlip
b = isinstance(doc, ARMSalarySlip)
print('isinstance(ARMSalarySlip):', b)
print('Test B:', 'PASS' if b else 'FAIL')

print()
print('=== TEST C: Real draft slip ===')
draft_slips = frappe.get_all('Salary Slip', filters={'docstatus': 0}, limit=1, fields=['name', 'net_pay'])
if not draft_slips:
    print('  No draft salary slips found.')
else:
    slip_name = draft_slips[0]['name']
    print(f'  Using slip: {slip_name}')
    slip = frappe.get_doc('Salary Slip', slip_name)
    print(f'  Before save: net_pay={slip.net_pay}, rounded_total={slip.rounded_total}')
    slip.save()
    frappe.db.commit()
    slip.reload()
    print(f'  After save:  net_pay={slip.net_pay}, rounded_total={slip.rounded_total}, base_rounded_total={slip.base_rounded_total}')
    print(f'  total_in_words: {slip.total_in_words}')
    c1 = int(slip.rounded_total) % 5 == 0
    c2 = slip.rounded_total >= slip.net_pay
    print(f'  rounded_total % 5 == 0: {c1}')
    print(f'  rounded_total >= net_pay: {c2}')
    print('Test C:', 'PASS' if (c1 and c2) else 'FAIL')
