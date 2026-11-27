"""產生 Qlib × DEAP × Optuna 指南用的 4 張 diagram-design 風格圖（HTML + inline SVG）"""
import math
import os
import sys
import unicodedata

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

PAPER, INK, MUTED, SOFT = "#f5f5f5", "#2d3142", "#4f5d75", "#5a6580"
ACC, ACC_TINT, LINK = "#bf4520", "rgba(191,69,32,0.08)", "#2e5aa8"
SANS = "'Geist', 'Noto Sans TC', 'PingFang TC', 'Microsoft JhengHei', sans-serif"
MONO = "'Geist Mono', ui-monospace, monospace"
SERIF_I = "'Instrument Serif', 'Noto Serif TC', serif"


def tw(s, size, mono=False):
    """style-guide 寬度預算：全形 1em，其餘 0.60em(sans)/0.62em(mono)"""
    w = 0.0
    for ch in s:
        if unicodedata.combining(ch):
            continue
        w += size if unicodedata.east_asian_width(ch) in ("W", "F") else size * (0.62 if mono else 0.60)
    return w


def is_cjk(s):
    return any(unicodedata.east_asian_width(c) in ("W", "F") for c in s)


def r4(v):
    return int(4 * math.ceil(v / 4))


def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Noto+Serif:ital@0;1&family=Noto+Sans+TC:wght@400;500;600&family=Noto+Serif+TC:wght@400&display=swap" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Geist', 'Noto Sans TC', system-ui, sans-serif;
      background: #f5f5f5; color: #2d3142;
      min-height: 100vh; display: flex; align-items: center; justify-content: center;
      padding: 3rem 2rem;
    }}
    .frame {{ max-width: 1280px; width: 100%; }}
    .diagram-container {{ width: 100%; overflow-x: auto; }}
    .eyebrow {{ font-family: 'Geist Mono', ui-monospace, monospace; font-size: 0.66rem; font-weight: 500;
      letter-spacing: 0.18em; text-transform: uppercase; color: #4f5d75; margin-bottom: 0.5rem; }}
    h1 {{ font-family: 'Instrument Serif', 'Noto Serif TC', serif; font-size: clamp(1.5rem, 2.4vw + 0.75rem, 2rem);
      font-weight: 400; letter-spacing: -0.02em; line-height: 1.15; color: #2d3142; margin-bottom: 1.5rem; }}
    svg {{ width: 100%; min-width: {vw}px; display: block; }}
    @media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{title}</h1>
    <div class="diagram-container">
      <svg viewBox="0 0 {vw} {vh}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
        <title id="{slug}-title">{title}</title>
        <desc id="{slug}-desc">{desc}</desc>
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#4f5d75"/></marker>
          <marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#bf4520"/></marker>
          <marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#2e5aa8"/></marker>
          <marker id="arrow-soft" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#5a6580"/></marker>
        </defs>
        <rect width="100%" height="100%" fill="#f5f5f5"/>
"""
TAIL = """      </svg>
    </div>
  </div>
</body>
</html>
"""


def page(slug, eyebrow, title, desc, vw, vh, body):
    html = HEAD.format(slug=slug, eyebrow=eyebrow, title=title, desc=desc, vw=vw, vh=vh) + body + TAIL
    with open(os.path.join(OUT, f"{slug}.html"), "w", encoding="utf-8") as fh:
        fh.write(html)


def text(x, y, s, size=12, fill=INK, weight=None, family=None, anchor="middle", extra=""):
    family = family or SANS
    w = f' font-weight="{weight}"' if weight else ""
    return (f'        <text x="{f(x)}" y="{f(y)}" fill="{fill}" font-size="{size}"{w} '
            f'font-family="{family}" text-anchor="{anchor}"{extra}>{s}</text>\n')


def label(cx, cy, s):
    """箭頭標籤：Latin → 8px mono 大寫；中文 → 12px sans 500（style-guide 中文規則）。回傳 (svg, 寬, 高)"""
    if is_cjk(s):
        w = r4(tw(s, 12) + 8)
        h = 16
        svg = (f'        <rect x="{f(cx - w / 2)}" y="{f(cy - h / 2)}" width="{w}" height="{h}" rx="2" fill="{PAPER}"/>\n'
               + text(cx, cy + 4, s, 12, SOFT, 500))
    else:
        w = r4(tw(s, 8, True) + 0.06 * 8 * len(s) + 8)
        h = 12
        svg = (f'        <rect x="{f(cx - w / 2)}" y="{f(cy - h / 2)}" width="{w}" height="{h}" rx="2" fill="{PAPER}"/>\n'
               + text(cx, cy + 3, s, 8, SOFT, None, MONO, extra=' letter-spacing="0.06em"'))
    return svg, w, h


def node(x, y, w, h, name, sub, tag, kind="backend"):
    fill, stroke, tagc = {
        "backend": ("#ffffff", INK, "rgba(45,49,66,0.40)"),
        "focal": (ACC_TINT, ACC, "rgba(191,69,32,0.40)"),
        "input": ("rgba(79,93,117,0.10)", SOFT, "rgba(90,101,128,0.40)"),
    }[kind]
    tagw = r4(tw(tag, 7, True) + 0.08 * 7 * len(tag) + 8)
    namec = ACC if kind == "focal" else INK
    cx = x + w / 2
    return (f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>\n'
            f'        <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>\n'
            f'        <rect x="{x + 8}" y="{y + 6}" width="{tagw}" height="12" rx="2" fill="transparent" stroke="{tagc}" stroke-width="0.8"/>\n'
            + text(x + 8 + tagw / 2, y + 15, tag, 7, stroke, None, MONO, extra=' letter-spacing="0.08em"')
            + text(cx, y + h / 2 + 6, name, 12, namec, 600)
            + text(cx, y + h / 2 + 22, sub, 9, MUTED, None, MONO))


# ─────────────────────────────── 1. 三工具串接（Architecture）
def d1():
    H, Y = 72, 96
    A = (40, Y, 160)
    B = (248, Y, 160)
    C = (488, Y, 184)
    D = (752, Y, 184)
    E = (488, 304, 184)
    vw, vh = 1000, E[1] + H + 48
    cy = Y + H / 2
    b = ""
    # zone（Qlib）
    zx, zy, zw, zh = 464, Y - 32, 496, H + 32 + 24
    b += (f'        <rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="8" fill="rgba(45,49,66,0.02)" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>\n'
          f'        <rect x="{zx + 12}" y="{zy + 4}" width="40" height="12" rx="2" fill="{PAPER}"/>\n'
          + text(zx + 32, zy + 13, "QLIB", 7, SOFT, None, MONO, extra=' letter-spacing="0.14em"')
          .replace('font-size="7"', 'font-size="7"'))
    # 箭頭（先畫線）
    b += f'        <line x1="{A[0] + A[2]}" y1="{cy}" x2="{B[0]}" y2="{cy}" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#arrow)"/>\n'
    b += f'        <line x1="{B[0] + B[2]}" y1="{cy}" x2="{C[0]}" y2="{cy}" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#arrow)"/>\n'
    b += f'        <line x1="{C[0] + C[2]}" y1="{cy}" x2="{D[0]}" y2="{cy}" stroke="{MUTED}" stroke-width="1.2" marker-end="url(#arrow)"/>\n'
    dcx = D[0] + D[2] / 2
    ecy = E[1] + H / 2
    b += (f'        <path d="M{dcx},{Y + H} V{ecy - 8} Q{dcx},{ecy} {dcx - 8},{ecy} H{E[0] + E[2]}" fill="none" '
          f'stroke="{MUTED}" stroke-width="1.2" marker-end="url(#arrow)"/>\n')
    ccx = C[0] + C[2] / 2
    b += f'        <line x1="{ccx}" y1="{E[1]}" x2="{ccx}" y2="{Y + H}" stroke="{ACC}" stroke-width="1.2" marker-end="url(#arrow-accent)"/>\n'
    # 標籤：水平線上方 8px 間隙；垂直線旁 8px
    s, w, h = label((B[0] + B[2] + C[0]) / 2, cy - 8 - 8, "因子公式"); b += s
    s, w, h = label((C[0] + C[2] + D[0]) / 2, cy - 8 - 8, "預測分數"); b += s
    lw = r4(tw("績效指標", 12) + 8)
    s, w, h = label(dcx + 8 + lw / 2, (zy + zh + ecy) / 2, "績效指標"); b += s
    lw = r4(tw("最佳參數", 12) + 8)
    s, w, h = label(ccx - 8 - lw / 2, (zy + zh + E[1]) / 2, "最佳參數"); b += s
    # 節點
    b += node(A[0], A[1], A[2], H, "原始行情", "OHLCV · CSV", "DATA", "input")
    b += node(B[0], B[1], B[2], H, "DEAP 挖因子", "gp · Rank IC", "DEAP")
    b += node(C[0], C[1], C[2], H, "模型訓練", "LGBModel · Alpha158", "MODEL", "focal")
    b += node(D[0], D[1], D[2], H, "回測分析", "TopkDropout · IC", "BACKTEST")
    b += node(E[0], E[1], E[2], H, "Optuna 調參", "TPE · NSGA-II", "OPTUNA")
    # callout
    b += text(E[0] - 40, E[1] + 42, "在 valid 期調參，test 期只回測一次", 14, INK, None, SERIF_I, "end", ' font-style="italic"')
    page("qlib-pipeline", "Architecture · Qlib × DEAP × Optuna", "三工具分工與串接",
         "DEAP 從原始行情挖出因子公式交給 Qlib 訓練模型，模型分數進回測，回測績效回饋給 Optuna 調出最佳參數再送回模型訓練。",
         vw, vh, b)


# ─────────────────────────────── 2. DEAP 演化迴圈（Loop）
def d2():
    stations = [
        ("族群 Population", "toolbox.population", False),
        ("評分 Evaluate", "Rank IC / Sharpe", True),
        ("選擇 Select", "selTournament", False),
        ("交配 Crossover", "cxOnePoint", False),
        ("突變 Mutate", "mutUniform", False),
    ]
    N, R, sw, sh, hw, hh, margin = len(stations), 240, 160, 64, 200, 104, 64
    # 先以 (0,0) 為圓心算範圍再平移
    raw = []
    for k in range(N):
        th = math.radians(-90 + k * 360 / N)
        raw.append((R * math.cos(th), R * math.sin(th)))
    minx = min(x for x, _ in raw) - sw / 2 - margin
    maxx = max(x for x, _ in raw) + sw / 2 + margin
    miny = min(y for _, y in raw) - sh / 2 - margin
    maxy = max(y for _, y in raw) + sh / 2 + margin
    minx, miny = min(minx, -R - margin), min(miny, -R - margin)
    maxx, maxy = max(maxx, R + margin), max(maxy, R + margin)
    cx, cy = r4(-minx), r4(-miny)
    vw, vh = r4(cx + maxx), r4(cy + maxy)
    rects = []
    for k, (x, y) in enumerate(raw):
        rx = round((cx + x - sw / 2) / 4) * 4
        ry = round((cy + y - sh / 2) / 4) * 4
        rects.append((rx, ry))
    # 對稱修正：k 與 N-k 鏡像
    for k in range(1, (N + 1) // 2):
        j = N - k
        rects[j] = (2 * cx - rects[k][0] - sw, rects[k][1])
    rects[0] = (cx - sw / 2, rects[0][1])

    def ang(px, py):
        return math.atan2(py - cy, px - cx) % (2 * math.pi)

    def inter(rx, ry):
        pts = []
        for xe in (rx, rx + sw):
            d = R * R - (xe - cx) ** 2
            if d >= 0:
                for s in (1, -1):
                    yy = cy + s * math.sqrt(d)
                    if ry <= yy <= ry + sh:
                        pts.append((xe, yy))
        for ye in (ry, ry + sh):
            d = R * R - (ye - cy) ** 2
            if d >= 0:
                for s in (1, -1):
                    xx = cx + s * math.sqrt(d)
                    if rx <= xx <= rx + sw:
                        pts.append((xx, ye))
        return pts

    entry, exit_ = [], []
    for k, (rx, ry) in enumerate(rects):
        th = math.radians(-90 + k * 360 / N) % (2 * math.pi)
        pts = inter(rx, ry)
        diff = lambda p: ((ang(*p) - th + math.pi) % (2 * math.pi)) - math.pi
        entry.append(min((p for p in pts if diff(p) < 0), key=lambda p: -diff(p)))
        exit_.append(min((p for p in pts if diff(p) > 0), key=diff))
    b = ""
    for k in range(N):
        j = (k + 1) % N
        sx, sy = exit_[k]
        pe = math.atan2(entry[j][1] - cy, entry[j][0] - cx) - 1.2 / R
        ex, ey = cx + R * math.cos(pe), cy + R * math.sin(pe)
        b += (f'        <path d="M{f(sx)} {f(sy)} A{R} {R} 0 0 1 {f(ex)} {f(ey)}" fill="none" stroke="{MUTED}" '
              f'stroke-width="1.2" marker-end="url(#arrow)"/>\n')
    # 回寫 spoke：每代族群 hof.update(population)
    k = 0
    rx, ry = rects[k]
    pcx, pcy = rx + sw / 2, ry + sh / 2
    ux, uy = cx - pcx, cy - pcy
    L = math.hypot(ux, uy); ux, uy = ux / L, uy / L      # 指向中心
    def bd(vx, vy, a, bb):
        c = []
        if abs(vx) > 1e-9: c.append(a / abs(vx))
        if abs(vy) > 1e-9: c.append(bb / abs(vy))
        return min(c)
    ds = bd(ux, uy, sw / 2, sh / 2)
    dh = bd(ux, uy, hw / 2, hh / 2)
    s0 = (pcx + ds * ux, pcy + ds * uy)
    e0 = (cx - (dh + 6) * ux, cy - (dh + 6) * uy)
    b += (f'        <path d="M{f(s0[0])} {f(s0[1])} L{f(e0[0])} {f(e0[1])}" fill="none" stroke="{SOFT}" stroke-width="1.2" '
          f'stroke-dasharray="5,4" marker-end="url(#arrow-soft)"/>\n')
    # 標籤放在 spoke 下方（法向量），與線保持 8px
    mx, my = (s0[0] + e0[0]) / 2, (s0[1] + e0[1]) / 2
    nx, ny = -uy, ux
    if ny < 0: nx, ny = -nx, -ny
    lw, lh = r4(tw("每代更新", 12) + 8), 16
    off = 8 + abs(nx) * lw / 2 + abs(ny) * lh / 2
    s, _, _ = label(mx + nx * off, my + ny * off, "每代更新"); b += s
    # 站點
    for k, ((rx, ry), (name, sub, foc)) in enumerate(zip(rects, stations)):
        fill, stroke, nc = (ACC_TINT, ACC, ACC) if foc else (PAPER, INK, INK)
        b += f'        <rect x="{f(rx)}" y="{f(ry)}" width="{sw}" height="{sh}" rx="6" fill="{PAPER}"/>\n'
        b += f'        <rect x="{f(rx)}" y="{f(ry)}" width="{sw}" height="{sh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>\n'
        b += text(rx + sw / 2, ry + 28, name, 12, nc, 600)
        b += text(rx + sw / 2, ry + 48, sub, 9, MUTED, None, MONO)
    # Hub
    b += f'        <rect x="{cx - hw / 2}" y="{cy - hh / 2}" width="{hw}" height="{hh}" rx="8" fill="{INK}"/>\n'
    b += text(cx, cy - 6, "HallOfFame", 14, PAPER, 600)
    b += text(cx, cy + 18, "保留歷代最佳個體", 12, PAPER, 500)
    page("deap-loop", "Loop · DEAP 演化", "DEAP 演化迴圈",
         "DEAP 每一代依序做族群、評分、選擇、交配、突變，再回到新族群；每一代族群都會更新中央的 HallOfFame，保留歷代最佳個體。",
         vw, vh, b)


# ─────────────────────────────── 3. Qlib 工作流（Steps）
ICONS = {
    "database": '<path d="M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0" /> <path d="M4 6v6a8 3 0 0 0 16 0v-6" /> <path d="M4 12v6a8 3 0 0 0 16 0v-6" />',
    "pipeline": '<path d="M5 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" /> <path d="M5 6a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" /> <path d="M15 12a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" /> <path d="M7 8l0 8" /> <path d="M7 8a4 4 0 0 0 4 4h4" />',
    "volume": '<path d="M7 21h10a2 2 0 0 0 2 -2v-14a2 2 0 0 0 -2 -2h-6.172a2 2 0 0 0 -1.414 .586l-3.828 3.828a2 2 0 0 0 -.586 1.414v10.172a2 2 0 0 0 2 2" /> <path d="M13 6v2" /> <path d="M16 6v2" /> <path d="M10 7v1" />',
    "robot": '<path d="M6 6a2 2 0 0 1 2 -2h8a2 2 0 0 1 2 2v4a2 2 0 0 1 -2 2h-8a2 2 0 0 1 -2 -2l0 -4" /> <path d="M12 2v2" /> <path d="M9 12v9" /> <path d="M15 12v9" /> <path d="M5 16l4 -2" /> <path d="M15 14l4 2" /> <path d="M9 18h6" /> <path d="M10 8v.01" /> <path d="M14 8v.01" />',
    "search": '<path d="M3 10a7 7 0 1 0 14 0a7 7 0 1 0 -14 0" /> <path d="M21 21l-6 -6" />',
    "monitoring": '<path d="M4 19l16 0" /> <path d="M4 15l4 -6l4 2l4 -5l4 4" />',
    "log": '<path d="M14 3v4a1 1 0 0 0 1 1h4" /> <path d="M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2" /> <path d="M9 9l1 0" /> <path d="M9 13l6 0" /> <path d="M9 17l6 0" />',
}


FOC = ' data-focal="true"'


def d3():
    steps = [
        ("資料 Data", "database", ["二進位行情資料", "D.features 讀取"]),
        ("因子 Handler", "pipeline", ["Alpha158 內建", "158 個因子"]),
        ("切分 Dataset", "volume", ["依時間切三段", "train·valid·test"]),
        ("模型 Model", "robot", ["LGBModel 訓練", "預測隔日報酬"]),
        ("策略 Strategy", "search", ["TopkDropout", "選前 K 檔輪動"]),
        ("回測 Backtest", "monitoring", ["手續費、漲跌停", "模擬成交"]),
        ("紀錄 Recorder", "log", ["MLflow 存結果", "IC、報酬、MDD"]),
    ]
    focal = 3
    vw, outer = 1280, 80
    n = len(steps)
    stw = min(224, 4 * ((vw - 2 * outer) // (4 * n)))
    sx0 = (vw - n * stw) / 2
    num_y, g1, g2, rail_y, rail_h = 56, 76, 112, 132, 48
    mcy, title_y, d1y, d2y = rail_y + rail_h / 2, 252, 280, 300
    vh = 340
    b = '        <g aria-hidden="true">\n'
    for i in range(n):
        x = sx0 + i * stw
        if i == focal:
            b += (f'          <rect x="{f(x)}" y="{rail_y}" width="{stw}" height="{rail_h}" fill="{ACC_TINT}" data-role="rail" data-step="s{i+1}" data-index="{i+1}" data-focal="true"/>\n'
                  f'          <line x1="{f(x)}" y1="{rail_y + 0.5}" x2="{f(x + stw)}" y2="{rail_y + 0.5}" stroke="{ACC}" stroke-width="1"/>\n'
                  f'          <line x1="{f(x)}" y1="{rail_y + rail_h - 0.5}" x2="{f(x + stw)}" y2="{rail_y + rail_h - 0.5}" stroke="{ACC}" stroke-width="1"/>\n')
        else:
            op = "0.05" if i % 2 == 0 else "0.09"
            b += f'          <rect x="{f(x)}" y="{rail_y}" width="{stw}" height="{rail_h}" fill="rgba(45,49,66,{op})" data-role="rail" data-step="s{i+1}" data-index="{i+1}"/>\n'
    b += "        </g>\n"
    for i, (title, icon, desc) in enumerate(steps):
        cxs = sx0 + i * stw + stw / 2
        foc = i == focal
        c = ACC if foc else INK
        b += text(cxs, num_y, f"{i+1:02d}", 8, ACC if foc else MUTED, 600, MONO, extra=f' letter-spacing="0.14em" data-role="number" data-step="s{i+1}"')
        b += f'        <line x1="{f(cxs)}" y1="{g1}" x2="{f(cxs)}" y2="{g2}" stroke="{ACC if foc else "#bfc0c0"}" stroke-width="1"/>\n'
        b += f'        <circle cx="{f(cxs)}" cy="{f(mcy)}" r="36" fill="{PAPER}"/>\n'
        b += (f'        <circle cx="{f(cxs)}" cy="{f(mcy)}" r="36" fill="{ACC_TINT if foc else PAPER}" stroke="{c}" stroke-width="1" '
              f'data-role="medallion" data-step="s{i+1}"{FOC if foc else ""}/>\n')
        b += (f'        <g aria-hidden="true" transform="translate({f(cxs - 12)},{f(mcy - 12)})" color="{c}"><svg width="24" height="24" viewBox="0 0 24 24" '
              f'fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</svg></g>\n')
        b += text(cxs, title_y, title, 12, c, 600)
        for k, line in enumerate(desc):
            b += text(cxs, d1y if k == 0 else d2y, line, 12, MUTED)
    page("qlib-workflow", "Steps · Qlib 工作流", "Qlib 工作流七步驟",
         "Qlib 依序把資料、因子 Handler、Dataset 切分、模型訓練、選股策略、回測、實驗紀錄串成一條流水線，模型訓練是核心步驟。",
         vw, vh, b)


# ─────────────────────────────── 4. 資料切分（Gantt）
def d4():
    vw = 1040
    lx, tx0, tx1 = 20, 220, 1000
    y0, y1 = 2008.0, 2021.0
    X = lambda yr: tx0 + (yr - y0) * (tx1 - tx0) / (y1 - y0)
    axis_y, sep_y, row0, rh = 76, 84, 96, 40
    tasks = [
        ("DEAP 挖因子", 2008.0, 2015.0, "Rank IC − λ·len", False),
        ("因子去相關篩選", 2015.0, 2017.0, "corr < 0.7", False),
        ("Optuna 調模型", 2015.0, 2017.0, "valid Rank IC", False),
        ("Optuna 調策略", 2015.0, 2017.0, "topk · n_drop", False),
        ("最終回測", 2017.0, 2020.6, "只跑一次", True),
    ]
    rows_end = row0 + rh * len(tasks)
    vh = rows_end + 72
    phases = [("TRAIN", 2008.0, 2015.0, "2008–2014"), ("VALID", 2015.0, 2017.0, "2015–2016"),
              ("TEST", 2017.0, 2020.6, "2017–2020.08")]
    b = ""
    for name, a, z, span in phases:
        xa, xz = X(a), X(z)
        b += (f'        <rect x="{f(xa)}" y="{sep_y}" width="{f(xz - xa)}" height="{rows_end + 8 - sep_y}" '
              f'fill="rgba(45,49,66,{"0.05" if name == "VALID" else "0.02"})" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>\n')
        b += text((xa + xz) / 2, 36, name, 8, INK, 600, MONO, extra=' letter-spacing="0.18em"')
        b += text((xa + xz) / 2, 52, span, 9, MUTED, None, MONO)
    for yr in range(2008, 2022):
        x = X(yr)
        b += text(x, axis_y, str(yr), 8, SOFT, None, MONO, extra=' letter-spacing="0.06em"')
    b += f'        <line x1="{tx0}" y1="{sep_y}" x2="{tx1}" y2="{sep_y}" stroke="#bfc0c0" stroke-width="1"/>\n'
    for i, (name, a, z, inbar, foc) in enumerate(tasks):
        ry = row0 + i * rh
        b += text(lx, ry + 25, name, 12, ACC if foc else INK, 600, anchor="start")
        xa, xz = X(a) + 4, X(z) - 4
        fill, stroke = ("rgba(191,69,32,0.12)", ACC) if foc else ("rgba(79,93,117,0.15)", MUTED)
        b += f'        <rect x="{f(xa)}" y="{ry + 8}" width="{f(xz - xa)}" height="24" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>\n'
        cjk = is_cjk(inbar)
        b += text(xa + 8, ry + 24, inbar, 12 if cjk else 9, ACC if foc else INK, 600 if cjk else None, SANS if cjk else MONO, "start")
    # callout
    tx = X(2017.0) + 4
    b += text(tx1, rows_end + 44, "看過 test 再回頭調參，等於拿考卷答案練習", 14, ACC, None, SERIF_I, "end", ' font-style="italic"')
    b += (f'        <path d="M{f(X(2018.8))} {rows_end + 30} Q{f(X(2018.8))} {rows_end + 12} {f(X(2018.8))} {rows_end - 4}" fill="none" '
          f'stroke="rgba(191,69,32,0.50)" stroke-width="1" stroke-dasharray="4,3"/>\n'
          f'        <circle cx="{f(X(2018.8))}" cy="{rows_end - 4}" r="2" fill="{ACC}"/>\n')
    page("data-split", "Gantt · 防過擬合", "資料切分：哪段時間做哪件事",
         "train 期間用 DEAP 挖因子，valid 期間篩因子並用 Optuna 調模型與策略參數，test 期間只做一次最終回測。",
         vw, vh, b)


d1(); d2(); d3(); d4()
print("done")
