from dataclasses import dataclass


@dataclass
class Expense:
    name: str
    amount: float


expenses = [Expense("rent", 900), Expense("food", 240.5)]
total = sum(e.amount for e in expenses)
print(f"Total: {total:.2f}")
