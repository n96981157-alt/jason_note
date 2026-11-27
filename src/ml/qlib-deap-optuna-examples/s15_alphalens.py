import alphalens as al
import matplotlib; matplotlib.use("Agg")
from common import make_panel
p = make_panel()
price_df = p["close"]
my_factor_series = (price_df / price_df.shift(5) - 1).stack()
my_factor_series.index.names = ["date", "asset"]
factor_data = al.utils.get_clean_factor_and_forward_returns(factor=my_factor_series, prices=price_df,
                                                            quantiles=5, periods=(1, 5, 10))
print(al.performance.factor_information_coefficient(factor_data).mean())
al.tears.create_full_tear_sheet(factor_data)
print("tear sheet OK")
