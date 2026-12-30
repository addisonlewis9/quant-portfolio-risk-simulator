import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go


with st.container():
    st.title("📊Quant Portfolio Risk Simulator")
    st.markdown("Analyze portfolio performance and risk metrics using historical adjusted stock prices.")

with st.container():
    left, right = st.columns([2, 1])

    with left:
        tickers = st.multiselect(
            "Select up to 5 stock tickers",
            ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", "NVDA", "JPM", "META"],
            max_selections = 5
        )

        start_date = st.date_input("Start Date", pd.to_datetime("2023-01-01"))
        end_date = st.date_input("End Date", pd.to_datetime("2023-12-31"))

    with right:
        st.markdown("### 📌 How to use this page")
        st.markdown(
            "- Pick up to 5 tickers\n"
            "- Choose a backtest period\n"
            "- Assign portfolio weights\n"
            "- View metrics, charts, and explanations below"
        )



weights = []
if tickers:
    st.subheader("Assign Portfolio Weights")
    for ticker in tickers:
        weight = st.slider(f"{ticker} weight (%)", 0, 100, 20)
        weights.append(weight/100)

    if not np.isclose(sum(weights), 1.0):
        st.warning("Weights must sum to 100%. Adjust sliders.")
    else:
        raw_data = yf.download (
            tickers,
            start = start_date,
            end = end_date,
            auto_adjust = False
        )

        try:
            data = raw_data["Adj Close"]
        except:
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

        portfolio_return = np.dot(weights, mean_returns) * 252
        portfolio_volatility = np.sqrt(np.dot(weights, np.dot(cov_matrix * 252, weights)))
        sharpe_ratio = portfolio_return / portfolio_volatility

        with st.container():
            st.subheader("📈 Portfolio Metrics")

            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("Annualized Mean Return", f"{portfolio_return:.2%}")
            with m2:
                st.metric("Annual Volatility", f"{portfolio_volatility:.2%}")
            with m3:
                st.metric("Sharpe Ratio (0% risk-free rate)", f"{sharpe_ratio:.2f}")


        #adding in pie chart here, the other stuff belwow as already there
        return_contributions = mean_returns * weights
        fig_pie = go.Figure(data=[go.Bar(x=tickers, y=return_contributions * 252)])
        st.subheader("📊Contribution to Annualized Mean Return")
        st.plotly_chart(fig_pie, use_container_width=True)

    
        #Table: Individual Stock Metrics
        stock_metrics = pd.DataFrame({
            "Annual Return": returns.mean() * 252,
            "Annual Volatility": returns.std() * np.sqrt(252)
        })
        st.subheader("📌 Individual Stock Metrics")
        st.dataframe(stock_metrics.style.format("{:.2%}"))
        
        # 📈 Line Chart: Individual Stock Cumulative Returns
        cumulative_returns = (1 + returns).cumprod()
        fig_individual = go.Figure()
        for ticker in tickers:
            fig_individual.add_trace(go.Scatter(
                x=cumulative_returns.index,
                y=cumulative_returns[ticker],
                mode="lines",
                name=ticker
            ))
        st.subheader("📈 Individual Stock Cumulative Returns")
        st.plotly_chart(fig_individual, use_container_width=True)

     # 📘 Explainer Section
        with st.expander("📘 What do these metrics mean?"):
            st.markdown("""
            - **Expected Return**: The historical daily average multiplied by 252, not a forecast.
            - **Volatility**: How much your portfolio might bounce up and down.
            - **Sharpe Ratio**: Higher is better — it means you're getting more return for each unit of risk.
            - **Annual Return & Volatility**: These show how each stock performed individually.
            """)

#stuff from before
        portfolio_cum_returns = (1 + returns.dot(weights)).cumprod()

        fig_portfolio = go.Figure()
        fig_portfolio.add_trace(go.Scatter(
            x=portfolio_cum_returns.index,
            y=portfolio_cum_returns,
            mode="lines",
            name="Portfolio"
        ))
        fig_portfolio.update_layout(
            xaxis_title="Date",
            yaxis_title="Growth",
            template="plotly_dark"
        )

        st.subheader("📈 Portfolio Cumulative Returns")
        st.plotly_chart(fig_portfolio, use_container_width=True)
