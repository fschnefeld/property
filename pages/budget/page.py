import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.constants import LOAN_PRODUCTS, MARKET_DATA
from helpers.calc import fmt_dkk, monthly_payment


def _sample_listings(max_price: float, region_filter: list[str]) -> list[dict]:
    """Generate representative sample listings from market data."""
    listings = []
    size_variants = [("Studio/1-bed", 0.65), ("2-bed", 0.90), ("3-bed", 1.15), ("4-bed+", 1.40)]
    sqm_mult      = [0.97, 1.00, 1.02, 1.05]
    for area, d in MARKET_DATA.items():
        if region_filter and d["city"] not in region_filter:
            continue
        for (desc, sf), pm in zip(size_variants, sqm_mult):
            size  = round(d["avg_size"] * sf)
            price = round(d["sqm_price"] * pm * size / 1000) * 1000
            listings.append({
                "Area":    area,
                "City":    d["city"],
                "Type":    desc,
                "Size m²": size,
                "Price":   price,
                "Price/m²": round(price / size),
                "Affordable": "✅" if price <= max_price else "❌",
            })
    return listings


def render(inputs: dict) -> None:
    result      = inputs["budget_result"]
    mp          = result["max_price"]
    max_gearing = inputs.get("max_gearing", 3.5)
    rk_product  = inputs["rk_product"]
    bk_product  = inputs["bk_product"]
    rk_rate     = inputs["rk_rate"]
    bk_rate     = inputs["bk_rate"]
    savings     = inputs["savings"]
    region_filter = inputs["region_filter"]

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
        color = "#dc2626" if result["debt_factor"] > max_gearing else "#16a34a"
        st.markdown(f"""<div class="metric-card">
          <div class="label">Debt Factor</div>
          <div class="value" style="color:{color}">{result['debt_factor']:.2f}×</div>
          <div class="sub">Max allowed: {max_gearing:.1f}×</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### Financing Breakdown")
        fig_pie = go.Figure(go.Pie(
            labels=["Savings", "Realkreditlån (80%)", "Bank Top-Loan (15%)"],
            values=[result["own_funds_needed"], result["realkredit_amount"], result["bank_loan_amount"]],
            marker=dict(colors=["#16a34a", "#2563eb", "#f59e0b"]),
            textinfo="label+percent", hole=0.45, textfont_size=13,
        ))
        fig_pie.update_layout(
            height=320, margin=dict(t=20, b=20, l=20, r=20),
            showlegend=False, paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with right:
        st.markdown("#### Rule Ceilings")
        rules = {
            "Savings (5%)":          result["max_price_by_savings"],
            "DSTI (40%)":            result["max_price_by_dsti"],
            f"Gearing ({max_gearing:.1f}×)": result["max_price_by_gearing"],
        }
        fig_bar = go.Figure(go.Bar(
            x=list(rules.keys()),
            y=[v / 1_000_000 for v in rules.values()],
            marker_color=["#16a34a" if v == mp else "#93c5fd" for v in rules.values()],
            text=[f"{v/1e6:.2f}M" for v in rules.values()],
            textposition="outside",
        ))
        fig_bar.update_layout(
            yaxis_title="Max Price (M DKK)", height=280,
            margin=dict(t=30, b=10, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        st.caption("Green bar = binding constraint (limits you most)")

    # ── Matching listings ─────────────────────────────────────
    st.markdown("---")
    st.markdown("#### Matching Sample Listings")
    st.caption(
        "Representative listings generated from Q1 2026 market averages. "
        "Check boligsiden.dk for real listings."
    )
    listings = _sample_listings(mp, region_filter)
    affordable = [l for l in listings if l["Price"] <= mp]
    over_budget = [l for l in listings if l["Price"] > mp]

    show_over = st.checkbox("Also show over-budget listings", value=False)
    display = listings if show_over else affordable

    if display:
        df_l = pd.DataFrame(display)
        df_l["Price"] = df_l["Price"].apply(fmt_dkk)
        df_l["Price/m²"] = df_l["Price/m²"].apply(fmt_dkk)
        st.dataframe(df_l, use_container_width=True, hide_index=True)
        if not show_over:
            st.caption(f"{len(affordable)} affordable listings shown. {len(over_budget)} over budget hidden.")
    else:
        st.info("No affordable listings found in selected cities. Try increasing your budget or expanding city selection.")

    # ── Amortization ──────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### Outstanding Debt Over Time")
    rk_term = LOAN_PRODUCTS[rk_product]["term_years"]
    bk_term = LOAN_PRODUCTS[bk_product]["term_years"]
    months  = np.arange(0, rk_term * 12 + 1)
    rk_principal = result["realkredit_amount"]
    bk_principal = result["bank_loan_amount"]
    rk_r, rk_n = rk_rate / 12, rk_term * 12
    bk_r, bk_n = bk_rate / 12, bk_term * 12

    def balance(principal, r, n, m):
        if m >= n:
            return 0.0
        if r > 0:
            return principal * ((1 + r) ** n - (1 + r) ** m) / ((1 + r) ** n - 1)
        return max(0, principal * (1 - m / n))

    df_amort = pd.DataFrame({
        "Year":          months / 12,
        "Realkreditlån": [balance(rk_principal, rk_r, rk_n, m) / 1_000 for m in months],
        "Bank Top-Loan": [balance(bk_principal, bk_r, bk_n, m) / 1_000 for m in months],
    })
    fig_amort = go.Figure()
    fig_amort.add_trace(go.Scatter(
        x=df_amort["Year"], y=df_amort["Realkreditlån"],
        fill="tozeroy", name="Realkreditlån", line_color="#2563eb",
    ))
    fig_amort.add_trace(go.Scatter(
        x=df_amort["Year"], y=df_amort["Bank Top-Loan"],
        fill="tozeroy", name="Bank Top-Loan", line_color="#f59e0b",
    ))
    fig_amort.update_layout(
        xaxis_title="Years", yaxis_title="Balance (DKK '000)",
        height=300, margin=dict(t=20, b=40, l=40, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_amort, use_container_width=True)

    st.markdown("---")
    st.markdown("#### What Can You Afford in Each Area?")
    rows = []
    for area, d in MARKET_DATA.items():
        if region_filter and d["city"] not in region_filter:
            continue
        sqm = mp / d["sqm_price"]
        rows.append({
            "Area": area, "City": d["city"],
            "Your m²": round(sqm, 0),
            "Price/m²": fmt_dkk(d["sqm_price"]),
            "Avg listing size": f"{d['avg_size']} m²",
            "Status": (
                "Feasible" if sqm >= d["avg_size"] * 0.8
                else ("Small unit" if sqm >= 40 else "Very tight")
            ),
        })
    if rows:
        st.dataframe(
            pd.DataFrame(rows).sort_values("Your m²", ascending=False),
            use_container_width=True, hide_index=True,
        )
