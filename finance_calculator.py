"""
Personal Finance Calculator
============================
Collects employee salary details and produces a detailed financial
breakdown report for an AI startup's employee benefits portal.

Features
--------
* Full input validation with re-prompting
* Indian Rupee formatting (lakh / crore grouping)
* Financial Health Score (0-100)
* Side-by-side two-employee comparison table
"""

# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------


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


def collect_inputs(label: str = "") -> dict:
    """
    Interactively collect and validate all employee financial inputs.

    Args:
        label: Optional label printed before prompts (e.g. "Employee 1").

    Returns:
        A dictionary containing:
            - employee_name      (str)
            - annual_salary      (float)
            - tax_bracket        (float)  – percentage, e.g. 30.0
            - monthly_rent       (float)
            - savings_goal_pct   (float)  – percentage, e.g. 20.0
    """
    heading = f" {label}" if label else ""
    print(f"\nPlease enter details for{heading}:\n")

    employee_name = get_employee_name()
    annual_salary = get_positive_float("Enter annual salary (₹): ", "Annual salary")
    tax_bracket = get_bounded_float(
        "Enter tax bracket percentage (0–50): ", "Tax bracket", 0.0, 50.0
    )
    monthly_rent = get_positive_float("Enter monthly rent (₹): ", "Monthly rent")
    savings_goal_pct = get_bounded_float(
        "Enter savings goal percentage (0–100): ", "Savings goal", 0.0, 100.0
    )

    return {
        "employee_name": employee_name,
        "annual_salary": annual_salary,
        "tax_bracket": tax_bracket,
        "monthly_rent": monthly_rent,
        "savings_goal_pct": savings_goal_pct,
    }


# ---------------------------------------------------------------------------
# Financial calculations
# ---------------------------------------------------------------------------


def calculate_financials(data: dict) -> dict:
    """
    Compute the complete monthly and annual financial breakdown.

    Args:
        data: Dictionary of validated inputs from ``collect_inputs()``.

    Returns:
        A dictionary containing all computed financial figures:
            Monthly  – gross_salary, tax_deduction, net_salary,
                       rent_ratio, savings_amount, disposable_income,
                       disposable_pct
            Annual   – total_tax, total_savings, total_rent
    """
    annual_salary = data["annual_salary"]
    tax_bracket = data["tax_bracket"]
    monthly_rent = data["monthly_rent"]
    savings_goal_pct = data["savings_goal_pct"]

    # Monthly
    gross_salary = annual_salary / 12
    tax_deduction = gross_salary * (tax_bracket / 100)
    net_salary = gross_salary - tax_deduction
    rent_ratio = (monthly_rent / net_salary) * 100
    savings_amount = net_salary * (savings_goal_pct / 100)
    disposable_income = net_salary - monthly_rent - savings_amount
    disposable_pct = (disposable_income / net_salary) * 100

    # Annual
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
        "disposable_pct": disposable_pct,
        "total_tax": total_tax,
        "total_savings": total_savings,
        "total_rent": total_rent,
    }


# ---------------------------------------------------------------------------
# Financial Health Score
# ---------------------------------------------------------------------------

# Scoring thresholds
_RENT_EXCELLENT = 25.0  # rent_ratio ≤ this  → full rent points
_RENT_GOOD = 35.0  # rent_ratio ≤ this  → partial rent points
_RENT_MAX = 50.0  # above this          → 0 rent points
_SAVE_EXCELLENT = 25.0  # savings_rate ≥ this → full savings points
_SAVE_GOOD = 15.0  # savings_rate ≥ this → partial savings points
_DISP_EXCELLENT = 30.0  # disposable_pct ≥ this → full disposable points
_DISP_GOOD = 15.0  # disposable_pct ≥ this → partial disposable points


def _score_rent(rent_ratio: float) -> float:
    """
    Compute the rent-pillar score (0–40 pts). Lower rent ratio is better.

    Args:
        rent_ratio: Monthly rent as a percentage of net salary.

    Returns:
        Points earned (float) in the range [0, 40].
    """
    if rent_ratio <= _RENT_EXCELLENT:
        return 40.0
    if rent_ratio <= _RENT_GOOD:
        pts = 40.0 * ((_RENT_GOOD - rent_ratio) / (_RENT_GOOD - _RENT_EXCELLENT))
        return max(20.0, pts)
    if rent_ratio <= _RENT_MAX:
        return 20.0 * ((_RENT_MAX - rent_ratio) / (_RENT_MAX - _RENT_GOOD))
    return 0.0


def _score_savings(savings_rate: float) -> float:
    """
    Compute the savings-pillar score (0–40 pts). Higher savings rate is better.

    Args:
        savings_rate: Savings goal as a percentage of net salary.

    Returns:
        Points earned (float) in the range [0, 40].
    """
    if savings_rate >= _SAVE_EXCELLENT:
        return 40.0
    if savings_rate >= _SAVE_GOOD:
        return 20.0 + 20.0 * (
            (savings_rate - _SAVE_GOOD) / (_SAVE_EXCELLENT - _SAVE_GOOD)
        )
    return 20.0 * (savings_rate / _SAVE_GOOD)


def _score_disposable(disposable_pct: float) -> float:
    """
    Compute the disposable-income pillar score (0–20 pts).

    Args:
        disposable_pct: Disposable income as a percentage of net salary.

    Returns:
        Points earned (float) in the range [0, 20].
    """
    if disposable_pct >= _DISP_EXCELLENT:
        return 20.0
    if disposable_pct >= _DISP_GOOD:
        return 10.0 + 10.0 * (
            (disposable_pct - _DISP_GOOD) / (_DISP_EXCELLENT - _DISP_GOOD)
        )
    return max(0.0, 10.0 * (disposable_pct / _DISP_GOOD))


def calculate_health_score(financials: dict, data: dict) -> dict:
    """
    Compute a Financial Health Score (0–100) from three weighted pillars.

    Scoring formula
    ---------------
    Pillar              Weight   Excellent threshold        Good threshold
    ──────────────────  ──────   ────────────────────────   ─────────────────
    Rent Ratio          40 pts   rent_ratio ≤ 25 %          ≤ 35 %
    Savings Rate        40 pts   savings_rate ≥ 25 %        ≥ 15 %
    Disposable Income   20 pts   disposable_pct ≥ 30 %      ≥ 15 %

    Args:
        financials: Computed financials dict from ``calculate_financials()``.
        data:       Validated inputs dict from ``collect_inputs()``.

    Returns:
        Dictionary with keys:
            score       (float) – total score 0-100
            rent_pts    (float) – points earned from rent pillar
            savings_pts (float) – points earned from savings pillar
            disp_pts    (float) – points earned from disposable pillar
            grade       (str)   – "Excellent" / "Good" / "Fair" / "Needs Work"
    """
    rent_pts = _score_rent(financials["rent_ratio"])
    savings_pts = _score_savings(data["savings_goal_pct"])
    disp_pts = _score_disposable(financials["disposable_pct"])

    score = round(rent_pts + savings_pts + disp_pts, 1)

    if score >= 80:
        grade = "Excellent 🟢"
    elif score >= 60:
        grade = "Good 🟡"
    elif score >= 40:
        grade = "Fair 🟠"
    else:
        grade = "Needs Work 🔴"

    return {
        "score": score,
        "rent_pts": round(rent_pts, 1),
        "savings_pts": round(savings_pts, 1),
        "disp_pts": round(disp_pts, 1),
        "grade": grade,
    }


# ---------------------------------------------------------------------------
# Indian number formatting
# ---------------------------------------------------------------------------


def _apply_indian_grouping(integer_str: str) -> str:
    """
    Apply Indian comma grouping (last 3 digits, then groups of 2).

    Args:
        integer_str: String of digits representing the integer part.

    Returns:
        Comma-grouped string, e.g. "1,20,00,000".
    """
    if len(integer_str) <= 3:
        return integer_str
    last_three = integer_str[-3:]
    rest = integer_str[:-3]
    groups = []
    while rest:
        groups.append(rest[-2:])
        rest = rest[:-2]
    groups.reverse()
    return ",".join(groups) + "," + last_three


def format_inr(amount: float) -> str:
    """
    Format a float as an Indian Rupee string with Indian comma grouping.

    Args:
        amount: The monetary value to format.

    Returns:
        A string like ``₹ 1,00,000.00``.
    """
    int_part = int(amount)
    decimal_part = round((amount - int_part) * 100)
    formatted_int = _apply_indian_grouping(str(int_part))
    return f"₹ {formatted_int}.{decimal_part:02d}"


def format_inr_compact(amount: float) -> str:
    """
    Format a float as a compact Indian Rupee label using lakh / crore units.

    Thresholds
    ----------
    ≥ 1 Crore  (10,000,000)  → displayed as ``X.XX Cr``
    ≥ 1 Lakh   (100,000)     → displayed as ``X.XX L``
    < 1 Lakh                 → full Indian-formatted amount

    Args:
        amount: The monetary value to format.

    Returns:
        A compact label string, e.g. ``"₹12.00 L"`` or ``"₹1.20 Cr"``.
    """
    crore = 1_00_00_000  # 10 million
    lakh = 1_00_000  # 100 thousand

    if amount >= crore:
        return f"₹{amount / crore:.2f} Cr"
    if amount >= lakh:
        return f"₹{amount / lakh:.2f} L"
    return format_inr(amount)


# ---------------------------------------------------------------------------
# Individual report rendering
# ---------------------------------------------------------------------------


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


def _health_section(health: dict, thin: str) -> str:
    """
    Render the 'Financial Health Score' block of the report.

    Args:
        health: Score dictionary from ``calculate_health_score()``.
        thin:   Horizontal divider string.

    Returns:
        Formatted multi-line string for the health score section.
    """
    bar_filled = int(health["score"] / 5)
    bar_empty = 20 - bar_filled
    progress_bar = "█" * bar_filled + "░" * bar_empty

    return (
        f"{thin}\n"
        f"Financial Health Score:\n"
        f"  Score    : {health['score']:.1f} / 100  {health['grade']}\n"
        f"  [{progress_bar}]\n"
        f"  Rent     : {health['rent_pts']:>4.1f} / 40 pts\n"
        f"  Savings  : {health['savings_pts']:>4.1f} / 40 pts\n"
        f"  Disposable: {health['disp_pts']:>4.1f} / 20 pts"
    )


def generate_report(data: dict, financials: dict) -> str:
    """
    Build and return the formatted individual financial summary report.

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
        f"{'Annual Salary':<20}: {annual_formatted}  "
        f"({format_inr_compact(data['annual_salary'])})\n"
        f"{thin}\n"
    )
    health = calculate_health_score(financials, data)
    monthly = _monthly_section(data, financials, thin)
    annual = _annual_section(financials)
    health_block = _health_section(health, thin)

    return header + monthly + "\n" + annual + "\n" + health_block + "\n" + wide


# ---------------------------------------------------------------------------
# Side-by-side comparison table
# ---------------------------------------------------------------------------


def _winner_marker(val_a: float, val_b: float, higher_is_better: bool = True) -> tuple:
    """
    Return winner/loser markers for a pair of compared values.

    Args:
        val_a:           Value for employee A.
        val_b:           Value for employee B.
        higher_is_better: If True, the higher value wins.

    Returns:
        Tuple ``(marker_a, marker_b)`` where the winner gets ``" ◀"`` and
        the loser gets ``"  "``.
    """
    if val_a == val_b:
        return ("  ", "  ")
    a_wins = (val_a > val_b) if higher_is_better else (val_a < val_b)
    return ("◀", " ") if a_wins else (" ", "◀")


def _comparison_row(
    label: str, val_a: str, val_b: str, mark_a: str = "", mark_b: str = ""
) -> str:
    """
    Format a single row for the side-by-side comparison table.

    Args:
        label:  Row label (metric name).
        val_a:  Formatted value for Employee A.
        val_b:  Formatted value for Employee B.
        mark_a: Winner marker for A ("◀" or " ").
        mark_b: Winner marker for B ("◀" or " ").

    Returns:
        A single formatted line string including a trailing newline.
    """
    return f"  {label:<20} {val_a:>14}{mark_a:<2}  {val_b:>14}{mark_b:<2}\n"


def generate_comparison(
    data_a: dict,
    fin_a: dict,
    data_b: dict,
    fin_b: dict,
) -> str:
    """
    Build and return a formatted side-by-side comparison table for two employees.

    Args:
        data_a: Validated inputs for Employee A.
        fin_a:  Computed financials for Employee A.
        data_b: Validated inputs for Employee B.
        fin_b:  Computed financials for Employee B.

    Returns:
        A multi-line string with a two-column comparison table.
    """
    health_a = calculate_health_score(fin_a, data_a)
    health_b = calculate_health_score(fin_b, data_b)
    wide = "═" * 68
    thin = "─" * 68
    name_a = data_a["employee_name"][:14]
    name_b = data_b["employee_name"][:14]

    # All winner markers in a single dict to keep local count low
    marks = {
        "sal": _winner_marker(data_a["annual_salary"], data_b["annual_salary"]),
        "net": _winner_marker(fin_a["net_salary"], fin_b["net_salary"]),
        "rent": _winner_marker(
            fin_a["rent_ratio"], fin_b["rent_ratio"], higher_is_better=False
        ),
        "save": _winner_marker(data_a["savings_goal_pct"], data_b["savings_goal_pct"]),
        "disp": _winner_marker(fin_a["disposable_income"], fin_b["disposable_income"]),
        "tax": _winner_marker(
            fin_a["tax_deduction"], fin_b["tax_deduction"], higher_is_better=False
        ),
    }
    score_a_mark = "◀" if health_a["score"] > health_b["score"] else " "
    score_b_mark = "◀" if health_b["score"] > health_a["score"] else " "

    return (
        f"\n{wide}\n"
        f"{'EMPLOYEE COMPARISON TABLE':^68}\n"
        f"{wide}\n"
        f"  {'Metric':<20} {name_a:>14}    {name_b:>14}  \n"
        f"{thin}\n"
        + _comparison_row(
            "Annual Salary",
            format_inr_compact(data_a["annual_salary"]),
            format_inr_compact(data_b["annual_salary"]),
            marks["sal"][0],
            marks["sal"][1],
        )
        + _comparison_row(
            "Monthly Net",
            format_inr_compact(fin_a["net_salary"]),
            format_inr_compact(fin_b["net_salary"]),
            marks["net"][0],
            marks["net"][1],
        )
        + _comparison_row(
            "Monthly Tax",
            format_inr_compact(fin_a["tax_deduction"]),
            format_inr_compact(fin_b["tax_deduction"]),
            marks["tax"][0],
            marks["tax"][1],
        )
        + _comparison_row(
            "Rent Ratio",
            f"{fin_a['rent_ratio']:.1f}%",
            f"{fin_b['rent_ratio']:.1f}%",
            marks["rent"][0],
            marks["rent"][1],
        )
        + _comparison_row(
            "Savings Rate",
            f"{data_a['savings_goal_pct']:.1f}%",
            f"{data_b['savings_goal_pct']:.1f}%",
            marks["save"][0],
            marks["save"][1],
        )
        + _comparison_row(
            "Disposable/mo",
            format_inr_compact(fin_a["disposable_income"]),
            format_inr_compact(fin_b["disposable_income"]),
            marks["disp"][0],
            marks["disp"][1],
        )
        + _comparison_row(
            "Annual Savings",
            format_inr_compact(fin_a["total_savings"]),
            format_inr_compact(fin_b["total_savings"]),
            marks["save"][0],
            marks["save"][1],
        )
        + f"{thin}\n"
        + f"  {'Health Score':<20} {health_a['score']:>13.1f}{score_a_mark}  "
        + f"{health_b['score']:>13.1f}{score_b_mark}\n"
        + f"  {'Grade':<20} {health_a['grade']:>14}    {health_b['grade']:>14}\n"
        + f"{wide}\n"
        + "  ◀ = better value for that metric\n"
        + wide
    )


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def main():
    """
    Entry point – presents a menu and orchestrates input, calculation, reports.

    Menu
    ----
    1. Single employee report
    2. Two-employee comparison
    3. Both (individual reports + comparison)
    """
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║       Personal Finance Calculator  —  AI Startup Benefits        ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print("\n  1. Single employee report")
    print("  2. Two-employee side-by-side comparison")
    print("  3. Both (individual reports + comparison table)")

    choice = ""
    while choice not in ("1", "2", "3"):
        choice = input("\nSelect an option [1/2/3]: ").strip()
        if choice not in ("1", "2", "3"):
            print("  ✗ Please enter 1, 2, or 3.")

    if choice == "1":
        data = collect_inputs()
        financials = calculate_financials(data)
        print(generate_report(data, financials))

    elif choice == "2":
        data_a = collect_inputs("Employee 1")
        data_b = collect_inputs("Employee 2")
        fin_a = calculate_financials(data_a)
        fin_b = calculate_financials(data_b)
        print(generate_comparison(data_a, fin_a, data_b, fin_b))

    else:
        data_a = collect_inputs("Employee 1")
        data_b = collect_inputs("Employee 2")
        fin_a = calculate_financials(data_a)
        fin_b = calculate_financials(data_b)
        print(generate_report(data_a, fin_a))
        print(generate_report(data_b, fin_b))
        print(generate_comparison(data_a, fin_a, data_b, fin_b))


if __name__ == "__main__":
    main()
