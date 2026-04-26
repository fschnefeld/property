# Property App — Claude Code Context

## What it is
Danish apartment budget planner (Streamlit). Targeted at foreign nationals buying in Denmark.
All data hardcoded; no external APIs.

## Run
```bash
uv venv
uv pip install -r requirements.txt
uv run streamlit run app.py
```

## Architecture — file map
| File | Role | Read when |
|------|------|-----------|
| `app.py` | Entry point: sidebar, budget calc, tab dispatch (~100 lines) | Always |
| `theme.py` | CSS injection + `COLORS` dict | UI style task only |
| `.streamlit/config.toml` | Streamlit base theme | Theme task only |
| `data/constants.py` | `MARKET_DATA`, `LOAN_PRODUCTS` | Data update task |
| `helpers/calc.py` | `monthly_payment`, `total_interest`, `calc_max_budget`, `fmt_dkk` | Logic task |
| `pages/budget/page.py` | Tab 1: budget summary + charts | Budget tab task |
| `pages/loans/page.py` | Tab 2: loan comparison + sensitivity | Loan tab task |
| `pages/market/page.py` | Tab 3: market treemap + scatter | Market tab task |
| `pages/rules/page.py` | Tab 4: lending rules + compliance | Rules tab task |
| `pages/foreigners/page.py` | Tab 5: legal status, docs, economy, timeline | Foreigners tab task |
| `pages/tips/page.py` | Tab 6: negotiation tips + resources | Tips tab task |

## Data flow
```
Sidebar inputs
  → calc_max_budget()        (helpers/calc.py)
  → budget_result dict
  → inputs dict              (all sidebar values + budget_result)
  → passed to every page.render(inputs)
```

## Key helpers (helpers/calc.py)
```python
monthly_payment(principal, annual_rate, years) -> float
total_interest(principal, annual_rate, years) -> float
calc_max_budget(gross_annual_income, existing_debt, savings, realkredit_rate, bank_rate) -> dict
fmt_dkk(amount) -> str
```

## Workflow hints
- Add neighborhood: edit `MARKET_DATA` in `data/constants.py`, check `pages/market/page.py`
- Add loan product: edit `LOAN_PRODUCTS` in `data/constants.py`, check `pages/loans/page.py`
- Change colors: edit `COLORS` dict in `theme.py` and matching values in `.streamlit/config.toml`
- Change calculation rule: edit `helpers/calc.py`, verify `pages/budget/page.py` metrics
- Foreign nationals content: all in `pages/foreigners/page.py` as module-level list constants
- Skip reading `theme.py` for logic tasks; skip reading page files for data-only tasks

## Standards
See `STANDARDS.md`. No file should exceed 400 lines.
