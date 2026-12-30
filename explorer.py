import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go


from datetime import date, timedelta

@st.cache_data(ttl=3600, show_spinner="Loading historical prices…")
def prices(symbols, start, end):
    return yf.download(list(symbols), start=start, end=end + timedelta(days=1),
                       auto_adjust=False, progress=False, timeout=10)

st.caption("ADDISON LEWIS   /   QUANT PORTFOLIO RISK SIMULATOR")
st.title("Market Data Explorer")
st.write("Choose a period and allocate 100% across up to five stocks.")
with st.container(border=True):
    tickers = st.multiselect("Holdings", ["AAPL","MSFT","GOOGL","TSLA","AMZN","NVDA","JPM","META"],
                             default=["AAPL","MSFT"], max_selections=5)
    left, right = st.columns(2)
    start_date = left.date_input("Start date", date.today()-timedelta(days=365))
    end_date = right.date_input("End date", date.today())
    if not tickers:
        st.info("Choose at least one holding.")
        st.stop()
    if start_date >= end_date:
        st.warning("Choose an end date after the start date.")
        st.stop()
    cols = st.columns(len(tickers))
    base, extra = divmod(100,len(tickers))
    weights = [cols[i].slider(f"{t} weight (%)",0,100,base+int(i<extra),key="-".join(tickers)+t)/100 for i,t in enumerate(tickers)]
    if not np.isclose(sum(weights),1.0):
        st.warning(f"Allocated {sum(weights):.0%}. Adjust the weights to total 100%.")
        st.stop()

try:
    raw_data=prices(tuple(tickers),start_date,end_date)
    data=raw_data["Adj Close"]
    if isinstance(data,pd.Series):
        data=data.to_frame(tickers[0])
    data=data.reindex(columns=tickers).dropna()
except Exception:
    data=pd.DataFrame()
if len(data)<3:
    st.warning("Too few shared prices were available. Check the date range or retry the market data service.")
    if st.button("Retry download"):
        prices.clear()
        st.rerun()
    st.stop()

returns = data.pct_change().dropna()
mean_returns = returns.mean()
cov_matrix = returns.cov()

portfolio_return = np.dot(weights, mean_returns) * 252
portfolio_volatility = np.sqrt(np.dot(weights, np.dot(cov_matrix * 252, weights)))
sharpe_ratio = portfolio_return / portfolio_volatility if portfolio_volatility else None

a,b,c=st.columns(3)
a.metric("Annualized mean return", f"{portfolio_return:.2%}")
b.metric("Annual volatility", f"{portfolio_volatility:.2%}")
c.metric("Sharpe ratio", f"{sharpe_ratio:.2f}" if sharpe_ratio is not None else "—")
st.caption(f"{len(returns)} trading days · Adjusted prices via yfinance · 0% risk-free rate")
portfolio_cum_returns=(1+returns.dot(weights)).cumprod()
cumulative_returns=(1+returns).cumprod()
tabs=st.tabs(["Portfolio growth","Individual stocks","Return contributions"])
colors=["#128573","#4779bb","#c87b31","#9368af","#cd5577"]
for tab,series in zip(tabs[:2],[portfolio_cum_returns.to_frame("Portfolio"),cumulative_returns]):
    with tab:
        st.subheader("Growth of $10,000")
        fig=go.Figure()
        for i,t in enumerate(series):
            fig.add_scatter(x=data.index,y=[10000]+list(series[t]*10000),name=t,mode="lines",
                line=dict(color=colors[i],width=2.6),hovertemplate="%{y:$,.2f}")
        fig.update_layout(hovermode="x unified",yaxis_tickformat="$,.0f",height=360,margin=dict(t=12,b=10),legend_orientation="h")
        st.plotly_chart(fig,use_container_width=True)
with tabs[2]:
    st.subheader("Contribution to annualized mean return")
    fig=go.Figure(go.Bar(x=tickers,y=mean_returns*weights*252,marker_color=colors[:len(tickers)]))
    fig.update_layout(yaxis_tickformat=".1%",height=360,margin=dict(t=12,b=10))
    st.plotly_chart(fig,use_container_width=True)
st.subheader("Holdings")
stock_metrics=pd.DataFrame({"Weight":weights,"Annualized mean return":mean_returns*252,"Annual volatility":returns.std()*np.sqrt(252)})
st.dataframe(stock_metrics.style.format("{:.2%}"))
with st.expander("How are the metrics calculated?"):
    st.write("Annualized mean return multiplies the daily average by 252. Volatility scales the daily standard deviation by √252. The Sharpe ratio divides the mean annualized return by volatility, assuming a zero risk-free rate. Growth compounds daily rebalanced returns before taxes and fees.")
