"""
Pandas-powered analytics layer. Takes raw transaction rows (as dicts) and
turns them into the numbers the dashboard needs: totals, category
breakdowns, monthly trends, and simple rule-based saving suggestions.
"""
from datetime import date
from typing import List, Dict
import pandas as pd


def _to_dataframe(transactions: List[dict]) -> pd.DataFrame:
    if not transactions:
        return pd.DataFrame(columns=["id", "date", "description", "amount", "category"])
    df = pd.DataFrame(transactions)
    df["date"] = pd.to_datetime(df["date"])
    return df


def summary(transactions: List[dict]) -> Dict:
    df = _to_dataframe(transactions)
    if df.empty:
        return {"total_balance": 0.0, "monthly_income": 0.0, "monthly_expenses": 0.0}

    total_balance = round(df["amount"].sum(), 2)

    current_month = pd.Timestamp.today().to_period("M")
    df["month"] = df["date"].dt.to_period("M")
    this_month = df[df["month"] == current_month]

    monthly_income = round(this_month.loc[this_month["amount"] > 0, "amount"].sum(), 2)
    monthly_expenses = round(-this_month.loc[this_month["amount"] < 0, "amount"].sum(), 2)

    return {
        "total_balance": total_balance,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
    }


def category_breakdown(transactions: List[dict]) -> List[Dict]:
    """Expenses grouped by category, current calendar month, largest first."""
    df = _to_dataframe(transactions)
    if df.empty:
        return []

    current_month = pd.Timestamp.today().to_period("M")
    df["month"] = df["date"].dt.to_period("M")
    expenses = df[(df["month"] == current_month) & (df["amount"] < 0)].copy()
    if expenses.empty:
        return []

    expenses["amount"] = expenses["amount"].abs()
    grouped = (
        expenses.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .round(2)
    )
    return [{"category": cat, "amount": amt} for cat, amt in grouped.items()]


def monthly_trend(transactions: List[dict], months: int = 6) -> List[Dict]:
    """Income vs expenses for each of the last N months."""
    df = _to_dataframe(transactions)
    if df.empty:
        return []

    df["month"] = df["date"].dt.to_period("M")
    grouped = df.groupby("month")["amount"].agg(
        income=lambda s: s[s > 0].sum(),
        expenses=lambda s: -s[s < 0].sum(),
    ).round(2)
    grouped = grouped.tail(months)

    return [
        {"month": str(period), "income": row["income"], "expenses": row["expenses"]}
        for period, row in grouped.iterrows()
    ]


def saving_suggestions(transactions: List[dict], budgets: Dict[str, float] = None) -> List[Dict]:
    """
    Rule-based suggestions:
    1. Flag categories over their set budget.
    2. Flag categories that grew >20% vs the prior month.
    3. Nudge if discretionary spend (Dining Out + Entertainment + Shopping)
       exceeds 30% of total monthly expenses.
    """
    budgets = budgets or {}
    df = _to_dataframe(transactions)
    if df.empty:
        return []

    df["month"] = df["date"].dt.to_period("M")
    months_sorted = sorted(df["month"].unique())
    if not months_sorted:
        return []
    current_month = months_sorted[-1]
    prev_month = months_sorted[-2] if len(months_sorted) > 1 else None

    cur = df[(df["month"] == current_month) & (df["amount"] < 0)].copy()
    cur["amount"] = cur["amount"].abs()
    cur_by_cat = cur.groupby("category")["amount"].sum()

    suggestions = []

    # 1. Budget overruns
    for category, limit in budgets.items():
        spent = cur_by_cat.get(category, 0)
        if spent > limit:
            over = round(spent - limit, 2)
            suggestions.append({
                "type": "budget_exceeded",
                "category": category,
                "message": f"You've gone {over:.0f} over your {category} budget this month. "
                           f"Consider capping further {category.lower()} spend.",
            })

    # 2. Month-over-month spikes
    if prev_month is not None:
        prev = df[(df["month"] == prev_month) & (df["amount"] < 0)].copy()
        prev["amount"] = prev["amount"].abs()
        prev_by_cat = prev.groupby("category")["amount"].sum()

        for category, cur_amt in cur_by_cat.items():
            prev_amt = prev_by_cat.get(category, 0)
            if prev_amt > 0 and cur_amt > prev_amt * 1.2:
                pct = round((cur_amt / prev_amt - 1) * 100)
                potential_saving = round(cur_amt - prev_amt, 2)
                suggestions.append({
                    "type": "spending_spike",
                    "category": category,
                    "message": f"{category} spend is up {pct}% vs last month. "
                               f"You could save ~{potential_saving:.0f} by reducing "
                               f"{category.lower()} back to last month's level.",
                })

    # 3. Discretionary spend ratio
    discretionary_cats = {"Dining Out", "Entertainment", "Shopping"}
    total_expenses = cur_by_cat.sum()
    discretionary_total = sum(cur_by_cat.get(c, 0) for c in discretionary_cats)
    if total_expenses > 0 and discretionary_total / total_expenses > 0.3:
        pct = round(discretionary_total / total_expenses * 100)
        suggestions.append({
            "type": "discretionary_ratio",
            "category": "Dining Out / Entertainment / Shopping",
            "message": f"Discretionary spending is {pct}% of this month's expenses. "
                       f"Trimming it toward 30% would free up "
                       f"~{round(discretionary_total - total_expenses * 0.3):.0f}.",
        })

    return suggestions
