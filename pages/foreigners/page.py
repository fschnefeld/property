import streamlit as st


_LEGAL_STATUS = [
    ("EU / EEA citizens with CPR + 2 yrs work",
     "Treated largely like Danish citizens by most lenders. You need a CPR number, "
     "Danish bank account, and 2+ years of Danish tax history (årsopgørelse). "
     "Full access to realkreditlån and bank top-loans."),
    ("Non-EU citizens — the 5-year rule",
     "Danish law (ejendomsavancebeskatningsloven) requires non-EU citizens to hold permanent "
     "residence (tidsubegrænset opholdstilladelse) for 5+ years to purchase property freely. "
     "Exceptions exist for spouses of Danish citizens and certain other categories. "
     "Verify your eligibility at borger.dk or with a lawyer before starting."),
    ("Temporary permit holders (work/student visa)",
     "Realkredit providers typically will not lend to holders of temporary permits. "
     "You may access bank loans only, at higher rates and stricter LTV caps (≤ 70%). "
     "If your permit has an expiry date, banks treat you as a flight risk."),
    ("Permanent residents (< 5 years)",
     "You have the right to reside but may still face restrictions on property purchase. "
     "Some lenders make exceptions; a housing lawyer (boligadvokat) can assess your exact status."),
]

_DOCUMENTS = [
    ("CPR number (mandatory first step)",
     "Apply at your local borgerservice (municipality office). Processing takes 4–6 weeks. "
     "Without a CPR number you cannot open a NemKonto, sign a purchase agreement, or register "
     "property ownership. Do this before apartment hunting."),
    ("NemKonto (Danish bank account)",
     "Required for all government disbursements and property transactions. Open at Nordea, "
     "Danske Bank, or Handelsbanken — all offer English-language expat services. "
     "Avoid local savings banks unless you speak Danish."),
    ("Passport + residence permit",
     "Certified copies of both. Non-EU citizens: bring the original physical permit card. "
     "EU citizens: bring your EU-format ID or passport plus proof of registration (registreringsbevis)."),
    ("Income documentation",
     "Last 3 years of Danish tax assessments (årsopgørelse from skat.dk) + 3 recent payslips "
     "(lønsedler) + your employment contract. Self-employed: 3 years of company accounts and tax returns. "
     "Foreign income: banks accept it but apply a haircut — typically 70–80% of stated amount."),
    ("Savings documentation ('3-month rule')",
     "Your down payment funds must be demonstrably yours for ≥ 3 months. "
     "Provide full bank statements for all accounts. Gifts from family are allowed but must be "
     "documented with a gift declaration (gavebrev) and ideally paid 3+ months before application."),
    ("Credit history",
     "Denmark uses RKI (Ribers Kredit Information) for blacklisting. As a new resident you have "
     "no Danish credit file — neither good nor bad. Take a small Danish credit card or consumer "
     "loan 12–24 months before your purchase to build a positive record."),
]

_ECONOMY_APPROACH = [
    ("Stress-test your budget for Danish living costs",
     "Denmark has high baseline costs: utilities, A-kasse (unemployment fund), fagforening "
     "(union dues), and high marginal taxes (up to 52%). Build a 12-month Danish expense budget "
     "before calculating how much you can allocate to mortgage payments."),
    ("Currency risk if your income is not in DKK",
     "If you earn in GBP, EUR, or USD, fluctuations in exchange rates directly affect your "
     "purchasing power and mortgage serviceability. Banks will stress-test you in DKK only. "
     "Consider hedging or maintaining a DKK reserve equivalent to 6 months of payments."),
    ("Tax implications of property ownership",
     "Denmark taxes property via ejendomsværdiskat (property value tax) and grundskyld (land tax). "
     "Rates vary by municipality. Use skat.dk's property tax calculator and factor this into your "
     "monthly budget — it is in addition to mortgage payments."),
    ("Relocation costs to budget for",
     "Estate agent fee (selvsalg vs. mægler): 1–2% of price. Legal review (boligadvokat): "
     "kr. 10,000–25,000. Title insurance (ejerskifteforsikring): kr. 5,000–15,000. "
     "Tinglysningsafgift (registration fee): 0.6% of price + kr. 1,750. Moving costs. "
     "Total one-time costs: typically 3–5% of purchase price on top of the down payment."),
    ("Emergency fund",
     "Maintain 3–6 months of total living expenses in a liquid Danish account. "
     "Lenders check this indirectly when assessing savings — having it also protects you "
     "if your work situation changes while holding a Danish mortgage."),
]

_TIMELINE = [
    ("12+ months before: legal eligibility check",
     "Confirm your residency status and property-purchase eligibility. "
     "If you need permanent residency, check your timeline at nyidanmark.dk."),
    ("12 months before: CPR & bank account",
     "Apply for CPR number. Open a Danish bank account. "
     "Take a small credit product to start building a Danish credit file."),
    ("9 months before: save and document",
     "Accumulate your down payment in a Danish account. Start collecting payslips "
     "and tax assessments. Ensure all savings are clean and documented."),
    ("6 months before: mortgage pre-approval",
     "Visit 2–3 banks and 1–2 realkredit providers. Get a pre-approval letter (lånetilbud). "
     "Compare ÅOP (annualized percentage rate) — not just the headline interest rate."),
    ("3 months before: hire professionals",
     "Engage a køberrådgiver (buyer's agent) and a boligadvokat (housing lawyer). "
     "They review tinglysning records, the purchase contract, and ejerskifteforsikring."),
    ("At purchase: sign & register",
     "Sign the purchase agreement (købsaftale). Your lawyer registers the deed at tinglysning.dk. "
     "The bank disburses funds directly to the seller's account at closing."),
]

_PITFALLS = [
    ("Assuming your foreign bank can finance Danish property",
     "Foreign mortgage lenders generally cannot place a mortgage on Danish property. "
     "You must use a Danish realkredit institution for the 80% portion."),
    ("Underestimating the bidragssats",
     "The visible interest rate is not your full cost. The bidragssats (credit fee) adds "
     "0.4–1.5% annually on top of the bond rate. Always compare ÅOP, not the raw rate."),
    ("Missing the 5% own-funds rule",
     "Many expats try to use foreign home equity or family loans as their 5% contribution. "
     "These do not qualify. The 5% must be cash savings you own outright."),
    ("Not getting an independent legal review",
     "Danish purchase contracts heavily favour the seller. A køberrådgiver and boligadvokat "
     "protect you from hidden charges, illegal alterations, and encumbrances in the register."),
    ("Buying before permanent residency is confirmed",
     "Non-EU buyers have lost deposits and faced legal complications by committing to a "
     "purchase before confirming their legal right to buy. Verify eligibility first."),
]


def render(inputs: dict) -> None:
    st.markdown('<p class="section-title">Guide for Foreign Nationals</p>', unsafe_allow_html=True)
    st.markdown(
        "Buying property in Denmark as a foreigner is entirely possible — but it involves "
        "an additional layer of legal eligibility, documentation, and financial preparation. "
        "This guide covers what you need to prepare, how to approach your finances, and the "
        "most common pitfalls to avoid."
    )

    st.markdown("### Legal Eligibility")
    for title, desc in _LEGAL_STATUS:
        st.markdown(
            f'<div class="rule-card"><h4>📋 {title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### Documentation Checklist")
    st.markdown("Prepare all of the following before approaching a bank.")
    col1, col2 = st.columns(2)
    for i, (title, desc) in enumerate(_DOCUMENTS):
        with (col1 if i % 2 == 0 else col2):
            st.markdown(
                f'<div class="checklist-card"><h4>✅ {title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("### How to Approach Your Economy")
    col3, col4 = st.columns(2)
    for i, (title, desc) in enumerate(_ECONOMY_APPROACH):
        with (col3 if i % 2 == 0 else col4):
            st.markdown(
                f'<div class="checklist-card"><h4>💡 {title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("### 12-Month Preparation Timeline")
    for i, (title, desc) in enumerate(_TIMELINE, 1):
        st.markdown(
            f'<div class="tip-card"><span class="tip-num">{i}</span>'
            f'<h4>{title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### Common Pitfalls")
    for title, desc in _PITFALLS:
        st.markdown(
            f'<div class="warn-card"><h4>⚠️ {title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("### Key Resources for Foreigners")
    resources = [
        ("Borger.dk — CPR & residency", "https://www.borger.dk — Apply for CPR, check residency rights"),
        ("Nyidanmark.dk — Residence permits", "https://www.nyidanmark.dk — Immigration service for non-EU nationals"),
        ("Tinglysning.dk — Property register", "https://www.tinglysning.dk — Check ownership, charges, and encumbrances"),
        ("Skat.dk — Tax returns", "https://www.skat.dk — Download årsopgørelse and property tax info"),
        ("Boligsiden.dk — Listings", "https://www.boligsiden.dk — Denmark's largest property portal"),
        ("Finanstilsynet — Lending rules", "https://www.finanstilsynet.dk — Official FSA guidelines"),
        ("Mybanker.dk — Compare banks", "https://www.mybanker.dk — Compare and negotiate loan offers"),
        ("Lendino.dk — Mortgage broker", "https://www.lendino.dk — Independent broker, English-friendly"),
    ]
    cols = st.columns(2)
    for i, (name, desc) in enumerate(resources):
        with cols[i % 2]:
            st.markdown(f"**{name}**  \n{desc}")
