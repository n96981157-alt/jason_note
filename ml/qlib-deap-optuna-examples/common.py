import numpy as np
import pandas as pd

np.random.seed(0)
close = pd.Series(100 * np.exp(np.cumsum(np.random.randn(2000) * 0.01)),
                  index=pd.bdate_range("2015-01-01", periods=2000))

def ma_returns(fast, slow, close=close):
    ma_f = close.rolling(fast).mean()
    ma_s = close.rolling(slow).mean()
    pos = (ma_f > ma_s).astype(int).shift(1).fillna(0)
    ret = close.pct_change().fillna(0) * pos
    ret -= pos.diff().abs().fillna(0) * 0.001
    return ret

def backtest_ma(fast, slow, close=close):
    if fast >= slow:
        return -10.0
    ret = ma_returns(fast, slow, close)
    if ret.std() == 0:
        return -10.0
    return ret.mean() / ret.std() * np.sqrt(252)

def sharpe(fast, slow):
    return backtest_ma(fast, slow)

def max_dd(fast, slow):
    if fast >= slow:
        return 1.0
    eq = (1 + ma_returns(fast, slow)).cumprod()
    return float((1 - eq / eq.cummax()).max())

def make_panel(n_days=500, n_stocks=50, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2018-01-01", periods=n_days)
    cols = [f"S{i:03d}" for i in range(n_stocks)]
    r = rng.normal(0, 0.02, (n_days, n_stocks))
    c = pd.DataFrame(100 * np.exp(np.cumsum(r, 0)), idx, cols)
    o = c.shift(1).fillna(c) * (1 + rng.normal(0, 0.005, c.shape))
    h = np.maximum(o, c) * (1 + abs(rng.normal(0, 0.005, c.shape)))
    l = np.minimum(o, c) * (1 - abs(rng.normal(0, 0.005, c.shape)))
    v = pd.DataFrame(rng.lognormal(10, 1, c.shape), idx, cols)
    label = c.shift(-2) / c.shift(-1) - 1
    return {"open": o, "high": h, "low": l, "close": c, "volume": v, "label": label}

def make_xy(n=3000, k=10, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, k))
    y = X[:, 0] * 0.5 - X[:, 1] * X[:, 2] * 0.3 + rng.normal(0, 0.5, n)
    s = int(n * 0.7)
    return X[:s], y[:s], X[s:], y[s:]
