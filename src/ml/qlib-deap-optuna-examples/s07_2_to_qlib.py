import operator, random
from deap import gp
import s07_1_gp_factor as m   # 重用 7.1 的 pset/hof（會先跑一次 7.1）

BIN = {"add": "+", "sub": "-", "mul": "*", "protected_div": "/"}
TS = {"ts_mean": "Mean", "ts_std": "Std", "ts_rank": "Rank"}

def to_qlib(tree):
    """遞迴走訪 DEAP PrimitiveTree → Qlib 表達式字串；遇到 cs_rank 回傳 None"""
    def walk(i):
        node = tree[i]
        if isinstance(node, gp.Terminal):
            v = node.value
            return (f"${v}" if isinstance(v, str) else str(v)), i + 1
        args, j = [], i + 1
        for _ in range(node.arity):
            a, j = walk(j); args.append(a)
        n = node.name
        if n in BIN:      return f"({args[0]}{BIN[n]}{args[1]})", j
        if n in TS:       return f"{TS[n]}({args[0]},{args[1]})", j
        if n == "ts_delta": return f"({args[0]}-Ref({args[0]},{args[1]}))", j
        if n == "id_int": return args[0], j
        if n == "cs_rank": raise ValueError("cs_rank")
        raise ValueError(n)
    try:
        return walk(0)[0]
    except ValueError:
        return None

for ind in m.hof:
    print(str(ind), "->", to_qlib(ind))

# 驗證轉出來的字串 Qlib 能算
import qlib
from qlib.constant import REG_CN
from qlib.data import D
from qcfg import PROVIDER
qlib.init(provider_uri=PROVIDER, region=REG_CN)
random.seed(1)
exprs = [e for e in (to_qlib(m.toolbox.individual()) for _ in range(30)) if e][:8]
df = D.features(["SH600000"], exprs, start_time="2020-06-01", end_time="2020-06-05")
print("Qlib 可計算的轉換結果數:", df.shape[1]); print(exprs[:3])
