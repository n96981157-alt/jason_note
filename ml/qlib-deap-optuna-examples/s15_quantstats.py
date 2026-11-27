import os, quantstats as qs
from common import ma_returns, close
os.makedirs("out", exist_ok=True)
strategy_returns = ma_returns(20, 60); bench_returns = close.pct_change().fillna(0)
qs.reports.html(strategy_returns, benchmark=bench_returns, output="out/report.html")
print("report size:", os.path.getsize("out/report.html"))
