
import unittest
import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "src")
)

from finance import calculate_summary, expenses_by_category


class TestFinance(unittest.TestCase):

    def setUp(self):
        self.transactions = [
            (1, "Доход", 5000000, "Зарплата", "", ""),
            (2, "Расход", 150000, "Продукты", "", ""),
            (3, "Расход", 500000, "Транспорт", "", "")
        ]

    def test_income(self):
        income, _, _ = calculate_summary(self.transactions)
        self.assertEqual(income, 5000000)

    def test_expenses(self):
        _, expenses, _ = calculate_summary(self.transactions)
        self.assertEqual(expenses, 650000)

    def test_balance(self):
        _, _, balance = calculate_summary(self.transactions)
        self.assertEqual(balance, 4350000)

    def test_empty_transactions(self):
        self.assertEqual(calculate_summary([]), (0, 0, 0))

    def test_categories(self):
        result = expenses_by_category(self.transactions)
        self.assertEqual(result, {
            "Продукты": 150000,
            "Транспорт": 500000
        })


if __name__ == "__main__":
    unittest.main()
