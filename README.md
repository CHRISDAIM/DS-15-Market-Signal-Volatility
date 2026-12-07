# Volatility regime and signal backtest

Test whether lagged price features improve a volatility proxy and compare long/flat directional signals after a turnover-cost sensitivity.

[Open the report source](docs/index.html) · [Read machine-readable results](docs/results.json)

## Reproduce

Using Python 3.11+, run:

```sh
python -m venv .venv
# Activate .venv (Windows PowerShell: .venv/Scripts/Activate.ps1)
pip install -r requirements.txt
python run.py
python -m unittest discover
python -m http.server 8000 --directory docs
```

Open http://127.0.0.1:8000 for the static interface. No server or dashboard hosting is implied. Data are downloaded locally, not committed; use `DATA_CACHE` to reuse an input snapshot. Digests and URLs are recorded with results. Upstream series can be revised, so output is only identical with the same input hashes.

## Data

[Robert Shiller's data](http://www.econ.yale.edu/~shiller/data.htm), accessed via [DataHub dataset mirror](https://github.com/datasets/s-and-p-500).

## Limitations

Shiller monthly average price indices are not execution prices. Returns are research proxies excluding dividends, cash yield, fees other than stated turnover cost, and taxes. No timestamped vintage, intramonth microstructure, or live trading.

## Monitoring plan

Monitor next-month volatility error and turnover by vintage. Only promote a revised signal after a new out-of-sample comparison; no trading recommendation.

This is a portfolio research prototype, not a production decision system.
