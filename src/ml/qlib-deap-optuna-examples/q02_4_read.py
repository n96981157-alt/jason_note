import qlib
from qlib.constant import REG_CN
from qlib.data import D
from qcfg import PROVIDER
qlib.init(provider_uri=PROVIDER, region=REG_CN)
print(D.calendar(start_time="2020-01-01", end_time="2020-01-10"))
instruments = D.instruments("all")
df = D.features(instruments, fields=["$close", "$volume", "$close/Ref($close,1)-1", "Mean($close,20)"],
                start_time="2020-01-01", end_time="2020-12-31")
print(df.head()); print(df.index.names)
# 4.1 運算子抽測
ops = ["Ref($close,5)", "Mean($close,20)", "Std($close,20)", "Rank($close,20)", "IdxMax($close,20)",
       "Quantile($close,20,0.8)", "Corr($close,$volume,10)", "Slope($close,20)", "Rsquare($close,20)",
       "Resi($close,20)", "EMA($close,12)", "WMA($close,12)", "Abs($close)", "Log($volume+1)",
       "Sign($close-$open)", "Power($close,2)", "If($close>$open,1,0)", "Greater($close,$open)", "Med($close,5)"]
d2 = D.features(["SH600000"], ops, start_time="2020-06-01", end_time="2020-06-05")
print("4.1 運算子全部可用:", d2.shape)
