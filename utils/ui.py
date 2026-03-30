import streamlit as st
from pathlib import Path


def load_css(css_file_path="assets/styles.css"):
    """
    Load external CSS file into Streamlit.
    """
    css_path = Path(css_file_path)

    if not css_path.exists():
        st.warning("CSS file not found. Continuing without custom styling.")
        return

    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def render_hero(title, subtitle):
    st.markdown(f"""
        <div class="hero-box">
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
    """, unsafe_allow_html=True)


def render_section_title(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )


def render_plain_balance(label, value, delta):
    delta_color = "#22c55e" if delta >= 0 else "#ef4444"
    delta_prefix = "+" if delta >= 0 else ""

    st.markdown(f"""
        <div style="text-align:right; margin-top:0.15rem;">
            <div style="font-size:0.82rem; color:#94a3b8; margin-bottom:0.15rem;">
                {label}
            </div>
            <div style="font-size:1.55rem; font-weight:700; color:#f8fafc; line-height:1.1;">
                ${value:,.2f}
            </div>
            <div style="font-size:0.88rem; color:{delta_color}; margin-top:0.2rem;">
                {delta_prefix}${delta:,.2f}
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_insight_box(title, value, color="#f8fafc"):
    st.markdown(f"""
        <div class="insight-box">
            <div style="color:#94a3b8; font-size:0.9rem; margin-bottom:8px;">{title}</div>
            <div style="color:{color}; font-weight:800; font-size:1rem; line-height:1.4;">{value}</div>
        </div>
    """, unsafe_allow_html=True)


def render_trade_log(df):
    display_df = df[["date", "symbol", "r_multiple", "pnl_amount", "result"]].copy()
    display_df["date"] = display_df["date"].dt.date
    display_df.index = range(1, len(display_df) + 1)

    display_df = display_df.rename(columns={
        "date": "Date",
        "symbol": "Symbol",
        "r_multiple": "R Multiple",
        "pnl_amount": "P&L ($)",
        "result": "Result"
    })

    expanded_view = st.toggle("Expanded table view", value=False, help="Increase the table height for easier inspection.")

    table_height = 900 if expanded_view else 520

    def highlight_r(val):
        if val > 0:
            return "color: #22c55e; font-weight: 700;"
        elif val < 0:
            return "color: #ef4444; font-weight: 700;"
        return "color: #94a3b8; font-weight: 700;"

    def highlight_usd(val):
        if val > 0:
            return "color: #22c55e; font-weight: 700;"
        elif val < 0:
            return "color: #ef4444; font-weight: 700;"
        return "color: #94a3b8; font-weight: 700;"

    styled_df = (
        display_df.style
        .map(highlight_r, subset=["R Multiple"])
        .map(highlight_usd, subset=["P&L ($)"])
        .format({
            "R Multiple": "{:.2f}R",
            "P&L ($)": "${:,.2f}"
        })
    )

    st.dataframe(styled_df, use_container_width=True, height=table_height)

def render_plain_balance(label, value, delta):
    delta_color = "#22c55e" if delta >= 0 else "#ef4444"
    delta_prefix = "+" if delta >= 0 else ""

    st.markdown(f"""
        <div style="text-align:right; margin-top:0.15rem;">
            <div style="font-size:0.82rem; color:#94a3b8; margin-bottom:0.15rem;">
                {label}
            </div>
            <div style="font-size:1.55rem; font-weight:700; color:#f8fafc; line-height:1.1;">
                ${value:,.2f}
            </div>
            <div style="font-size:0.88rem; color:{delta_color}; margin-top:0.2rem;">
                {delta_prefix}${delta:,.2f}
            </div>
        </div>
    """, unsafe_allow_html=True)