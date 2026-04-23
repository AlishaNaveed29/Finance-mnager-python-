import unittest

# --------------------------------------------------------
# FUNCTION: validate_amount
# --------------------------------------------------------
def validate_amount(value):
    try:
        amount = float(value)
        if amount <= 0:
            return "Amount must be greater than zero"
        return amount
    except ValueError:
        return "Invalid numeric input"

# --------------------------------------------------------
# FUNCTION: calculate_dashboard
# --------------------------------------------------------
def calculate_dashboard(transactions):
    income = 0
    expense = 0
    for _, amount, _, tx_type, _ in transactions:
        if tx_type == "Income":
            income += amount
        elif tx_type == "Expense":
            expense += amount
    balance = income - expense
    return income, expense, balance

# --------------------------------------------------------
# FUNCTION: validate_budget_limit
# --------------------------------------------------------
def validate_budget_limit(value):
    try:
        amount = float(value)
        if amount <= 0:
            return "Budget limit must be greater than zero"
        return amount
    except ValueError:
        return "Invalid numeric input"

# --------------------------------------------------------
# FUNCTION: calculate_budget_usage
# --------------------------------------------------------
def calculate_budget_usage(transactions, category, budget_limit):
    used = sum(amount for _, amount, cat, tx_type, _ in transactions
               if tx_type == "Expense" and cat == category)
    remaining = budget_limit - used
    return used, remaining

# --------------------------------------------------------
# UNIT TEST CLASS
# --------------------------------------------------------
class TestFinanceManagerLogic(unittest.TestCase):

    # ---------------------------
    # TRANSACTION AMOUNT VALIDATION
    # ---------------------------
    def test_valid_amount(self):
        self.assertEqual(validate_amount("500"), 500.0)

    def test_zero_amount(self):
        self.assertEqual(validate_amount("0"), "Amount must be greater than zero")

    def test_negative_amount(self):
        self.assertEqual(validate_amount("-100"), "Amount must be greater than zero")

    def test_invalid_amount(self):
        self.assertEqual(validate_amount("abc"), "Invalid numeric input")

    # ---------------------------
    # DASHBOARD CALCULATION
    # ---------------------------
    def test_dashboard_calculation(self):
        transactions = [
            (1, 5000, "Salary", "Income", "2025-01-01"),
            (2, 2000, "Food", "Expense", "2025-01-02"),
            (3, 1000, "Rent", "Expense", "2025-01-03")
        ]
        income, expense, balance = calculate_dashboard(transactions)
        self.assertEqual(income, 5000)
        self.assertEqual(expense, 3000)
        self.assertEqual(balance, 2000)

    # ---------------------------
    # BUDGET LIMIT VALIDATION
    # ---------------------------
    def test_valid_budget_limit(self):
        self.assertEqual(validate_budget_limit("5000"), 5000.0)

    def test_zero_budget_limit(self):
        self.assertEqual(validate_budget_limit("0"), "Budget limit must be greater than zero")

    def test_negative_budget_limit(self):
        self.assertEqual(validate_budget_limit("-1000"), "Budget limit must be greater than zero")

    def test_invalid_budget_limit(self):
        self.assertEqual(validate_budget_limit("abc"), "Invalid numeric input")

    # ---------------------------
    # BUDGET USAGE CALCULATION
    # ---------------------------
    def test_budget_usage(self):
        transactions = [
            (1, 200, "Food", "Expense", "2025-01-01"),
            (2, 500, "Food", "Expense", "2025-01-02"),
            (3, 1000, "Rent", "Expense", "2025-01-02"),
            (4, 1500, "Salary", "Income", "2025-01-01")
        ]
        budget_limit = 1000
        used, remaining = calculate_budget_usage(transactions, "Food", budget_limit)
        self.assertEqual(used, 700)
        self.assertEqual(remaining, 300)

    def test_budget_usage_no_expense(self):
        transactions = [
            (1, 500, "Rent", "Expense", "2025-01-01")
        ]
        budget_limit = 1000
        used, remaining = calculate_budget_usage(transactions, "Food", budget_limit)
        self.assertEqual(used, 0)
        self.assertEqual(remaining, 1000)

# --------------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------------
if __name__ == "__main__":
    unittest.main()
