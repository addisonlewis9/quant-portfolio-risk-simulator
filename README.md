# Quant Portfolio Risk Simulator

By Addison Lewis

[Launch the interactive demo](https://addisonlewis9.github.io/quant-portfolio-risk-simulator/)

Change allocations and compare volatility, annualized mean return and cumulative growth. The browser demo runs locally in your tab with reproducible simulated data. It does not use live quotes or Gemini.

## Run the original Streamlit project

Use Python 3.11 or newer. From this directory run

```sh
python -m pip install -r requirements.txt
python -m streamlit run Home_Page.py
```

Market Data Explorer downloads adjusted historical prices with yfinance. For the optional AI Risk Assessment and Portfolio Q&A pages, set GOOGLE_API_KEY in the environment or Streamlit secrets. Never commit credentials. These pages send the selected portfolio summary and prompts to Google.

## Model

The calculator assumes daily rebalancing, 252 trading days per year and a zero risk-free rate. Volatility uses the sample standard deviation of weighted daily returns. Growth compounds those returns without fees or taxes. Results illustrate model behavior and do not predict performance.
