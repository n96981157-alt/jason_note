#!/usr/bin/env bash
# 用法：在此資料夾外層建 .venv 並安裝套件後執行 ./run_all.sh
set -uo pipefail
cd "$(dirname "$0")"
export MLFLOW_DISABLE_AGENT_HINT=1
mkdir -p out
mkdir -p .work; QDIR=$(pwd)/.work/qdata/qlib
if [ ! -d "$QDIR" ]; then
  python gen_qlib_data.py
  [ -d .work/qlib-src ] || git clone -q --depth 1 https://github.com/microsoft/qlib.git .work/qlib-src
  python .work/qlib-src/scripts/dump_bin.py dump_all --data_path .work/qdata/csv --qlib_dir "$QDIR" \
    --include_fields open,high,low,close,volume,vwap,factor --date_field_name date
fi
sed "s|__QLIB_DATA__|$QDIR|" workflow_lgb.yaml > out/workflow_lgb.yaml
fail=0
for f in s06_3_ga_ma s07_1_gp_factor s07_2_to_qlib s08_3_optuna s09_3_prune s13_deap_adv s14_optuna_adv \
         s15_hyperopt s15_skopt s15_nevergrad s15_flaml s15_pymoo s15_pygad s15_gplearn \
         s15_alphalens s15_vectorbt s15_quantstats s15_ray q02_4_read q04_2_handler q03_2_python q09_optuna_qlib; do
  if timeout 900 python -W ignore "$f.py" > "out/$f.log" 2>&1; then echo "PASS $f"; else echo "FAIL $f"; fail=1; fi
done
if qrun out/workflow_lgb.yaml > out/qrun.log 2>&1; then echo "PASS qrun"; else echo "FAIL qrun"; fail=1; fi
exit $fail
