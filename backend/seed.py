"""Populate the database with a few months of sample transactions so the
dashboard has something to show immediately. Run with: python seed.py"""
import random
from datetime import date, timedelta

from database import SessionLocal, engine, Base
from models import Transaction
from categorizer import categorize

Base.metadata.create_all(bind=engine)

SAMPLE = [
    ("Salary credit", 65000),
    ("DMart groceries", -3200),
    ("Swiggy dinner", -450),
    ("Uber to office", -180),
    ("Netflix subscription", -649),
    ("Electricity bill", -1800),
    ("Amazon order", -2400),
    ("Starbucks coffee", -320),
    ("SIP mutual fund", -5000),
    ("Rent payment", -18000),
    ("Apollo pharmacy", -650),
    ("Flipkart shopping", -3800),
]


def seed():
    db = SessionLocal()
    today = date.today()
    for month_offset in range(5, -1, -1):
        month_date = today.replace(day=1) - timedelta(days=month_offset * 30)
        for desc, base_amount in SAMPLE:
            amount = base_amount + random.randint(-200, 200) if base_amount < 0 else base_amount
            txn_date = month_date + timedelta(days=random.randint(0, 25))
            db.add(Transaction(
                date=txn_date,
                description=desc,
                amount=amount,
                category=categorize(desc, amount),
                auto_categorized=1,
            ))
    db.commit()
    db.close()
    print("Seeded sample transactions.")


if __name__ == "__main__":
    seed()
