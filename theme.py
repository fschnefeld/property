import streamlit as st

# Edit colors here to retheme the app. Coordinate with .streamlit/config.toml.
COLORS = {
    "primary":    "#2563eb",
    "dark":       "#0f2740",
    "hero_start": "#1a3c5e",
    "hero_end":   "#0f2740",
    "rule_bg":    "#f0f7ff",
    "rule_border":"#2563eb",
    "warn_bg":    "#fffbeb",
    "warn_border":"#f59e0b",
    "ok_bg":      "#f0fdf4",
    "ok_border":  "#16a34a",
    "tip_bg":     "#faf5ff",
    "tip_border": "#d8b4fe",
    "tip_num":    "#7c3aed",
    "sidebar_bg": "#f8fafc",
}

_CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
  html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}

  .hero {{
    background: linear-gradient(135deg, {COLORS['hero_start']} 0%, {COLORS['hero_end']} 100%);
    border-radius: 16px; padding: 2.5rem 2.5rem 2rem; margin-bottom: 2rem; color: white;
  }}
  .hero h1 {{ font-size: 2.4rem; font-weight: 700; margin: 0 0 0.4rem; }}
  .hero p  {{ font-size: 1.05rem; opacity: 0.85; margin: 0; }}

  .metric-card {{
    background: white; border: 1px solid #e8edf3; border-radius: 12px;
    padding: 1.25rem 1.5rem; box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    text-align: center; height: 100%;
  }}
  .metric-card .label {{ font-size: 0.78rem; color: #6b7280; text-transform: uppercase; letter-spacing: .05em; font-weight: 600; }}
  .metric-card .value {{ font-size: 1.9rem; font-weight: 700; color: {COLORS['dark']}; margin: 0.3rem 0; }}
  .metric-card .sub   {{ font-size: 0.82rem; color: #9ca3af; }}

  .rule-card {{
    background: {COLORS['rule_bg']}; border-left: 4px solid {COLORS['rule_border']};
    border-radius: 8px; padding: 1rem 1.2rem; margin-bottom: 0.8rem;
  }}
  .rule-card h4 {{ margin: 0 0 0.3rem; color: #1e40af; font-size: 0.9rem; font-weight: 600; }}
  .rule-card p  {{ margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }}

  .warn-card {{
    background: {COLORS['warn_bg']}; border-left: 4px solid {COLORS['warn_border']};
    border-radius: 8px; padding: 1rem 1.2rem; margin-bottom: 0.8rem;
  }}
  .warn-card h4 {{ margin: 0 0 0.3rem; color: #92400e; font-size: 0.9rem; font-weight: 600; }}
  .warn-card p  {{ margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }}

  .ok-card {{
    background: {COLORS['ok_bg']}; border-left: 4px solid {COLORS['ok_border']};
    border-radius: 8px; padding: 1rem 1.2rem; margin-bottom: 0.8rem;
  }}
  .ok-card h4 {{ margin: 0 0 0.3rem; color: #166534; font-size: 0.9rem; font-weight: 600; }}
  .ok-card p  {{ margin: 0; color: #374151; font-size: 0.88rem; line-height: 1.5; }}

  .tip-card {{
    background: {COLORS['tip_bg']}; border: 1px solid {COLORS['tip_border']};
    border-radius: 12px; padding: 1.2rem 1.4rem; margin-bottom: 1rem;
  }}
  .tip-card .tip-num {{
    display: inline-block; background: {COLORS['tip_num']}; color: white;
    border-radius: 50%; width: 26px; height: 26px;
    text-align: center; line-height: 26px; font-size: 0.82rem; font-weight: 700; margin-right: 0.5rem;
  }}
  .tip-card h4 {{ display: inline; font-size: 0.95rem; font-weight: 600; color: #4c1d95; }}
  .tip-card p  {{ margin: 0.5rem 0 0; color: #374151; font-size: 0.87rem; line-height: 1.55; }}

  .checklist-card {{
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 1rem 1.2rem; margin-bottom: 0.6rem;
  }}
  .checklist-card h4 {{ margin: 0 0 0.2rem; font-size: 0.9rem; font-weight: 600; color: {COLORS['dark']}; }}
  .checklist-card p  {{ margin: 0; font-size: 0.86rem; color: #4b5563; line-height: 1.5; }}

  .section-title {{
    font-size: 1.4rem; font-weight: 700; color: {COLORS['dark']};
    margin: 0.2rem 0 1.2rem; border-bottom: 2px solid #e5e7eb; padding-bottom: 0.5rem;
  }}
  .stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
  .stTabs [data-baseweb="tab"] {{ border-radius: 8px 8px 0 0; padding: 0.5rem 1.2rem; font-weight: 500; }}
  div[data-testid="stSidebarContent"] {{ background: {COLORS['sidebar_bg']}; }}
</style>
"""


def inject() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
