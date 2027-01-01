/**
 * arm_hr/public/js/salary_slip.js
 *
 * Preview-only client script for Salary Slip.
 *
 * Previews the ARM ceiling-to-5 rounding in the UI WITHOUT putting the form
 * into a dirty ("Not Saved") state. The authoritative value is always computed
 * server-side by ARMSalarySlip.apply_arm_rounding() on every save.
 *
 * IMPORTANT: frm.set_value is intentionally NOT used here because it sets
 * the document dirty and hides the Submit button.
 */

frappe.ui.form.on("Salary Slip", {
	refresh(frm) {
		arm_preview_rounding(frm);
	},
	net_pay(frm) {
		arm_preview_rounding(frm);
	},
});

/**
 * Compute the ceiling-to-multiple-of-5 rounding client-side and update the
 * rounded_total field display without marking the form dirty.
 *
 * The 1e-9 epsilon corrects for floating-point noise so that exact multiples
 * of 5 (e.g. 1950.000) are not bumped up to the next multiple.
 */
function arm_preview_rounding(frm) {
	if (frm.doc.docstatus !== 0) return;

	const net = flt(frm.doc.net_pay, 3);
	// Equivalent to Python's ceil_to_multiple(value, step=5)
	const rounded = Math.ceil(Math.round(net * 1000) / 1000 / 5 - 1e-9) * 5;

	if (flt(frm.doc.rounded_total) !== rounded) {
		// Direct assignment + refresh_field: updates display only, no dirty state
		frm.doc.rounded_total = rounded;
		frm.refresh_field("rounded_total");
	}
}
