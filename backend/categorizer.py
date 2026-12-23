"""
Lightweight rule-based transaction categorizer.

This keeps the project dependency-free (no ML model needed to get started)
while still auto-categorizing transactions the way the spec asks for.
Swap `categorize()` for a trained classifier later if you want — the rest
of the app doesn't care how the category is produced.
"""

CATEGORY_KEYWORDS = {
    "Groceries": ["grocery", "supermarket", "walmart", "kroger", "big bazaar",
                  "dmart", "reliance fresh", "whole foods", "instacart"],
    "Dining Out": ["restaurant", "cafe", "coffee", "starbucks", "mcdonald",
                   "swiggy", "zomato", "doordash", "uber eats", "pizza"],
    "Transport": ["uber", "ola", "lyft", "fuel", "petrol", "gas station",
                  "metro", "taxi", "parking", "irctc", "flight", "airlines"],
    "Rent": ["rent", "landlord", "lease"],
    "Utilities": ["electricity", "water bill", "internet", "wifi", "broadband",
                  "mobile recharge", "phone bill", "gas bill"],
    "Entertainment": ["netflix", "spotify", "prime video", "hotstar", "movie",
                       "cinema", "bookmyshow", "steam", "playstation"],
    "Shopping": ["amazon", "flipkart", "myntra", "mall", "shopping"],
    "Healthcare": ["pharmacy", "hospital", "clinic", "doctor", "medical",
                    "medplus", "apollo"],
    "Education": ["udemy", "coursera", "tuition", "course", "books", "school fee"],
    "Income": ["salary", "payroll", "stipend", "refund", "interest credit"],
    "Savings/Investment": ["mutual fund", "sip", "stocks", "fd deposit",
                            "recurring deposit", "investment"],
}

DEFAULT_CATEGORY = "Other"


def categorize(description: str, amount: float) -> str:
    """Return a best-guess category for a transaction based on its
    description text. Falls back to Income/Other when no keyword matches."""
    text = description.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return category

    # No keyword hit: fall back based on sign of the amount.
    return "Income" if amount > 0 else DEFAULT_CATEGORY
