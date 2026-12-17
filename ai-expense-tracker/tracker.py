import json
import os
from datetime import datetime

FILE_NAME = "expenses.json"


def load_expenses():
    if not os.path.exists(FILE_NAME):
        return []
    with open(FILE_NAME, "r", encoding="utf-8") as f:
        return json.load(f)


def save_expenses(expenses):
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2)


def add_expense(item, category, amount, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime("%b %d")
    expenses = load_expenses()
    expenses.append({
        "date": date_str,
        "item": item,
        "category": category,
        "amount": int(amount) if float(amount).is_integer() else float(amount),
    })
    save_expenses(expenses)
    return expenses


def get_total_spent(expenses):
    return sum(e["amount"] for e in expenses)


if __name__ == "__main__":
    sample_expenses = [
        {"date": "Dec 01", "item": "Monthly Rent", "category": "Bills", "amount": 18500},
        {"date": "Dec 02", "item": "Supermarket Groceries", "category": "Food", "amount": 4250},
        {"date": "Dec 03", "item": "Electricity Bill", "category": "Bills", "amount": 2180},
        {"date": "Dec 04", "item": "Fiber Internet", "category": "Bills", "amount": 999},
        {"date": "Dec 05", "item": "Petrol Full Tank", "category": "Travel", "amount": 2600},
        {"date": "Dec 06", "item": "Swiggy Family Dinner", "category": "Food", "amount": 1450},
        {"date": "Dec 08", "item": "Metro Card Recharge", "category": "Travel", "amount": 1000},
        {"date": "Dec 09", "item": "Pharmacy & Checkup", "category": "Health", "amount": 1850},
        {"date": "Dec 11", "item": "Amazon Headphones", "category": "Shopping", "amount": 3499},
        {"date": "Dec 12", "item": "Weekend Movie Night", "category": "Fun", "amount": 850},
        {"date": "Dec 14", "item": "Gym Membership", "category": "Health", "amount": 2500},
        {"date": "Dec 15", "item": "Uber Airport Drop", "category": "Travel", "amount": 1120},
    ]
    save_expenses(sample_expenses)

    loaded = load_expenses()
    print(f"Spent this month: Rs. {get_total_spent(loaded):,}\n")
    print(f"{'DATE':<8} | {'ITEM':<22} | {'CATEGORY':<10} | {'AMOUNT':>10}")
    print("-" * 60)
    for e in loaded:
        print(f"{e['date']:<8} | {e['item']:<22} | {e['category']:<10} | Rs. {e['amount']:>6,}")
    print(f"\nSaved {len(loaded)} expenses to {FILE_NAME}")
    save_expenses(sample_expenses)

    loaded = load_expenses()
    print(f"Spent this month: Rs. {get_total_spent(loaded):,}")
    for e in loaded:
        print(f"{e['date']}  |  {e['item']:<12}  |  {e['category']:<7}  |  Rs. {e['amount']:,}")
    print(f"\nSaved {len(loaded)} expenses to {FILE_NAME}")