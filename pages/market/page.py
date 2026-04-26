import pandas as pd
import plotly.express as px
import streamlit as st

from data.constants import MARKET_DATA
from helpers.calc import fmt_dkk


def render(inputs: dict) -> None:
    mp            = inputs["budget_result"]["max_price"]
    region_filter = inputs["region_filter"]

    st.markdown('<p class="section-title">Danish Apartment Market Overview</p>', unsafe_allow_html=True)
    st.caption(
        "Prices are Q1 2026 estimates based on Boligsiden.dk / Statistics Denmark trend data. "
        "Verify current prices at boligsiden.dk or home.dk before making decisions."
    )

    df = pd.DataFrame([
        {"Area": area, **d, "avg_price": d["sqm_price"] * d["avg_size"]}
        for area, d in MARKET_DATA.items()
    ])
    if region_filter:
        df = df[df["city"].isin(region_filter)]

    fig_tree = px.treemap(
        df, path=["city", "Area"], values="avg_price",
        color="sqm_price", color_continuous_scale="Blues",
        labels={"sqm_price": "DKK/m²", "avg_price": "Avg. Listing Price"},
        title="Average Apartment Price by Area (DKK)",
    )
    fig_tree.update_traces(
        textinfo="label+value",
        texttemplate="%{label}<br>kr. %{value:,.0f}",
    )
    fig_tree.update_layout(height=420, margin=dict(t=50, b=10))
    st.plotly_chart(fig_tree, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig_scatter = px.scatter(
            df, x="avg_size", y="sqm_price", color="city",
            size="avg_price", hover_name="Area",
            labels={"avg_size": "Avg Size (m²)", "sqm_price": "Price per m² (DKK)"},
            title="Price/m² vs Average Apartment Size",
        )
        fig_scatter.update_layout(height=350, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with col2:
        df["your_sqm"] = mp / df["sqm_price"]
        fig_sqm = px.bar(
            df.sort_values("your_sqm", ascending=True),
            x="your_sqm", y="Area", orientation="h", color="city",
            title=f"m² You Can Buy for {fmt_dkk(mp)}",
            labels={"your_sqm": "m²"},
        )
        fig_sqm.add_vline(x=50, line_dash="dot", annotation_text="50m² min")
        fig_sqm.update_layout(height=420, showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_sqm, use_container_width=True)

    df_display = df[["Area", "city", "sqm_price", "avg_size", "avg_price"]].copy()
    df_display.columns = ["Area", "City", "Price/m² (DKK)", "Avg Size (m²)", "Avg List Price (DKK)"]
    df_display["Avg List Price (DKK)"] = df_display["Avg List Price (DKK)"].apply(lambda x: f"kr. {x:,.0f}")
    df_display["Price/m² (DKK)"]       = df_display["Price/m² (DKK)"].apply(lambda x: f"kr. {x:,.0f}")
    st.dataframe(
        df_display.sort_values("Price/m² (DKK)", ascending=False),
        use_container_width=True, hide_index=True,
    )
