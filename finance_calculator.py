"""
Personal Finance Calculator
============================
Collects employee salary details and produces a detailed
financial breakdown report for an AI startup's employee
benefits portal.
"""


def get_employee_name() -> str:
    """Prompt and return a non-empty employee name from the user."""
    while True:
        name = input("Enter employee name: ").strip()
        if name:
            return name
        print("  ✗ Name cannot be empty. Please try again.")


def get_positive_float(prompt: str, field: str) -> float:
    """
    Prompt for a float value that must be strictly greater than zero.

    Args:
        prompt: The input prompt string shown to the user.
        field:  Human-readable field name used in error messages.

    Returns:
        A validated positive float value.
    """
    while True:
        try:
            value = float(input(prompt))
            if value > 0:
                return value
            print(f"  ✗ {field} must be greater than 0. Please try again.")
        except ValueError:
            print(f"  ✗ Invalid input. Please enter a numeric value for {field}.")


def get_bounded_float(prompt: str, field: str, low: float, high: float) -> float:
    """
    Prompt for a float value that must lie within [low, high] (inclusive).

    Args:
        prompt: The input prompt string shown to the user.
        field:  Human-readable field name used in error messages.
        low:    Minimum allowed value (inclusive).
        high:   Maximum allowed value (inclusive).

    Returns:
        A validated float value within the specified range.
    """
    while True:
        try:
            value = float(input(prompt))
            if low <= value <= high:
                return value
            print(
                f"  ✗ {field} must be between {low} and {high}. "
                f"You entered {value}. Please try again."
            )
        except ValueError:
            print(f"  ✗ Invalid input. Please enter a numeric value for {field}.")


def collect_inputs() -> dict:
    """
    Interactively collect and validate all employee financial inputs.

    Returns:
        A dictionary containing:
            - employee_name      (str)
            - annual_salary      (float)
            - tax_bracket        (float) – percentage, e.g. 30.0
            - monthly_rent       (float)
            - savings_goal_pct   (float) – percentage, e.g. 20.0
    """
    print("\nPlease enter the following details:\n")

    employee_name = get_employee_name()

    annual_salary = get_positive_float(
        "Enter annual salary (₹): ",
        "Annual salary",
    )

    tax_bracket = get_bounded_float(
        "Enter tax bracket percentage (0–50): ",
        "Tax bracket",
        0.0,
        50.0,
    )

    monthly_rent = get_positive_float(
        "Enter monthly rent (₹): ",
        "Monthly rent",
    )

    savings_goal_pct = get_bounded_float(
        "Enter savings goal percentage (0–100): ",
        "Savings goal",
        0.0,
        100.0,
    )

    return {
        "employee_name": employee_name,
        "annual_salary": annual_salary,
        "tax_bracket": tax_bracket,
        "monthly_rent": monthly_rent,
        "savings_goal_pct": savings_goal_pct,
    }


def calculate_financials(data: dict) -> dict:
    """
    Compute the complete monthly and annual financial breakdown.

    Args:
        data: Dictionary of validated inputs from ``collect_inputs()``.

    Returns:
        A dictionary containing all computed financial figures:
            Monthly  – gross_salary, tax_deduction, net_salary,
                       rent_ratio, savings_amount, disposable_income
            Annual   – total_tax, total_savings, total_rent
    """
    annual_salary = data["annual_salary"]
    tax_bracket = data["tax_bracket"]
    monthly_rent = data["monthly_rent"]
    savings_goal_pct = data["savings_goal_pct"]

    # Monthly calculations
    gross_salary = annual_salary / 12
    tax_deduction = gross_salary * (tax_bracket / 100)
    net_salary = gross_salary - tax_deduction
    rent_ratio = (monthly_rent / net_salary) * 100
    savings_amount = net_salary * (savings_goal_pct / 100)
    disposable_income = net_salary - monthly_rent - savings_amount

    # Annual projections
    total_tax = tax_deduction * 12
    total_savings = savings_amount * 12
    total_rent = monthly_rent * 12

    return {
        "gross_salary": gross_salary,
        "tax_deduction": tax_deduction,
        "net_salary": net_salary,
        "rent_ratio": rent_ratio,
        "savings_amount": savings_amount,
        "disposable_income": disposable_income,
        "total_tax": total_tax,
        "total_savings": total_savings,
        "total_rent": total_rent,
    }


def format_inr(amount: float) -> str:
    """
    Format a float as an Indian Rupee string with comma-separated groups.

    Follows the Indian numbering system: last three digits form the first
    group, then pairs of two digits for higher groups.

    Args:
        amount: The monetary value to format.

    Returns:
        A string like ``₹ 1,00,000.00``.
    """
    # Split into integer and decimal parts
    int_part = int(amount)
    decimal_part = round((amount - int_part) * 100)

    s = str(int_part)
    if len(s) > 3:
        last_three = s[-3:]
        rest = s[:-3]
        groups = []
        while rest:
            groups.append(rest[-2:])
            rest = rest[:-2]
        groups.reverse()
        formatted_int = ",".join(groups) + "," + last_three
    else:
        formatted_int = s

    return f"₹ {formatted_int}.{decimal_part:02d}"


def _monthly_section(data: dict, financials: dict, thin: str) -> str:
    """
    Render the 'Monthly Breakdown' block of the report.

    Args:
        data:       Validated input dictionary.
        financials: Computed financials dictionary.
        thin:       Horizontal divider string.

    Returns:
        Formatted multi-line string for the monthly section.
    """
    tax_bracket = data["tax_bracket"]
    savings_goal_pct = data["savings_goal_pct"]
    monthly_rent = data["monthly_rent"]
    gross_salary = financials["gross_salary"]
    tax_deduction = financials["tax_deduction"]
    net_salary = financials["net_salary"]
    rent_ratio = financials["rent_ratio"]
    savings_amount = financials["savings_amount"]
    disposable_income = financials["disposable_income"]

    return (
        f"Monthly Breakdown:\n"
        f"  {'Gross Salary':<18}: {format_inr(gross_salary)}\n"
        f"  {'Tax (' + str(tax_bracket) + '%)':<18}: {format_inr(tax_deduction)}\n"
        f"  {'Net Salary':<18}: {format_inr(net_salary)}\n"
        f"  {'Rent':<18}: {format_inr(monthly_rent)} ({rent_ratio:.1f}% of net)\n"
        f"  {'Savings (' + str(savings_goal_pct) + '%)':<18}: {format_inr(savings_amount)}\n"
        f"  {'Disposable':<18}: {format_inr(disposable_income)}\n"
        f"{thin}"
    )


def _annual_section(financials: dict) -> str:
    """
    Render the 'Annual Projection' block of the report.

    Args:
        financials: Computed financials dictionary.

    Returns:
        Formatted multi-line string for the annual projection section.
    """
    return (
        f"Annual Projection:\n"
        f"  {'Total Tax':<18}: {format_inr(financials['total_tax'])}\n"
        f"  {'Total Savings':<18}: {format_inr(financials['total_savings'])}\n"
        f"  {'Total Rent':<18}: {format_inr(financials['total_rent'])}"
    )


def generate_report(data: dict, financials: dict) -> str:
    """
    Build and return the formatted financial summary report string.

    Args:
        data:       Validated input dictionary from ``collect_inputs()``.
        financials: Computed figures from ``calculate_financials()``.

    Returns:
        A multi-line string ready to be printed to stdout.
    """
    wide = "═" * 44
    thin = "─" * 44
    annual_formatted = format_inr(data["annual_salary"]).replace("₹ ", "₹")

    header = (
        f"\n{wide}\n"
        f"{'EMPLOYEE FINANCIAL SUMMARY':^44}\n"
        f"{wide}\n"
        f"{'Employee':<20}: {data['employee_name']}\n"
        f"{'Annual Salary':<20}: {annual_formatted}\n"
        f"{thin}\n"
    )
    monthly = _monthly_section(data, financials, thin)
    annual = _annual_section(financials)

    return header + monthly + "\n" + annual + "\n" + wide


def main():
    """
    Entry point – orchestrates input collection, calculation, and reporting.
    """
    print("╔══════════════════════════════════════════╗")
    print("║  Personal Finance Calculator              ║")
    print("║  AI Startup — Employee Benefits Portal   ║")
    print("╚══════════════════════════════════════════╝")

    inputs = collect_inputs()
    financials = calculate_financials(inputs)
    report = generate_report(inputs, financials)
    print(report)


if __name__ == "__main__":
    main()
