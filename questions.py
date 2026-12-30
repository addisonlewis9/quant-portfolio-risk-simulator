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
    st.title("Portfolio Q&A")
    st.info("Gemini is not connected on this deployment. You can still analyze historical returns and volatility in the explorer.")
    st.page_link("explorer.py",label="Open Market Data Explorer")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

with st.container():
    st.title("💬 Quant Portfolio Q&A")
    st.markdown("Configure your portfolio, then ask any questions about its risk and characteristics.")

with st.container():
    tickers = st.multiselect(
        "Select up to 5 stock tickers",
        ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", "NVDA", "JPM", "META"],
        max_selections=5
    )

start_date = st.date_input("Start Date", pd.to_datetime("2023-01-01"))
end_date = st.date_input("End Date", pd.to_datetime("2023-12-31"))

weights = []
portfolio_ready = False
portfolio_context = {}

if tickers:
    with st.container():
        st.subheader("Assign Portfolio Weights")

        left, right = st.columns([2, 1])

        with left:
            for ticker in tickers:
                weight = st.slider(f"{ticker} weight (%)", 0, 100, 20)
                weights.append(weight / 100)

        with right:
            st.markdown("### 💡 Tip")
            st.markdown(
                "Try to balance weights so your portfolio isn't overly concentrated."
            )

    if not np.isclose(sum(weights), 1.0):
        st.warning("Weights must sum to 100%. Adjust sliders.")
    else:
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

        portfolio_context = {
            "tickers": tickers,
            "weights": weights,
            "start_date": start_date,
            "end_date": end_date,
            "portfolio_return": portfolio_return,
            "portfolio_volatility": portfolio_volatility,
            "sharpe_ratio": sharpe_ratio,
            "stock_metrics_md": stock_metrics_md,
        }
        portfolio_ready = True
else:
    st.info("Select at least one ticker to begin.")

with st.container():
    st.markdown("---")
    st.subheader("Ask Questions About Your Portfolio")

    if not portfolio_ready:
        st.info("Configure a valid portfolio (tickers and weights summing to 100%) above to enable Q&A.")
    else:
        # layout with two columns
        q_col, summary_col = st.columns([2, 1])

        with q_col:
            user_question = st.text_area("Type your question:", "")

        with summary_col:
            st.markdown("### 📌 Quick Summary")
            st.markdown(f"- **Return**: {portfolio_context['portfolio_return']:.2%}")
            st.markdown(f"- **Volatility**: {portfolio_context['portfolio_volatility']:.2%}")
            st.markdown(f"- **Sharpe**: {portfolio_context['sharpe_ratio']:.2f}")
            st.markdown("Ask about:\n- Risk\n- Concentration\n- Drawdowns\n- Volatility\n- Diversification")
    


if portfolio_ready and user_question and st.button("Ask AI About Portfolio"):
    ctx = portfolio_context

    qa_prompt = f"""
You are a helpful portfolio analyst. You are given the context of a user's equity portfolio and their question.

Portfolio configuration:
- Tickers: {", ".join(ctx["tickers"])}
- Weights (in %): {", ".join(f"{t}: {w*100:.1f}%" for t, w in zip(ctx["tickers"], ctx["weights"]))}
- Backtest period: {ctx["start_date"]} to {ctx["end_date"]}

Portfolio-level metrics (annualised, based on historical data in that period):
- Expected annual return: {ctx["portfolio_return"]:.2%}
- Annual volatility: {ctx["portfolio_volatility"]:.2%}
- Sharpe ratio (risk-free rate ~0): {ctx["sharpe_ratio"]:.2f}

Individual stock metrics (annualised, same period):

{ctx["stock_metrics_md"]}

User question:
\"\"\"{user_question}\"\"\"

Instructions:
- Answer the question using only the information above and standard portfolio/risk concepts.
- Be explicit when you are reasoning qualitatively rather than directly from the numbers.
- If the question cannot be answered with this data (e.g., needs live prices, taxes, or personal circumstances), explain the limitation.
- Keep jargon light and explain any technical terms.
"""

    with st.spinner("Thinking about your question..."):
        try:
            response = model.generate_content(qa_prompt)
            answer_text = response.text

            with st.container():
                st.markdown("### 🧠 AI Answer")
                st.markdown(answer_text)
        except Exception as e:
            st.error(f"Error generating answer: {e}")
