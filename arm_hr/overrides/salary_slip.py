from decimal import Decimal, ROUND_CEILING

from frappe.utils import flt
from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip


def ceil_to_multiple(value, step=5, precision=3):
    """Round up (ceiling) to the nearest multiple of `step`.

    Uses Decimal arithmetic to avoid floating-point errors.
    Examples:
        ceil_to_multiple(1189.075) -> 1190
        ceil_to_multiple(1951.000) -> 1955
        ceil_to_multiple(77.210)   -> 80
        ceil_to_multiple(1950.000) -> 1950
        ceil_to_multiple(1950.0000001) -> 1950  (precision guard)
    """
    # Round to currency precision first so tiny float noise (e.g. 1950.0000001)
    # is eliminated before ceiling logic runs.
    d = Decimal(str(flt(value, precision)))
    step_d = Decimal(step)
    return float((d / step_d).to_integral_value(rounding=ROUND_CEILING) * step_d)


class ARMSalarySlip(SalarySlip):
    """SalarySlip subclass that rounds net pay UP to the nearest multiple of 5."""

    def calculate_net_pay(self, *args, **kwargs):
        """Call super() then apply ARM rounding so it is never overwritten."""
        result = super().calculate_net_pay(*args, **kwargs)
        self.apply_arm_rounding()
        return result

    def validate(self):
        """Safety net: guarantees our rounding is applied after validate."""
        super().validate()
        self.apply_arm_rounding()

    def _validate(self):
        """Final safety net: guarantees our rounding is the last word after before_save

        hooks and server scripts, right before db_insert / db_update.
        """
        super()._validate()
        self.apply_arm_rounding()

    def apply_arm_rounding(self):
        """Set rounded_total = ceil(net_pay, 5) and refresh dependent fields."""
        precision = self.precision("net_pay") or 3

        self.rounded_total = ceil_to_multiple(self.net_pay, 5, precision)

        rate = flt(self.get("exchange_rate")) or 1
        self.base_rounded_total = flt(
            self.rounded_total * rate,
            self.precision("base_rounded_total"),
        )

        # Refresh the "total in words" field so it reflects the new rounded value
        if hasattr(self, "set_net_total_in_words"):
            self.set_net_total_in_words()
