#!/usr/bin/env bash
set -euo pipefail

note="open-evolve-reproduction-notes.md"

echo "==> document checks"
if [[ ! -f "$note" ]]; then
  echo "FAIL: missing $note"
  exit 1
fi

required=(
  '^# OpenEvolve 復現筆記整理$'
  '^## 核心概念$'
  '^## 執行流程與模組$'
  '^## Fibonacci 最小複現$'
  '^## ICPC 改寫題實驗$'
  '^## 結論與限制$'
  'https://zhuanlan.zhihu.com/p/2070892500533909227'
)
for pattern in "${required[@]}"; do
  if ! rg -q "$pattern" "$note"; then
    echo "FAIL: missing required content: $pattern"
    exit 1
  fi
done

if [[ $(rg -c '^# ' "$note") -ne 1 ]]; then
  echo "FAIL: document must have exactly one H1 heading"
  exit 1
fi

if [[ $(rg -c '^```' "$note" || true) =~ ^[0-9]+$ ]]; then
  fence_count=$(rg -c '^```' "$note")
  if (( fence_count % 2 != 0 )); then
    echo "FAIL: unmatched Markdown code fence"
    exit 1
  fi
fi

echo "PASS: document structure and source link"
echo "==> all tests passed"
