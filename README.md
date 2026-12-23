# Ledger — Personal Finance Tracker with AI Insights

Track expenses, auto-categorize transactions, and get saving suggestions —
built with **FastAPI**, **Pandas**, **SQLAlchemy** (PostgreSQL-ready), and a
**Chart.js** dashboard.

## Project structure

```
finance-tracker/
├── backend/
│   ├── main.py          # FastAPI app & routes
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py        # Pydantic request/response models
│   ├── database.py       # DB engine/session (SQLite by default, Postgres via env var)
│   ├── categorizer.py     # Rule-based auto-categorization
│   ├── insights.py       # Pandas analytics: totals, trends, suggestions
│   ├── seed.py            # Optional: populate demo data
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js          # Calls the API, renders Chart.js charts
└── README.md
```

## How it works

- **Add a transaction** → if you don't specify a category, `categorizer.py`
  keyword-matches the description (e.g. "Swiggy dinner" → *Dining Out*).
- **Insights endpoints** pull all transactions into a Pandas DataFrame and
  compute totals, a category breakdown, a 6-month income/expense trend, and
  rule-based saving suggestions (budget overruns, month-over-month spikes,
  high discretionary spend).
- **Frontend** is plain HTML/CSS/JS (no build step) — it fetches from the API
  and draws the charts with Chart.js.

## Run it locally

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Optional: load a few months of sample data
python seed.py

# Start the API
uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive docs at `/docs`.

By default it uses a local SQLite file (`finance_tracker.db`), so there's
nothing else to install. To use PostgreSQL instead, set an environment
variable before starting the server:

```bash
export DATABASE_URL="postgresql://user:password@localhost:5432/finance_tracker"
```

### 2. Frontend

No build step — just open the file:

```bash
cd frontend
open index.html      # macOS
# or just double-click index.html / drag it into a browser
```

If your browser blocks `fetch()` from a `file://` page, serve it instead:

```bash
python -m http.server 5500
# then visit http://127.0.0.1:5500
```

## API reference

| Method | Endpoint                        | Purpose                              |
|--------|----------------------------------|---------------------------------------|
| POST   | `/transactions`                  | Add a transaction (auto-categorized)  |
| GET    | `/transactions`                  | List recent transactions              |
| PATCH  | `/transactions/{id}/category`    | Manually correct a category           |
| DELETE | `/transactions/{id}`             | Remove a transaction                  |
| POST   | `/budgets`                       | Set/update a monthly budget per category |
| GET    | `/budgets`                       | List budgets                          |
| GET    | `/insights/summary`              | Total balance, monthly income/expenses |
| GET    | `/insights/category-breakdown`   | Current-month spend by category        |
| GET    | `/insights/monthly-trend`        | Income vs. expenses, last N months     |
| GET    | `/insights/suggestions`          | Saving suggestions                     |

## Pushing to GitHub

```bash
cd finance-tracker
git init
git add .
git commit -m "Personal finance tracker with AI insights"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

## Extending it

- Swap `categorizer.py`'s keyword rules for a trained ML classifier (e.g.
  scikit-learn on a labeled transaction dataset) — the rest of the app
  doesn't need to change.
- Add auth (FastAPI's `OAuth2PasswordBearer`) if this needs to support more
  than one user.
- Add CSV import (`pandas.read_csv`) to bulk-load bank statements.
