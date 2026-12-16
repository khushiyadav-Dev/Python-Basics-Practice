"""Day 32 — Testing with unittest

Test = code jo aapke code ko check karta hai. Ek baar likho, hamesha faayda:
  - galti (bug) turant pakdi jaati hai
  - purana code badalne ka dar nahi rehta (refactoring safe)
  - interviewer ke liye sabse strong signal

Is file mein pehle code hai, phir uske tests. Chalao:
    python Day32_challenge.py
"""

import unittest


# ================= TEST KARNE WALA CODE =================
def add(a, b):
    return a + b


def divide(a, b):
    if b == 0:
        raise ValueError("zero se divide nahi kar sakte")
    return round(a / b, 2)


def average(numbers):
    if not numbers:
        return 0.0
    return round(sum(numbers) / len(numbers), 2)


def is_valid_phone(phone):
    return isinstance(phone, str) and len(phone) == 10 and phone.isdigit() and phone[0] in "6789"


class BankAccount:
    def __init__(self, owner, balance=0):
        if balance < 0:
            raise ValueError("balance negative nahi ho sakta")
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit 0 se bada hona chahiye")
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("withdraw 0 se bada hona chahiye")
        if amount > self.balance:
            raise ValueError("balance kam hai")
        self.balance -= amount
        return self.balance


# ================= TESTS =================
class TestMathFunctions(unittest.TestCase):
    def test_add_positive(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative(self):
        self.assertEqual(add(-2, -3), -5)

    def test_add_zero(self):
        self.assertEqual(add(0, 0), 0)

    def test_divide_normal(self):
        self.assertEqual(divide(10, 4), 2.5)

    def test_divide_rounds(self):
        self.assertEqual(divide(10, 3), 3.33)

    def test_divide_by_zero_raises(self):
        # error aana chahiye — ye check karne ka tarika
        with self.assertRaises(ValueError):
            divide(10, 0)

    def test_divide_error_message(self):
        with self.assertRaises(ValueError) as ctx:
            divide(10, 0)
        self.assertIn("zero", str(ctx.exception))


class TestAverage(unittest.TestCase):
    def test_average_normal(self):
        self.assertEqual(average([78, 92, 65]), 78.33)

    def test_average_empty_list(self):
        self.assertEqual(average([]), 0.0)        # edge case!

    def test_average_single(self):
        self.assertEqual(average([50]), 50.0)

    def test_average_float(self):
        self.assertAlmostEqual(average([1, 2]), 1.5, places=2)


class TestPhoneValidation(unittest.TestCase):
    def test_valid_numbers(self):
        for phone in ["9876543210", "6123456789"]:
            self.assertTrue(is_valid_phone(phone), f"{phone} valid hona chahiye tha")

    def test_invalid_numbers(self):
        for phone in ["5876543210", "98765", "abcdefghij", 9876543210]:
            self.assertFalse(is_valid_phone(phone), f"{phone} invalid hona chahiye tha")


class TestBankAccount(unittest.TestCase):
    def setUp(self):
        """Har test se PEHLE chalta hai — fresh account milta hai."""
        self.acc = BankAccount("khushiyadav-Dev", 1000)

    def tearDown(self):
        """Har test ke BAAD chalta hai."""
        self.acc = None

    def test_initial_balance(self):
        self.assertEqual(self.acc.balance, 1000)

    def test_deposit_increases(self):
        self.assertEqual(self.acc.deposit(500), 1500)

    def test_withdraw_decreases(self):
        self.assertEqual(self.acc.withdraw(300), 700)

    def test_negative_balance_rejected(self):
        with self.assertRaises(ValueError):
            BankAccount("x", -100)

    def test_deposit_zero_rejected(self):
        with self.assertRaises(ValueError):
            self.acc.deposit(0)

    def test_withdraw_more_than_balance(self):
        with self.assertRaises(ValueError):
            self.acc.withdraw(5000)

    def test_balance_unchanged_after_failed_withdraw(self):
        try:
            self.acc.withdraw(5000)
        except ValueError:
            pass
        self.assertEqual(self.acc.balance, 1000)      # balance waisa hi raha

    def test_tests_are_isolated(self):
        # setUp har test se pehle naya account deta hai, isliye yahan bhi 1000
        self.assertEqual(self.acc.balance, 1000)


# ================= DEMO =================
if __name__ == "__main__":
    print("=== Manual demo ===")
    print("add(2, 3)        =", add(2, 3))
    print("divide(10, 3)    =", divide(10, 3))
    print("average([])      =", average([]))
    print("valid phone?     =", is_valid_phone("9876543210"))

    acc = BankAccount("khushi", 1000)
    acc.deposit(500)
    acc.withdraw(300)
    print("final balance    =", acc.balance)

    print("\n=== Tests chalu ===")
    unittest.main(exit=False, verbosity=2)

    print("""================ YAAD RAKHO ================
1. Test class TestCase se inherit karti hai, har test ka naam test_ se shuru
2. assertEqual, assertTrue, assertFalse, assertIn, assertAlmostEqual (float ke liye)
3. Error check: with self.assertRaises(ValueError): ...
4. setUp() har test se pehle, tearDown() baad mein — tests isolated rehte hain
5. Har function ke 3-4 test: normal case, edge case (khali/zero), error case
6. Float compare karne ke liye assertAlmostEqual use karo (0.1+0.2 wala issue)
7. Ek test mein ek hi cheez check karo — fail hone par pata chale kya toota
8. Chalao: python Day32_challenge.py ya python -m unittest discover
9. pytest bhi hota hai (sirf assert likhna hota hai) — unittest built-in hai
============================================
""")
