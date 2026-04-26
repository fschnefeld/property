import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.constants import MARKET_DATA
from data.db import delete_assessment, load_assessments, save_assessment
from helpers.calc import fmt_dkk, monthly_payment, total_interest


def render(inputs: dict) -> None:
    db        = inputs["db"]
    rk_rate   = inputs["rk_rate"]
    bk_rate   = inputs["bk_rate"]
    max_price = inputs["budget_result"]["max_price"]

    st.markdown('<p class="section-title">Assess a Property</p>', unsafe_allow_html=True)
    st.markdown(
        "Enter a specific listing to see how it compares to the market, "
        "what it will cost over the loan term, and whether it fits your budget."
    )

    with st.form("assess_form"):
        c1, c2 = st.columns(2)
        with c1:
            label        = st.text_input("Label / address", placeholder="e.g. Nørrebrogade 42, 3rd fl.")
            asking_price = st.number_input("Asking price (DKK)", min_value=500_000,
                                           max_value=50_000_000, value=3_000_000, step=50_000)
            size_sqm     = st.number_input("Size (m²)", min_value=20.0,
                                            max_value=500.0, value=80.0, step=1.0)
        with c2:
            neighborhood = st.selectbox("Neighborhood", list(MARKET_DATA.keys()))
            notes        = st.text_area("Notes (optional)",
                                        placeholder="Condition, seller motivation, renovation needed…",
                                        height=108)
        submitted = st.form_submit_button("Assess →", use_container_width=True)

    if submitted:
        st.session_state["last_assessment"] = {
            "label": label, "asking_price": asking_price, "size_sqm": size_sqm,
            "neighborhood": neighborhood, "notes": notes,
        }

    if "last_assessment" in st.session_state:
        a = st.session_state["last_assessment"]
        _show_result(a, max_price, rk_rate, bk_rate)

        save_col, _ = st.columns([1, 4])
        with save_col:
            if st.button("💾 Save to history", use_container_width=True):
                save_assessment(db, a["label"], a["asking_price"], a["size_sqm"],
                                a["neighborhood"], a["notes"])
                st.success("Saved to history.")

    st.markdown("---")
    _show_history(db)


def _show_result(a: dict, max_price: float, rk_rate: float, bk_rate: float) -> None:
    price  = a["asking_price"]
    size   = a["size_sqm"]
    nb     = a["neighborhood"]
    market = MARKET_DATA.get(nb, {})

    market_sqm = market.get("sqm_price", 0)
    paid_sqm   = price / size if size > 0 else 0
    premium    = (paid_sqm / market_sqm - 1) * 100 if market_sqm > 0 else 0

    rk_amt  = price * 0.80
    bk_amt  = price * 0.15
    m_rk    = monthly_payment(rk_amt, rk_rate, 30)
    m_bk    = monthly_payment(bk_amt, bk_rate, 20)
    m_total = m_rk + m_bk
    int_rk  = total_interest(rk_amt, rk_rate, 30)
    int_bk  = total_interest(bk_amt, bk_rate, 20)
    total_cost = price + int_rk + int_bk

    st.markdown("#### Assessment Results")
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        ok = price <= max_price
        color = "#16a34a" if ok else "#dc2626"
        label = "Within budget" if ok else "Over budget"
        st.markdown(f"""<div class="metric-card">
          <div class="label">Budget Status</div>
          <div class="value" style="color:{color}">{label}</div>
          <div class="sub">Your max: {fmt_dkk(max_price)}</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        prem_color = "#dc2626" if premium > 5 else ("#16a34a" if premium < -2 else "#0f2740")
        prem_label = f"+{premium:.1f}%" if premium >= 0 else f"{premium:.1f}%"
        st.markdown(f"""<div class="metric-card">
          <div class="label">vs. Area Avg (m²)</div>
          <div class="value" style="color:{prem_color}">{prem_label}</div>
          <div class="sub">{fmt_dkk(paid_sqm)}/m² | avg {fmt_dkk(market_sqm)}/m²</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Monthly Payment</div>
          <div class="value">{fmt_dkk(m_total)}</div>
          <div class="sub">RK {fmt_dkk(m_rk)} + Bank {fmt_dkk(m_bk)}</div>
        </div>""", unsafe_allow_html=True)

    with c4:
        st.markdown(f"""<div class="metric-card">
          <div class="label">Total Cost (30 yr)</div>
          <div class="value">{fmt_dkk(total_cost)}</div>
          <div class="sub">Incl. {fmt_dkk(int_rk + int_bk)} interest</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    sqm_df = pd.DataFrame([
        {"Area": area, "Price/m²": d["sqm_price"]}
        for area, d in MARKET_DATA.items()
    ]).sort_values("Price/m²")

    colors = ["#dc2626" if area == nb else "#93c5fd" for area in sqm_df["Area"]]
    fig = go.Figure(go.Bar(
        x=sqm_df["Area"], y=sqm_df["Price/m²"],
        marker_color=colors,
        text=[fmt_dkk(p) for p in sqm_df["Price/m²"]],
        textposition="outside",
    ))
    fig.add_hline(
        y=paid_sqm, line_dash="dot", line_color="#f59e0b",
        annotation_text=f"This property: {fmt_dkk(paid_sqm)}/m²",
    )
    fig.update_layout(
        title=f"Price/m² — {nb} (red) vs all areas",
        xaxis_tickangle=-45, yaxis_title="DKK/m²",
        height=400, margin=dict(t=50, b=130, l=40, r=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#f8fafc",
    )
    st.plotly_chart(fig, use_container_width=True)


def _show_history(db) -> None:
    st.markdown("### Assessment History")
    history = load_assessments(db)
    if not history:
        st.info("No assessments saved yet. Assess a property above and click Save.")
        return

    df = pd.DataFrame(history)
    df["asking_price"] = df["asking_price"].apply(fmt_dkk)
    df["size_sqm"]     = df["size_sqm"].apply(lambda x: f"{x:.0f} m²")
    df["assessed_at"]  = pd.to_datetime(df["assessed_at"]).dt.strftime("%Y-%m-%d %H:%M")
    st.dataframe(
        df[["label", "asking_price", "size_sqm", "neighborhood", "notes", "assessed_at"]],
        use_container_width=True, hide_index=True,
    )

    del_id = st.number_input("Delete assessment by ID", min_value=0, value=0, step=1,
                              label_visibility="collapsed")
    if st.button("Delete selected ID") and del_id > 0:
        delete_assessment(db, int(del_id))
        st.rerun()
