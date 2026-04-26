import streamlit as st

_NEGOTIATE_TIPS = [
    ("Get competing offers — always",
     "Visit at least 3 banks and 2 realkredit providers. Danish banks routinely lower their "
     "bidragssats (credit fee) by 0.1–0.3% when they know you're comparing. "
     "That's tens of thousands of kroner over 30 years."),
    ("Compare ÅOP, not the headline rate",
     "The visible interest rate is not your total cost. The bidragssats adds 0.4–1.5% annually "
     "on top of the bond rate. Always ask every lender to show you ÅOP (annualized percentage rate) "
     "— this is the apples-to-apples number."),
    ("Bring a rådgiver (financial advisor)",
     "An independent mortgage advisor (e.g., via Mybanker.dk or Lendino) negotiates on your "
     "behalf with access to wholesale rates. Typically costs kr. 5,000–15,000 but often saves "
     "far more. Well worth it for purchases above kr. 2M."),
    ("Leverage your bankpakke",
     "Danish banks offer bundled packages. Being a 'total customer' — home insurance, pension, "
     "accounts, salary — at one bank can unlock 0.1–0.5% better bidragssats. "
     "Explicitly ask: 'What do I get if I move my pension here?'"),
    ("Timing: watch the yield curve",
     "When the yield curve is flat or inverted, fixed-rate costs are very competitive vs. "
     "adjustable. Check Nationalbanken's daily yield curve before choosing your loan type."),
    ("Negotiate the bank top-loan separately",
     "The top-loan (the 15% bank portion) carries the highest margin for the bank. "
     "Don't accept the first offer. Ask specifically about 'nedsættelse af rente på "
     "topfinansieringen' and reference competing quotes you've received."),
    ("Ask about green mortgage discounts",
     "If the property has energy rating A or B, ask about grønt boliglån products. "
     "Totalkredit and Nykredit both offer lower bidragssats for energy-efficient homes — "
     "this can save 0.05–0.15% annually over the loan term."),
]

_RESOURCES = {
    "Boligsiden.dk":              "https://www.boligsiden.dk — Denmark's largest property listing portal",
    "Tinglysning.dk":             "https://www.tinglysning.dk — Official property register (charges, ownership)",
    "Nationalbanken yield curve": "https://www.nationalbanken.dk — Current bond rates and yield curve",
    "Finanstilsynet guidelines":  "https://www.finanstilsynet.dk — Official FSA lending rules",
    "Mybanker.dk":                "https://www.mybanker.dk — Compare and negotiate bank offers",
    "Lendino.dk":                 "https://www.lendino.dk — Independent mortgage broker",
    "Vurderingsportalen.dk":      "https://www.vurderingsportalen.dk — Official property valuation (used by banks)",
    "Home.dk":                    "https://home.dk — Alternative listing portal",
}


def render(inputs: dict) -> None:
    st.markdown('<p class="section-title">Tips & Negotiation</p>', unsafe_allow_html=True)

    st.markdown("### Negotiating Your Loan")
    for i, (title, desc) in enumerate(_NEGOTIATE_TIPS, 1):
        st.markdown(
            f'<div class="tip-card"><span class="tip-num">{i}</span>'
            f'<h4>{title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### Key Resources")
    cols = st.columns(2)
    for i, (name, desc) in enumerate(_RESOURCES.items()):
        with cols[i % 2]:
            st.markdown(f"**{name}**  \n{desc}")

    st.markdown("---")
    st.markdown(
        "<small>⚠️ **Disclaimer:** This tool is for informational purposes only and does not "
        "constitute financial advice. Interest rates and lending rules change frequently. "
        "Always consult a licensed Danish mortgage advisor (realkreditrådgiver) and an attorney "
        "before purchasing property.</small>",
        unsafe_allow_html=True,
    )
