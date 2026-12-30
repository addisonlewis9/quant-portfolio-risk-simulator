import streamlit as st

st.set_page_config(page_title="Quant Portfolio Risk Simulator", layout="wide")
def home():
    st.title("Quant Portfolio Risk Simulator")
    st.caption("Addison Lewis")
    st.write("Choose up to five stocks and adjust their weights to see how the mix changes historical return and volatility.")
    st.page_link("explorer.py", label="Open Market Data Explorer")
    st.write("AI Risk Assessment and Portfolio Q&A require a server-side Gemini key. Never enter brokerage credentials.")
    st.caption("Educational model with daily rebalancing, 252 trading days and a zero risk-free rate. Historical results are not forecasts.")

st.navigation([st.Page(home, title="Overview", default=True),
               st.Page("explorer.py", title="Market Data Explorer"),
               st.Page("assessment.py", title="AI Risk Assessment"),
               st.Page("questions.py", title="Portfolio Q&A")]).run()
