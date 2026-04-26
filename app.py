import streamlit as st

from data.constants import LOAN_PRODUCTS, MARKET_DATA
from data.db import delete_profile, get_db, load_profiles, save_profile
from helpers.calc import calc_max_budget
from theme import inject
import pages.assess.page as assess_page
import pages.budget.page as budget_page
import pages.foreigners.page as foreigners_page
import pages.loans.page as loans_page
import pages.market.page as market_page
import pages.rules.page as rules_page
import pages.tips.page as tips_page

st.set_page_config(
    page_title="Danish Apartment Budget Calculator",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject()

db = get_db()

if "loaded_profile" not in st.session_state:
    st.session_state.loaded_profile = {}

lp = st.session_state.loaded_profile

# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:

    # Load saved profile
    profiles = load_profiles(db)
    if profiles:
        with st.expander("📁 Load Saved Profile"):
            names = [p["name"] for p in profiles]
            sel = st.selectbox("Profile", ["— select —"] + names, key="profile_select")
            btn_load, btn_del = st.columns(2)
            with btn_load:
                if st.button("Load", use_container_width=True) and sel != "— select —":
                    p = next(x for x in profiles if x["name"] == sel)
                    st.session_state.loaded_profile = p
                    st.rerun()
            with btn_del:
                if st.button("Delete", use_container_width=True) and sel != "— select —":
                    p = next(x for x in profiles if x["name"] == sel)
                    delete_profile(db, p["id"])
                    st.session_state.loaded_profile = {}
                    st.rerun()

    st.markdown("## Your Profile")
    st.markdown("---")

    gross_income = st.number_input(
        "Gross annual income (DKK)",
        min_value=100_000, max_value=5_000_000,
        value=int(lp.get("gross_income", 600_000)), step=10_000,
        help="Pre-tax household income.",
    )
    has_coapplicant = st.checkbox(
        "Co-applicant / buying as a couple",
        value=bool(lp.get("has_coapplicant", False)),
    )
    partner_income = 0
    if has_coapplicant:
        partner_income = st.number_input(
            "Partner gross annual income (DKK)",
            min_value=0, max_value=5_000_000,
            value=int(lp.get("partner_income", 500_000)), step=10_000,
        )
        gross_income += partner_income

    savings = st.number_input(
        "Available savings / down payment (DKK)",
        min_value=0, max_value=10_000_000,
        value=int(lp.get("savings", 500_000)), step=10_000,
        help="Cash toward the purchase (minimum 5% of price required).",
    )
    existing_debt = st.number_input(
        "Existing debt (DKK, car/student/etc.)",
        min_value=0, max_value=5_000_000,
        value=int(lp.get("existing_debt", 0)), step=10_000,
    )

    st.markdown("---")
    st.markdown("### Loan Selection")

    rk_options = [k for k, v in LOAN_PRODUCTS.items() if v["type"] == "realkredit"]
    bk_options = [k for k, v in LOAN_PRODUCTS.items() if v["type"] == "bank"]
    rk_saved   = lp.get("rk_product", rk_options[0])
    bk_saved   = lp.get("bk_product", bk_options[0])

    rk_product = st.selectbox(
        "Realkreditlån (mortgage)", rk_options,
        index=rk_options.index(rk_saved) if rk_saved in rk_options else 0,
    )
    bk_product = st.selectbox(
        "Bank top-loan", bk_options,
        index=bk_options.index(bk_saved) if bk_saved in bk_options else 0,
    )

    st.markdown("---")
    st.markdown("### Region of Interest")
    saved_regions = [r for r in str(lp.get("region_filter", "")).split(",") if r]
    default_regions = saved_regions if saved_regions else ["Copenhagen", "Aarhus"]
    region_filter = st.multiselect(
        "Cities to explore",
        options=sorted(set(v["city"] for v in MARKET_DATA.values())),
        default=default_regions,
    )

    st.markdown("---")
    st.markdown("### Advanced Settings")
    max_gearing = st.slider(
        "Max gearing factor (×)", 1.0, 5.0,
        float(lp.get("max_gearing", 3.5)), step=0.1,
        help="Finanstilsynet guideline: 3.5×. Some lenders accept up to 4× for low-risk profiles.",
    )

    # Save profile
    st.markdown("---")
    with st.expander("💾 Save Current Profile"):
        profile_name = st.text_input("Profile name", placeholder="e.g. Conservative budget")
        if st.button("Save", use_container_width=True) and profile_name.strip():
            save_profile(db, profile_name.strip(), {
                "gross_income":    gross_income - partner_income,
                "savings":         savings,
                "existing_debt":   existing_debt,
                "has_coapplicant": has_coapplicant,
                "partner_income":  partner_income,
                "rk_product":      rk_product,
                "bk_product":      bk_product,
                "region_filter":   region_filter,
                "max_gearing":     max_gearing,
            })
            st.success("Profile saved!")

# ── Compute budget (shared across tabs) ──────────────────────
rk_rate = LOAN_PRODUCTS[rk_product]["annual_rate"]
bk_rate = LOAN_PRODUCTS[bk_product]["annual_rate"]
budget_result = calc_max_budget(
    gross_income, existing_debt, savings, rk_rate, bk_rate, max_gearing
)

inputs = {
    "gross_income":   gross_income,
    "savings":        savings,
    "existing_debt":  existing_debt,
    "rk_product":     rk_product,
    "bk_product":     bk_product,
    "rk_rate":        rk_rate,
    "bk_rate":        bk_rate,
    "region_filter":  region_filter,
    "budget_result":  budget_result,
    "max_gearing":    max_gearing,
    "db":             db,
}

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🇩🇰 Danish Apartment Budget Planner</h1>
  <p>Calculate what you can afford, compare neighbourhoods, explore loan products, and learn how
  to navigate the Danish market — including as a foreign national.</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "💰 Your Budget",
    "🏦 Loan Calculator",
    "🗺 Market Overview",
    "📋 Lending Rules",
    "🌍 Foreign Nationals",
    "💡 Tips & Negotiation",
    "🏷 Assess Property",
])

with tab1:
    budget_page.render(inputs)
with tab2:
    loans_page.render(inputs)
with tab3:
    market_page.render(inputs)
with tab4:
    rules_page.render(inputs)
with tab5:
    foreigners_page.render(inputs)
with tab6:
    tips_page.render(inputs)
with tab7:
    assess_page.render(inputs)
