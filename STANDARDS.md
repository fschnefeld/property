# Code Standards — Property App

## Runtime
- Python 3.11+, Streamlit

## Naming
- Functions/variables: `snake_case`
- Module-level constants: `UPPER_CASE` (e.g., `NEIGHBORHOODS`, `LOAN_PRODUCTS`)
- No abbreviations except: `dkk`, `ltv`, `dsti`

## Imports
- Stdlib first, then third-party; alphabetical within each group
- No unused imports

## Data
- Static lookup data (neighborhoods, loan products) lives at module top in `UPPER_CASE` dicts/lists — never inline inside functions or UI blocks
- Market data is hardcoded; no external HTTP calls
- Update data by editing the top-level constants only

## Functions
- Pure helpers go in the `# --- helpers ---` block (L195–288)
- No `st.*` calls inside helper functions — helpers return values, tabs consume them
- Signature style: `def fn(param: type, ...) -> type:`

## UI
- All `st.*` calls inside tab blocks (L350–898)
- Metric cards: `st.markdown(html, unsafe_allow_html=True)` with inline CSS
- Use `st.columns()` for horizontal layout; avoid deeply nested columns
- Keep sidebar inputs in the sidebar block (L294–345) only

## Commits
- One logical change per commit
- Message format: `<verb> <what>` — e.g., `add neighborhood Aarhus V`, `fix DSTI calculation`
