import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data.constants import LOAN_PRODUCTS
from helpers.calc import afdragsfrit_comparison, fmt_dkk, monthly_payment, total_interest


def render(inputs: dict) -> None:
    rk_rate = inputs["rk_rate"]
    mp      = inputs["budget_result"]["max_price"]

    st.markdown('<p class="section-title">Loan Product Details & Comparison</p>', unsafe_allow_html=True)
    st.caption("Rates are approximate April 2026 indicatives. Always request current quotes from lenders.")

    col_a, col_b = st.columns(2)
    with col_a:
        property_price = st.number_input(
            "Property price (DKK)",
            min_value=500_000, max_value=20_000_000,
            value=int(min(mp, 3_000_000)), step=50_000,
        )
        own_pct = st.slider("Down payment (%)", 5, 40, 10, step=1)
    with col_b:
        remaining = property_price * (1 - own_pct / 100)
        rk_pct    = st.slider("Realkreditlån share (%)", 60, 80, 80, step=5,
                               help="Typically 80%; lower if you put in more equity")
        rk_amount = property_price * rk_pct / 100
        bk_amount = max(0, remaining - rk_amount)
        st.metric("Bank top-loan amount", fmt_dkk(bk_amount))

    st.markdown("---")
    st.markdown("#### All Available Loan Products")
    product_rows = []
    for name, p in LOAN_PRODUCTS.items():
        principal = rk_amount if p["type"] == "realkredit" else bk_amount
        product_rows.append({
            "Product":        name,
            "Provider":       p["provider"],
            "Type":           "Realkreditlån" if p["type"] == "realkredit" else "Bank Loan",
            "Rate":           f"{p['annual_rate']*100:.2f}%",
            "Term":           f"{p['term_years']}y",
            "Monthly":        fmt_dkk(monthly_payment(principal, p["annual_rate"], p["term_years"])),
            "Total Interest": fmt_dkk(total_interest(principal, p["annual_rate"], p["term_years"])),
            "Description":    p["description"],
        })

    df = pd.DataFrame(product_rows)
    st.dataframe(df.drop("Description", axis=1), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### Monthly Payment Comparison")
    rk_rows = [r for r in product_rows if r["Type"] == "Realkreditlån"]
    bk_rows = [r for r in product_rows if r["Type"] == "Bank Loan"]

    def _extract(r):
        return float(r["Monthly"].replace("kr. ", "").replace(",", ""))

    fig = make_subplots(rows=1, cols=2, subplot_titles=["Realkreditlån", "Bank Top-Loans"])
    fig.add_trace(go.Bar(
        x=[r["Product"].rsplit(" ", 2)[0] for r in rk_rows],
        y=[_extract(r) for r in rk_rows],
        marker_color="#2563eb", name="Realkredit",
        text=[r["Monthly"] for r in rk_rows], textposition="outside",
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        x=[r["Provider"] for r in bk_rows],
        y=[_extract(r) for r in bk_rows],
        marker_color="#f59e0b", name="Bank Loan",
        text=[r["Monthly"] for r in bk_rows], textposition="outside",
    ), row=1, col=2)
    fig.update_layout(
        height=350, showlegend=False, margin=dict(t=40, b=40),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Rate Sensitivity — Monthly Payment vs Interest Rate")
    rates_range = np.arange(0.01, 0.09, 0.005)
    fig_sens = go.Figure()
    for years, color in [(20, "#2563eb"), (25, "#7c3aed"), (30, "#f59e0b")]:
        fig_sens.add_trace(go.Scatter(
            x=rates_range * 100,
            y=[monthly_payment(rk_amount, r, years) for r in rates_range],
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

    # ── Afdragsfrit lån ───────────────────────────────────────
    st.markdown("---")
    st.markdown("#### Afdragsfrit Lån — Interest-Only Mortgage")
    with st.expander("What is afdragsfrit lån and when does it make sense?"):
        st.markdown("""
**Afdragsfrit lån** means you pay only interest — no principal — for an initial period (up to 10 years
under Danish law). After the interest-only period ends, the full loan amount amortizes over the
remaining term at a higher monthly payment.

**When it can make sense:**
- You expect the property value to appreciate faster than your effective interest rate
- You plan to sell or refinance before the amortizing phase begins
- You want lower payments now while investing the monthly difference at a higher return

**The hidden cost:** You build no equity during the interest-only period and pay significantly more
total interest. If prices fall, you still owe the full principal.

**Break-even rule of thumb:** If `expected annual appreciation (%) > loan rate (%)`, the price gain
exceeds the extra interest — *in theory*. But this requires prices to actually rise and you to sell.

**Danish rules:** Available for up to 10 years on realkreditlån. Banks typically require LTV < 60%
to grant afdragsfrit terms. Not available on bank top-loans.
        """)

    io_years = st.slider("Interest-only period (years)", 1, 10, 10, step=1,
                          key="io_slider")
    comp = afdragsfrit_comparison(rk_amount, rk_rate, io_years, 30)

    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Monthly (interest-only phase)</div>
          <div class="value">{fmt_dkk(comp['io_monthly'])}</div>
          <div class="sub">vs {fmt_dkk(comp['amort_monthly'])} amortizing</div>
        </div>""", unsafe_allow_html=True)
    with mc2:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Monthly after yr {io_years}</div>
          <div class="value">{fmt_dkk(comp['amort_after_monthly'])}</div>
          <div class="sub">Full principal over {comp['remaining_years']} years</div>
        </div>""", unsafe_allow_html=True)
    with mc3:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Monthly saving now</div>
          <div class="value">{fmt_dkk(comp['monthly_saving_in_io'])}</div>
          <div class="sub">per month during IO phase</div>
        </div>""", unsafe_allow_html=True)
    with mc4:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Extra total interest</div>
          <div class="value" style="color:#dc2626">{fmt_dkk(comp['extra_interest'])}</div>
          <div class="sub">vs straight amortization</div>
        </div>""", unsafe_allow_html=True)

    # Break-even appreciation chart
    st.markdown("<br>", unsafe_allow_html=True)
    appr_rates = np.arange(0, 0.08, 0.005)
    years_total = 30
    price_gains = [property_price * ((1 + r) ** io_years - 1) for r in appr_rates]
    extra_int = comp["extra_interest"]
    net_benefit = [g - extra_int for g in price_gains]

    fig_io = go.Figure()
    fig_io.add_trace(go.Scatter(
        x=appr_rates * 100, y=net_benefit,
        name="Net benefit (gain − extra interest)",
        fill="tozeroy", line_color="#2563eb",
        fillcolor="rgba(37,99,235,0.15)",
    ))
    fig_io.add_hline(y=0, line_dash="dash", line_color="#dc2626",
                     annotation_text="Break-even")
    break_even_rate = (extra_int / property_price + 1) ** (1 / io_years) - 1 if property_price > 0 else 0
    fig_io.add_vline(x=break_even_rate * 100, line_dash="dot", line_color="#f59e0b",
                     annotation_text=f"Min appreciation: {break_even_rate*100:.1f}%/yr")
    fig_io.update_layout(
        title=f"Net benefit of afdragsfrit over {io_years}-year IO period",
        xaxis_title="Annual price appreciation (%)", yaxis_title="DKK",
        height=320, margin=dict(t=50, b=40),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
    )
    st.plotly_chart(fig_io, use_container_width=True)
    st.caption(
        f"If the property appreciates more than {break_even_rate*100:.1f}%/yr over {io_years} years, "
        f"the price gain covers the extra {fmt_dkk(extra_int)} in interest. "
        "This assumes you sell at that point and ignores transaction costs."
    )
