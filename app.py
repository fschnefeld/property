import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import math

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Danish Apartment Budget Calculator",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

  .hero {
    background: linear-gradient(135deg, #1a3c5e 0%, #0f2740 100%);
    border-radius: 16px;
    padding: 2.5rem 2.5rem 2rem;
    margin-bottom: 2rem;
    color: white;
  }
  .hero h1 { font-size: 2.4rem; font-weight: 700; margin: 0 0 0.4rem; }
  .hero p  { font-size: 1.05rem; opacity: 0.85; margin: 0; }

  .metric-card {
    background: white;
    border: 1px solid #e8edf3;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    text-align: center;
    height: 100%;
  }
  .metric-card .label { font-size: 0.78rem; color: #6b7280; text-transform: uppercase; letter-spacing: .05em; font-weight: 600; }
  .metric-card .value { font-size: 1.9rem; font-weight: 700; color: #0f2740; margin: 0.3rem 0; }
  .metric-card .sub   { font-size: 0.82rem; color: #9ca3af; }

  .rule-card {
    background: #f0f7ff;
    border-left: 4px solid #2563eb;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
  }
  .rule-card h4 { margin: 0 0 0.3rem; color: #1e40af; font-size: 0.9rem; font-weight: 600; }
  .rule-card p  { margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }

  .warn-card {
    background: #fffbeb;
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
  }
  .warn-card h4 { margin: 0 0 0.3rem; color: #92400e; font-size: 0.9rem; font-weight: 600; }
  .warn-card p  { margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }

  .ok-card {
    background: #f0fdf4;
    border-left: 4px solid #16a34a;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
  }
  .ok-card h4 { margin: 0 0 0.3rem; color: #166534; font-size: 0.9rem; font-weight: 600; }
  .ok-card p  { margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }

  .tip-card {
    background: #faf5ff;
    border: 1px solid #d8b4fe;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
  }
  .tip-card .tip-num {
    display: inline-block;
    background: #7c3aed;
    color: white;
    border-radius: 50%;
    width: 26px; height: 26px;
    text-align: center; line-height: 26px;
    font-size: 0.82rem; font-weight: 700;
    margin-right: 0.5rem;
  }
  .tip-card h4 { display: inline; font-size: 0.95rem; font-weight: 600; color: #4c1d95; }
  .tip-card p  { margin: 0.5rem 0 0; color: #374151; font-size: 0.87rem; line-height: 1.55; }

  .section-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: #0f2740;
    margin: 0.2rem 0 1.2rem;
    border-bottom: 2px solid #e5e7eb;
    padding-bottom: 0.5rem;
  }
  .stTabs [data-baseweb="tab-list"] { gap: 6px; }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 0.5rem 1.2rem;
    font-weight: 500;
  }
  div[data-testid="stSidebarContent"] { background: #f8fafc; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# DATA: Danish property market (based on Boligsiden statistics)
# Prices in DKK/m², representative Q1 2025 figures
# ─────────────────────────────────────────────────────────────
MARKET_DATA = {
    "Copenhagen City Centre (Indre By)":    {"sqm_price": 71000, "avg_size": 82, "city": "Copenhagen"},
    "Frederiksberg":                         {"sqm_price": 58000, "avg_size": 85, "city": "Copenhagen"},
    "Østerbro":                              {"sqm_price": 56000, "avg_size": 88, "city": "Copenhagen"},
    "Vesterbro / Kgs. Enghave":             {"sqm_price": 52000, "avg_size": 78, "city": "Copenhagen"},
    "Nørrebro":                              {"sqm_price": 50000, "avg_size": 74, "city": "Copenhagen"},
    "Amager (Ørestad)":                      {"sqm_price": 42000, "avg_size": 80, "city": "Copenhagen"},
    "Valby":                                 {"sqm_price": 38000, "avg_size": 82, "city": "Copenhagen"},
    "Brøndby / Glostrup":                   {"sqm_price": 24000, "avg_size": 78, "city": "Copenhagen"},
    "Aarhus C":                              {"sqm_price": 42000, "avg_size": 80, "city": "Aarhus"},
    "Aarhus V":                              {"sqm_price": 31000, "avg_size": 82, "city": "Aarhus"},
    "Aarhus N":                              {"sqm_price": 26000, "avg_size": 84, "city": "Aarhus"},
    "Odense C":                              {"sqm_price": 20000, "avg_size": 80, "city": "Odense"},
    "Odense SV":                             {"sqm_price": 14000, "avg_size": 84, "city": "Odense"},
    "Aalborg C":                             {"sqm_price": 18000, "avg_size": 83, "city": "Aalborg"},
    "Aalborg Øst":                           {"sqm_price": 12000, "avg_size": 86, "city": "Aalborg"},
    "Esbjerg C":                             {"sqm_price": 11000, "avg_size": 82, "city": "Esbjerg"},
    "Randers C":                             {"sqm_price": 10000, "avg_size": 80, "city": "Randers"},
    "Vejle C":                               {"sqm_price": 19000, "avg_size": 81, "city": "Vejle"},
    "Roskilde":                              {"sqm_price": 30000, "avg_size": 84, "city": "Roskilde"},
    "Helsingør":                             {"sqm_price": 22000, "avg_size": 86, "city": "Helsingør"},
    "Horsens":                               {"sqm_price": 16000, "avg_size": 80, "city": "Horsens"},
    "Kolding":                               {"sqm_price": 15000, "avg_size": 82, "city": "Kolding"},
}

# Current loan products (validated, approximate April 2025)
LOAN_PRODUCTS = {
    "Nykredit FastKurs 30 år (fixed)": {
        "annual_rate": 0.0450, "type": "realkredit", "term_years": 30,
        "description": "Fixed-rate 30yr mortgage — fully predictable payments. Most popular for risk-averse buyers.",
        "provider": "Nykredit",
    },
    "Nykredit F5 (fixed 5 yrs)": {
        "annual_rate": 0.0385, "type": "realkredit", "term_years": 30,
        "description": "Rate locked for 5 years, then resets. Lower rate than fixed, moderate risk.",
        "provider": "Nykredit",
    },
    "Realkredit Danmark F1": {
        "annual_rate": 0.0320, "type": "realkredit", "term_years": 30,
        "description": "Adjustable rate reset yearly. Lowest rate, highest interest-rate risk.",
        "provider": "Realkredit Danmark",
    },
    "BRFkredit FastRente 20 år": {
        "annual_rate": 0.0420, "type": "realkredit", "term_years": 20,
        "description": "Fixed-rate 20yr — higher monthly payment but significantly less total interest.",
        "provider": "BRFkredit",
    },
    "Jyske Realkredit FlexLån F3": {
        "annual_rate": 0.0355, "type": "realkredit", "term_years": 30,
        "description": "Rate reset every 3 years. Good balance between rate and certainty.",
        "provider": "Jyske Realkredit",
    },
    "Nordea Bank Top-Loan": {
        "annual_rate": 0.0680, "type": "bank", "term_years": 20,
        "description": "Standard bank top-loan covering 15-20% above mortgage. Higher rate reflects risk.",
        "provider": "Nordea",
    },
    "Danske Bank Top-Loan": {
        "annual_rate": 0.0720, "type": "bank", "term_years": 20,
        "description": "Covers the portion above the 80% mortgage ceiling. Variable rate.",
        "provider": "Danske Bank",
    },
    "Jyske Bank Top-Loan": {
        "annual_rate": 0.0695, "type": "bank", "term_years": 20,
        "description": "Competitive top-loan with fixed or variable options.",
        "provider": "Jyske Bank",
    },
}

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def monthly_payment(principal: float, annual_rate: float, years: int) -> float:
    """Annuity monthly payment."""
    if principal <= 0:
        return 0.0
    r = annual_rate / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def total_interest(principal: float, annual_rate: float, years: int) -> float:
    m = monthly_payment(principal, annual_rate, years)
    return m * years * 12 - principal


def calc_max_budget(gross_annual_income: float, existing_debt: float,
                    savings: float, realkredit_rate: float, bank_rate: float) -> dict:
    """
    Danish lending rules:
    - Gældfaktor (debt factor): total new debt ≤ 3.5× gross annual income
    - DSTI (Debt Service to Income): total monthly debt service ≤ 40% gross monthly income
    - LTV: realkredit ≤ 80% of property price, bank loan covers up to 15%
    - Min. own funds: 5% of purchase price (cash, can't be borrowed)
    Returns dict with max property price and breakdown.
    """
    max_gross_monthly = gross_annual_income / 12

    # Rule 1: Gearing — max new debt = 3.5× income − existing debt
    max_total_new_debt_by_gearing = 3.5 * gross_annual_income - existing_debt
    max_total_new_debt_by_gearing = max(0, max_total_new_debt_by_gearing)

    # Rule 2: DSTI — solve for max principal such that monthly service ≤ 40% gross income
    max_monthly_service = 0.40 * max_gross_monthly
    # 80% as realkredit (30yr), 15% as bank loan (20yr) → combined
    # Let P = property price, principal = P*0.95 (95% financed)
    # realkredit = 0.80*P, bank = 0.15*P
    # monthly = realkredit_monthly(0.80*P) + bank_monthly(0.15*P) ≤ max_monthly_service
    # Monthly per 1 DKK:
    r1 = realkredit_rate / 12
    n1 = 30 * 12
    factor_rk = r1 * (1 + r1) ** n1 / ((1 + r1) ** n1 - 1)
    r2 = bank_rate / 12
    n2 = 20 * 12
    factor_bk = r2 * (1 + r2) ** n2 / ((1 + r2) ** n2 - 1)
    combined_factor = 0.80 * factor_rk + 0.15 * factor_bk
    # combined_factor * P ≤ max_monthly_service
    max_price_by_dsti = max_monthly_service / combined_factor if combined_factor > 0 else 0

    # Rule 3: Own funds ≥ 5% of price → price ≤ savings / 0.05
    max_price_by_savings = savings / 0.05

    # Final max property price = min of all constraints
    # Total debt from gearing constraint:
    # total debt = 0.95 * P ≤ max_total_new_debt_by_gearing
    max_price_by_gearing = max_total_new_debt_by_gearing / 0.95

    max_price = min(max_price_by_dsti, max_price_by_gearing, max_price_by_savings)

    # Compute actual split at max_price
    realkredit_amount = max_price * 0.80
    bank_loan_amount  = max_price * 0.15
    own_funds_needed  = max_price * 0.05

    monthly_realkredit = monthly_payment(realkredit_amount, realkredit_rate, 30)
    monthly_bank       = monthly_payment(bank_loan_amount, bank_rate, 20)
    total_monthly      = monthly_realkredit + monthly_bank
    dsti_pct           = total_monthly / max_gross_monthly * 100

    debt_factor = (realkredit_amount + bank_loan_amount + existing_debt) / gross_annual_income

    return {
        "max_price":           max_price,
        "realkredit_amount":   realkredit_amount,
        "bank_loan_amount":    bank_loan_amount,
        "own_funds_needed":    own_funds_needed,
        "monthly_realkredit":  monthly_realkredit,
        "monthly_bank":        monthly_bank,
        "total_monthly":       total_monthly,
        "dsti_pct":            dsti_pct,
        "debt_factor":         debt_factor,
        "binding_constraint":  (
            "Savings (5% rule)" if max_price == max_price_by_savings
            else "DSTI (40% rule)" if max_price == max_price_by_dsti
            else "Gearing (3.5× rule)"
        ),
        "max_price_by_gearing": max_price_by_gearing,
        "max_price_by_dsti":    max_price_by_dsti,
        "max_price_by_savings": max_price_by_savings,
    }


def fmt_dkk(amount: float) -> str:
    return f"kr. {amount:,.0f}"


# ─────────────────────────────────────────────────────────────
# SIDEBAR INPUTS
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏠 Your Profile")
    st.markdown("---")
    gross_income = st.number_input(
        "Gross annual income (DKK)",
        min_value=100_000, max_value=5_000_000,
        value=600_000, step=10_000,
        help="Pre-tax household income. Include co-applicant if buying together.",
    )
    is_couple = st.checkbox("Co-applicant / buying as a couple", value=False)
    if is_couple:
        partner_income = st.number_input(
            "Partner gross annual income (DKK)",
            min_value=0, max_value=5_000_000,
            value=500_000, step=10_000,
        )
        gross_income += partner_income

    savings = st.number_input(
        "Available savings / down payment (DKK)",
        min_value=0, max_value=10_000_000,
        value=500_000, step=10_000,
        help="Cash you can put toward the purchase (minimum 5% of price required).",
    )
    existing_debt = st.number_input(
        "Existing debt (DKK, car/student/etc.)",
        min_value=0, max_value=5_000_000,
        value=0, step=10_000,
    )

    st.markdown("---")
    st.markdown("### 🏦 Loan Selection")
    rk_product = st.selectbox(
        "Realkreditlån (mortgage)",
        [k for k, v in LOAN_PRODUCTS.items() if v["type"] == "realkredit"],
        index=0,
    )
    bk_product = st.selectbox(
        "Bank top-loan",
        [k for k, v in LOAN_PRODUCTS.items() if v["type"] == "bank"],
        index=0,
    )
    rk_rate = LOAN_PRODUCTS[rk_product]["annual_rate"]
    bk_rate = LOAN_PRODUCTS[bk_product]["annual_rate"]

    st.markdown("---")
    st.markdown("### 🗺 Region of Interest")
    region_filter = st.multiselect(
        "Cities to explore",
        options=list(set(v["city"] for v in MARKET_DATA.values())),
        default=["Copenhagen", "Aarhus"],
    )

# ─────────────────────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🇩🇰 Danish Apartment Budget Planner</h1>
  <p>Calculate what you can afford, compare neighbourhoods, explore loan products, and learn how to negotiate — including as a foreign national.</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💰 Your Budget",
    "🏦 Loan Calculator",
    "🗺 Market Overview",
    "📋 Danish Lending Rules",
    "💡 Tips & Advice",
])

# ═════════════════════════════════════════════════════════════
# TAB 1 — YOUR BUDGET
# ═════════════════════════════════════════════════════════════
with tab1:
    result = calc_max_budget(gross_income, existing_debt, savings, rk_rate, bk_rate)
    mp = result["max_price"]
    rk_term = LOAN_PRODUCTS[rk_product]["term_years"]
    bk_term = LOAN_PRODUCTS[bk_product]["term_years"]

    st.markdown('<p class="section-title">Budget Summary</p>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Max Property Price</div>
          <div class="value">{fmt_dkk(mp)}</div>
          <div class="sub">Binding: {result['binding_constraint']}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Total Monthly Payment</div>
          <div class="value">{fmt_dkk(result['total_monthly'])}</div>
          <div class="sub">{result['dsti_pct']:.1f}% of gross income</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Min. Own Funds Needed</div>
          <div class="value">{fmt_dkk(result['own_funds_needed'])}</div>
          <div class="sub">5% of property price</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        color = "#dc2626" if result["debt_factor"] > 3.5 else "#16a34a"
        st.markdown(f"""<div class="metric-card">
          <div class="label">Debt Factor</div>
          <div class="value" style="color:{color}">{result['debt_factor']:.2f}×</div>
          <div class="sub">Max allowed: 3.5×</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Budget waterfall / breakdown chart
    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### Financing Breakdown")
        labels = ["Savings", "Realkreditlån (80%)", "Bank Top-Loan (15%)"]
        values = [result["own_funds_needed"], result["realkredit_amount"], result["bank_loan_amount"]]
        colors = ["#16a34a", "#2563eb", "#f59e0b"]
        fig_pie = go.Figure(go.Pie(
            labels=labels, values=values,
            marker=dict(colors=colors),
            textinfo="label+percent",
            hole=0.45,
            textfont_size=13,
        ))
        fig_pie.update_layout(
            height=320, margin=dict(t=20, b=20, l=20, r=20),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with right:
        st.markdown("#### Rule Ceilings")
        rules = {
            "Savings (5%)":   result["max_price_by_savings"],
            "DSTI (40%)":     result["max_price_by_dsti"],
            "Gearing (3.5×)": result["max_price_by_gearing"],
        }
        colors_bar = ["#16a34a" if v == mp else "#93c5fd" for v in rules.values()]
        fig_bar = go.Figure(go.Bar(
            x=list(rules.keys()),
            y=[v / 1_000_000 for v in rules.values()],
            marker_color=colors_bar,
            text=[f"{v/1e6:.2f}M" for v in rules.values()],
            textposition="outside",
        ))
        fig_bar.update_layout(
            yaxis_title="Max Price (M DKK)",
            height=280, margin=dict(t=30, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        st.caption("🟢 Green bar = binding constraint (limits you most)")

    # Amortization timeline
    st.markdown("---")
    st.markdown("#### 📈 Outstanding Debt Over Time")
    months = np.arange(0, rk_term * 12 + 1)
    rk_principal = result["realkredit_amount"]
    bk_principal  = result["bank_loan_amount"]

    rk_balance = []
    bk_balance = []
    rk_r = rk_rate / 12
    bk_r = bk_rate / 12
    rk_n = rk_term * 12
    bk_n = bk_term * 12

    for m in months:
        if rk_r > 0:
            rk_bal = rk_principal * ((1 + rk_r)**rk_n - (1 + rk_r)**m) / ((1 + rk_r)**rk_n - 1)
        else:
            rk_bal = max(0, rk_principal * (1 - m / rk_n))
        rk_balance.append(max(0, rk_bal))

    for m in months:
        if m >= bk_n:
            bk_bal = 0.0
        else:
            if bk_r > 0:
                bk_bal = bk_principal * ((1 + bk_r)**bk_n - (1 + bk_r)**m) / ((1 + bk_r)**bk_n - 1)
            else:
                bk_bal = max(0, bk_principal * (1 - m / bk_n))
        bk_balance.append(max(0, bk_bal))

    df_amort = pd.DataFrame({
        "Year": months / 12,
        "Realkreditlån": np.array(rk_balance) / 1_000,
        "Bank Top-Loan": np.array(bk_balance) / 1_000,
    })
    fig_amort = go.Figure()
    fig_amort.add_trace(go.Scatter(x=df_amort["Year"], y=df_amort["Realkreditlån"],
                                   fill="tozeroy", name="Realkreditlån", line_color="#2563eb"))
    fig_amort.add_trace(go.Scatter(x=df_amort["Year"], y=df_amort["Bank Top-Loan"],
                                   fill="tozeroy", name="Bank Top-Loan", line_color="#f59e0b"))
    fig_amort.update_layout(
        xaxis_title="Years", yaxis_title="Balance (DKK '000)",
        height=300, margin=dict(t=20, b=40, l=40, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_amort, use_container_width=True)

    # What can I get?
    st.markdown("---")
    st.markdown("#### 🏘 What Can You Afford in Each Area?")
    rows = []
    for area, d in MARKET_DATA.items():
        if region_filter and d["city"] not in region_filter:
            continue
        sqm = mp / d["sqm_price"]
        affordable = sqm >= 40
        rows.append({
            "Area": area,
            "City": d["city"],
            "Your m²": round(sqm, 0),
            "Price/m²": fmt_dkk(d["sqm_price"]),
            "Avg listing size": f"{d['avg_size']} m²",
            "Status": "✅ Feasible" if sqm >= d["avg_size"] * 0.8 else ("⚠️ Small unit" if affordable else "❌ Very tight"),
        })
    if rows:
        df_areas = pd.DataFrame(rows)
        st.dataframe(df_areas.sort_values("Your m²", ascending=False), use_container_width=True, hide_index=True)


# ═════════════════════════════════════════════════════════════
# TAB 2 — LOAN CALCULATOR
# ═════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<p class="section-title">Loan Product Details & Comparison</p>', unsafe_allow_html=True)

    # Interactive loan calculator
    col_a, col_b = st.columns([1, 1])
    with col_a:
        property_price_input = st.number_input(
            "Property price (DKK)",
            min_value=500_000, max_value=20_000_000,
            value=int(min(mp, 3_000_000)), step=50_000,
        )
        own_pct = st.slider("Down payment (%)", 5, 40, 10, step=1)

    with col_b:
        own_funds_input   = property_price_input * own_pct / 100
        remaining         = property_price_input - own_funds_input
        rk_pct_slider     = st.slider("Realkreditlån share (%)", 60, 80, 80, step=5,
                                       help="Typically 80%; lower if you put in more equity")
        rk_amount_input   = property_price_input * rk_pct_slider / 100
        bk_amount_input   = max(0, remaining - rk_amount_input)

    st.markdown("---")

    # Comparison table of all products
    st.markdown("#### All Available Loan Products")
    product_rows = []
    for name, p in LOAN_PRODUCTS.items():
        if p["type"] == "realkredit":
            principal = rk_amount_input
        else:
            principal = bk_amount_input
        mp_val = monthly_payment(principal, p["annual_rate"], p["term_years"])
        ti_val = total_interest(principal, p["annual_rate"], p["term_years"])
        product_rows.append({
            "Product": name,
            "Provider": p["provider"],
            "Type": "Realkreditlån" if p["type"] == "realkredit" else "Bank Loan",
            "Rate": f"{p['annual_rate']*100:.2f}%",
            "Term": f"{p['term_years']}y",
            "Monthly Payment": fmt_dkk(mp_val),
            "Total Interest": fmt_dkk(ti_val),
            "Description": p["description"],
        })

    df_products = pd.DataFrame(product_rows)
    st.dataframe(df_products.drop("Description", axis=1), use_container_width=True, hide_index=True)

    # Visual comparison
    st.markdown("---")
    st.markdown("#### Monthly Payment Comparison")
    fig_comp = make_subplots(rows=1, cols=2, subplot_titles=["Realkreditlån", "Bank Top-Loans"])

    rk_rows = [r for r in product_rows if r["Type"] == "Realkreditlån"]
    bk_rows = [r for r in product_rows if r["Type"] == "Bank Loan"]

    def extract_monthly(r):
        return float(r["Monthly Payment"].replace("kr. ", "").replace(",", ""))

    fig_comp.add_trace(go.Bar(
        x=[r["Product"].split(" ")[0] + " " + r["Product"].split(" ")[1] for r in rk_rows],
        y=[extract_monthly(r) for r in rk_rows],
        marker_color="#2563eb", name="Realkredit",
        text=[r["Monthly Payment"] for r in rk_rows], textposition="outside",
    ), row=1, col=1)

    fig_comp.add_trace(go.Bar(
        x=[r["Provider"] for r in bk_rows],
        y=[extract_monthly(r) for r in bk_rows],
        marker_color="#f59e0b", name="Bank Loan",
        text=[r["Monthly Payment"] for r in bk_rows], textposition="outside",
    ), row=1, col=2)

    fig_comp.update_layout(
        height=350, showlegend=False, margin=dict(t=40, b=40),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    # Sensitivity analysis
    st.markdown("---")
    st.markdown("#### 📊 Rate Sensitivity — Monthly Payment vs Interest Rate")
    rates_range = np.arange(0.01, 0.09, 0.005)
    fig_sens = go.Figure()
    for years, color in [(20, "#2563eb"), (25, "#7c3aed"), (30, "#f59e0b")]:
        fig_sens.add_trace(go.Scatter(
            x=rates_range * 100,
            y=[monthly_payment(rk_amount_input, r, years) for r in rates_range],
            name=f"{years}yr term", line=dict(color=color, width=2.5),
        ))
    fig_sens.add_vline(x=rk_rate * 100, line_dash="dot", line_color="#dc2626",
                        annotation_text=f"Current: {rk_rate*100:.2f}%")
    fig_sens.update_layout(
        xaxis_title="Annual Interest Rate (%)", yaxis_title="Monthly Payment (DKK)",
        height=340, margin=dict(t=20, b=40),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_sens, use_container_width=True)


# ═════════════════════════════════════════════════════════════
# TAB 3 — MARKET OVERVIEW
# ═════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<p class="section-title">Danish Apartment Market Overview</p>', unsafe_allow_html=True)
    st.caption(
        "📊 Prices are representative Q1 2025 figures based on published Boligsiden.dk / Statistics Denmark data. "
        "Individual listings vary; always verify current prices on boligsiden.dk or home.dk."
    )

    # Filter by region
    df_market = pd.DataFrame([
        {"Area": area, **d, "avg_price": d["sqm_price"] * d["avg_size"]}
        for area, d in MARKET_DATA.items()
    ])
    if region_filter:
        df_market = df_market[df_market["city"].isin(region_filter)]

    # Treemap of prices
    fig_tree = px.treemap(
        df_market,
        path=["city", "Area"],
        values="avg_price",
        color="sqm_price",
        color_continuous_scale="Blues",
        labels={"sqm_price": "DKK/m²", "avg_price": "Avg. Listing Price"},
        title="Average Apartment Price by Area (DKK)",
    )
    fig_tree.update_traces(
        textinfo="label+value",
        texttemplate="%{label}<br>kr. %{value:,.0f}",
    )
    fig_tree.update_layout(height=420, margin=dict(t=50, b=10))
    st.plotly_chart(fig_tree, use_container_width=True)

    # Scatter: price/m² vs avg size
    col1, col2 = st.columns(2)
    with col1:
        fig_scatter = px.scatter(
            df_market,
            x="avg_size", y="sqm_price",
            color="city",
            size="avg_price",
            hover_name="Area",
            labels={"sqm_size": "Avg Size (m²)", "sqm_price": "Price per m² (DKK)"},
            title="Price/m² vs Average Apartment Size",
        )
        fig_scatter.update_layout(height=350, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with col2:
        # Bar — what your budget gets you in m²
        df_market["your_sqm"] = mp / df_market["sqm_price"]
        fig_sqm = px.bar(
            df_market.sort_values("your_sqm", ascending=True),
            x="your_sqm", y="Area",
            orientation="h",
            color="city",
            title=f"m² You Can Buy for {fmt_dkk(mp)}",
            labels={"your_sqm": "m²"},
        )
        fig_sqm.add_vline(x=50, line_dash="dot", annotation_text="50m² min")
        fig_sqm.update_layout(height=420, showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_sqm, use_container_width=True)

    # Data table
    df_display = df_market[["Area", "city", "sqm_price", "avg_size", "avg_price"]].copy()
    df_display.columns = ["Area", "City", "Price/m² (DKK)", "Avg Size (m²)", "Avg List Price (DKK)"]
    df_display["Avg List Price (DKK)"] = df_display["Avg List Price (DKK)"].apply(lambda x: f"kr. {x:,.0f}")
    df_display["Price/m² (DKK)"] = df_display["Price/m² (DKK)"].apply(lambda x: f"kr. {x:,.0f}")
    st.dataframe(df_display.sort_values("Price/m² (DKK)", ascending=False), use_container_width=True, hide_index=True)


# ═════════════════════════════════════════════════════════════
# TAB 4 — DANISH LENDING RULES
# ═════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<p class="section-title">Danish Mortgage & Lending Guidelines</p>', unsafe_allow_html=True)
    st.markdown(
        "These rules come from **Finanstilsynet** (the Danish FSA), "
        "**Nationalbanken**, and industry guidelines from **Realkreditrådet**. "
        "All major lenders in Denmark are required to follow them."
    )

    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### 🔑 Core Rules")
        rules = [
            ("Gældfaktor ≤ 3.5×", "Your total debt (all loans) may not exceed 3.5× your gross annual income. "
             "Some flexibility to 4× for well-qualified borrowers buying their primary residence, "
             "but most banks stay strict at 3.5×."),
            ("Realkreditlån ≤ 80% LTV", "Mortgage credit (realkredit) is capped at 80% of the property's "
             "assessed value. This is the most cost-effective part of the financing."),
            ("Minimum 5% own funds", "You must contribute at least 5% of the purchase price from your own "
             "savings — these cannot be borrowed. The money must be documentably yours for ≥ 3 months."),
            ("DSTI ≤ 40%", "Debt Service to Income: the sum of all monthly loan payments cannot exceed 40% "
             "of your gross monthly income. Some banks use 35% as a stricter internal guideline."),
            ("Bank top-loan: ≤ 15–20%", "The bank loan (above the 80% mortgage) typically covers up to "
             "15%, bringing total financing to 95%. Higher gearing requires exceptional circumstances."),
            ("Stress test at +3%", "Banks stress-test your ability to service the loan if rates rise "
             "by 3 percentage points. You must pass this even for fixed-rate loans."),
        ]
        for title, desc in rules:
            st.markdown(f"""<div class="rule-card"><h4>📌 {title}</h4><p>{desc}</p></div>""",
                        unsafe_allow_html=True)

    with col_r:
        st.markdown("#### ⚠️ Special Considerations")
        warnings = [
            ("Self-employed / Variable income",
             "Banks typically use a 3-year average. If your income varies widely, expect them to take "
             "the most conservative view. Bring 3 years of tax returns (årsopgørelse) and accounts."),
            ("Interest-only periods (afdragsfrihed)",
             "Allowed for up to 10 years on realkreditlån. However, regulators require stricter DSTI "
             "checks, and you must have LTV ≤ 75% to qualify at most providers."),
            ("Variable-rate loans (FlexLån / F1-F5)",
             "Cheap entry rate but monthly payments can rise significantly at reset. FSA requires "
             "banks to document that borrowers understand and can absorb rate increases."),
            ("Boligydelse / boligsikring",
             "Housing benefit from the municipality can improve your DSTI calculation, "
             "but lenders treat it as a supplementary — not primary — income source."),
            ("Housing cooperative (andelsbolig)",
             "Different rules apply: no realkredit, bank loan only. LTV typically max 70%, "
             "and the value is tied to the association's valuation — not a free market price."),
        ]
        for title, desc in warnings:
            st.markdown(f"""<div class="warn-card"><h4>⚠️ {title}</h4><p>{desc}</p></div>""",
                        unsafe_allow_html=True)

        st.markdown("#### ✅ Your Status")
        checks = [
            (result["debt_factor"] <= 3.5, f"Debt factor: {result['debt_factor']:.2f}× (max 3.5×)"),
            (result["dsti_pct"] <= 40,      f"DSTI: {result['dsti_pct']:.1f}% (max 40%)"),
            (savings >= result["own_funds_needed"],
             f"Own funds: {fmt_dkk(savings)} (need {fmt_dkk(result['own_funds_needed'])})"),
        ]
        for ok, label in checks:
            card_class = "ok-card" if ok else "warn-card"
            icon = "✅" if ok else "❌"
            st.markdown(f"""<div class="{card_class}"><p>{icon} {label}</p></div>""",
                        unsafe_allow_html=True)

    # Visual: gearing slider context
    st.markdown("---")
    st.markdown("#### 📊 Debt Factor in Context")
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=result["debt_factor"],
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Gældfaktor (Debt Factor)"},
        gauge={
            "axis": {"range": [0, 5], "tickwidth": 1},
            "bar": {"color": "#2563eb"},
            "steps": [
                {"range": [0, 3.5], "color": "#d1fae5"},
                {"range": [3.5, 4.0], "color": "#fef3c7"},
                {"range": [4.0, 5.0], "color": "#fee2e2"},
            ],
            "threshold": {"line": {"color": "red", "width": 3}, "thickness": 0.8, "value": 3.5},
        },
    ))
    fig_gauge.update_layout(height=280, margin=dict(t=40, b=20), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_gauge, use_container_width=True)


# ═════════════════════════════════════════════════════════════
# TAB 5 — TIPS & ADVICE
# ═════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<p class="section-title">Tips, Negotiation & Foreign Nationals</p>', unsafe_allow_html=True)

    col_t1, col_t2 = st.columns(2)

    with col_t1:
        st.markdown("### 🤝 Negotiating Your Loan")
        negotiate_tips = [
            ("Get competing offers — always",
             "Visit at least 3 banks and 2 realkredit providers. Danish banks routinely lower their "
             "bidding price (bidragssats — the credit fee on top of the bond rate) by 0.1–0.3% when "
             "they know you're comparing. That's tens of thousands of kroner over 30 years."),
            ("Understand the bidragssats",
             "The visible interest rate is not your total cost. The bidragssats (credit fee) is "
             "additional and varies by lender and LTV. Nykredit, for example, charges lower bidragssats "
             "for LTV ≤ 60%. Ask every lender to show you ÅOP (Annualized Percentage Rate) — this "
             "is the apples-to-apples number."),
            ("Bring a rådgiver (financial advisor)",
             "An independent mortgage advisor (e.g., through Mybanker.dk or Lendino) negotiates on your "
             "behalf and has access to wholesale rates. Typically costs kr. 5,000–15,000 but often saves "
             "far more. Well worth it for purchases above kr. 2M."),
            ("Leverage your bankpakke",
             "Danish banks offer bundled packages. Being a 'total customer' (home insurance, pension, "
             "account, salary account) at one bank can unlock a 0.1–0.5% better bidragssats. "
             "Explicitly ask: 'What do I get if I move my pension here?'"),
            ("Timing: lock fixed rates when curves invert",
             "When the yield curve is flat or inverted, fixed-rate costs are very competitive vs. "
             "adjustable. Check Nationalbanken's daily yield curve before choosing loan type."),
            ("Negotiate the bank top-loan separately",
             "The top-loan (the 15% bank portion) has much higher margin for the bank. Don't accept "
             "the first offer. Ask specifically about 'nedsættelse af rente på topfinansieringen' and "
             "reference the competitor rate you were quoted."),
        ]
        for i, (title, desc) in enumerate(negotiate_tips, 1):
            st.markdown(f"""<div class="tip-card">
              <span class="tip-num">{i}</span><h4>{title}</h4>
              <p>{desc}</p>
            </div>""", unsafe_allow_html=True)

    with col_t2:
        st.markdown("### 🌍 Guide for Foreign Nationals")
        foreign_tips = [
            ("EU citizens: close to equal treatment",
             "If you have a CPR number (folkeregisteradresse) and have worked in Denmark for ≥ 2 years, "
             "you are treated largely like a Danish citizen by most lenders. Bring your årsopgørelse "
             "(annual tax assessment), lønsedler (pay slips), and employment contract."),
            ("Non-EU citizens: extra documentation",
             "You'll need a valid residence permit with right to work (opholdstilladelse), 2+ years "
             "of Danish tax history, and ideally a permanent contract. Temporary permits or student visas "
             "typically disqualify you from realkredit — banks see you as a flight risk."),
            ("The Nationalbanken rule",
             "By Danish law (Ejendomsavancebeskatningsloven + boligreguleringsloven), non-EU citizens "
             "must have permanent residence for 5+ years to buy property freely. There are exceptions "
             "(spouse of Dane, children, etc.). Verify your status before starting the process."),
            ("CPR number is essential",
             "You cannot open a NemKonto (mandatory bank account), sign a purchase agreement, or "
             "register property without a CPR number. Apply via your local commune (borgerservice). "
             "Processing can take 4–6 weeks — do this before apartment hunting."),
            ("Find an English-speaking bank",
             "Nordea, Danske Bank, and Handelsbanken all have English-language services for expats. "
             "Nykredit has an international desk. Avoid local savings banks (lokale andelskasser) "
             "unless you speak Danish — documentation processes are entirely in Danish."),
            ("Credit history: start early",
             "Denmark uses RKI (Ribers Kredit Information) for blacklisting bad debtors. As a new "
             "resident you have no Danish credit history — neither good nor bad. Take a small Danish "
             "credit card or loan 1–2 years before your purchase to build a file."),
            ("Get a buyer's agent (køberrådgiver)",
             "As a foreigner, having a køberrådgiver is highly recommended. They review the "
             "ejerskifteforsikring (title insurance), check for legal encumbrances in tinglysning.dk "
             "(the property register), and translate all key documents. Cost: kr. 10,000–25,000."),
        ]
        for i, (title, desc) in enumerate(foreign_tips, 1):
            st.markdown(f"""<div class="tip-card">
              <span class="tip-num">{i}</span><h4>{title}</h4>
              <p>{desc}</p>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📚 Key Resources")
    resources = {
        "🔗 Boligsiden.dk": "https://www.boligsiden.dk — Denmark's largest property listing portal",
        "🔗 Tinglysning.dk": "https://www.tinglysning.dk — Official property register (charges, ownership, easements)",
        "🔗 Nationalbanken yield curve": "https://www.nationalbanken.dk — Use for current bond rates",
        "🔗 Finanstilsynet guidelines": "https://www.finanstilsynet.dk — Official FSA lending rules",
        "🔗 Mybanker.dk": "https://www.mybanker.dk — Compare and negotiate bank offers",
        "🔗 Lendino.dk": "https://www.lendino.dk — Independent mortgage broker",
        "🔗 SKAT Ejendomsvurdering": "https://www.vurderingsportalen.dk — Official property valuation (used by banks)",
        "🔗 Home.dk": "https://home.dk — Alternative to Boligsiden for listings",
    }
    cols = st.columns(2)
    for i, (name, desc) in enumerate(resources.items()):
        with cols[i % 2]:
            st.markdown(f"**{name}**  \n{desc}")

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<small>⚠️ **Disclaimer:** This tool is for informational purposes only and does not constitute "
    "financial advice. Interest rates and lending rules change frequently. Always consult a licensed "
    "Danish mortgage advisor (realkreditrådgiver) and an attorney before purchasing property.</small>",
    unsafe_allow_html=True,
)