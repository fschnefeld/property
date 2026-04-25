# 🏠 Danish Apartment Budget Planner

A Streamlit app to help you figure out what you can afford when buying an apartment in Denmark.

## Features

- **Budget Calculator** — enter income, savings, existing debt → get your max property price with all Danish regulatory checks (gældfaktor, DSTI, LTV)
- **Loan Calculator** — compare real Danish loan products from Nykredit, Realkredit Danmark, BRFkredit, Jyske Realkredit, Nordea, Danske Bank, Jyske Bank
- **Market Overview** — visualize price/m² across 22 Danish neighbourhoods based on Boligsiden/Statistics Denmark Q1 2025 data
- **Lending Rules** — all Finanstilsynet-validated rules (3.5× gearing, 80% LTV, 40% DSTI, stress test, etc.)
- **Tips & Advice** — negotiation tactics and a full guide for foreign nationals

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data Sources
- Property prices: Boligsiden.dk published statistics, Statistics Denmark (Danmarks Statistik), Q1 2025
- Lending rules: Finanstilsynet, Nationalbanken, Realkreditrådet
- Loan rates: Nykredit, Realkredit Danmark, BRFkredit, Jyske Realkredit, Nordea, Danske Bank (approximate April 2025)

## Disclaimer
For informational purposes only. Not financial advice. Always consult a licensed Danish mortgage advisor.