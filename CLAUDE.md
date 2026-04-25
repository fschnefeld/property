# Property App — Claude Code Context

## What it is
Danish apartment budget planner (Streamlit). Single file: `app.py` (899 lines). No external APIs; all data hardcoded.

## Run
```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows bash
pip install -r requirements.txt
streamlit run app.py
```

## Architecture — line map
| Lines | Content | Read when |
|-------|---------|-----------|
| 1–117 | CSS / page styling | UI style task only |
| 123–190 | Static data: `NEIGHBORHOODS` dict, `LOAN_PRODUCTS` list | Data update task |
| 195–288 | Pure helpers | Logic/calculation task |
| 294–345 | Sidebar inputs (`st.sidebar`) | Input/filter task |
| 350–521 | Tab 1: Budget summary | Budget tab task |
| 527–624 | Tab 2: Loan calculator | Loan tab task |
| 630–697 | Tab 3: Market overview | Market tab task |
| 703–790 | Tab 4: Lending rules | Rules tab task |
| 796–898 | Tab 5: Tips & footer | Tips tab task |

## Key helpers (L195–288)
```python
monthly_payment(principal, annual_rate, years) -> float
total_interest(principal, annual_rate, years) -> float
calc_max_budget(gross_income, savings, existing_debt, loan_type, selected_products) -> dict
fmt_dkk(amount) -> str
```

## Data flow
Sidebar inputs → `calc_max_budget()` → results dict → Tab 1 renders metrics/charts  
Tab 2: local inputs → `monthly_payment()` / `total_interest()` per product  
Tab 3: reads `NEIGHBORHOODS` directly  

## Standards
See `STANDARDS.md`.

## Workflow hints
- To add a neighborhood: edit `NEIGHBORHOODS` dict (L123–190), check Tab 3 chart rendering
- To add a loan product: edit `LOAN_PRODUCTS` list (L123–190), check Tab 2 table
- To change a calculation rule: edit helpers (L195–288), verify Tab 1 metrics
- Skip reading L1–117 unless the task is about colors, fonts, or card layout
