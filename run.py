import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from common import fetch, publish

p = fetch("market2.csv","https://raw.githubusercontent.com/datasets/s-and-p-500/master/data/data.csv")
d = pd.read_csv(p, parse_dates=["Date"]).set_index("Date").SP500.loc["1950":].iloc[:-1]
r = d.pct_change(fill_method=None)
x = pd.DataFrame({"ret":r,"momentum_3":d.pct_change(3),"momentum_12":d.pct_change(12),"vol_6":r.rolling(6).std(),"vol_12":r.rolling(12).std(),"downside_12":r.clip(upper=0).abs().rolling(12).mean()})
x["next_return"] = r.shift(-1)
x["next_abs_return"] = r.abs().shift(-1)
x=x.dropna()
rows=[]
for i in range(240,len(x)):
    # Purge one row so all training outcomes are known before the current feature date.
    train=x.iloc[i-240:i-1]
    test=x.iloc[[i]]
    cols=x.columns[:6]
    rule = make_pipeline(StandardScaler(),Ridge(alpha=20)).fit(train[cols],train.next_return)
    vol = make_pipeline(StandardScaler(),Ridge(alpha=20)).fit(train[cols],train.next_abs_return)
    signals = {"long_flat_ridge":int(rule.predict(test[cols])[0]>0),
               "momentum_12":int(test.momentum_12.iloc[0]>0),"passive":1}
    rows.append({"date":test.index[0].strftime("%Y-%m"),"next_return":float(test.next_return.iloc[0]),
                 "realized_abs_return":float(test.next_abs_return.iloc[0]),"ridge_abs_return":max(0,float(vol.predict(test[cols])[0])),
                 "historical_abs_return":float(train.next_abs_return.mean()), **signals})
res=pd.DataFrame(rows)
def performance(weights,cost):
    amount=(res.next_return*weights - weights.diff().fillna(weights)*0).to_numpy()
    changes=np.abs(weights.diff().fillna(weights))
    net=amount-cost*changes
    wealth=(1+net).cumprod()
    return {"annualized_growth_proxy":float(wealth.iloc[-1]**(12/len(wealth))-1),
            "annualized_volatility":float(net.std()*12**.5),
            "max_drawdown":float((wealth/wealth.cummax().clip(lower=1)-1).min()),
            "turnover":float(changes.sum())}
metrics={f"{bps} bps":{s:performance(res[s],bps/10000) for s in ["long_flat_ridge","momentum_12","passive"]} for bps in [0,25,100]}
mae={key:float(mean_absolute_error(res.realized_abs_return,res[key])) for key in ["ridge_abs_return","historical_abs_return"]}
high = res.ridge_abs_return >= res.ridge_abs_return.rolling(60,min_periods=60).quantile(.8).shift(1)
regimes={"predicted_high_volatility_n":int(high.sum()),"mean_realized_abs_return_when_high":float(res.loc[high,"realized_abs_return"].mean()),
         "mean_realized_abs_return_other_later_months":float(res.loc[~high & (res.index>=60),"realized_abs_return"].mean())}
publish("Volatility regime and signal backtest",{"held_out_months":len(res),"feature_period":[res.date.iloc[0],res.date.iloc[-1]],
"walk_forward": "239 preceding known outcomes in a rolling 240-row window. Fixed ridge hyperparameter, lagged features only. Forecast is for next month.",
"volatility_proxy_mae":mae,"volatility_regimes":regimes,"strategy_cost_comparison":metrics,
"limitations":"Shiller monthly average price indices are not execution prices. Returns are research proxies excluding dividends, cash yield, fees other than stated turnover cost, and taxes. No timestamped vintage, intramonth microstructure, or live trading."})
