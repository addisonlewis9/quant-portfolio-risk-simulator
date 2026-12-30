import streamlit as st

st.set_page_config(page_title="Quant Portfolio Risk Simulator", layout="wide")
st.markdown("""
<style>
.block-container{max-width:1180px;padding-top:4rem}
[data-testid="stMetric"]{border:1px solid #799b9944;border-radius:16px;padding:1rem}
[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums;letter-spacing:-.04em}
.hero{background:#102e33;color:#f4faf3;border-radius:22px;padding:clamp(22px,5vw,58px);position:relative;overflow:hidden}
.hero h1{font:normal clamp(39px,5vw,67px)/1.04 Georgia;color:#fff;letter-spacing:-.04em;margin:22px 0;padding:0}
.hero p{max-width:470px;font-size:17px;line-height:1.55;color:#d1e4df;margin:0}
.hero small{font:12px monospace;color:#c3f6a3;letter-spacing:.14em}
.hero svg{position:absolute;width:38%;right:0;top:8%;height:84%}
@media(max-width:1050px){.hero svg{display:none}}
</style>
""", unsafe_allow_html=True)

def home():
    st.markdown("""
<div class="hero"><small>ADDISON LEWIS &nbsp; / &nbsp; QUANT LAB</small>
<h1>Quant Portfolio<br>Risk Simulator</h1>
<p>What happens when one stock takes up half your portfolio? Adjust the weights and see how the mix changes historical returns and volatility.</p>
<svg viewBox="0 0 320 240" aria-hidden="true" fill="none">
<path stroke="#355357" d="M0 40H320M0 90H320M0 140H320M0 190H320M50 0V240M120 0V240M190 0V240M260 0V240"/>
<path stroke="#7eb7ad" stroke-width="2" d="M0 190L35 175 65 184 85 154 115 168 160 115 195 132 240 96 260 108 320 69"/>
<path stroke="#c3f6a3" stroke-width="3" d="M0 190L35 148 65 164 85 112 115 140 160 72 195 105 240 43 260 65 320 12"/>
<circle cx="240" cy="43" r="6" fill="#c3f6a3"/></svg></div>
""", unsafe_allow_html=True)
    st.write("")
    with st.container(border=True):
        st.subheader("Market Data Explorer")
        st.write("Compare up to five stocks using adjusted historical prices from Yahoo Finance.")
        if st.button("Explore historical data →", type="primary"):
            st.switch_page("explorer.py")
    for col, title, body, path in zip(st.columns(2), ["AI Risk Assessment","Portfolio Q&A"],
        ["Review concentration and other sources of risk.","Ask a follow-up question about your holdings."],
        ["assessment.py","questions.py"]):
        with col.container(border=True):
            st.subheader(title)
            st.write(body)
            st.page_link(path, label="Open "+title, disabled=not ready)
            if not ready:
                st.caption("Optional · Gemini is not connected on this deployment.")
    st.caption("Educational model · Daily rebalancing · Historical performance does not predict future results.")

import os
ready = bool(os.getenv("GOOGLE_API_KEY"))
if not ready:
    try:
        ready = bool(st.secrets.get("GOOGLE_API_KEY"))
    except FileNotFoundError:
        pass
st.navigation([st.Page(home, title="Overview", default=True),
               st.Page("explorer.py", title="Market Data Explorer"),
               st.Page("assessment.py", title="AI Risk Assessment"),
               st.Page("questions.py", title="Portfolio Q&A")]).run()
