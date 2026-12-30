import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import google.generativeai as genai
import os


api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    try:
        api_key = st.secrets.get("GOOGLE_API_KEY")
    except FileNotFoundError:
        api_key = None
if not api_key:
    st.title("AI Risk Assessment")
    st.info("Gemini is not connected on this deployment. You can still analyze historical returns and volatility in the explorer.")
    st.page_link("explorer.py",label="Open Market Data Explorer")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

with st.container():
    st.title("📊 Quant Portfolio Risk Assessment")
    st.markdown("Build a portfolio, and get an AI-generated risk assessment powered by Gemini.")


with st.container():
    left, right = st.columns([2, 1])

    with left:
        tickers = st.multiselect(
            "Select up to 5 stock tickers",
            ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", "NVDA", "JPM", "META"],
            max_selections=5
        )

        start_date = st.date_input("Start Date", pd.to_datetime("2023-01-01"))
        end_date = st.date_input("End Date", pd.to_datetime("2023-12-31"))

    with right:
        st.markdown("### 🧠 What this page does")
        st.markdown(
            "- Uses historical data for your chosen stocks\n"
            "- Builds a portfolio with your weights\n"
            "- Sends stats to Gemini to generate a risk write-up"
        )
        

weights = []
if tickers:
    st.subheader("Assign Portfolio Weights")
    for ticker in tickers:
        weight = st.slider(f"{ticker} weight (%)", 0, 100, 20)
        weights.append(weight / 100)

    if not np.isclose(sum(weights), 1.0):
        st.warning("Weights must sum to 100%. Adjust sliders.")
    else:
        
        if st.button("Generate AI Risk Assessment"):
            raw_data = yf.download(
                tickers,
                start=start_date,
                end=end_date,
                auto_adjust=False
            )

            try:
                data = raw_data["Adj Close"]
            except Exception:
                if "Adj Close" in raw_data.columns:
                    data = raw_data[["Adj Close"]]
                    data.columns = tickers
                else:
                    st.error("No Adj Close prices found. Try different tickers or dates.")
                    st.stop()

            if data.empty:
                st.error("No data found. Try different tickers or date range.")
                st.stop()

            data = data.reindex(columns=tickers).dropna()
            if len(data) < 3:
                st.warning("Choose a longer period with shared trading dates.")
                st.stop()
            returns = data.pct_change().dropna()
            mean_returns = returns.mean()
            cov_matrix = returns.cov()

            portfolio_return = float(np.dot(weights, mean_returns) * 252)
            portfolio_volatility = float(
                np.sqrt(np.dot(weights, np.dot(cov_matrix * 252, weights)))
            )
            sharpe_ratio = float(
                portfolio_return / portfolio_volatility
            ) if portfolio_volatility > 0 else 0.0

            stock_metrics = pd.DataFrame({
                "Annual Return": returns.mean() * 252,
                "Annual Volatility": returns.std() * np.sqrt(252)
            })

            stock_metrics_md = stock_metrics.to_markdown(floatfmt=".2%")

            prompt = f"""
You are a professional portfolio risk manager. The user has built the following equity portfolio:

- Tickers: {", ".join(tickers)}
- Weights (in %): {", ".join(f"{t}: {w*100:.1f}%" for t, w in zip(tickers, weights))}
- Backtest period: {start_date} to {end_date}

Portfolio-level metrics (annualised, based on historical data in that period):
- Expected annual return: {portfolio_return:.2%}
- Annual volatility: {portfolio_volatility:.2%}
- Sharpe ratio (risk-free rate ~0): {sharpe_ratio:.2f}

Individual stock metrics (annualised, same period):

{stock_metrics_md}

Using this information, write a clear, structured **portfolio risk assessment** covering:

1. Overall risk profile of the portfolio.
2. Key sources of risk and concentration (by ticker and broad theme, e.g., tech, growth, cyclicals, etc.).
3. Interpretation of the expected return, volatility, and Sharpe ratio in practical terms.
4. Scenario / drawdown considerations (what could go wrong, and in what types of market environments).
5. Suggestions for risk management or diversification (without recommending specific new tickers).
6. A short plain-language summary for a non-quant investor.

Keep it under about 600 words, avoid formulas, and be specific, referencing the actual tickers and weights where helpful.
"""

            # --- Call Gemini ---
            with st.spinner("Generating AI risk assessment..."):
                try:
                    response = model.generate_content(prompt)
                    assessment_text = response.text

                    st.markdown("### 🧠 AI Risk Assessment")
                    st.markdown(assessment_text)
                except Exception as e:
                    st.error(f"Error generating risk assessment: {e}")

else:
    st.info("Select at least one ticker to begin.")
