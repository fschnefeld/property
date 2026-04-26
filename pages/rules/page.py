import plotly.graph_objects as go
import streamlit as st

from helpers.calc import fmt_dkk


def render(inputs: dict) -> None:
    result  = inputs["budget_result"]
    savings = inputs["savings"]

    st.markdown('<p class="section-title">Danish Mortgage & Lending Guidelines</p>', unsafe_allow_html=True)
    st.markdown(
        "Rules from **Finanstilsynet** (Danish FSA), **Nationalbanken**, and "
        "**Realkreditrådet**. All major lenders are required to follow them."
    )

    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("#### Core Rules")
        core_rules = [
            ("Gældfaktor ≤ 3.5×",
             "Total debt (all loans) may not exceed 3.5× gross annual income. "
             "Some flexibility to 4× for well-qualified primary-residence buyers, "
             "but most banks hold firm at 3.5×."),
            ("Realkreditlån ≤ 80% LTV",
             "Mortgage credit (realkredit) is capped at 80% of the assessed property value. "
             "This is the lowest-cost part of your financing."),
            ("Minimum 5% own funds",
             "You must contribute at least 5% of the purchase price from documented savings — "
             "these cannot be borrowed and must be verifiably yours for ≥ 3 months."),
            ("DSTI ≤ 40%",
             "Debt Service to Income: all monthly loan payments combined cannot exceed 40% "
             "of gross monthly income. Some banks use 35% as a stricter internal threshold."),
            ("Bank top-loan ≤ 15–20%",
             "The bank loan (above the 80% mortgage) typically covers up to 15%, "
             "bringing total financing to 95%. Higher gearing requires exceptional circumstances."),
            ("Stress test at +3%",
             "Banks test your ability to service the loan if rates rise by 3 percentage points. "
             "You must pass even for fixed-rate loans."),
        ]
        for title, desc in core_rules:
            st.markdown(
                f'<div class="rule-card"><h4>📌 {title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

    with col_r:
        st.markdown("#### Special Considerations")
        warnings = [
            ("Self-employed / Variable income",
             "Banks use a 3-year average of your income. Bring 3 years of tax returns "
             "(årsopgørelse) and business accounts. Expect conservative treatment of variable bonuses."),
            ("Interest-only periods (afdragsfrihed)",
             "Allowed up to 10 years on realkreditlån, but regulators require stricter DSTI "
             "checks. You must have LTV ≤ 75% to qualify at most providers."),
            ("Variable-rate loans (FlexLån / F1–F5)",
             "Low entry rate but payments can rise sharply at reset. FSA requires lenders to "
             "document that borrowers understand and can absorb rate increases."),
            ("Boligydelse / boligsikring",
             "Housing benefit from the municipality improves your DSTI calculation, "
             "but lenders treat it as supplementary — not primary — income."),
            ("Housing cooperative (andelsbolig)",
             "Different rules apply: no realkredit, bank loan only. LTV typically max 70%, "
             "value tied to the association's valuation — not free-market price."),
        ]
        for title, desc in warnings:
            st.markdown(
                f'<div class="warn-card"><h4>⚠️ {title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

        st.markdown("#### Your Status")
        checks = [
            (result["debt_factor"] <= 3.5,
             f"Debt factor: {result['debt_factor']:.2f}× (max 3.5×)"),
            (result["dsti_pct"] <= 40,
             f"DSTI: {result['dsti_pct']:.1f}% (max 40%)"),
            (savings >= result["own_funds_needed"],
             f"Own funds: {fmt_dkk(savings)} (need {fmt_dkk(result['own_funds_needed'])})"),
        ]
        for ok, label in checks:
            cls  = "ok-card" if ok else "warn-card"
            icon = "✅" if ok else "❌"
            st.markdown(f'<div class="{cls}"><p>{icon} {label}</p></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### Debt Factor in Context")
    fig = go.Figure(go.Indicator(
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
    fig.update_layout(height=280, margin=dict(t=40, b=20), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
