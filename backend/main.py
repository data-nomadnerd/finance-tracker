from typing import List
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import models
import schemas
import insights
from database import engine, get_db, Base
from categorizer import categorize

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Personal Finance Tracker with AI Insights")

# Allow the static frontend (served from anywhere, incl. file://) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _rows_as_dicts(rows) -> List[dict]:
    return [
        {"id": r.id, "date": r.date, "description": r.description,
         "amount": r.amount, "category": r.category}
        for r in rows
    ]


# ---------- Transactions ----------

@app.post("/transactions", response_model=schemas.TransactionOut)
def create_transaction(txn: schemas.TransactionCreate, db: Session = Depends(get_db)):
    category = txn.category or categorize(txn.description, txn.amount)
    db_txn = models.Transaction(
        date=txn.date,
        description=txn.description,
        amount=txn.amount,
        category=category,
        auto_categorized=0 if txn.category else 1,
    )
    db.add(db_txn)
    db.commit()
    db.refresh(db_txn)
    return db_txn


@app.get("/transactions", response_model=List[schemas.TransactionOut])
def list_transactions(skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    return (
        db.query(models.Transaction)
        .order_by(models.Transaction.date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@app.patch("/transactions/{txn_id}/category", response_model=schemas.TransactionOut)
def recategorize_transaction(txn_id: int, update: schemas.TransactionUpdateCategory,
                              db: Session = Depends(get_db)):
    db_txn = db.query(models.Transaction).filter(models.Transaction.id == txn_id).first()
    if not db_txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db_txn.category = update.category
    db_txn.auto_categorized = 0
    db.commit()
    db.refresh(db_txn)
    return db_txn


@app.delete("/transactions/{txn_id}")
def delete_transaction(txn_id: int, db: Session = Depends(get_db)):
    db_txn = db.query(models.Transaction).filter(models.Transaction.id == txn_id).first()
    if not db_txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(db_txn)
    db.commit()
    return {"ok": True}


# ---------- Budgets ----------

@app.post("/budgets", response_model=schemas.BudgetOut)
def upsert_budget(budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Budget).filter(models.Budget.category == budget.category).first()
    if existing:
        existing.monthly_limit = budget.monthly_limit
        db.commit()
        db.refresh(existing)
        return existing
    db_budget = models.Budget(category=budget.category, monthly_limit=budget.monthly_limit)
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget


@app.get("/budgets", response_model=List[schemas.BudgetOut])
def list_budgets(db: Session = Depends(get_db)):
    return db.query(models.Budget).all()


# ---------- Insights (Pandas-powered) ----------

@app.get("/insights/summary")
def get_summary(db: Session = Depends(get_db)):
    rows = _rows_as_dicts(db.query(models.Transaction).all())
    return insights.summary(rows)


@app.get("/insights/category-breakdown")
def get_category_breakdown(db: Session = Depends(get_db)):
    rows = _rows_as_dicts(db.query(models.Transaction).all())
    return insights.category_breakdown(rows)


@app.get("/insights/monthly-trend")
def get_monthly_trend(months: int = 6, db: Session = Depends(get_db)):
    rows = _rows_as_dicts(db.query(models.Transaction).all())
    return insights.monthly_trend(rows, months=months)


@app.get("/insights/suggestions")
def get_suggestions(db: Session = Depends(get_db)):
    txn_rows = _rows_as_dicts(db.query(models.Transaction).all())
    budget_rows = db.query(models.Budget).all()
    budgets = {b.category: b.monthly_limit for b in budget_rows}
    return insights.saving_suggestions(txn_rows, budgets)


@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs"}
