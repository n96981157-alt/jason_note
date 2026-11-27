"""產生 40 檔假股票 CSV（2014~2020），供 dump_bin.py 轉成 Qlib 格式"""
import os, numpy as np, pandas as pd
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".work", "qdata", "csv")
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(0)
idx = pd.bdate_range("2014-01-01", "2020-12-31")
for i in range(40):
    r = rng.normal(0.0003, 0.02, len(idx)); c = 100 * np.exp(np.cumsum(r))
    o = c * (1 + rng.normal(0, 0.005, len(idx))); h = np.maximum(o, c) * 1.005; l = np.minimum(o, c) * 0.995
    v = rng.lognormal(12, 0.5, len(idx))
    pd.DataFrame(dict(date=idx.strftime("%Y-%m-%d"), open=o, high=h, low=l, close=c, volume=v,
                      vwap=(h + l + c) / 3, factor=1.0)).to_csv(f"{out}/SH6{i:05d}.csv", index=False)
