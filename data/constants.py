# Q1 2026 estimates. Source: Boligsiden / Statistics Denmark trend data.
# Verify current prices at boligsiden.dk before making decisions.
MARKET_DATA = {
    "Copenhagen City Centre (Indre By)":    {"sqm_price": 74500, "avg_size": 82, "city": "Copenhagen"},
    "Frederiksberg":                         {"sqm_price": 61000, "avg_size": 85, "city": "Copenhagen"},
    "Østerbro":                              {"sqm_price": 58500, "avg_size": 88, "city": "Copenhagen"},
    "Vesterbro / Kgs. Enghave":             {"sqm_price": 54500, "avg_size": 78, "city": "Copenhagen"},
    "Nørrebro":                              {"sqm_price": 52500, "avg_size": 74, "city": "Copenhagen"},
    "Amager (Ørestad)":                      {"sqm_price": 44000, "avg_size": 80, "city": "Copenhagen"},
    "Valby":                                 {"sqm_price": 40000, "avg_size": 82, "city": "Copenhagen"},
    "Brøndby / Glostrup":                   {"sqm_price": 25500, "avg_size": 78, "city": "Copenhagen"},
    "Aarhus C":                              {"sqm_price": 44000, "avg_size": 80, "city": "Aarhus"},
    "Aarhus V":                              {"sqm_price": 32500, "avg_size": 82, "city": "Aarhus"},
    "Aarhus N":                              {"sqm_price": 27500, "avg_size": 84, "city": "Aarhus"},
    "Odense C":                              {"sqm_price": 21000, "avg_size": 80, "city": "Odense"},
    "Odense SV":                             {"sqm_price": 14500, "avg_size": 84, "city": "Odense"},
    "Aalborg C":                             {"sqm_price": 19000, "avg_size": 83, "city": "Aalborg"},
    "Aalborg Øst":                           {"sqm_price": 12500, "avg_size": 86, "city": "Aalborg"},
    "Esbjerg C":                             {"sqm_price": 11500, "avg_size": 82, "city": "Esbjerg"},
    "Randers C":                             {"sqm_price": 10500, "avg_size": 80, "city": "Randers"},
    "Vejle C":                               {"sqm_price": 20000, "avg_size": 81, "city": "Vejle"},
    "Roskilde":                              {"sqm_price": 31500, "avg_size": 84, "city": "Roskilde"},
    "Helsingør":                             {"sqm_price": 23000, "avg_size": 86, "city": "Helsingør"},
    "Horsens":                               {"sqm_price": 17000, "avg_size": 80, "city": "Horsens"},
    "Kolding":                               {"sqm_price": 16000, "avg_size": 82, "city": "Kolding"},
}

# Approximate April 2026 indicative rates. Always get current quotes — rates change daily.
LOAN_PRODUCTS = {
    "Nykredit FastKurs 30 år (fast rente)": {
        "annual_rate": 0.0380, "type": "realkredit", "term_years": 30,
        "description": "Fixed-rate 30yr — predictable payments, best for risk-averse buyers.",
        "provider": "Nykredit",
    },
    "Nykredit F5 (fast 5 år)": {
        "annual_rate": 0.0320, "type": "realkredit", "term_years": 30,
        "description": "Rate locked for 5 years, then resets. Lower rate than fixed, moderate risk.",
        "provider": "Nykredit",
    },
    "Realkredit Danmark F1": {
        "annual_rate": 0.0250, "type": "realkredit", "term_years": 30,
        "description": "Adjustable rate reset annually. Lowest rate, highest interest-rate risk.",
        "provider": "Realkredit Danmark",
    },
    "BRFkredit FastRente 20 år": {
        "annual_rate": 0.0350, "type": "realkredit", "term_years": 20,
        "description": "Fixed-rate 20yr — higher monthly payment but significantly less total interest.",
        "provider": "BRFkredit",
    },
    "Jyske Realkredit FlexLån F3": {
        "annual_rate": 0.0290, "type": "realkredit", "term_years": 30,
        "description": "Rate reset every 3 years. Good balance between certainty and cost.",
        "provider": "Jyske Realkredit",
    },
    "Totalkredit Grønt Boliglån 30 år": {
        "annual_rate": 0.0365, "type": "realkredit", "term_years": 30,
        "description": "Green mortgage for energy-rated A/B homes. Lower bidragssats than standard fixed.",
        "provider": "Totalkredit",
    },
    "Nordea Bank Top-Loan": {
        "annual_rate": 0.0600, "type": "bank", "term_years": 20,
        "description": "Standard bank top-loan covering the 15% above mortgage. Higher rate reflects risk.",
        "provider": "Nordea",
    },
    "Danske Bank Top-Loan": {
        "annual_rate": 0.0630, "type": "bank", "term_years": 20,
        "description": "Covers the portion above the 80% mortgage ceiling. Variable rate.",
        "provider": "Danske Bank",
    },
    "Jyske Bank Top-Loan": {
        "annual_rate": 0.0610, "type": "bank", "term_years": 20,
        "description": "Competitive top-loan with fixed or variable options.",
        "provider": "Jyske Bank",
    },
}
