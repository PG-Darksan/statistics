"""
Statistics Atlas — Video Scenes Part 1 (Videos 00–09):
  00: Atlas Overview (5-step statistics journey)
  01: Descriptive vs Inferential Statistics
  02: Population, Sampling & Random vs Biased Sampling
  03: Stevens' 4 Scales of Measurement
  04: Mean vs Median under Outliers (Income simulation)
  05: Variance & Standard Deviation (Deviation Squares!)
  06: Why Unbiased Variance Divides by n - 1
  07: Box Plot & Z-score / T-score (Hensachi)
  08: Normal Distribution & 68-95-99.7% Rule
  09: Binomial Distribution Bin(n, p)
"""

import math
import random
import cairo
import numpy as np
from .engine import (
    WIDTH, HEIGHT, CONTENT_DUR,
    C_PAPER, C_SURFACE, C_ELEVATED, C_SUBTLE, C_GRID, C_BORDER,
    C_INK, C_TEXT_SUB, C_TEXT_MUTED,
    C_TEAL, C_TEAL_LIGHT, C_TEAL_SOFT,
    C_WARM, C_WARM_SOFT,
    C_AMBER, C_AMBER_SOFT,
    C_SUCCESS, C_SUCCESS_SOFT,
    C_DANGER, C_PURPLE, C_PURPLE_SOFT,
    FONT_SERIF, FONT_SANS, FONT_MONO,
    clamp01, lerp, seg, ease_out, ease_in_out, ease_back,
    normal_pdf, normal_cdf, binomial_pmf,
    set_rgb, rounded_rect, draw_card, draw_pill, draw_text,
    draw_arrow, draw_line, draw_circle, draw_curve, draw_axes,
    draw_header, draw_caption_bar,
)


# ---------------------------------------------------------------------------
# 00. Statistics Atlas Overview (Intro Digest)
# ---------------------------------------------------------------------------
def scene_00_overview(ctx, t):
    draw_header(ctx, "STATISTICS ATLAS · OVERVIEW", "データから真実を見抜く、統計学の全体マップ",
                "生データを「要約」し、確率で「推測・検定」して「未来を予測」する5つのステップ", t)

    steps = [
        ("01", "記述統計", "平均・中央値・標準偏差で\n手元の特徴を要約する", C_TEAL, C_TEAL_SOFT),
        ("02", "確率分布", "正規・二項・ポアソンなど\n偶然の「型」を当てはめる", C_TEAL, C_TEAL_SOFT),
        ("03", "推定と検定", "信頼区間と p値 で\n標本から母集団を判定する", C_WARM, C_WARM_SOFT),
        ("04", "相関と回帰", "変数どうしの関係を見抜き\n数式で未来を予測する", C_AMBER, C_AMBER_SOFT),
        ("05", "罠の回避", "擬似相関やY軸カットに\n騙されない目を養う", C_PURPLE, C_PURPLE_SOFT),
    ]

    # Top row: 5 animated pipeline cards
    cw, ch = 216, 200
    gap = 26
    start_x = (WIDTH - (cw * 5 + gap * 4)) / 2.0
    cy = 152

    for i, (num, name, desc, col, soft) in enumerate(steps):
        p = ease_out(seg(t, 0.4 + i * 0.9, 1.2 + i * 0.9))
        dy = lerp(24, 0, p)
        cx = start_x + i * (cw + gap)
        highlight = 1.0 if (t >= 0.9 + i * 0.9) else 0.0
        draw_card(ctx, cx, cy + dy, cw, ch, r=14, fill=C_SURFACE,
                  border=col if highlight else C_BORDER, border_w=2.2 if highlight else 1.4, alpha=p)
        draw_pill(ctx, cx + 16, cy + dy + 16, f"STEP {num}", bg=soft, fg=col, font=FONT_MONO, size=12, alpha=p)
        draw_text(ctx, name, cx + 16, cy + dy + 54, font=FONT_SERIF, size=22, bold=True, color=C_INK, alpha=p)
        draw_text(ctx, desc, cx + 16, cy + dy + 94, font=FONT_SANS, size=14, color=C_TEXT_SUB, max_width=cw - 32, alpha=p)
        if i < 4:
            ap = ease_out(seg(t, 1.0 + i * 0.9, 1.45 + i * 0.9))
            draw_arrow(ctx, cx + cw + 4, cy + ch / 2, cx + cw + gap - 4, cy + ch / 2, color=col, width=2.8, head=9, alpha=ap)

    # Bottom showcase card: Live mini visual evolution (Raw dots -> Bell -> CI -> Regression)
    bx, by, bw, bh = 48, 380, WIDTH - 96, 236
    p_bot = ease_out(seg(t, 3.8, 4.6))
    draw_card(ctx, bx, by, bw, bh, r=16, fill=C_SURFACE, border=C_BORDER, alpha=p_bot)

    # 3 synchronized mini-panels inside bottom showcase
    pw = (bw - 64) / 3.0
    # Panel A: Histogram -> Normal curve
    p1x = bx + 20
    draw_text(ctx, "① 分布を可視化", p1x + 8, by + 16, font=FONT_SANS, size=15, bold=True, color=C_TEAL, alpha=p_bot)
    bins = [2, 5, 11, 18, 22, 17, 10, 5, 2]
    bar_w = (pw - 30) / len(bins)
    grow1 = ease_out(seg(t, 4.4, 6.2))
    for i, b in enumerate(bins):
        bh_i = (b / 24.0) * 130 * grow1
        rounded_rect(ctx, p1x + 12 + i * bar_w, by + 194 - bh_i, bar_w - 5, bh_i, 4)
        set_rgb(ctx, C_TEAL, 0.28 * p_bot)
        ctx.fill()
    pts_n = []
    for k in range(60):
        u = -3.0 + 6.0 * (k / 59.0)
        px = p1x + 12 + (k / 59.0) * (pw - 30)
        py = by + 194 - normal_pdf(u, 0, 1.0) * 320 * ease_out(seg(t, 5.2, 6.8))
        pts_n.append((px, py))
    draw_curve(ctx, pts_n, color=C_TEAL, width=3.0, alpha=p_bot)
    draw_line(ctx, p1x + 10, by + 194, p1x + pw - 14, by + 194, color=C_TEXT_MUTED, width=1.6, alpha=p_bot)

    # Panel B: 95% CI intervals
    p2x = p1x + pw + 12
    draw_text(ctx, "② 95%信頼区間で推定", p2x + 8, by + 16, font=FONT_SANS, size=15, bold=True, color=C_WARM, alpha=p_bot)
    mid_x = p2x + pw * 0.5
    draw_line(ctx, mid_x, by + 48, mid_x, by + 198, color=C_INK, width=2.0, dashed=[5, 4], alpha=0.8 * p_bot)
    draw_text(ctx, "真値 μ", mid_x, by + 202, font=FONT_MONO, size=12, bold=True, color=C_INK, align="center", alpha=p_bot)
    ci_data = [(-0.2, 0.5), (-0.45, 0.25), (0.12, 0.82), (-0.35, 0.35), (-0.1, 0.6), (-0.52, 0.18)]
    for i, (lo, hi) in enumerate(ci_data):
        cp = ease_out(seg(t, 6.2 + i * 0.32, 6.9 + i * 0.32))
        iy = by + 62 + i * 22
        hit = (lo <= 0.0 <= hi)
        col = C_TEAL if hit else C_WARM
        x_lo = mid_x + lo * (pw * 0.44)
        x_hi = mid_x + hi * (pw * 0.44)
        xm = (x_lo + x_hi) / 2.0
        draw_line(ctx, lerp(xm, x_lo, cp), iy, lerp(xm, x_hi, cp), iy, color=col, width=3.2, alpha=cp)
        draw_circle(ctx, xm, iy, 4.0 * cp, fill=col, alpha=cp)

    # Panel C: Regression prediction
    p3x = p2x + pw + 12
    draw_text(ctx, "③ 回帰モデルで予測", p3x + 8, by + 16, font=FONT_SANS, size=15, bold=True, color=C_AMBER, alpha=p_bot)
    draw_axes(ctx, p3x + 18, by + 54, p3x + pw - 16, by + 194, alpha=p_bot)
    rng = random.Random(42)
    rp = ease_out(seg(t, 8.2, 10.0))
    for i in range(14):
        u = 0.08 + 0.82 * (i / 13.0)
        v = clamp01(0.15 + 0.72 * u + rng.uniform(-0.1, 0.1))
        px = lerp(p3x + 24, p3x + pw - 22, u)
        py = lerp(by + 188, by + 60, v)
        dp = ease_out(seg(t, 7.6 + i * 0.08, 8.1 + i * 0.08))
        draw_circle(ctx, px, py, 4.5 * dp, fill=C_TEAL, alpha=0.85 * dp)
    lx1, ly1 = p3x + 24, by + 174
    lx2, ly2 = p3x + pw - 22, by + 72
    draw_line(ctx, lx1, ly1, lerp(lx1, lx2, rp), lerp(ly1, ly2, rp), color=C_WARM, width=3.2, alpha=rp)

    if t < 4.5:
        cap = "統計学は「まとめる・確率で測る・推測する・予測する・罠を見抜く」の5本柱で構成されます"
    elif t < 9.0:
        cap = "数式を丸暗記せず、グラフの動きと視覚的な直感で本質を掴むのが最短ルートです"
    else:
        cap = "全8章・30本の解説動画とインタラクティブ実験室で、データを読む力を身につけましょう"
    draw_caption_bar(ctx, cap, badge="全体像", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 01. Descriptive vs Inferential Statistics
# ---------------------------------------------------------------------------
def scene_01_desc_vs_inf(ctx, t):
    draw_header(ctx, "CHAPTER 01 · TWO PILLARS", "記述統計と推測統計の違い",
                "「手元のデータをまとめる」記述統計と、「一部から全体を推し量る」推測統計", t)

    # Left Card: Descriptive Statistics
    lx, ly, lw, lh = 48, 140, 566, 480
    p_l = ease_out(seg(t, 0.3, 1.0))
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_TEAL, border_w=2.0, alpha=p_l)
    draw_pill(ctx, lx + 24, ly + 22, "1つ目の柱 · 記述統計", bg=C_TEAL_SOFT, fg=C_TEAL, size=14, alpha=p_l)
    draw_text(ctx, "手元にあるデータを要約・可視化", lx + 24, ly + 60, font=FONT_SERIF, size=24, bold=True, color=C_INK, alpha=p_l)
    draw_text(ctx, "例：クラス40人のテスト結果 → 平均・中央値・ヒストグラム", lx + 24, ly + 96, font=FONT_SANS, size=14, color=C_TEXT_SUB, alpha=p_l)

    # Animated bars of 40 students' scores
    bars = [2, 4, 7, 11, 8, 5, 3]
    labels = ["30", "40", "50", "60", "70", "80", "90"]
    ax0, ay0, ax1, ay1 = lx + 42, ly + 152, lx + lw - 34, ly + 362
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="得点", ylabel="人数", grid_y=4, alpha=p_l)
    bw = (ax1 - ax0 - 24) / len(bars)
    for i, cnt in enumerate(bars):
        gp = ease_out(seg(t, 1.1 + i * 0.14, 2.0 + i * 0.14))
        bh = (cnt / 12.0) * (ay1 - ay0 - 14) * gp
        bx = ax0 + 12 + i * bw
        rounded_rect(ctx, bx + 4, ay1 - bh, bw - 10, bh, 5)
        set_rgb(ctx, C_TEAL, 0.78 * p_l)
        ctx.fill()
        draw_text(ctx, labels[i], bx + bw / 2, ay1 + 8, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center", alpha=p_l)
    # Mean vertical indicator
    mp = ease_out(seg(t, 2.5, 3.3))
    mx = ax0 + 12 + 3.55 * bw
    draw_line(ctx, mx, ay0 + 10, mx, ay1, color=C_WARM, width=2.8, dashed=[6, 4], alpha=mp)
    draw_pill(ctx, mx, ay0 + 4, "平均 62.5点 / SD 13.8", bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=13, align="center", alpha=mp)

    draw_card(ctx, lx + 24, ly + 404, lw - 48, 54, r=10, fill=C_TEAL_SOFT, border=None, shadow=False, alpha=mp)
    draw_text(ctx, "語るのは「観測した40人」の特徴まで（推測はしない）", lx + lw / 2, ly + 431,
              font=FONT_SANS, size=15, bold=True, color=C_TEAL, align="center", valign="middle", alpha=mp)

    # Right Card: Inferential Statistics
    rx, ry, rw, rh = 666, 140, 566, 480
    p_r = ease_out(seg(t, 4.2, 5.0))
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_WARM, border_w=2.0, alpha=p_r)
    draw_pill(ctx, rx + 24, ry + 22, "2つ目の柱 · 推測統計", bg=C_WARM_SOFT, fg=C_WARM, size=14, alpha=p_r)
    draw_text(ctx, "標本から未知の母集団を推定・検定", rx + 24, ry + 60, font=FONT_SERIF, size=24, bold=True, color=C_INK, alpha=p_r)
    draw_text(ctx, "例：無作為1,000人の調査 → 全国の支持率を ±3% で推定", rx + 24, ry + 96, font=FONT_SANS, size=14, color=C_TEXT_SUB, alpha=p_r)

    # Population cloud (left) -> Sample circle (right) -> Inference arrow back
    pop_cx, pop_cy = rx + 148, ry + 258
    smp_cx, smp_cy = rx + 438, ry + 258
    draw_circle(ctx, pop_cx, pop_cy, 96, fill=C_TEAL_SOFT, stroke=C_TEAL, stroke_w=2.5, alpha=p_r)
    rng = random.Random(7)
    for i in range(42):
        ang = rng.uniform(0, 2 * math.pi)
        rad = math.sqrt(rng.uniform(0.05, 0.85)) * 80
        is_sel = (i < 9)
        dx, dy = pop_cx + math.cos(ang) * rad, pop_cy + math.sin(ang) * rad
        draw_circle(ctx, dx, dy, 4.0, fill=C_WARM if (is_sel and t > 5.8) else C_TEAL, alpha=0.65 * p_r)
    draw_text(ctx, "母集団（全国）", pop_cx, pop_cy - 12, font=FONT_SANS, size=16, bold=True, color=C_INK, align="center", alpha=p_r)
    draw_text(ctx, "未知の真値 μ", pop_cx, pop_cy + 14, font=FONT_MONO, size=13, bold=True, color=C_TEAL, align="center", alpha=p_r)

    # Top arrow: Random Sampling
    p_s = ease_out(seg(t, 5.6, 6.8))
    draw_arrow(ctx, pop_cx + 76, pop_cy - 68, smp_cx - 58, smp_cy - 54, color=C_TEAL, width=3.2, head=11, alpha=p_s)
    draw_text(ctx, "無作為抽出", (pop_cx + smp_cx) / 2, pop_cy - 92, font=FONT_SANS, size=14, bold=True, color=C_TEAL, align="center", alpha=p_s)

    # Sample circle
    draw_circle(ctx, smp_cx, smp_cy, 68 * p_s, fill=C_WARM_SOFT, stroke=C_WARM, stroke_w=2.5, alpha=p_s)
    draw_text(ctx, "標本", smp_cx, smp_cy - 18, font=FONT_SANS, size=17, bold=True, color=C_INK, align="center", alpha=p_s)
    draw_text(ctx, "n = 1,000", smp_cx, smp_cy + 8, font=FONT_MONO, size=14, bold=True, color=C_WARM, align="center", alpha=p_s)

    # Bottom arrow: Probabilistic Inference
    p_inf = ease_out(seg(t, 7.6, 9.0))
    draw_arrow(ctx, smp_cx - 58, smp_cy + 58, pop_cx + 76, pop_cy + 68, color=C_WARM, width=3.4, head=11, alpha=p_inf)
    draw_pill(ctx, (pop_cx + smp_cx) / 2, pop_cy + 74, "推定・仮説検定（確率論）", bg=C_WARM_SOFT, fg=C_WARM, size=13, align="center", alpha=p_inf)

    draw_card(ctx, rx + 24, ry + 404, rw - 48, 54, r=10, fill=C_WARM_SOFT, border=None, shadow=False, alpha=p_inf)
    draw_text(ctx, "手元の一部から「見えない全体の真実」を確率付きで語る", rx + rw / 2, ry + 431,
              font=FONT_SANS, size=15, bold=True, color=C_WARM, align="center", valign="middle", alpha=p_inf)

    if t < 4.5:
        cap = "記述統計は、平均・標準偏差・グラフで「手元のデータそのもの」を整理する手法です"
    elif t < 8.5:
        cap = "推測統計は、全体から無作為に選んだ標本を使い、母集団の真値を推定・検定します"
    else:
        cap = "まず記述統計でデータを掴み、次に推測統計で一般化するのがデータ分析の基本フローです"
    draw_caption_bar(ctx, cap, badge="2本柱", badge_color=C_TEAL if t < 4.5 else C_WARM, t=t)


# ---------------------------------------------------------------------------
# 02. Population & Sampling: Biased vs Random Sampling
# ---------------------------------------------------------------------------
def scene_02_sampling(ctx, t):
    draw_header(ctx, "CHAPTER 01 · SAMPLING", "なぜ「無作為抽出」が不可欠なのか？",
                "偏った抽出（選択バイアス）では、どんなに高度な数式を使っても真値 μ を大きく外す", t)

    # Deterministic population of 160 people with attribute value y in [20, 80], true mean = 50.0
    rng = random.Random(101)
    pop = []
    for i in range(160):
        px = rng.uniform(0.06, 0.94)
        # Spatial gradient so top-right has higher values (illustrating spatial/SNS bias!)
        val = 30.0 + 40.0 * px + rng.gauss(0, 8.0)
        val = max(15.0, min(88.0, val))
        py = rng.uniform(0.08, 0.92)
        pop.append((px, py, val))
    true_mu = sum(p[2] for p in pop) / len(pop)

    # Biased sample: pick 20 points from rightmost region (px > 0.72)
    biased_idx = [i for i, p in enumerate(pop) if p[0] > 0.73][:20]
    biased_mean = sum(pop[i][2] for i in biased_idx) / len(biased_idx)

    # Random sample: pick 20 uniformly scattered points
    rng2 = random.Random(202)
    rand_idx = rng2.sample(range(len(pop)), 20)
    rand_mean = sum(pop[i][2] for i in rand_idx) / len(rand_idx)

    # Stage: Left population box (660px wide), Right meter panel (490px wide)
    lx, ly, lw, lh = 48, 140, 660, 480
    rx, ry, rw, rh = 732, 140, 500, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Phase 1 (t < 6.4): Biased sampling; Phase 2 (t >= 6.4): Random sampling
    is_phase2 = t >= 6.4
    p_bias = ease_out(seg(t, 1.4, 3.6))
    p_rand = ease_out(seg(t, 7.0, 9.2))

    title_left = "母集団（N = 160）：" + ("無作為抽出（ランダム）" if is_phase2 else "偏った抽出（右端の層だけ調査）")
    draw_text(ctx, title_left, lx + 24, ly + 22, font=FONT_SANS, size=18, bold=True,
              color=C_TEAL if is_phase2 else C_WARM)

    # Plot region inside left card
    px0, py0, pw, ph = lx + 28, ly + 66, lw - 56, lh - 104
    rounded_rect(ctx, px0, py0, pw, ph, 12)
    set_rgb(ctx, C_ELEVATED)
    ctx.fill_preserve()
    set_rgb(ctx, C_GRID)
    ctx.set_line_width(1.2)
    ctx.stroke()

    # Highlight biased zone in phase 1
    if not is_phase2:
        zb = ease_out(seg(t, 1.0, 2.2))
        rounded_rect(ctx, px0 + pw * 0.72, py0 + 8, pw * 0.28 - 8, ph - 16, 10)
        set_rgb(ctx, C_WARM, 0.14 * zb)
        ctx.fill_preserve()
        set_rgb(ctx, C_WARM, 0.7 * zb)
        ctx.set_line_width(2.0)
        ctx.set_dash([6, 4])
        ctx.stroke()
        ctx.set_dash([])
        draw_text(ctx, "回答しやすい層\n(例:SNS一部)", px0 + pw * 0.86, py0 + 20, font=FONT_SANS, size=13,
                  bold=True, color=C_WARM, align="center", alpha=zb)

    # Draw population dots
    for i, (ux, uy, val) in enumerate(pop):
        cx = px0 + ux * pw
        cy = py0 + uy * ph
        if not is_phase2:
            if i in biased_idx:
                k = biased_idx.index(i)
                sp = ease_out(seg(t, 1.5 + k * 0.09, 2.0 + k * 0.09))
                draw_circle(ctx, cx, cy, lerp(5.0, 8.5, sp), fill=C_WARM, stroke=C_SURFACE, stroke_w=1.8, alpha=0.95)
            else:
                draw_circle(ctx, cx, cy, 4.8, fill=C_TEXT_MUTED, alpha=0.35)
        else:
            if i in rand_idx:
                k = rand_idx.index(i)
                sp = ease_out(seg(t, 7.0 + k * 0.09, 7.5 + k * 0.09))
                draw_circle(ctx, cx, cy, lerp(5.0, 8.5, sp), fill=C_TEAL, stroke=C_SURFACE, stroke_w=1.8, alpha=0.95)
            else:
                draw_circle(ctx, cx, cy, 4.8, fill=C_TEXT_MUTED, alpha=0.32)

    draw_text(ctx, "← 値が低い層", px0 + 10, py0 + ph + 10, font=FONT_SANS, size=13, color=C_TEXT_MUTED)
    draw_text(ctx, "値が高い層 →", px0 + pw - 10, py0 + ph + 10, font=FONT_SANS, size=13, color=C_TEXT_MUTED, align="right")

    # Right panel: Comparison gauge of True μ vs Estimated x̄
    draw_text(ctx, "推定結果の比較（真の母平均 μ とのズレ）", rx + 24, ry + 24, font=FONT_SANS, size=17, bold=True, color=C_INK)

    # Number line from 20 to 80
    gx0, gx1 = rx + 36, rx + rw - 36
    def val_x(v):
        return lerp(gx0, gx1, (v - 20.0) / 60.0)

    # Row 1: Biased result
    y_b = ry + 148
    draw_text(ctx, "① 偏った抽出（n = 20）", rx + 30, y_b - 58, font=FONT_SANS, size=16, bold=True, color=C_WARM)
    draw_line(ctx, gx0, y_b, gx1, y_b, color=C_BORDER, width=4.0)
    mu_x = val_x(true_mu)
    draw_line(ctx, mu_x, y_b - 24, mu_x, y_b + 24, color=C_INK, width=2.5, dashed=[4, 3])
    draw_text(ctx, f"真値 μ={true_mu:.1f}", mu_x, y_b + 30, font=FONT_MONO, size=12, bold=True, color=C_INK, align="center")
    bx_cur = lerp(mu_x, val_x(biased_mean), p_bias)
    if p_bias > 0.05:
        draw_line(ctx, mu_x, y_b, bx_cur, y_b, color=C_WARM, width=7.0, alpha=0.45 * p_bias)
        draw_circle(ctx, bx_cur, y_b, 9.0, fill=C_WARM, stroke=C_SURFACE, stroke_w=2.0, alpha=p_bias)
        draw_pill(ctx, bx_cur, y_b - 46, f"x̄ = {biased_mean:.1f} (+{biased_mean - true_mu:.1f})",
                  bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=13, align="center", alpha=p_bias)

    # Row 2: Random sampling result
    y_r = ry + 318
    draw_text(ctx, "② 無作為抽出（n = 20）", rx + 30, y_r - 58, font=FONT_SANS, size=16, bold=True,
              color=C_TEAL if is_phase2 else C_TEXT_MUTED)
    draw_line(ctx, gx0, y_r, gx1, y_r, color=C_BORDER, width=4.0)
    draw_line(ctx, mu_x, y_r - 24, mu_x, y_r + 24, color=C_INK, width=2.5, dashed=[4, 3])
    draw_text(ctx, f"真値 μ={true_mu:.1f}", mu_x, y_r + 30, font=FONT_MONO, size=12, bold=True, color=C_INK, align="center")
    if p_rand > 0.05:
        rx_cur = lerp(gx0, val_x(rand_mean), p_rand)
        draw_circle(ctx, rx_cur, y_r, 9.0, fill=C_TEAL, stroke=C_SURFACE, stroke_w=2.0, alpha=p_rand)
        err = rand_mean - true_mu
        sign = "+" if err >= 0 else ""
        draw_pill(ctx, rx_cur, y_r - 46, f"x̄ = {rand_mean:.1f} ({sign}{err:.1f})",
                  bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=13, align="center", alpha=p_rand)

    # Bottom takeaway badge inside right card
    p_ok = ease_out(seg(t, 9.4, 10.4))
    draw_card(ctx, rx + 26, ry + 394, rw - 52, 62, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.5, shadow=False, alpha=p_ok)
    draw_text(ctx, "全員が同じ確率で選ばれる「無作為抽出」こそ\n推測統計が正しく機能するための絶対条件", rx + rw / 2, ry + 425,
              font=FONT_SANS, size=14, bold=True, color=C_TEAL, align="center", valign="middle", alpha=p_ok)

    if t < 6.4:
        cap = "偏った一部の層だけを集めると、標本平均 x̄ は真の母平均 μ から大きくズレてしまいます"
        bcol = C_WARM
    else:
        cap = "無作為抽出なら標本サイズは同じ n=20 でも、標本平均 x̄ が真値 μ の近くに収まります"
        bcol = C_TEAL
    draw_caption_bar(ctx, cap, badge="サンプリング", badge_color=bcol, t=t)


# ---------------------------------------------------------------------------
# 03. Stevens' 4 Measurement Scales
# ---------------------------------------------------------------------------
def scene_03_four_scales(ctx, t):
    draw_header(ctx, "CHAPTER 01 · DATA SCALES", "データの4つの尺度（スティーヴンズの分類）",
                "尺度によって「平均を計算してよいか」「2倍と言ってよいか」が決まる", t)

    rows = [
        ("1. 名義尺度", "質的", "区別するだけのラベル", "血液型・性別・背番号", [True, False, False, False], C_TEXT_SUB, C_SUBTLE),
        ("2. 順序尺度", "質的", "大小・順位のみ意味あり", "順位・震度・5段階評価", [True, True, False, False], C_AMBER, C_AMBER_SOFT),
        ("3. 間隔尺度", "量的", "差に意味あり（0は仮の基準）", "摂氏温度(℃)・西暦・偏差値", [True, True, True, False], C_TEAL, C_TEAL_SOFT),
        ("4. 比例尺度", "量的", "絶対0があり比率も成立", "身長・金額・年齢・時間", [True, True, True, True], C_SUCCESS, C_SUCCESS_SOFT),
    ]
    cols_h = ["最頻値", "中央値", "平均・差", "2倍(比率)"]

    tx, ty, tw = 48, 144, WIDTH - 96
    # Table header row
    draw_card(ctx, tx, ty, tw, 46, r=10, fill=C_INK, border=None, shadow=False)
    draw_text(ctx, "尺度", tx + 24, ty + 23, font=FONT_SANS, size=15, bold=True, color=C_SURFACE, valign="middle")
    draw_text(ctx, "性質・身近な具体例", tx + 230, ty + 23, font=FONT_SANS, size=15, bold=True, color=C_SURFACE, valign="middle")
    for j, ch_lbl in enumerate(cols_h):
        draw_text(ctx, ch_lbl, tx + 730 + j * 112, ty + 23, font=FONT_SANS, size=15, bold=True,
                  color=C_SURFACE, align="center", valign="middle")

    # 4 scale rows appearing sequentially
    for i, (name, kind, prop, ex, marks, col, soft) in enumerate(rows):
        p = ease_out(seg(t, 0.6 + i * 1.8, 1.5 + i * 1.8))
        ry = ty + 58 + i * 86
        dx = lerp(-30, 0, p)
        draw_card(ctx, tx + dx, ry, tw, 76, r=12, fill=C_SURFACE, border=col if p > 0.9 else C_BORDER, border_w=1.8, alpha=p)
        # Left colored bar
        rounded_rect(ctx, tx + dx, ry, 7, 76, 3)
        set_rgb(ctx, col, p)
        ctx.fill()

        draw_text(ctx, name, tx + dx + 24, ry + 18, font=FONT_SERIF, size=19, bold=True, color=C_INK, alpha=p)
        draw_pill(ctx, tx + dx + 24, ry + 45, kind, bg=soft, fg=col, size=11, pad_x=8, pad_y=2, alpha=p)

        draw_text(ctx, prop, tx + dx + 230, ry + 16, font=FONT_SANS, size=16, bold=True, color=C_INK, alpha=p)
        draw_text(ctx, f"例：{ex}", tx + dx + 230, ry + 43, font=FONT_SANS, size=14, color=C_TEXT_MUTED, alpha=p)

        for j, ok in enumerate(marks):
            mp = ease_back(seg(t, 1.1 + i * 1.8 + j * 0.14, 1.5 + i * 1.8 + j * 0.14))
            cx = tx + dx + 730 + j * 112
            cy = ry + 38
            if ok:
                draw_circle(ctx, cx, cy, 18 * mp, fill=C_TEAL_SOFT, stroke=C_TEAL, stroke_w=2.0, alpha=p)
                draw_text(ctx, "○", cx, cy, font=FONT_SANS, size=20, bold=True, color=C_TEAL, align="center", valign="middle", alpha=p)
            else:
                draw_circle(ctx, cx, cy, 16 * mp, fill=C_WARM_SOFT, stroke=None, alpha=0.8 * p)
                draw_text(ctx, "×", cx, cy, font=FONT_SANS, size=18, bold=True, color=C_WARM, align="center", valign="middle", alpha=p)

    # Bottom highlight box contrasting Interval vs Ratio (20℃ vs 10℃)
    p_tip = ease_out(seg(t, 8.6, 9.5))
    draw_card(ctx, tx, 554, tw, 72, r=12, fill=C_AMBER_SOFT, border=C_AMBER, border_w=1.8, shadow=False, alpha=p_tip)
    draw_pill(ctx, tx + 20, 574, "よくある罠", bg=C_AMBER, fg=C_SURFACE, size=13, alpha=p_tip)
    draw_text(ctx, "20℃ は 10℃ の「2倍暑い」ではない！（0℃は無ではない間隔尺度）  一方、400万円は200万円の「2倍」（比例尺度）",
              tx + 128, 590, font=FONT_SANS, size=16, bold=True, color=C_INK, valign="middle", alpha=p_tip)

    if t < 4.2:
        cap = "名義・順序は「質的データ」。血液型コードの平均や順位の掛け算には意味がありません"
    elif t < 8.5:
        cap = "間隔・比例は「量的データ」。情報量が増えるほど使える統計手法の幅が広がります"
    else:
        cap = "分析の最初に「この変数はどの尺度か？」を確認すると、手法選びのミスを防げます"
    draw_caption_bar(ctx, cap, badge="4つの尺度", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 04. Mean vs Median under Outliers (Income Demo)
# ---------------------------------------------------------------------------
def scene_04_mean_median(ctx, t):
    draw_header(ctx, "CHAPTER 02 · CENTRAL TENDENCY", "外れ値で動く平均値、動かない中央値",
                "年収 320万〜560万円の社員9人に「10人目」が加わると、平均と中央値はどう変わるか？", t)

    base9 = [320, 350, 380, 410, 440, 460, 490, 520, 560]
    # Animate 10th person's income:
    # 0.0-2.5s: 480万円 -> 2.5-6.0s: slide to 1500万円 -> 6.0-9.5s: slide to 5000万円 -> hold
    if t < 2.4:
        inc10 = 480.0
        stage_lbl = "通常メンバー（480万円）"
    elif t < 5.6:
        inc10 = lerp(480.0, 1500.0, ease_in_out(seg(t, 2.4, 4.8)))
        stage_lbl = "役員クラスが入室（1,500万円）"
    else:
        inc10 = lerp(1500.0, 5000.0, ease_in_out(seg(t, 5.8, 9.4)))
        stage_lbl = "大富豪が入室！（5,000万円）"

    arr = sorted(base9 + [inc10])
    mean_v = sum(arr) / len(arr)
    med_v = (arr[4] + arr[5]) / 2.0
    gap_v = mean_v - med_v

    # Top KPI cards
    cards = [
        ("10人目の年収", f"{int(round(inc10)):,}万円", C_AMBER, C_AMBER_SOFT),
        ("平均値（Mean）", f"{mean_v:.0f}万円", C_WARM, C_WARM_SOFT),
        ("中央値（Median）", f"{med_v:.0f}万円", C_TEAL, C_TEAL_SOFT),
        ("平均 − 中央値", f"+{gap_v:.0f}万円", C_INK, C_SUBTLE),
    ]
    cw = (WIDTH - 96 - 48) / 4.0
    for i, (lbl, val, col, soft) in enumerate(cards):
        cx = 48 + i * (cw + 16)
        draw_card(ctx, cx, 140, cw, 92, r=14, fill=C_SURFACE, border=col if i in (1, 2) else C_BORDER, border_w=2.0 if i in (1, 2) else 1.4)
        draw_text(ctx, lbl, cx + 18, 154, font=FONT_SANS, size=14, bold=True, color=C_TEXT_MUTED)
        draw_text(ctx, val, cx + 18, 182, font=FONT_MONO, size=29, bold=True, color=col)

    # Main visual number line card
    px, py, pw, ph = 48, 254, WIDTH - 96, 366
    draw_card(ctx, px, py, pw, ph, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, px + 24, py + 20, stage_lbl, bg=C_WARM_SOFT if inc10 > 1000 else C_TEAL_SOFT,
              fg=C_WARM if inc10 > 1000 else C_TEAL, size=15)

    ax0, ax1 = px + 60, px + pw - 60
    axis_y = py + 230
    max_scale = 5200.0
    def x_of(v):
        return lerp(ax0, ax1, v / max_scale)

    # Grid & ticks
    for tick in [0, 500, 1000, 2000, 3000, 4000, 5000]:
        tx = x_of(tick)
        draw_line(ctx, tx, py + 84, tx, axis_y + 10, color=C_GRID, width=1.2, dashed=[4, 4])
        draw_text(ctx, f"{tick:,}万", tx, axis_y + 18, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center")
    draw_line(ctx, ax0, axis_y, ax1, axis_y, color=C_INK, width=2.5)

    # 9 regular employees dots (stacked gently if close)
    for idx, v in enumerate(base9):
        dx = x_of(v)
        dy = axis_y - 22 - (idx % 3) * 18
        draw_circle(ctx, dx, dy, 8.5, fill=C_TEAL, stroke=C_SURFACE, stroke_w=2.0)

    # 10th person glowing dot sliding right!
    x10 = x_of(inc10)
    draw_line(ctx, x_of(480), axis_y - 40, x10, axis_y - 40, color=C_AMBER, width=4.0, alpha=0.35)
    draw_circle(ctx, x10, axis_y - 40, 14.0, fill=C_AMBER, stroke=C_SURFACE, stroke_w=3.0)
    draw_text(ctx, f"10人目: {int(round(inc10)):,}万", min(x10, ax1 - 60), axis_y - 78, font=FONT_SANS,
              size=14, bold=True, color=C_AMBER, align="center")

    # Median marker (stays rock solid!)
    x_med = x_of(med_v)
    draw_line(ctx, x_med, py + 92, x_med, axis_y + 72, color=C_TEAL, width=3.5)
    draw_pill(ctx, x_med, axis_y + 58, f"中央値 {med_v:.0f}万（動かない！）",
              bg=C_TEAL, fg=C_SURFACE, font=FONT_SANS, size=14, align="left" if x_med < ax0 + 180 else "center")

    # Mean marker (shoots far to the right!)
    x_mean = x_of(mean_v)
    draw_line(ctx, x_mean, py + 76, x_mean, axis_y + 8, color=C_WARM, width=3.5)
    # Gap highlight bar between Median and Mean
    if abs(x_mean - x_med) > 4:
        rounded_rect(ctx, min(x_med, x_mean), axis_y - 8, abs(x_mean - x_med), 16, 4)
        set_rgb(ctx, C_WARM, 0.25)
        ctx.fill()
    draw_pill(ctx, max(x_mean, ax0 + 130), py + 62, f"平均値 {mean_v:.0f}万 →",
              bg=C_WARM, fg=C_SURFACE, font=FONT_SANS, size=14, align="center")

    if t < 3.0:
        cap = "メンバー全員の年収が近いとき、平均値と中央値はほぼ一致します（どちらも440万円前後）"
    elif t < 7.5:
        cap = "高額所得者がたった1人加わると、合計を人数で割る「平均値」だけが右へ大きく引っ張られます"
    else:
        cap = "年収・貯蓄額のように右裾が長いデータでは、外れ値に強い「中央値」が実態を表します"
    draw_caption_bar(ctx, cap, badge="代表値", badge_color=C_WARM if inc10 > 1000 else C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 05. Variance & Standard Deviation (Visualizing Squared Deviations)
# ---------------------------------------------------------------------------
def scene_05_variance_sd(ctx, t):
    draw_header(ctx, "CHAPTER 02 · SPREAD", "分散と標準偏差：なぜ「偏差を2乗」するのか？",
                "同じ平均60点でも散らばりは全く別物。ズレを「正方形の面積」にして測るのが分散", t)

    # Left: Class A (tight) vs Class B (wide), both mean = 60
    lx, ly, lw, lh = 48, 142, 548, 476
    rx, ry, rw, rh = 620, 142, 612, 476
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_text(ctx, "同じ「平均 60点」の2クラスを比較", lx + 24, ly + 22, font=FONT_SERIF, size=20, bold=True, color=C_INK)
    ax0, ax1 = lx + 42, lx + lw - 42
    def sx(score):
        return lerp(ax0, ax1, (score - 10.0) / 100.0)

    classA = [57, 58, 59, 60, 60, 61, 62, 63]
    classB = [20, 32, 44, 58, 62, 76, 88, 100]

    # Class A row
    ya = ly + 150
    draw_pill(ctx, lx + 24, ya - 74, "クラス A：全員が60点付近に密集", bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    draw_line(ctx, ax0, ya, ax1, ya, color=C_BORDER, width=2.2)
    draw_line(ctx, sx(60), ya - 34, sx(60), ya + 28, color=C_INK, width=2.2, dashed=[4, 3])
    pa = ease_out(seg(t, 0.5, 1.8))
    for i, sc in enumerate(classA):
        draw_circle(ctx, sx(sc), ya - 14 - (i % 2) * 14, 7.5 * pa, fill=C_TEAL, stroke=C_SURFACE, stroke_w=1.8, alpha=pa)
    draw_text(ctx, "平均 = 60.0   標準偏差 s = 2.1 点", lx + 24, ya + 34, font=FONT_MONO, size=15, bold=True, color=C_TEAL, alpha=pa)

    # Class B row
    yb = ly + 332
    pb = ease_out(seg(t, 1.8, 3.2))
    draw_pill(ctx, lx + 24, yb - 74, "クラス B：20点〜100点まで大きくバラつく", bg=C_WARM_SOFT, fg=C_WARM, size=14, alpha=pb)
    draw_line(ctx, ax0, yb, ax1, yb, color=C_BORDER, width=2.2, alpha=pb)
    draw_line(ctx, sx(60), yb - 34, sx(60), yb + 28, color=C_INK, width=2.2, dashed=[4, 3], alpha=pb)
    for sc in classB:
        draw_line(ctx, sx(60), yb, sx(sc), yb, color=C_WARM, width=3.5, alpha=0.25 * pb)
        draw_circle(ctx, sx(sc), yb - 14, 8.0 * pb, fill=C_WARM, stroke=C_SURFACE, stroke_w=1.8, alpha=pb)
    draw_text(ctx, "平均 = 60.0   標準偏差 s = 27.6 点", lx + 24, yb + 34, font=FONT_MONO, size=15, bold=True, color=C_WARM, alpha=pb)

    for sc in [20, 40, 60, 80, 100]:
        draw_text(ctx, str(sc), sx(sc), yb + 6, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center", alpha=pb)

    # Right card: Visual proof of why we square deviations (x_i - x_bar)^2
    p_sq = ease_out(seg(t, 3.6, 4.4))
    draw_text(ctx, "「偏差の2乗」を正方形の面積で見る", rx + 24, ry + 22, font=FONT_SERIF, size=20, bold=True, color=C_INK, alpha=p_sq)
    draw_text(ctx, "そのまま足すと (+20) + (−20) = 0 で消えてしまう！", rx + 24, ry + 54, font=FONT_SANS, size=14, bold=True, color=C_WARM, alpha=p_sq)

    # Plot 5 points along vertical Y with mean line at mx_r
    pts = [35, 48, 60, 74, 83]  # mean = 60
    mx_r = rx + 290
    draw_line(ctx, mx_r, ry + 92, mx_r, ry + 356, color=C_INK, width=2.6, dashed=[6, 4], alpha=p_sq)
    draw_text(ctx, "平均 x̄ = 60", mx_r, ry + 362, font=FONT_MONO, size=13, bold=True, color=C_INK, align="center", alpha=p_sq)

    sq_grow = ease_in_out(seg(t, 5.2, 8.2))
    scale_px = 4.6
    for i, v in enumerate(pts):
        py_i = ry + 118 + i * 52
        dev = v - 60
        px_i = mx_r + dev * scale_px
        col = C_TEAL if dev >= 0 else C_WARM
        # Deviation segment
        dp = ease_out(seg(t, 4.0 + i * 0.2, 4.7 + i * 0.2))
        draw_line(ctx, mx_r, py_i, lerp(mx_r, px_i, dp), py_i, color=col, width=3.0, alpha=dp)
        # Expanding square of side |dev| * scale_px
        side = abs(dev) * scale_px
        if side > 2 and sq_grow > 0.01:
            sq_x = mx_r if dev >= 0 else (mx_r - side)
            sq_h = side * sq_grow * 0.48  # visual area scaled nicely to avoid overlap
            rounded_rect(ctx, sq_x, py_i - sq_h / 2.0, side, sq_h, 3)
            set_rgb(ctx, col, 0.22 * sq_grow)
            ctx.fill_preserve()
            set_rgb(ctx, col, 0.75 * sq_grow)
            ctx.set_line_width(1.6)
            ctx.stroke()
        draw_circle(ctx, lerp(mx_r, px_i, dp), py_i, 6.5 * dp, fill=col, stroke=C_SURFACE, stroke_w=1.8, alpha=dp)
        lbl = f"+{dev}" if dev > 0 else f"{dev}"
        if sq_grow > 0.5 and dev != 0:
            lbl = f"({lbl})² = {dev*dev}"
        draw_text(ctx, lbl, px_i + (12 if dev >= 0 else -12), py_i, font=FONT_MONO, size=13, bold=True,
                  color=col, align="left" if dev >= 0 else "right", valign="middle", alpha=dp)

    # Formula summary box
    pf = ease_out(seg(t, 8.8, 9.8))
    draw_card(ctx, rx + 24, ry + 394, rw - 48, 66, r=12, fill=C_ELEVATED, border=C_TEAL, border_w=1.6, shadow=False, alpha=pf)
    draw_text(ctx, "分散 s² = Σ(xᵢ − x̄)² / (n − 1)    →    標準偏差 s = √s²", rx + rw / 2, ry + 416,
              font=FONT_MONO, size=16, bold=True, color=C_INK, align="center", valign="middle", alpha=pf)
    draw_text(ctx, "最後に √ をとることで、2乗した単位（点²）を元の単位（点）へ戻す！", rx + rw / 2, ry + 444,
              font=FONT_SANS, size=13, bold=True, color=C_TEAL, align="center", valign="middle", alpha=pf)

    if t < 4.0:
        cap = "平均値が同じでもデータの散らばりは大きく異なるため、散布度（標準偏差）の確認が必須です"
    elif t < 8.5:
        cap = "偏差をそのまま足すと正負で打ち消し合って0になるため、2乗して正の面積として合計します"
    else:
        cap = "分散の平方根が標準偏差 s。元のデータと同じ単位で「典型的なズレ幅」を読み取れます"
    draw_caption_bar(ctx, cap, badge="分散とSD", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 06. Why Unbiased Variance Divides by n - 1
# ---------------------------------------------------------------------------
def scene_06_unbiased(ctx, t):
    draw_header(ctx, "CHAPTER 02 · UNBIASED VARIANCE", "なぜ不偏分散は n ではなく n−1 で割るのか？",
                "標本平均 x̄ は標本の中心に寄るため、真の母平均 μ より必ずズレが小さく見積もられる", t)

    # Left visual: Sample points vs true mu vs sample x_bar
    lx, ly, lw, lh = 48, 142, 560, 476
    rx, ry, rw, rh = 632, 142, 600, 476
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_text(ctx, "① 標本平均 x̄ は手元の点に寄りすぎる", lx + 24, ly + 22, font=FONT_SERIF, size=20, bold=True, color=C_INK)
    # Show 4 points pulled slightly right of true mu=50
    true_mu = 50.0
    pts = [53.0, 58.0, 62.0, 67.0]  # x_bar = 60.0
    x_bar = sum(pts) / len(pts)

    ax0, ax1 = lx + 44, lx + lw - 44
    def xp(v):
        return lerp(ax0, ax1, (v - 30.0) / 50.0)

    # Top number line: distances from true mu
    y1 = ly + 150
    p1 = ease_out(seg(t, 0.5, 2.0))
    draw_text(ctx, "真の母平均 μ=50 からの距離（真のばらつき）", lx + 28, y1 - 66, font=FONT_SANS, size=15, bold=True, color=C_TEAL, alpha=p1)
    draw_line(ctx, ax0, y1, ax1, y1, color=C_BORDER, width=2.2)
    draw_line(ctx, xp(true_mu), y1 - 36, xp(true_mu), y1 + 26, color=C_TEAL, width=3.0, dashed=[5, 4])
    draw_text(ctx, "μ=50", xp(true_mu), y1 + 32, font=FONT_MONO, size=13, bold=True, color=C_TEAL, align="center")
    for idx, v in enumerate(pts):
        draw_line(ctx, xp(true_mu), y1 - 8 - idx * 7, xp(v), y1 - 8 - idx * 7, color=C_TEAL, width=2.4, alpha=0.6 * p1)
        draw_circle(ctx, xp(v), y1, 7.5, fill=C_INK, stroke=C_SURFACE, stroke_w=1.8, alpha=p1)
    ss_mu = sum((v - true_mu) ** 2 for v in pts)
    draw_pill(ctx, lx + lw - 28, y1 + 32, f"Σ(xᵢ−μ)² = {ss_mu:.0f}", bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=14, align="right", alpha=p1)

    # Bottom number line: distances from sample mean x_bar (ALWAYS smaller!)
    y2 = ly + 318
    p2 = ease_out(seg(t, 2.6, 4.2))
    draw_text(ctx, "標本平均 x̄=60 からの距離（必ず小さくなる！）", lx + 28, y2 - 66, font=FONT_SANS, size=15, bold=True, color=C_WARM, alpha=p2)
    draw_line(ctx, ax0, y2, ax1, y2, color=C_BORDER, width=2.2, alpha=p2)
    draw_line(ctx, xp(true_mu), y2 - 20, xp(true_mu), y2 + 20, color=C_TEXT_MUTED, width=1.6, dashed=[4, 4], alpha=0.5 * p2)
    draw_line(ctx, xp(x_bar), y2 - 36, xp(x_bar), y2 + 26, color=C_WARM, width=3.0, alpha=p2)
    draw_text(ctx, "x̄=60", xp(x_bar), y2 + 32, font=FONT_MONO, size=13, bold=True, color=C_WARM, align="center", alpha=p2)
    for idx, v in enumerate(pts):
        draw_line(ctx, xp(x_bar), y2 - 8 - idx * 7, xp(v), y2 - 8 - idx * 7, color=C_WARM, width=2.8, alpha=0.75 * p2)
        draw_circle(ctx, xp(v), y2, 7.5, fill=C_INK, stroke=C_SURFACE, stroke_w=1.8, alpha=p2)
    ss_xb = sum((v - x_bar) ** 2 for v in pts)
    draw_pill(ctx, lx + lw - 28, y2 + 32, f"Σ(xᵢ−x̄)² = {ss_xb:.0f} (過小!)", bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=14, align="right", alpha=p2)

    draw_card(ctx, lx + 24, ly + 400, lw - 48, 56, r=10, fill=C_WARM_SOFT, border=None, shadow=False, alpha=p2)
    draw_text(ctx, "Σ(xᵢ − x̄)²  ≤  Σ(xᵢ − μ)²  が数学的に必ず成り立つ", lx + lw / 2, ly + 428,
              font=FONT_MONO, size=16, bold=True, color=C_WARM, align="center", valign="middle", alpha=p2)

    # Right visual: Monte Carlo simulation of dividing by n vs n-1 (n=5, true sigma^2 = 100)
    draw_text(ctx, "② 500回抽出のシミュレーション（n=5, 真の σ²=100）", rx + 24, ry + 22, font=FONT_SERIF, size=19, bold=True, color=C_INK)
    rng = np.random.default_rng(77)
    samples = rng.normal(50.0, 10.0, size=(500, 5))
    ss = np.sum((samples - samples.mean(axis=1, keepdims=True)) ** 2, axis=1)
    est_n = np.cumsum(ss / 5.0) / np.arange(1, 501)
    est_nm1 = np.cumsum(ss / 4.0) / np.arange(1, 501)

    gx0, gy0, gx1, gy1 = rx + 62, ry + 84, rx + rw - 28, ry + 342
    draw_axes(ctx, gx0, gy0, gx1, gy1, xlabel="繰り返し回数 (最大500回)", ylabel="推定値の平均", grid_y=4)

    # Y range: 40 to 130
    def gy(val):
        return lerp(gy1, gy0, (val - 40.0) / 90.0)

    for vtick in [60, 80, 100, 120]:
        draw_text(ctx, str(vtick), gx0 - 10, gy(vtick), font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="right", valign="middle")

    # True sigma^2 = 100 line
    y_true = gy(100.0)
    draw_line(ctx, gx0, y_true, gx1, y_true, color=C_INK, width=2.2, dashed=[6, 4])
    draw_text(ctx, "真の母分散 σ² = 100", gx0 + 70, y_true - 34, font=FONT_MONO, size=12, bold=True, color=C_INK, align="left")

    sim_p = ease_in_out(seg(t, 4.6, 10.2))
    k_max = max(2, int(500 * sim_p))
    pts_n = []
    pts_nm1 = []
    step = max(1, k_max // 120)
    for k in range(0, k_max, step):
        px_k = lerp(gx0, gx1, k / 499.0)
        pts_n.append((px_k, gy(max(42, min(128, est_n[k])))))
        pts_nm1.append((px_k, gy(max(42, min(128, est_nm1[k])))))
    if k_max > 2:
        draw_curve(ctx, pts_n, color=C_WARM, width=3.2)
        draw_curve(ctx, pts_nm1, color=C_TEAL, width=3.5)

        draw_pill(ctx, gx1 - 8, gy(est_n[k_max - 1]) + 10, f"÷ n  → {est_n[k_max - 1]:.1f} (20%過小!)",
                  bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=13, align="right")
        draw_pill(ctx, gx1 - 8, gy(est_nm1[k_max - 1]) - 36, f"÷ (n−1) → {est_nm1[k_max - 1]:.1f} (的中!)",
                  bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=13, align="right")

    p_end = ease_out(seg(t, 9.6, 10.6))
    draw_card(ctx, rx + 24, ry + 394, rw - 48, 62, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.5, shadow=False, alpha=p_end)
    draw_text(ctx, "分母を n−1（自由度）にして割り増すことで、\n期待値が真の母分散 σ² にピッタリ一致する（不偏性）", rx + rw / 2, ry + 425,
              font=FONT_SANS, size=14, bold=True, color=C_TEAL, align="center", valign="middle", alpha=p_end)

    if t < 4.5:
        cap = "未知の母平均 μ の代わりに標本平均 x̄ を使うと、各点とのズレは常に控えめになります"
    elif t < 9.5:
        cap = "そのまま n で割ると母分散を過小評価してしまいますが、n−1 で割ると真値 σ² に収束します"
    else:
        cap = "標本から母集団のばらつきを推定するときは、必ず n−1 で割る「不偏分散 s²」を使います"
    draw_caption_bar(ctx, cap, badge="自由度 n−1", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 07. Box Plot & Standardization (Z-score / Hensachi)
# ---------------------------------------------------------------------------
def scene_07_boxplot_zscore(ctx, t):
    draw_header(ctx, "CHAPTER 02 · BOX PLOT & Z-SCORE", "箱ひげ図の読み方 ＆ 標準化・偏差値",
                "データの分布を一目で捉える箱ひげ図と、異なるテストを比較できるZスコア・偏差値", t)

    # Top panel: Animated Box Plot build-up
    bx, by, bw, bh = 48, 138, WIDTH - 96, 232
    draw_card(ctx, bx, by, bw, bh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_text(ctx, "① 箱ひげ図（5数要約＋外れ値）", bx + 24, by + 18, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    ax0, ax1 = bx + 90, bx + bw - 90
    mid_y = by + 124
    # Positions: min=12, Q1=32, Med=48, Q3=68, max_w=86, outlier=98
    def bx_of(v):
        return lerp(ax0, ax1, v / 100.0)

    p_dots = ease_out(seg(t, 0.3, 1.5))
    raw_pts = [12, 18, 25, 29, 32, 35, 39, 43, 46, 48, 51, 55, 60, 64, 68, 72, 78, 86, 98]
    for v in raw_pts:
        draw_circle(ctx, bx_of(v), mid_y + 42, 4.5 * p_dots, fill=C_WARM if v == 98 else C_TEAL, alpha=0.55 * p_dots)

    p_box = ease_out(seg(t, 1.6, 3.6))
    x_min, x_q1, x_med, x_q3, x_max, x_out = [bx_of(v) for v in (12, 32, 48, 68, 86, 98)]
    # Whiskers
    draw_line(ctx, lerp(x_q1, x_min, p_box), mid_y, x_q1, mid_y, color=C_INK, width=2.8, alpha=p_box)
    draw_line(ctx, x_q3, mid_y, lerp(x_q3, x_max, p_box), mid_y, color=C_INK, width=2.8, alpha=p_box)
    draw_line(ctx, x_min, mid_y - 18, x_min, mid_y + 18, color=C_INK, width=2.8, alpha=p_box)
    draw_line(ctx, x_max, mid_y - 18, x_max, mid_y + 18, color=C_INK, width=2.8, alpha=p_box)

    # Box Q1 to Q3
    rounded_rect(ctx, x_q1, mid_y - 30, (x_q3 - x_q1) * p_box, 60, 6)
    set_rgb(ctx, C_TEAL, 0.20 * p_box)
    ctx.fill_preserve()
    set_rgb(ctx, C_TEAL, p_box)
    ctx.set_line_width(3.0)
    ctx.stroke()

    # Median line
    draw_line(ctx, x_med, mid_y - 30, x_med, mid_y + 30, color=C_WARM, width=4.5, alpha=p_box)
    # Outlier
    p_out = ease_back(seg(t, 3.0, 4.0))
    draw_circle(ctx, x_out, mid_y, 8.5 * p_out, fill=C_WARM, stroke=C_SURFACE, stroke_w=2.0, alpha=p_out)

    # IQR bracket
    p_iqr = ease_out(seg(t, 3.4, 4.4))
    draw_line(ctx, x_q1, mid_y - 44, x_q3, mid_y - 44, color=C_TEAL, width=2.0, alpha=p_iqr)
    draw_line(ctx, x_q1, mid_y - 44, x_q1, mid_y - 36, color=C_TEAL, width=2.0, alpha=p_iqr)
    draw_line(ctx, x_q3, mid_y - 44, x_q3, mid_y - 36, color=C_TEAL, width=2.0, alpha=p_iqr)
    draw_pill(ctx, (x_q1 + x_q3) / 2, mid_y - 72, "IQR = Q3 − Q1（真ん中50%の幅）", bg=C_TEAL_SOFT, fg=C_TEAL, size=13, align="center", alpha=p_iqr)

    labels_box = [(x_min, "下端", C_TEXT_SUB), (x_q1, "Q1 (25%)", C_TEAL), (x_med, "中央値 (50%)", C_WARM),
                  (x_q3, "Q3 (75%)", C_TEAL), (x_max, "上端", C_TEXT_SUB), (x_out, "外れ値", C_WARM)]
    for lx_i, txt, col in labels_box:
        draw_text(ctx, txt, lx_i, mid_y + 62, font=FONT_SANS, size=13, bold=True, color=col, align="center", alpha=p_box)

    # Bottom panel: Z-score & Hensachi (Deviation Score)
    zx, zy, zw, zh = 48, 388, WIDTH - 96, 232
    p_z = ease_out(seg(t, 5.2, 6.2))
    draw_card(ctx, zx, zy, zw, zh, r=16, fill=C_SURFACE, border=C_BORDER, alpha=p_z)
    draw_text(ctx, "② 標準化（Zスコア）と 偏差値 の変換", zx + 24, zy + 18, font=FONT_SERIF, size=19, bold=True, color=C_INK, alpha=p_z)

    # Left side: bell curve showing x=75 (mu=60, sigma=10) -> z=+1.50
    gx0, gy0, gx1, gy1 = zx + 36, zy + 58, zx + 640, zy + 196
    pts_all = []
    pts_tail = []
    z_cur = lerp(0.0, 1.5, ease_in_out(seg(t, 6.4, 9.2)))
    for k in range(120):
        u = -3.4 + 6.8 * (k / 119.0)
        px_u = lerp(gx0, gx1, (u + 3.4) / 6.8)
        py_u = gy1 - normal_pdf(u, 0, 1.0) * 310
        pts_all.append((px_u, py_u))
        if u >= z_cur:
            pts_tail.append((px_u, py_u))
    draw_curve(ctx, pts_all, color=C_TEAL, width=3.0, fill_to_y=gy1, fill_alpha=0.14, alpha=p_z)
    if len(pts_tail) > 2:
        draw_curve(ctx, pts_tail, color=C_WARM, width=2.5, fill_to_y=gy1, fill_alpha=0.45, alpha=p_z)
    draw_line(ctx, gx0, gy1, gx1, gy1, color=C_TEXT_MUTED, width=1.8, alpha=p_z)

    x_zcur = lerp(gx0, gx1, (z_cur + 3.4) / 6.8)
    draw_line(ctx, x_zcur, gy0 + 8, x_zcur, gy1, color=C_WARM, width=3.0, alpha=p_z)
    score_cur = 60.0 + 10.0 * z_cur
    hensachi = 50.0 + 10.0 * z_cur
    top_pct = (1.0 - normal_cdf(z_cur)) * 100.0
    draw_pill(ctx, x_zcur, gy0 - 4, f"x={score_cur:.0f}点 (z=+{z_cur:.2f})", bg=C_WARM, fg=C_SURFACE, font=FONT_MONO, size=13, align="center", alpha=p_z)
    for zv in [-2, -1, 0, 1, 2]:
        xv = lerp(gx0, gx1, (zv + 3.4) / 6.8)
        draw_text(ctx, f"z={zv:+d}" if zv != 0 else "z=0 (μ)", xv, gy1 + 6, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center", alpha=p_z)

    # Right side: 3 live readout boxes
    rx0 = zx + 670
    readouts = [
        ("Zスコア = (x − μ) / σ", f"+{z_cur:.2f}", C_TEAL, C_TEAL_SOFT),
        ("偏差値 = 50 + 10z", f"{hensachi:.1f}", C_WARM, C_WARM_SOFT),
        ("上位パーセンタイル", f"上位 {top_pct:.1f}%", C_AMBER, C_AMBER_SOFT),
    ]
    for i, (rlbl, rval, rcol, rsoft) in enumerate(readouts):
        ry_i = zy + 50 + i * 56
        draw_card(ctx, rx0, ry_i, zw - 694, 48, r=10, fill=rsoft, border=rcol, border_w=1.4, shadow=False, alpha=p_z)
        draw_text(ctx, rlbl, rx0 + 16, ry_i + 24, font=FONT_SANS, size=14, bold=True, color=C_INK, valign="middle", alpha=p_z)
        draw_text(ctx, rval, rx0 + zw - 710, ry_i + 24, font=FONT_MONO, size=20, bold=True, color=rcol, align="right", valign="middle", alpha=p_z)

    if t < 5.2:
        cap = "箱ひげ図は「真ん中50%の幅（IQR）」と中央値・外れ値を1本の図に凝縮します"
    else:
        cap = "Zスコアは「平均から標準偏差いくつ分か」を表し、異なるテストでも公平に比較できます"
    draw_caption_bar(ctx, cap, badge="箱ひげ・偏差値", badge_color=C_TEAL if t < 5.2 else C_WARM, t=t)


# ---------------------------------------------------------------------------
# 08. Normal Distribution & 68-95-99.7% Rule
# ---------------------------------------------------------------------------
def scene_08_normal(ctx, t):
    draw_header(ctx, "CHAPTER 03 · NORMAL DISTRIBUTION", "正規分布と 68–95–99.7% ルール",
                "平均 μ で山の位置が、標準偏差 σ で広がりが決まる最も重要な連続型確率分布", t)

    # Phase 1 (0..4.5s): shift mu (0 -> +1.5 -> -1.2 -> 0)
    # Phase 2 (4.5..7.5s): stretch sigma (1.0 -> 0.55 -> 1.7 -> 1.0)
    # Phase 3 (7.5..13.0s): highlight ±1σ, ±2σ, ±3σ bands sequentially
    if t < 4.5:
        mu = 1.4 * math.sin(seg(t, 0.5, 4.3) * 2.0 * math.pi)
        sigma = 1.0
        phase_badge = "STEP 1: 平均 μ が山の中心を動かす"
    elif t < 7.6:
        mu = 0.0
        u = seg(t, 4.5, 7.5)
        sigma = 1.0 - 0.45 * math.sin(u * 2.0 * math.pi)
        phase_badge = "STEP 2: 標準偏差 σ が広がりを変える"
    else:
        mu = 0.0
        sigma = 1.0
        phase_badge = "STEP 3: 68 – 95 – 99.7% ルール"

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, phase_badge, bg=C_TEAL_SOFT, fg=C_TEAL, size=15)
    draw_pill(ctx, cx + cw - 26, cy + 20, f"N(μ = {mu:+.1f}, σ = {sigma:.2f}²)",
              bg=C_ELEVATED, fg=C_INK, font=FONT_MONO, size=16, align="right", border=C_BORDER)

    ax0, ay0, ax1, ay1 = cx + 64, cy + 88, cx + cw - 64, cy + 392
    draw_axes(ctx, ax0, ay0, ax1, ay1, grid_y=4)

    xmin, xmax = -4.2, 4.2
    def px_of(x):
        return lerp(ax0, ax1, (x - xmin) / (xmax - xmin))

    def py_of(y):
        return ay1 - (y / 0.82) * (ay1 - ay0 - 16)

    # Fill 68-95-99.7 bands in Phase 3
    if t >= 7.6:
        bands = [
            (3.0, ease_out(seg(t, 10.2, 11.2)), 0.14, "±3σ：99.7%", C_AMBER),
            (2.0, ease_out(seg(t, 9.0, 10.0)),  0.26, "±2σ：95.4%", C_TEAL_LIGHT),
            (1.0, ease_out(seg(t, 7.8, 8.8)),   0.44, "±1σ：68.3%", C_TEAL),
        ]
        for k_sig, bp, alpha_f, _, bcol in bands:
            if bp > 0.01:
                pts_b = []
                for j in range(90):
                    u = lerp(-k_sig, k_sig, j / 89.0)
                    pts_b.append((px_of(u), py_of(normal_pdf(u, 0, 1.0))))
                draw_curve(ctx, pts_b, color=bcol, width=0.0, fill_to_y=ay1, fill_alpha=alpha_f * bp)

    # Full curve
    pts = []
    for j in range(220):
        u = lerp(xmin, xmax, j / 219.0)
        pts.append((px_of(u), py_of(normal_pdf(u, mu, sigma))))
    draw_curve(ctx, pts, color=C_TEAL, width=4.0, fill_to_y=ay1 if t < 7.6 else None, fill_alpha=0.14)

    # Center mu dashed line
    draw_line(ctx, px_of(mu), py_of(normal_pdf(mu, mu, sigma)), px_of(mu), ay1, color=C_WARM, width=2.4, dashed=[5, 4])

    # X ticks
    for v in range(-4, 5):
        tx = px_of(v)
        lbl = "μ" if v == 0 else (f"{v:+d}σ" if t >= 7.6 else f"{v:+d}")
        draw_text(ctx, lbl, tx, ay1 + 10, font=FONT_MONO, size=14, bold=(v == 0), color=C_INK if v == 0 else C_TEXT_MUTED, align="center")

    # Rule callout cards at bottom of plot card in Phase 3
    if t >= 7.8:
        rule_items = [
            ("±1σ", "約 68.3%", C_TEAL, C_TEAL_SOFT, seg(t, 7.8, 8.6)),
            ("±2σ", "約 95.4%", C_WARM, C_WARM_SOFT, seg(t, 9.0, 9.8)),
            ("±3σ", "約 99.7%", C_AMBER, C_AMBER_SOFT, seg(t, 10.2, 11.0)),
        ]
        rw = 280
        rx_s = cx + (cw - (rw * 3 + 40)) / 2.0
        for i, (k_txt, pct_txt, rcol, rsoft, rp) in enumerate(rule_items):
            ap = ease_out(rp)
            if ap > 0.02:
                rx_i = rx_s + i * (rw + 20)
                draw_card(ctx, rx_i, cy + 422, rw, 44, r=10, fill=rsoft, border=rcol, border_w=1.5, shadow=False, alpha=ap)
                draw_text(ctx, f"{k_txt}  →  {pct_txt}", rx_i + rw / 2, cy + 444,
                          font=FONT_MONO, size=17, bold=True, color=rcol, align="center", valign="middle", alpha=ap)

    if t < 4.5:
        cap = "平均 μ が変わると、釣鐘の形はそのままで分布全体が左右に平行移動します"
    elif t < 7.6:
        cap = "標準偏差 σ が小さいほど鋭く高い山に、大きいほどなだらかで広い山になります"
    else:
        cap = "±1σ に約68%、±2σ に約95%、±3σ に約99.7%が収まるのが 68–95–99.7% ルールです"
    draw_caption_bar(ctx, cap, badge="正規分布", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 09. Binomial Distribution Bin(n, p)
# ---------------------------------------------------------------------------
def scene_09_binomial(ctx, t):
    draw_header(ctx, "CHAPTER 03 · BINOMIAL DISTRIBUTION", "二項分布：成功か失敗かを n 回くり返す",
                "確率 p で成功する2択の試行を独立に n 回行ったときの「成功回数 k」の分布", t)

    # Phase 1 (0..6.5s): n=16, sweep p = 0.2 -> 0.5 -> 0.8
    # Phase 2 (6.5..13.0s): p=0.5, increase n from 6 -> 32 and overlay normal approximation!
    if t < 6.5:
        n = 16
        if t < 3.2:
            p_prob = lerp(0.20, 0.50, ease_in_out(seg(t, 0.6, 2.8)))
        else:
            p_prob = lerp(0.50, 0.80, ease_in_out(seg(t, 3.6, 5.8)))
        stage = "フェーズ 1：成功確率 p を変えると山が左右に動く"
    else:
        p_prob = 0.50
        n = int(round(lerp(6, 32, ease_in_out(seg(t, 6.8, 11.0)))))
        stage = "フェーズ 2：試行回数 n が増えると正規分布に近づく"

    mean_b = n * p_prob
    sd_b = math.sqrt(n * p_prob * (1.0 - p_prob))

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, stage, bg=C_TEAL_SOFT if t < 6.5 else C_WARM_SOFT,
              fg=C_TEAL if t < 6.5 else C_WARM, size=14)
    draw_pill(ctx, cx + cw - 26, cy + 20, f"Bin(n={n}, p={p_prob:.2f})  |  期待値 np={mean_b:.1f}",
              bg=C_ELEVATED, fg=C_INK, font=FONT_MONO, size=15, align="right", border=C_BORDER)

    ax0, ay0, ax1, ay1 = cx + 70, cy + 84, cx + cw - 52, cy + 410
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="成功回数 k", ylabel="確率 P(X=k)", grid_y=4)

    max_k = 32 if t >= 6.5 else 16
    probs = [binomial_pmf(k, n, p_prob) for k in range(n + 1)]
    y_max = max(0.26, max(probs) * 1.18)
    slot_w = (ax1 - ax0 - 20) / float(max_k + 1)

    for k in range(n + 1):
        pk = probs[k]
        bh = (pk / y_max) * (ay1 - ay0 - 16)
        bx = ax0 + 10 + k * slot_w
        is_peak = abs(k - mean_b) <= 0.6
        rounded_rect(ctx, bx + 2, ay1 - bh, max(4, slot_w - 5), bh, 4)
        set_rgb(ctx, C_WARM if is_peak else C_TEAL, 0.85 if is_peak else 0.72)
        ctx.fill()
        if max_k <= 16 or k % 4 == 0:
            draw_text(ctx, str(k), bx + slot_w / 2, ay1 + 8, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center")

    # Overlay normal approximation when n grows large
    if t >= 8.2:
        na = ease_out(seg(t, 8.2, 9.6))
        pts_n = []
        for j in range(140):
            kv = lerp(0, n, j / 139.0)
            px_k = ax0 + 10 + (kv + 0.5) * slot_w
            py_k = ay1 - (normal_pdf(kv, mean_b, sd_b) / y_max) * (ay1 - ay0 - 16)
            pts_n.append((px_k, py_k))
        draw_curve(ctx, pts_n, color=C_WARM, width=3.5, dashed=[8, 5], alpha=na)
        draw_pill(ctx, ax1 - 12, ay0 + 14, f"正規近似 N({mean_b:.1f}, {sd_b*sd_b:.1f})",
                  bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=14, align="right", alpha=na)

    draw_text(ctx, "P(X = k) = nCk · p^k · (1−p)^(n−k)    期待値 E[X] = np,  分散 V[X] = np(1−p)",
              cx + cw / 2, cy + 452, font=FONT_MONO, size=14, bold=True, color=C_TEXT_SUB, align="center")

    if t < 6.5:
        cap = "コイン投げや広告クリックなど「2択×n回」の成功回数を表すのが二項分布です"
    else:
        cap = "試行回数 n が増えると、離散的な二項分布の棒グラフは滑らかな正規分布に近づきます"
    draw_caption_bar(ctx, cap, badge="二項分布", badge_color=C_TEAL, t=t)


SCENES_PART1 = [
    ("00-atlas-overview", "統計学の全体マップ（17秒ダイジェスト）", "全体像", "hero", 10.5, scene_00_overview),
    ("01-descriptive-vs-inferential", "記述統計と推測統計の2本柱", "第1章", "overview", 9.8, scene_01_desc_vs_inf),
    ("02-population-sampling", "無作為抽出 vs 偏った抽出（選択バイアス）", "第1章", "overview", 10.2, scene_02_sampling),
    ("03-four-scales", "データの4つの尺度（名義・順序・間隔・比例）", "第1章", "overview", 10.0, scene_03_four_scales),
    ("04-mean-median-outlier", "外れ値で動く平均値、動かない中央値", "第2章", "descriptive", 9.8, scene_04_mean_median),
    ("05-variance-sd", "分散と標準偏差：偏差を2乗する理由", "第2章", "descriptive", 9.6, scene_05_variance_sd),
    ("06-unbiased-n-minus-1", "なぜ不偏分散は n−1 で割るのか？", "第2章", "descriptive", 10.4, scene_06_unbiased),
    ("07-boxplot-zscore", "箱ひげ図と標準化・偏差値の仕組み", "第2章", "descriptive", 9.6, scene_07_boxplot_zscore),
    ("08-normal-distribution", "正規分布と 68–95–99.7% ルール", "第3章", "probability", 11.4, scene_08_normal),
    ("09-binomial-distribution", "二項分布と正規近似", "第3章", "probability", 10.8, scene_09_binomial),
]
