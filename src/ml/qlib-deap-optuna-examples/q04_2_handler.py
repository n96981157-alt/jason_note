import qlib
from qlib.constant import REG_CN
from qlib.contrib.data.handler import Alpha158
from qcfg import PROVIDER, handler_kwargs
qlib.init(provider_uri=PROVIDER, region=REG_CN)
class MyAlpha(Alpha158):
    def get_feature_config(self):
        fields, names = super().get_feature_config()
        fields += ["($close-Mean($close,20))/Std($close,20)",
                   "Corr($close/Ref($close,1), Log($volume+1), 10)",
                   "($high-$low)/$open"]
        names += ["ZSCORE20", "PV_CORR10", "AMP"]
        return fields, names
    def get_label_config(self):
        return ["Ref($close, -2)/Ref($close, -1) - 1"], ["LABEL0"]
h = MyAlpha(**handler_kwargs)
df = h.fetch(col_set="feature")
print("特徵數:", df.shape[1], "最後三個:", list(df.columns[-3:]))
