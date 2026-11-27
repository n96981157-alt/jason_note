#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
article="$project_dir/devin-vs-factory-router-ai-coding-agent-comparison.md"
summary="$project_dir/../SUMMARY.md"

fail() {
    printf 'FAIL: %s\n' "$1" >&2
    exit 1
}

[[ -f "$article" ]] || fail "找不到正式文章：$article"
[[ ! -e "$project_dir/test.md" ]] || fail "test.md 尚未重新命名"

h1_count="$(rg -c '^# ' "$article")"
[[ "$h1_count" == "1" ]] || fail "文章必須只有一個 H1，目前為 $h1_count 個"

mapfile -t image_paths < <(sed -nE 's/.*!\[[^]]*\]\(([^ )]+)( "[^"]*")?\).*/\1/p' "$article")
(( ${#image_paths[@]} > 0 )) || fail "文章未包含圖片"

for image_path in "${image_paths[@]}"; do
    [[ "$image_path" != http://* && "$image_path" != https://* ]] || fail "仍有遠端圖片：$image_path"
    [[ "$image_path" == images/* ]] || fail "圖片不在 images/：$image_path"
    [[ -f "$project_dir/$image_path" ]] || fail "圖片檔不存在：$image_path"
done

summary_count="$(rg -c 'ai_agent/devin-vs-factory-router-ai-coding-agent-comparison\.md' "$summary" || true)"
[[ "$summary_count" == "1" ]] || fail "SUMMARY.md 應有且僅有一筆文章連結，目前為 $summary_count 筆"

if rg -n '软件|代码库|项目|仓库|优化|默认|支持|通过|用户|数据|网络|服务器|接口|异步|智能体|人工智能|质量|信息|程序员|反馈|创建|链接|账号|内存|线程|进程|日志|屏幕|鼠标' "$article"; then
    fail "文章仍含簡體中文用語"
fi

printf 'PASS: 正式檔名、Markdown 結構、本機圖片、繁體用語與 SUMMARY 索引均符合要求。\n'
