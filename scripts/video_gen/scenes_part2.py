"""
Statistics Atlas — Video Scenes Part 2 (Videos 10–19):
  10: Poisson Distribution Pois(λ)
  11: Student's t-Distribution (Heavy Tails -> Normal as df increases)
  12: Chi-Square Distribution χ²(df)
  13: Exponential Distribution & Memorylessness
  14: Law of Large Numbers (LLN) & Central Limit Theorem (CLT)
  15: Bayes' Theorem & Medical Test Paradox (100-unit grid)
  16: 95% Confidence Interval (20-trial sampling animation)
  17: Hypothesis Testing 5 Steps & p-value Tail Area
  18: Type I / Type II Errors & Statistical Power (α, β, 1−β)
  19: Choosing the Right Hypothesis Test (4 Core Paradigms)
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
    normal_pdf, normal_cdf, student_t_pdf, chisq_pdf, poisson_pmf, exp_pdf,
    set_rgb, rounded_rect, draw_card, draw_pill, draw_text,
    draw_arrow, draw_line, draw_circle, draw_curve, draw_axes,
    draw_header, draw_caption_bar,
)


# ---------------------------------------------------------------------------
# 10. Poisson Distribution Pois(λ)
# ---------------------------------------------------------------------------
def scene_10_poisson(ctx, t):
    draw_header(ctx, "CHAPTER 03 · POISSON DISTRIBUTION", "ポアソン分布：まれな出来事の発生回数",
                "一定時間・面積あたり平均 λ 回起こるイベントの回数分布（着信数・アクセス数など）", t)

    # Top strip: live random arrival timeline showing events in 1-hour windows
    tx, ty, tw, th = 48, 138, WIDTH - 96, 118
    draw_card(ctx, tx, ty, tw, th, r=14, fill=C_SURFACE, border=C_BORDER)
    draw_text(ctx, "ランダム到着タイムライン（例：コールセンターの1時間あたり着信）", tx + 22, ty + 14,
              font=FONT_SANS, size=14, bold=True, color=C_TEXT_SUB)

    # Smoothly sweep lambda: 1.5 -> 4.0 -> 9.0
    if t < 4.5:
        lam = lerp(1.2, 4.0, ease_in_out(seg(t, 0.8, 4.2)))
    elif t < 9.5:
        lam = lerp(4.0, 9.0, ease_in_out(seg(t, 5.0, 9.0)))
    else:
        lam = 9.0

    # Draw 4 one-hour blocks with deterministic arrivals proportional to lam
    rng = random.Random(314)
    bx0, bx1 = tx + 28, tx + tw - 28
    by_line = ty + 76
    draw_line(ctx, bx0, by_line, bx1, by_line, color=C_BORDER, width=2.4)
    blk_w = (bx1 - bx0) / 4.0
    for b in range(4):
        x_start = bx0 + b * blk_w
        draw_line(ctx, x_start, by_line - 18, x_start, by_line + 18, color=C_TEXT_MUTED, width=1.6)
        # Generate up to 12 candidate positions; reveal ~round(lam) events
        cnt = max(1, int(round(lam + [-1, 0, 1, 0][b])))
        evs = sorted(rng.uniform(0.08, 0.92) for _ in range(14))[:cnt]
        for u in evs:
            ex = x_start + u * blk_w
            draw_line(ctx, ex, by_line - 14, ex, by_line + 2, color=C_WARM, width=2.2)
            draw_circle(ctx, ex, by_line - 14, 4.5, fill=C_WARM)
        draw_text(ctx, f"{b+1}時間目: {cnt}件", x_start + blk_w / 2, by_line + 16,
                  font=FONT_MONO, size=12, bold=True, color=C_TEAL, align="center")
    draw_line(ctx, bx1, by_line - 18, bx1, by_line + 18, color=C_TEXT_MUTED, width=1.6)

    # Bottom main histogram card
    cx, cy, cw, ch = 48, 272, WIDTH - 96, 348
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 24, cy + 16, f"平均発生回数 λ = {lam:.1f}", bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=15)
    draw_pill(ctx, cx + cw - 24, cy + 16, f"期待値 E[X] = {lam:.1f}   分散 V[X] = {lam:.1f}",
              bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=15, align="right")

    ax0, ay0, ax1, ay1 = cx + 68, cy + 68, cx + cw - 44, cy + 298
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="発生回数 k", ylabel="確率 P(X=k)", grid_y=4)

    max_k = 20
    probs = [poisson_pmf(k, lam) for k in range(max_k + 1)]
    y_max = 0.38
    slot_w = (ax1 - ax0 - 16) / float(max_k + 1)
    for k in range(max_k + 1):
        bh = min(1.0, probs[k] / y_max) * (ay1 - ay0 - 12)
        rx_k = ax0 + 8 + k * slot_w
        is_mode = abs(k - lam) <= 0.6
        rounded_rect(ctx, rx_k + 3, ay1 - bh, slot_w - 7, bh, 4)
        set_rgb(ctx, C_WARM if is_mode else C_TEAL, 0.88 if is_mode else 0.72)
        ctx.fill()
        draw_text(ctx, str(k), rx_k + slot_w / 2, ay1 + 8, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center")

    draw_text(ctx, "P(X = k) = (λ^k · e^(-λ)) / k!   —   パラメータは λ のみ（平均と分散が一致）",
              cx + cw / 2, cy + 328, font=FONT_MONO, size=13, bold=True, color=C_TEXT_SUB, align="center")

    if t < 4.8:
        cap = "λ が小さいときは 0回・1回に偏った右裾の長い形になります（希少イベント）"
    elif t < 9.5:
        cap = "λ が大きくなるにつれてピークが右へ移動し、左右対称な山型（正規分布）に近づきます"
    else:
        cap = "ポアソン分布は「期待値 ＝ 分散 ＝ λ」になるのが大きな特徴です"
    draw_caption_bar(ctx, cap, badge="ポアソン分布", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 11. Student's t-Distribution (Heavy Tails vs Standard Normal)
# ---------------------------------------------------------------------------
def scene_11_t_dist(ctx, t):
    draw_header(ctx, "CHAPTER 03 · STUDENT'S T-DISTRIBUTION", "t分布：少サンプルで「裾野が厚くなる」理由",
                "母分散 σ² が未知のとき、標本から計算した s を使う不確かさが「厚い裾野」に現れる", t)

    # Smoothly sweep df: 1 -> 2 -> 5 -> 30
    if t < 3.0:
        df = lerp(1.0, 2.0, ease_in_out(seg(t, 1.0, 2.8)))
    elif t < 6.8:
        df = lerp(2.0, 8.0, ease_in_out(seg(t, 3.4, 6.4)))
    else:
        df = lerp(8.0, 30.0, ease_in_out(seg(t, 7.2, 11.2)))

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, f"自由度 df = n − 1 = {df:.1f}", bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=16)

    # Legend top-right
    draw_line(ctx, cx + cw - 360, cy + 34, cx + cw - 322, cy + 34, color=C_WARM, width=4.0)
    draw_text(ctx, "t分布（実線）", cx + cw - 314, cy + 24, font=FONT_SANS, size=14, bold=True, color=C_WARM)
    draw_line(ctx, cx + cw - 196, cy + 34, cx + cw - 158, cy + 34, color=C_TEAL, width=3.0, dashed=[6, 4])
    draw_text(ctx, "標準正規 N(0,1)", cx + cw - 150, cy + 24, font=FONT_SANS, size=14, bold=True, color=C_TEAL)

    ax0, ay0, ax1, ay1 = cx + 68, cy + 84, cx + cw - 54, cy + 392
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="t値", ylabel="確率密度", grid_y=4)

    xmin, xmax = -5.0, 5.0
    def px_of(x):
        return lerp(ax0, ax1, (x - xmin) / (xmax - xmin))
    def py_of(y):
        return ay1 - (y / 0.45) * (ay1 - ay0 - 16)

    # Standard normal dashed reference
    pts_n = [(px_of(lerp(xmin, xmax, i / 219.0)), py_of(normal_pdf(lerp(xmin, xmax, i / 219.0)))) for i in range(220)]
    draw_curve(ctx, pts_n, color=C_TEAL, width=2.8, dashed=[7, 5], alpha=0.85)

    # t-distribution curve
    pts_t = [(px_of(lerp(xmin, xmax, i / 219.0)), py_of(student_t_pdf(lerp(xmin, xmax, i / 219.0), df))) for i in range(220)]
    draw_curve(ctx, pts_t, color=C_WARM, width=4.2, fill_to_y=ay1, fill_alpha=0.18)

    # Highlight heavy right tail when df is small
    tail_a = clamp01(1.0 - (df - 1.0) / 14.0)
    if tail_a > 0.08:
        pts_rt = [(px_of(lerp(2.2, 5.0, i / 49.0)), py_of(student_t_pdf(lerp(2.2, 5.0, i / 49.0), df))) for i in range(50)]
        draw_curve(ctx, pts_rt, color=C_DANGER, width=0.0, fill_to_y=ay1, fill_alpha=0.35 * tail_a)
        draw_arrow(ctx, px_of(3.3), ay1 - 125, px_of(3.1), ay1 - 32, color=C_DANGER, width=2.5, head=10, alpha=tail_a)
        draw_pill(ctx, px_of(3.3), ay1 - 156, "裾野が厚い！（極端な値が出やすい）",
                  bg=C_WARM_SOFT, fg=C_DANGER, size=13, align="center", alpha=tail_a)

    # Show convergence badge when df approaches 30
    conv_a = ease_out(seg(t, 9.6, 10.8))
    if conv_a > 0.02:
        draw_pill(ctx, cx + cw / 2, ay0 + 20, "df ≥ 30 で標準正規分布 N(0,1) にほぼ一致！",
                  bg=C_TEAL_SOFT, fg=C_TEAL, size=16, align="center", alpha=conv_a, border=C_TEAL)

    for xv in range(-4, 5):
        draw_text(ctx, f"{xv:+d}" if xv != 0 else "0", px_of(xv), ay1 + 10, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center")

    draw_text(ctx, "t = (x̄ − μ) / (s / √n)   —   少サンプルの平均推定・t検定の主役",
              cx + cw / 2, cy + 444, font=FONT_MONO, size=15, bold=True, color=C_TEXT_SUB, align="center")

    if t < 4.5:
        cap = "サンプル数が少ない（自由度 df が小さい）ほど、標準偏差 s のブレを反映して裾野が厚くなります"
    elif t < 9.5:
        cap = "データが増えて自由度 df が上がると、ピークが高くなり裾野が引き締まっていきます"
    else:
        cap = "自由度 30 以上で標準正規分布とほぼ一致するため、実務の t検定 でも広く使われます"
    draw_caption_bar(ctx, cap, badge="t分布", badge_color=C_WARM, t=t)


# ---------------------------------------------------------------------------
# 12. Chi-Square Distribution χ²(df)
# ---------------------------------------------------------------------------
def scene_12_chisq(ctx, t):
    draw_header(ctx, "CHAPTER 03 · CHI-SQUARE DISTRIBUTION", "カイ二乗分布（χ²分布）：標準正規の2乗和",
                "独立な標準正規変数を2乗して k 個足し合わせた分布。クロス集計の独立性検定で活躍", t)

    # Sweep df: 1 -> 2 -> 4 -> 8 -> 14
    if t < 3.0:
        df = lerp(1.2, 2.5, ease_in_out(seg(t, 0.5, 2.8)))
    elif t < 7.0:
        df = lerp(2.5, 6.0, ease_in_out(seg(t, 3.2, 6.6)))
    else:
        df = lerp(6.0, 14.0, ease_in_out(seg(t, 7.2, 11.2)))

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, f"自由度 df = {df:.1f}", bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=16)
    draw_pill(ctx, cx + cw - 26, cy + 20, f"期待値 = {df:.1f}   分散 = {2*df:.1f}   （値域 χ² ≥ 0）",
              bg=C_ELEVATED, fg=C_INK, font=FONT_MONO, size=15, align="right", border=C_BORDER)

    ax0, ay0, ax1, ay1 = cx + 68, cy + 84, cx + cw - 54, cy + 392
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="χ² 値（必ず 0 以上）", ylabel="確率密度", grid_y=4)

    xmax = 28.0
    def px_of(x):
        return lerp(ax0, ax1, x / xmax)
    def py_of(y):
        return ay1 - min(1.0, y / 0.34) * (ay1 - ay0 - 16)

    # Ghost reference curves for df=2, 5, 10
    for ref_df in (2, 5, 10):
        pts_ref = [(px_of(0.12 + (xmax - 0.12) * i / 179.0), py_of(chisq_pdf(0.12 + (xmax - 0.12) * i / 179.0, ref_df))) for i in range(180)]
        draw_curve(ctx, pts_ref, color=C_BORDER, width=1.6, dashed=[4, 4], alpha=0.8)

    # Active chi-square curve
    pts = [(px_of(0.12 + (xmax - 0.12) * i / 219.0), py_of(chisq_pdf(0.12 + (xmax - 0.12) * i / 219.0, df))) for i in range(220)]
    draw_curve(ctx, pts, color=C_TEAL, width=4.2, fill_to_y=ay1, fill_alpha=0.22)

    # Mark expected value E[X] = df
    x_mean = px_of(df)
    draw_line(ctx, x_mean, ay0 + 26, x_mean, ay1, color=C_WARM, width=2.8, dashed=[6, 4])
    draw_pill(ctx, x_mean, ay0 + 6, f"平均 = df = {df:.1f}", bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=13, align="center")

    for xv in range(0, 29, 4):
        draw_text(ctx, str(xv), px_of(xv), ay1 + 10, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center")

    draw_text(ctx, "χ² = Z₁² + Z₂² + … + Z_k²   —   クロス集計表の独立性検定・適合度検定に使用",
              cx + cw / 2, cy + 444, font=FONT_MONO, size=15, bold=True, color=C_TEXT_SUB, align="center")

    if t < 4.5:
        cap = "2乗した数の和なので必ず0以上。自由度が小さいときは右に強く歪んだ形になります"
    elif t < 9.0:
        cap = "自由度 df が増えると分布の山が右へ移動し、期待値は常に自由度 df と一致します"
    else:
        cap = "自由度がさらに増えると左右対称な正規分布に近づき、適合度検定や独立性検定を支えます"
    draw_caption_bar(ctx, cap, badge="カイ二乗分布", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 13. Exponential Distribution & Memorylessness
# ---------------------------------------------------------------------------
def scene_13_exponential(ctx, t):
    draw_header(ctx, "CHAPTER 03 · EXPONENTIAL DISTRIBUTION", "指数分布：次の出来事までの「待ち時間」",
                "ポアソン過程のイベント間隔を表す連続分布。過去の待ち時間が影響しない「無記憶性」が特徴", t)

    # Phase 1 (0..6.5s): sweep lambda 0.4 -> 1.5 -> 0.7
    # Phase 2 (6.5..13.0s): hold lambda=0.7 and visually demonstrate memorylessness (shift tail x >= 2)
    if t < 6.5:
        lam = 0.4 + 1.0 * math.sin(seg(t, 0.4, 6.2) * math.pi)
        stage = "フェーズ 1：発生率 λ が高いほど待ち時間は短くなる"
    else:
        lam = 0.7
        stage = "フェーズ 2：無記憶性（すでに2分待っても、残りの分布は同じ！）"

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, stage, bg=C_TEAL_SOFT if t < 6.5 else C_AMBER_SOFT,
              fg=C_TEAL if t < 6.5 else C_AMBER, size=14)
    draw_pill(ctx, cx + cw - 26, cy + 20, f"λ = {lam:.2f}  |  平均待ち時間 1/λ = {1.0/lam:.2f}",
              bg=C_ELEVATED, fg=C_INK, font=FONT_MONO, size=15, align="right", border=C_BORDER)

    ax0, ay0, ax1, ay1 = cx + 68, cy + 86, cx + cw - 54, cy + 392
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="待ち時間 x（分）", ylabel="確率密度 f(x)", grid_y=4)

    xmax = 7.0
    def px_of(x):
        return lerp(ax0, ax1, x / xmax)
    def py_of(y):
        return ay1 - min(1.0, y / 1.55) * (ay1 - ay0 - 16)

    # Main exponential curve
    pts = [(px_of(xmax * i / 199.0), py_of(exp_pdf(xmax * i / 199.0, lam))) for i in range(200)]
    draw_curve(ctx, pts, color=C_TEAL, width=4.0, fill_to_y=ay1, fill_alpha=0.18)

    # Mean wait 1/lambda marker
    xm = px_of(min(xmax, 1.0 / lam))
    draw_line(ctx, xm, ay0 + 30, xm, ay1, color=C_TEAL, width=2.2, dashed=[5, 4])
    draw_text(ctx, f"平均 1/λ={1.0/lam:.2f}", xm - 8, ay0 + 36, font=FONT_MONO, size=13, bold=True, color=C_TEAL, align="right")

    # Phase 2: Memorylessness animation! Highlight x >= 2.0, then rescale it to show identical curve!
    if t >= 6.8:
        p_cut = ease_out(seg(t, 6.8, 8.0))
        p_norm = ease_in_out(seg(t, 8.4, 10.6))
        x_cut = 2.0
        draw_line(ctx, px_of(x_cut), ay0 + 14, px_of(x_cut), ay1, color=C_WARM, width=3.0, alpha=p_cut)
        draw_pill(ctx, px_of(x_cut), ay0 - 2, "すでに 2.0 分経過", bg=C_WARM_SOFT, fg=C_WARM, size=13, align="center", alpha=p_cut)

        # Conditional tail scaled up by e^(lambda * 2) as p_norm goes 0 -> 1
        scale_up = lerp(1.0, math.exp(lam * x_cut), p_norm)
        pts_cond = []
        for i in range(120):
            u = lerp(x_cut, xmax, i / 119.0)
            y_val = exp_pdf(u, lam) * scale_up
            pts_cond.append((px_of(u), py_of(y_val)))
        draw_curve(ctx, pts_cond, color=C_WARM, width=4.0, fill_to_y=ay1, fill_alpha=0.25 * p_cut, alpha=p_cut)
        if p_norm > 0.6:
            draw_pill(ctx, px_of(4.5), ay0 + 96, "条件付き残り待ち時間 = 最初と全く同じ指数分布！",
                      bg=C_AMBER_SOFT, fg=C_AMBER, size=15, align="center", alpha=seg(p_norm, 0.6, 1.0), border=C_AMBER)

    for xv in range(0, 8):
        draw_text(ctx, f"{xv}分", px_of(xv), ay1 + 10, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center")

    draw_text(ctx, "f(x) = λ · e^(−λx)   (x ≥ 0)   —   来店間隔・部品の寿命・アクセス間隔のモデル",
              cx + cw / 2, cy + 444, font=FONT_MONO, size=15, bold=True, color=C_TEXT_SUB, align="center")

    if t < 6.5:
        cap = "発生率 λ が大きいほど曲線は左に寄り、次のイベントまでの平均待ち時間 1/λ は短くなります"
    else:
        cap = "「2分待った後にあとt分待つ確率」は「最初からt分待つ確率」と一致する（無記憶性）"
    draw_caption_bar(ctx, cap, badge="指数分布", badge_color=C_AMBER if t >= 6.5 else C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 14. Law of Large Numbers (LLN) & Central Limit Theorem (CLT)
# ---------------------------------------------------------------------------
def scene_14_lln_clt(ctx, t):
    draw_header(ctx, "CHAPTER 03 · TWO GREAT THEOREMS", "統計学を支える2大定理：大数の法則 ＆ 中心極限定理",
                "左：試行を増やすと平均は真値へ収束（大数の法則）  右：標本平均の分布は正規分布になる（CLT）", t)

    # Left Card: Law of Large Numbers (Dice rolling 1..400, true mean 3.5)
    lx, ly, lw, lh = 48, 140, 560, 480
    rx, ry, rw, rh = 632, 140, 600, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_pill(ctx, lx + 22, ly + 18, "1. 大数の法則（LLN）", bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    draw_text(ctx, "サイコロの平均は 3.5 へ収束する", lx + 22, ly + 52, font=FONT_SERIF, size=20, bold=True, color=C_INK)

    rng1 = np.random.default_rng(123)
    rolls = rng1.integers(1, 7, size=360)
    run_avg = np.cumsum(rolls) / np.arange(1, 361)

    gx0, gy0, gx1, gy1 = lx + 56, ly + 106, lx + lw - 26, ly + 370
    draw_axes(ctx, gx0, gy0, gx1, gy1, xlabel="振った回数 n", ylabel="標本平均", grid_y=4)
    def lln_y(v):
        return lerp(gy1, gy0, (v - 1.5) / 4.0)
    for v in [2.0, 3.0, 3.5, 4.0, 5.0]:
        draw_text(ctx, f"{v:.1f}", gx0 - 8, lln_y(v), font=FONT_MONO, size=11, color=C_INK if v == 3.5 else C_TEXT_MUTED, align="right", valign="middle")
    draw_line(ctx, gx0, lln_y(3.5), gx1, lln_y(3.5), color=C_WARM, width=2.2, dashed=[6, 4])

    p_lln = ease_out(seg(t, 0.4, 5.8))
    n_cur = max(2, int(360 * p_lln))
    pts_lln = [(lerp(gx0, gx1, i / 359.0), lln_y(max(1.6, min(5.4, run_avg[i])))) for i in range(0, n_cur, 2)]
    draw_curve(ctx, pts_lln, color=C_TEAL, width=3.2)
    draw_circle(ctx, pts_lln[-1][0], pts_lln[-1][1], 5.5, fill=C_WARM)
    draw_pill(ctx, lx + lw - 24, ly + 100, f"n={n_cur}  平均={run_avg[n_cur-1]:.2f}", bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=13, align="right")

    draw_card(ctx, lx + 22, ly + 408, lw - 44, 52, r=10, fill=C_ELEVATED, border=C_BORDER, shadow=False)
    draw_text(ctx, "試行回数 n を増やすほど、偶然のブレが消えて真の期待値 μ に近づく", lx + lw / 2, ly + 434,
              font=FONT_SANS, size=13, bold=True, color=C_TEXT_SUB, align="center", valign="middle")

    # Right Card: Central Limit Theorem (Skewed exponential pop -> n=1 -> n=5 -> n=25)
    draw_pill(ctx, rx + 22, ry + 18, "2. 中心極限定理（CLT）", bg=C_WARM_SOFT, fg=C_WARM, size=14)
    draw_text(ctx, "歪んだ母集団でも「標本平均」は正規分布に！", rx + 22, ry + 52, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    if t < 6.5:
        n_samp = 1
        clt_label = "n = 1（元の歪んだ指数分布そのまま）"
    elif t < 9.2:
        n_samp = 5
        clt_label = "n = 5 個の平均（一気に山型へ！）"
    else:
        n_samp = 25
        clt_label = "n = 25 個の平均（美しい正規分布に一致！）"

    draw_pill(ctx, rx + rw - 22, ry + 96, clt_label, bg=C_WARM_SOFT if n_samp > 1 else C_SUBTLE,
              fg=C_WARM if n_samp > 1 else C_TEXT_SUB, size=13, align="right")

    # Precompute deterministic histogram for n_samp from Exp(scale=1.0)
    rng2 = np.random.default_rng(999)
    means = rng2.exponential(scale=1.0, size=(3000, n_samp)).mean(axis=1)
    counts, edges = np.histogram(means, bins=26, range=(0.0, 3.2), density=True)

    cx0, cy0, cx1, cy1 = rx + 50, ry + 130, rx + rw - 26, ry + 370
    draw_axes(ctx, cx0, cy0, cx1, cy1, xlabel="標本平均 x̄", ylabel="密度", grid_y=4)
    y_scale = max(1.1, float(counts.max()) * 1.15)
    bw = (cx1 - cx0) / len(counts)
    grow_c = ease_out(seg(t, 4.8, 6.0)) if n_samp == 1 else 1.0
    for i, cval in enumerate(counts):
        bh = (cval / y_scale) * (cy1 - cy0 - 12) * grow_c
        rounded_rect(ctx, cx0 + i * bw + 1, cy1 - bh, max(2, bw - 3), bh, 3)
        set_rgb(ctx, C_TEAL, 0.72)
        ctx.fill()

    # Theoretical Normal N(1.0, 1/n) overlay when n >= 5
    if n_samp >= 5:
        se = 1.0 / math.sqrt(n_samp)
        pts_norm = []
        for j in range(140):
            xv = lerp(0.0, 3.2, j / 139.0)
            px_v = lerp(cx0, cx1, xv / 3.2)
            py_v = cy1 - min(1.0, normal_pdf(xv, 1.0, se) / y_scale) * (cy1 - cy0 - 12)
            pts_norm.append((px_v, py_v))
        draw_curve(ctx, pts_norm, color=C_WARM, width=3.5)

    draw_card(ctx, rx + 22, ry + 408, rw - 44, 52, r=10, fill=C_WARM_SOFT, border=None, shadow=False)
    draw_text(ctx, "どんな歪んだ母集団でも、平均の分布は N(μ, σ²/n) になる！", rx + rw / 2, ry + 434,
              font=FONT_SANS, size=14, bold=True, color=C_WARM, align="center", valign="middle")

    if t < 5.5:
        cap = "大数の法則：回数を増やすほど偶然の偏りがならされ、標本平均は真の期待値へ収束します"
    else:
        cap = "中心極限定理：元の分布が歪んでいても、n個平均をとれば正規分布になり推測統計が成立します"
    draw_caption_bar(ctx, cap, badge="2大定理", badge_color=C_TEAL if t < 5.5 else C_WARM, t=t)


# ---------------------------------------------------------------------------
# 15. Bayes' Theorem & Medical Test Paradox (100-Cell = 10,000 People Grid)
# ---------------------------------------------------------------------------
def scene_15_bayes(ctx, t):
    draw_header(ctx, "CHAPTER 03 · BAYES' THEOREM", "ベイズの定理と「検査陽性のパラドックス」",
                "有病率 1%・感度 99%・特異度 95% の検査で陽性が出た。本当に病気である確率は？", t)

    # Left: 10x10 Grid (each square = 100 people; total 10,000 people)
    # 1 square = Sick (100 people -> 99 True Positive, 1 False Negative)
    # 99 squares = Healthy (9,900 people -> 5% = 495 False Positive ≈ 5 squares!)
    lx, ly, lw, lh = 48, 140, 580, 480
    rx, ry, rw, rh = 652, 140, 580, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_text(ctx, "10,000人の内訳（1マス = 100人）", lx + 24, ly + 20, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    p_sick = ease_out(seg(t, 0.8, 2.0))
    p_fp   = ease_out(seg(t, 3.2, 5.4))
    p_zoom = ease_out(seg(t, 7.2, 8.6))

    gx0, gy0 = lx + 92, ly + 64
    cell = 34
    gap = 6
    for r in range(10):
        for c in range(10):
            idx = r * 10 + c
            cx_i = gx0 + c * (cell + gap)
            cy_i = gy0 + r * (cell + gap)
            if idx == 0:
                # Sick -> True Positive (99/100)
                col = C_TEAL
                alpha = 0.25 + 0.75 * p_sick
                border = C_INK if p_zoom > 0.2 else None
            elif 1 <= idx <= 5:
                # Healthy but False Positive (~495 people ≈ 5 squares!)
                col = C_WARM if p_fp > 0.1 else C_SUBTLE
                alpha = lerp(0.85, 0.92, p_fp) if p_fp > 0.1 else 0.85
                border = C_INK if p_zoom > 0.2 else None
            else:
                # Healthy & True Negative (~9,405 people)
                col = C_SUBTLE
                alpha = lerp(0.9, 0.28, p_zoom)
                border = C_GRID
            rounded_rect(ctx, cx_i, cy_i, cell, cell, 6)
            set_rgb(ctx, col, alpha)
            ctx.fill_preserve()
            if border is not None:
                set_rgb(ctx, border, 0.7 if idx <= 5 else 0.4)
                ctx.set_line_width(2.0 if idx <= 5 else 1.0)
                ctx.stroke()
            else:
                ctx.new_path()

    # Legend under grid
    leg_y = ly + 448
    draw_circle(ctx, lx + 42, leg_y, 7, fill=C_TEAL)
    draw_text(ctx, "真陽性: 99人", lx + 56, leg_y, font=FONT_SANS, size=14, bold=True, color=C_TEAL, valign="middle")
    draw_circle(ctx, lx + 204, leg_y, 7, fill=C_WARM)
    draw_text(ctx, "偽陽性: 495人", lx + 218, leg_y, font=FONT_SANS, size=14, bold=True, color=C_WARM, valign="middle")
    draw_circle(ctx, lx + 378, leg_y, 7, fill=C_SUBTLE, stroke=C_BORDER)
    draw_text(ctx, "真陰性: 9,405人", lx + 392, leg_y, font=FONT_SANS, size=14, color=C_TEXT_MUTED, valign="middle")

    # Right Card: Step-by-step Bayesian arithmetic
    draw_text(ctx, "なぜ「99%」ではなく「16.7%」になる？", rx + 24, ry + 20, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    # Step 1 box
    p1 = ease_out(seg(t, 1.0, 2.2))
    draw_card(ctx, rx + 24, ry + 66, rw - 48, 86, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.6, shadow=False, alpha=p1)
    draw_text(ctx, "① 本当に病気の人（有病率 1% = 100人）", rx + 42, ry + 82, font=FONT_SANS, size=15, bold=True, color=C_TEAL, alpha=p1)
    draw_text(ctx, "感度 99% で正しく陽性  →  真陽性 = 99人", rx + 42, ry + 114, font=FONT_MONO, size=17, bold=True, color=C_INK, alpha=p1)

    # Step 2 box
    p2 = ease_out(seg(t, 3.4, 4.8))
    draw_card(ctx, rx + 24, ry + 168, rw - 48, 86, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=1.6, shadow=False, alpha=p2)
    draw_text(ctx, "② 健康な人（99% = 9,900人）", rx + 42, ry + 184, font=FONT_SANS, size=15, bold=True, color=C_WARM, alpha=p2)
    draw_text(ctx, "誤検出 5%（1−特異度） →  偽陽性 = 495人！", rx + 42, ry + 216, font=FONT_MONO, size=17, bold=True, color=C_WARM, alpha=p2)

    # Step 3: Proportion bar of all 594 positives!
    p3 = ease_out(seg(t, 6.8, 8.4))
    draw_card(ctx, rx + 24, ry + 272, rw - 48, 184, r=14, fill=C_ELEVATED, border=C_INK, border_w=2.0, shadow=False, alpha=p3)
    draw_text(ctx, "③ 陽性者 594人 中、本当の患者は？", rx + 42, ry + 290, font=FONT_SANS, size=16, bold=True, color=C_INK, alpha=p3)
    draw_text(ctx, "P(病気 | 陽性) = 99 / (99 + 495) = 16.7%", rx + 42, ry + 324, font=FONT_MONO, size=21, bold=True, color=C_WARM, alpha=p3)

    # Stacked horizontal bar showing 16.7% teal vs 83.3% warm
    bar_x, bar_y, bar_w, bar_h = rx + 42, ry + 372, rw - 84, 34
    fill_p = ease_in_out(seg(t, 7.6, 9.4))
    w_tp = bar_w * (99.0 / 594.0) * fill_p
    w_fp = bar_w * (495.0 / 594.0) * fill_p
    rounded_rect(ctx, bar_x, bar_y, bar_w, bar_h, 8)
    set_rgb(ctx, C_SUBTLE, p3)
    ctx.fill()
    if w_tp > 1:
        rounded_rect(ctx, bar_x, bar_y, w_tp, bar_h, 8)
        set_rgb(ctx, C_TEAL, p3)
        ctx.fill()
    if w_fp > 1:
        rounded_rect(ctx, bar_x + w_tp + 2, bar_y, max(0, w_fp - 2), bar_h, 6)
        set_rgb(ctx, C_WARM, 0.85 * p3)
        ctx.fill()
    draw_text(ctx, "真陽性 16.7%", bar_x + 4, bar_y + 42, font=FONT_MONO, size=13, bold=True, color=C_TEAL, alpha=p3)
    draw_text(ctx, "偽陽性 83.3%（健康な人の誤判定！）", bar_x + bar_w, bar_y + 42, font=FONT_MONO, size=13, bold=True, color=C_WARM, align="right", alpha=p3)

    if t < 3.4:
        cap = "1万人中、本当に病気の人は100人（1%）。感度99%で99人が正しく陽性になります"
    elif t < 7.0:
        cap = "一方、健康な9,900人のうち5%＝495人が偽陽性となり、真陽性の5倍も出てしまいます"
    else:
        cap = "珍しい事象ほど「事前確率（基準率）」の重みが大きくなるのがベイズの定理の核心です"
    draw_caption_bar(ctx, cap, badge="ベイズの定理", badge_color=C_WARM, t=t)


# ---------------------------------------------------------------------------
# 16. 95% Confidence Interval (20-Trial Simulation)
# ---------------------------------------------------------------------------
def scene_16_confidence_interval(ctx, t):
    draw_header(ctx, "CHAPTER 04 · CONFIDENCE INTERVAL", "95%信頼区間の本当の意味（20回抽出実験）",
                "動くのは「真の母平均 μ」ではなく「標本から作る区間」の方。20回中19回前後が真値を捕まえる", t)

    # Deterministic 20 intervals around true mu = 50 (sigma=10, n=25 -> SE=2.0, half-width = 1.96*2 = 3.92)
    rng = random.Random(2026)
    means = [rng.gauss(50.0, 2.0) for _ in range(20)]
    # Ensure exactly 1 clear miss at index 11 so the educational point is unmistakable (19/20 = 95%!)
    means[11] = 55.1
    for i in range(20):
        if i != 11 and abs(means[i] - 50.0) > 3.6:
            means[i] = 50.0 + (2.4 if means[i] > 50 else -2.4)

    # Phase 1 (0..8.8s): 20 intervals drop in at 95% level (z=1.96)
    # Phase 2 (8.8..13.0s): Smoothly compare width at 99% (wider) vs 90% (narrower) -> back to 95%
    if t < 8.8:
        z_crit = 1.96
        lvl_txt = "信頼水準：95%（±1.96·SE）"
    elif t < 11.0:
        z_crit = lerp(1.96, 2.58, ease_in_out(seg(t, 8.8, 10.2)))
        lvl_txt = "99%信頼区間 → 幅が広くなり当たりやすい"
    else:
        z_crit = lerp(2.58, 1.645, ease_in_out(seg(t, 11.0, 12.4)))
        lvl_txt = "90%信頼区間 → 幅は狭いが外れやすい"

    half_w = z_crit * 2.0

    lx, ly, lw, lh = 48, 140, 748, 480
    rx, ry, rw, rh = 818, 140, 414, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_pill(ctx, lx + 24, ly + 18, lvl_txt, bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    ax0, ax1 = lx + 52, lx + lw - 44
    def x_of(v):
        return lerp(ax0, ax1, (v - 38.0) / 24.0)

    # True mu = 50 vertical line (FIXED!)
    mu_x = x_of(50.0)
    draw_line(ctx, mu_x, ly + 64, mu_x, ly + 432, color=C_INK, width=2.8, dashed=[6, 4])
    draw_pill(ctx, mu_x, ly + 436, "真の母平均 μ = 50（固定）", bg=C_INK, fg=C_SURFACE, font=FONT_MONO, size=12, align="center")

    hits = 0
    shown = 0
    for i in range(20):
        ip = ease_out(seg(t, 0.5 + i * 0.34, 0.95 + i * 0.34))
        if ip <= 0.01:
            continue
        shown += 1
        m = means[i]
        lo, hi = m - half_w, m + half_w
        hit = (lo <= 50.0 <= hi)
        if hit:
            hits += 1
        col = C_TEAL if hit else C_WARM
        iy = ly + 74 + i * 18.2
        xm = x_of(m)
        xlo = lerp(xm, x_of(lo), ip)
        xhi = lerp(xm, x_of(hi), ip)
        draw_line(ctx, xlo, iy, xhi, iy, color=col, width=3.2 if hit else 4.2, alpha=ip)
        draw_line(ctx, xlo, iy - 4, xlo, iy + 4, color=col, width=2.0, alpha=ip)
        draw_line(ctx, xhi, iy - 4, xhi, iy + 4, color=col, width=2.0, alpha=ip)
        draw_circle(ctx, xm, iy, 4.0 * ip, fill=col, alpha=ip)
        if not hit:
            draw_text(ctx, "外れ!", xhi + 8, iy, font=FONT_SANS, size=12, bold=True, color=C_WARM, valign="middle", alpha=ip)

    # Right stats & misinterpretation warning card
    draw_text(ctx, "20回抽出の結果", rx + 24, ry + 22, font=FONT_SERIF, size=21, bold=True, color=C_INK)
    pct = (hits / shown * 100.0) if shown else 0.0
    draw_card(ctx, rx + 24, ry + 66, rw - 48, 96, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.6, shadow=False)
    draw_text(ctx, "真値 μ を含んだ区間", rx + 40, ry + 80, font=FONT_SANS, size=14, bold=True, color=C_TEAL)
    draw_text(ctx, f"{hits} / {shown}  ({pct:.0f}%)", rx + 40, ry + 108, font=FONT_MONO, size=32, bold=True, color=C_TEAL)

    draw_card(ctx, rx + 24, ry + 180, rw - 48, 128, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=1.5, shadow=False)
    draw_text(ctx, "× よくある誤解", rx + 38, ry + 194, font=FONT_SANS, size=15, bold=True, color=C_WARM)
    draw_text(ctx, "「真の母平均が95%の確率で\nこの区間の中に揺れ動く」\n→ 母平均 μ は動かない定数！",
              rx + 38, ry + 222, font=FONT_SANS, size=14, color=C_INK, max_width=rw - 76)

    draw_card(ctx, rx + 24, ry + 324, rw - 48, 134, r=12, fill=C_ELEVATED, border=C_TEAL, border_w=1.5, shadow=False)
    draw_text(ctx, "○ 正しい解釈", rx + 38, ry + 338, font=FONT_SANS, size=15, bold=True, color=C_TEAL)
    draw_text(ctx, "「同じ方法で区間を何度も作れば、\nその95%の区間が真値 μ を捕まえる」\n信頼水準↑ → 区間幅も広くなる",
              rx + 38, ry + 366, font=FONT_SANS, size=14, bold=True, color=C_INK, max_width=rw - 76)

    if t < 8.5:
        cap = "抽出のたびに区間が左右にブレます。青い線が的中、赤い線が真値 μ を外した区間です"
    else:
        cap = "信頼水準を99%に上げると安心感は増しますが、区間幅が広がり推定はざっくりになります"
    draw_caption_bar(ctx, cap, badge="95%信頼区間", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 17. Hypothesis Testing 5 Steps & p-value Tail Area
# ---------------------------------------------------------------------------
def scene_17_hypothesis_pvalue(ctx, t):
    draw_header(ctx, "CHAPTER 04 · HYPOTHESIS TESTING & P-VALUE", "仮説検定と p値 の正体",
                "「差がない（H₀）」世界で、今回のデータ以上に極端な結果が偶然起きる確率が p値", t)

    # Top horizontal 5-step progress strip
    steps = ["1. H₀/H₁設定", "2. 有意水準α=5%", "3. 検定統計量z", "4. p値算出", "5. H₀を棄却判定"]
    sw = (WIDTH - 96 - 48) / 5.0
    active_step = min(4, int(t / 2.2))
    for i, st in enumerate(steps):
        sx = 48 + i * (sw + 12)
        done = i <= active_step
        draw_card(ctx, sx, 138, sw, 46, r=10,
                  fill=C_TEAL if i == active_step else (C_TEAL_SOFT if done else C_SURFACE),
                  border=C_TEAL if done else C_BORDER, border_w=1.6, shadow=False)
        draw_text(ctx, st, sx + sw / 2, 161, font=FONT_SANS, size=14, bold=True,
                  color=C_SURFACE if i == active_step else (C_TEAL if done else C_TEXT_MUTED),
                  align="center", valign="middle")

    # Main Null Distribution Visualization Card
    cx, cy, cw, ch = 48, 200, WIDTH - 96, 420
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_text(ctx, "帰無仮説 H₀（差がない世界）の分布", cx + 28, cy + 20, font=FONT_SERIF, size=20, bold=True, color=C_INK)

    ax0, ay0, ax1, ay1 = cx + 64, cy + 74, cx + cw - 64, cy + 344
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="検定統計量 z", grid_y=3)
    xmin, xmax = -4.0, 4.0
    def px_of(x):
        return lerp(ax0, ax1, (x - xmin) / (xmax - xmin))
    def py_of(y):
        return ay1 - (y / 0.44) * (ay1 - ay0 - 12)

    # Full H0 curve
    pts = [(px_of(lerp(xmin, xmax, i / 219.0)), py_of(normal_pdf(lerp(xmin, xmax, i / 219.0)))) for i in range(220)]
    draw_curve(ctx, pts, color=C_TEAL, width=3.8, fill_to_y=ay1, fill_alpha=0.12)

    # Step 2 (t >= 2.2): Shade alpha = 0.05 two-tailed rejection regions (|z| >= 1.96)
    p_alpha = ease_out(seg(t, 2.2, 3.6))
    if p_alpha > 0.02:
        pts_l = [(px_of(lerp(-4.0, -1.96, i / 49.0)), py_of(normal_pdf(lerp(-4.0, -1.96, i / 49.0)))) for i in range(50)]
        pts_r = [(px_of(lerp(1.96, 4.0, i / 49.0)), py_of(normal_pdf(lerp(1.96, 4.0, i / 49.0)))) for i in range(50)]
        draw_curve(ctx, pts_l, color=C_AMBER, width=0.0, fill_to_y=ay1, fill_alpha=0.32 * p_alpha)
        draw_curve(ctx, pts_r, color=C_AMBER, width=0.0, fill_to_y=ay1, fill_alpha=0.32 * p_alpha)
        draw_line(ctx, px_of(-1.96), ay0 + 40, px_of(-1.96), ay1, color=C_AMBER, width=2.2, dashed=[5, 4], alpha=p_alpha)
        draw_line(ctx, px_of(1.96), ay0 + 40, px_of(1.96), ay1, color=C_AMBER, width=2.2, dashed=[5, 4], alpha=p_alpha)
        draw_pill(ctx, px_of(-2.95), ay1 - 80, "棄却域 2.5%", bg=C_AMBER_SOFT, fg=C_AMBER, size=13, align="center", alpha=p_alpha)
        draw_pill(ctx, px_of(2.95), ay1 - 80, "棄却域 2.5%", bg=C_AMBER_SOFT, fg=C_AMBER, size=13, align="center", alpha=p_alpha)

    # Step 3 & 4 (t >= 4.6): Observed statistic z = +2.35 drops in & illuminates outer p-value area!
    p_obs = ease_out(seg(t, 4.6, 6.2))
    z_obs = lerp(0.0, 2.35, p_obs)
    if p_obs > 0.02:
        x_obs = px_of(z_obs)
        draw_line(ctx, x_obs, ay0 + 96, x_obs, ay1, color=C_WARM, width=3.6, alpha=p_obs)
        draw_circle(ctx, x_obs, ay1, 7.0, fill=C_WARM, stroke=C_SURFACE, stroke_w=2.0, alpha=p_obs)
        draw_pill(ctx, x_obs, ay0 + 62, f"観測値 z = +{z_obs:.2f}", bg=C_WARM, fg=C_SURFACE, font=FONT_MONO, size=13, align="center", alpha=p_obs)

    # Step 4 (t >= 6.8): p-value area highlighted in vermilion
    p_pval = ease_out(seg(t, 6.8, 8.2))
    if p_pval > 0.02:
        pts_pl = [(px_of(lerp(-4.0, -2.35, i / 39.0)), py_of(normal_pdf(lerp(-4.0, -2.35, i / 39.0)))) for i in range(40)]
        pts_pr = [(px_of(lerp(2.35, 4.0, i / 39.0)), py_of(normal_pdf(lerp(2.35, 4.0, i / 39.0)))) for i in range(40)]
        draw_curve(ctx, pts_pl, color=C_WARM, width=0.0, fill_to_y=ay1, fill_alpha=0.58 * p_pval)
        draw_curve(ctx, pts_pr, color=C_WARM, width=0.0, fill_to_y=ay1, fill_alpha=0.58 * p_pval)

    # Step 5 (t >= 8.8): Verdict callout box positioned top-left cleanly away from z=+2.35
    p_ver = ease_back(seg(t, 8.8, 9.8))
    if p_ver > 0.02:
        draw_card(ctx, cx + 28, cy + 62, 386, 86, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=2.0, shadow=False, alpha=p_ver)
        draw_text(ctx, "p値 = 0.0188  <  α = 0.05", cx + 221, cy + 84, font=FONT_MONO, size=19, bold=True, color=C_WARM, align="center", alpha=p_ver)
        draw_text(ctx, "→ 帰無仮説 H₀ を棄却（統計的に有意！）", cx + 221, cy + 114, font=FONT_SANS, size=14, bold=True, color=C_INK, align="center", alpha=p_ver)

    for xv in range(-3, 4):
        draw_text(ctx, f"{xv:+d}" if xv != 0 else "0 (H₀中心)", px_of(xv), ay1 + 10, font=FONT_MONO, size=13, color=C_TEXT_MUTED, align="center")

    draw_text(ctx, "注意：p値 = 0.019 は「帰無仮説が正しい確率が1.9%」という意味ではない！",
              cx + cw / 2, cy + 388, font=FONT_SANS, size=15, bold=True, color=C_WARM, align="center")

    if t < 4.5:
        cap = "まず「差がない（H₀）」と仮定し、偶然5%未満しか起きない棄却域を事前に決めます"
    elif t < 8.6:
        cap = "観測された統計量 z=+2.35 より外側の面積（両側）が p値 = 0.0188 です"
    else:
        cap = "p < α なら「偶然とは考えにくい」としてH₀を棄却。逆に p ≥ α は「証拠不十分」を意味します"
    draw_caption_bar(ctx, cap, badge="仮説検定・p値", badge_color=C_WARM, t=t)


# ---------------------------------------------------------------------------
# 18. Type I & Type II Errors and Statistical Power (α, β, 1−β)
# ---------------------------------------------------------------------------
def scene_18_errors_power(ctx, t):
    draw_header(ctx, "CHAPTER 04 · ERRORS & POWER", "第1種・第2種の過誤と検出力（α・β・1−β）",
                "偽陽性(α)と偽陰性(β)はトレードオフ。両方減らす最強の方法はサンプルサイズ n を増やすこと", t)

    # Phase 1 (0..6.5s): sigma = 1.0, move cutoff c from 1.65 -> 2.3 -> 1.65 to show α vs β trade-off
    # Phase 2 (6.5..13.0s): increase sample size n (sigma shrinks 1.0 -> 0.58), cutoff tracks 1.96*sigma -> β collapses & Power soars!
    mu0 = 0.0
    mu1 = 2.6
    if t < 6.5:
        sd = 1.0
        cutoff = 1.65 + 0.65 * math.sin(seg(t, 1.2, 6.2) * math.pi)
        stage = "フェーズ 1：基準を厳しくすると α↓ だが β↑（トレードオフ）"
    else:
        sd = lerp(1.0, 0.56, ease_in_out(seg(t, 6.8, 10.6)))
        cutoff = 1.96 * sd
        stage = "フェーズ 2：サンプルサイズ n を増やすと曲線が細くなり検出力↑！"

    alpha_val = 1.0 - normal_cdf(cutoff, mu0, sd)
    beta_val = normal_cdf(cutoff, mu1, sd)
    power_val = 1.0 - beta_val

    cx, cy, cw, ch = 48, 140, WIDTH - 96, 480
    draw_card(ctx, cx, cy, cw, ch, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_pill(ctx, cx + 26, cy + 20, stage, bg=C_WARM_SOFT if t < 6.5 else C_SUCCESS_SOFT,
              fg=C_WARM if t < 6.5 else C_SUCCESS, size=14)

    # Live KPI pills top-right
    draw_pill(ctx, cx + cw - 340, cy + 20, f"α(偽陽性)={alpha_val*100:.1f}%", bg=C_WARM_SOFT, fg=C_WARM, font=FONT_MONO, size=13, align="right")
    draw_pill(ctx, cx + cw - 180, cy + 20, f"β(偽陰性)={beta_val*100:.1f}%", bg=C_AMBER_SOFT, fg=C_AMBER, font=FONT_MONO, size=13, align="right")
    draw_pill(ctx, cx + cw - 24, cy + 20, f"検出力={power_val*100:.1f}%", bg=C_SUCCESS_SOFT, fg=C_SUCCESS, font=FONT_MONO, size=13, align="right")

    ax0, ay0, ax1, ay1 = cx + 60, cy + 84, cx + cw - 60, cy + 372
    draw_axes(ctx, ax0, ay0, ax1, ay1, grid_y=3)
    xmin, xmax = -3.2, 6.0
    def px_of(x):
        return lerp(ax0, ax1, (x - xmin) / (xmax - xmin))
    def py_of(y):
        return ay1 - min(1.0, y / 0.78) * (ay1 - ay0 - 14)

    # Shaded regions
    # 1. Alpha (H0 >= cutoff)
    pts_a = [(px_of(lerp(cutoff, xmax, i / 59.0)), py_of(normal_pdf(lerp(cutoff, xmax, i / 59.0), mu0, sd))) for i in range(60)]
    draw_curve(ctx, pts_a, color=C_WARM, width=0.0, fill_to_y=ay1, fill_alpha=0.45)
    # 2. Beta (H1 <= cutoff)
    pts_b = [(px_of(lerp(xmin, cutoff, i / 59.0)), py_of(normal_pdf(lerp(xmin, cutoff, i / 59.0), mu1, sd))) for i in range(60)]
    draw_curve(ctx, pts_b, color=C_AMBER, width=0.0, fill_to_y=ay1, fill_alpha=0.38)
    # 3. Power 1 - Beta (H1 >= cutoff)
    pts_pw = [(px_of(lerp(cutoff, xmax, i / 69.0)), py_of(normal_pdf(lerp(cutoff, xmax, i / 69.0), mu1, sd))) for i in range(70)]
    draw_curve(ctx, pts_pw, color=C_SUCCESS, width=0.0, fill_to_y=ay1, fill_alpha=0.26)

    # Full curves H0 and H1
    pts0 = [(px_of(lerp(xmin, xmax, i / 219.0)), py_of(normal_pdf(lerp(xmin, xmax, i / 219.0), mu0, sd))) for i in range(220)]
    pts1 = [(px_of(lerp(xmin, xmax, i / 219.0)), py_of(normal_pdf(lerp(xmin, xmax, i / 219.0), mu1, sd))) for i in range(220)]
    draw_curve(ctx, pts0, color=C_INK, width=3.2)
    draw_curve(ctx, pts1, color=C_TEAL, width=3.5)

    # Threshold line
    xc = px_of(cutoff)
    draw_line(ctx, xc, ay0 + 14, xc, ay1, color=C_WARM, width=3.2, dashed=[6, 4])
    draw_pill(ctx, xc, ay0 - 2, "判定ライン", bg=C_INK, fg=C_SURFACE, size=12, align="center")

    draw_text(ctx, "H₀（差がない）", px_of(mu0), py_of(normal_pdf(mu0, mu0, sd)) - 26, font=FONT_SANS, size=15, bold=True, color=C_INK, align="center")
    draw_text(ctx, "H₁（本当に差がある）", px_of(mu1), py_of(normal_pdf(mu1, mu1, sd)) - 26, font=FONT_SANS, size=15, bold=True, color=C_TEAL, align="center")

    # Legend strip at bottom of card
    ly_b = cy + 412
    items = [
        ("第1種の過誤 α", "無罪を有罪にする（偽陽性）", C_WARM, C_WARM_SOFT),
        ("第2種の過誤 β", "真の効果を見逃す（偽陰性）", C_AMBER, C_AMBER_SOFT),
        ("検出力 1−β", "真の効果を正しく発見（目安80%+）", C_SUCCESS, C_SUCCESS_SOFT),
    ]
    iw = (cw - 88) / 3.0
    for i, (it, idesc, icol, isoft) in enumerate(items):
        ix = cx + 28 + i * (iw + 16)
        draw_card(ctx, ix, ly_b, iw, 52, r=10, fill=isoft, border=icol, border_w=1.2, shadow=False)
        draw_text(ctx, it, ix + 14, ly_b + 8, font=FONT_SANS, size=13, bold=True, color=icol)
        draw_text(ctx, idesc, ix + 14, ly_b + 28, font=FONT_SANS, size=12, color=C_INK)

    if t < 6.5:
        cap = "α を厳しくして偽陽性を減らすと、代わりに本物の効果を見逃す β が増えてしまいます"
    else:
        cap = "サンプル数 n を増やすと標準誤差 σ/√n が縮み、α を保ったまま検出力 1−β を80%以上に高められます"
    draw_caption_bar(ctx, cap, badge="過誤と検出力", badge_color=C_SUCCESS if t >= 6.5 else C_WARM, t=t)


# ---------------------------------------------------------------------------
# 19. Choosing Representative Hypothesis Tests (4 Core Tests)
# ---------------------------------------------------------------------------
def scene_19_choosing_tests(ctx, t):
    draw_header(ctx, "CHAPTER 04 · CHOOSING TESTS", "代表的な仮説検定の使い分け（4大パターン）",
                "「何を比べるか（平均 vs 割合）」と「グループ数・対応の有無」で最適な検定が決まる", t)

    quads = [
        ("① Welch の t検定", "独立した 2群 の平均比較", "例：新UI vs 旧UI の平均滞在時間", C_TEAL, C_TEAL_SOFT),
        ("② 対応のある t検定", "同じ対象の 前後比較（2時点）", "例：トレーニング前後の同じ人の記録", C_AMBER, C_AMBER_SOFT),
        ("③ 一元配置分散分析 (ANOVA)", "3群以上 の平均をまとめて比較", "例：3つの価格帯の平均売上比較", C_WARM, C_WARM_SOFT),
        ("④ カイ二乗検定 (独立性)", "カテゴリ間の 割合・件数 の偏り", "例：ボタンA/Bのクリック率(CVR)差", C_PURPLE, C_PURPLE_SOFT),
    ]

    qw, qh = 576, 224
    gap_x, gap_y = 32, 24
    for i, (title, sub, ex, col, soft) in enumerate(quads):
        col_i = i % 2
        row_i = i // 2
        qx = 48 + col_i * (qw + gap_x)
        qy = 142 + row_i * (qh + gap_y)
        p = ease_out(seg(t, 0.5 + i * 2.3, 1.4 + i * 2.3))
        active = (i * 2.3 <= t < (i + 1) * 2.3 + 0.8) or t >= 10.2
        draw_card(ctx, qx, qy, qw, qh, r=16, fill=C_SURFACE,
                  border=col if active else C_BORDER, border_w=2.4 if active else 1.4, alpha=p)
        draw_pill(ctx, qx + 20, qy + 16, title, bg=soft, fg=col, size=15, alpha=p)
        draw_text(ctx, sub, qx + 20, qy + 56, font=FONT_SERIF, size=19, bold=True, color=C_INK, alpha=p)
        draw_text(ctx, ex, qx + 20, qy + 88, font=FONT_SANS, size=13, color=C_TEXT_SUB, alpha=p)

        # Mini custom diagram inside bottom half of each quadrant
        vx0, vy0, vw, vh = qx + 22, qy + 118, qw - 44, 88
        rounded_rect(ctx, vx0, vy0, vw, vh, 10)
        set_rgb(ctx, C_ELEVATED, p)
        ctx.fill()

        anim = ease_out(seg(t, 1.1 + i * 2.3, 2.3 + i * 2.3))
        if i == 0:
            # 2 independent bell curves
            for shift, c_i, lbl in [(0.34, C_TEAL, "A群"), (0.66, C_WARM, "B群")]:
                pts_q = [(vx0 + vw * lerp(0.08, 0.92, k / 59.0),
                          vy0 + vh - 12 - normal_pdf(lerp(-3, 3, k / 59.0) - (shift - 0.5) * 6, 0, 0.85) * 145 * anim)
                         for k in range(60)]
                draw_curve(ctx, pts_q, color=c_i, width=2.8, fill_to_y=vy0 + vh - 12, fill_alpha=0.18, alpha=p)
                draw_text(ctx, lbl, vx0 + vw * shift, vy0 + 12, font=FONT_SANS, size=13, bold=True, color=c_i, align="center", alpha=p)
        elif i == 1:
            # Paired dots connected by arrows (before -> after)
            for k in range(4):
                by_k = vy0 + 16 + k * 18
                x_pre = vx0 + 110 + (k % 2) * 28
                x_post = lerp(x_pre, x_pre + 220 + (k % 3) * 18, anim)
                draw_circle(ctx, x_pre, by_k, 5.5, fill=C_TEXT_MUTED, alpha=p)
                draw_arrow(ctx, x_pre + 8, by_k, x_post - 8, by_k, color=C_AMBER, width=2.2, head=8, alpha=anim)
                draw_circle(ctx, x_post, by_k, 6.0, fill=C_AMBER, alpha=anim)
            draw_text(ctx, "前", vx0 + 52, vy0 + vh / 2, font=FONT_SANS, size=14, bold=True, color=C_TEXT_MUTED, valign="middle", alpha=p)
            draw_text(ctx, "後", vx0 + vw - 66, vy0 + vh / 2, font=FONT_SANS, size=14, bold=True, color=C_AMBER, valign="middle", alpha=p)
        elif i == 2:
            # 3 group bars with means + error bars
            heights = [0.46, 0.78, 0.62]
            lbls = ["案A", "案B", "案C"]
            for k, hv in enumerate(heights):
                bx_k = vx0 + 84 + k * 140
                bh_k = hv * 62 * anim
                rounded_rect(ctx, bx_k, vy0 + vh - 14 - bh_k, 76, bh_k, 6)
                set_rgb(ctx, C_WARM if k == 1 else C_TEAL, 0.78 * p)
                ctx.fill()
                draw_text(ctx, lbls[k], bx_k + 38, vy0 + vh - 12, font=FONT_SANS, size=12, bold=True, color=C_INK, align="center", valign="top", alpha=p)
        else:
            # 2x2 contingency table animated cells
            cells = [("A群 CV", "75"), ("A群 非CV", "1425"), ("B群 CV", "102"), ("B群 非CV", "1398")]
            cw_c = (vw - 36) / 4.0
            for k, (clbl, cval) in enumerate(cells):
                cx_c = vx0 + 12 + k * (cw_c + 4)
                rounded_rect(ctx, cx_c, vy0 + 14, cw_c, 60, 8)
                set_rgb(ctx, C_PURPLE_SOFT if k in (0, 2) else C_SURFACE, anim)
                ctx.fill_preserve()
                set_rgb(ctx, C_PURPLE if k in (0, 2) else C_BORDER, anim)
                ctx.set_line_width(1.4)
                ctx.stroke()
                draw_text(ctx, clbl, cx_c + cw_c / 2, vy0 + 26, font=FONT_SANS, size=11, bold=True, color=C_TEXT_SUB, align="center", alpha=anim)
                draw_text(ctx, cval, cx_c + cw_c / 2, vy0 + 48, font=FONT_MONO, size=16, bold=True, color=C_PURPLE if k in (0, 2) else C_INK, align="center", alpha=anim)

    if t < 5.0:
        cap = "2群の平均比較は「独立なら Welch t検定」「同一対象の前後なら 対応のあるt検定」を選びます"
    elif t < 9.5:
        cap = "3群以上はANOVAで一括検定（t検定の乱発はNG）、割合やクロス表にはカイ二乗検定を使います"
    else:
        cap = "データの種類（量的 vs 質的）と群の数を押さえれば、実務の検定選びで迷わなくなります"
    draw_caption_bar(ctx, cap, badge="検定の選び方", badge_color=C_TEAL, t=t)


SCENES_PART2 = [
    ("10-poisson-distribution", "ポアソン分布：まれな出来事の発生回数", "第3章", "probability", 9.6, scene_10_poisson),
    ("11-t-distribution", "t分布：少サンプルと厚い裾野", "第3章", "probability", 4.0, scene_11_t_dist),
    ("12-chisq-distribution", "カイ二乗分布：標準正規の2乗和", "第3章", "probability", 8.5, scene_12_chisq),
    ("13-exponential-distribution", "指数分布：待ち時間と無記憶性", "第3章", "probability", 10.6, scene_13_exponential),
    ("14-lln-and-clt", "大数の法則 ＆ 中心極限定理（CLT）", "第3章", "probability", 10.4, scene_14_lln_clt),
    ("15-bayes-paradox", "ベイズの定理と検査陽性のパラドックス", "第3章", "probability", 9.8, scene_15_bayes),
    ("16-confidence-interval", "95%信頼区間の正体（20回抽出実験）", "第4章", "inference", 8.4, scene_16_confidence_interval),
    ("17-hypothesis-pvalue", "仮説検定の5ステップとp値の直感", "第4章", "inference", 10.2, scene_17_hypothesis_pvalue),
    ("18-type1-type2-error", "第1種・第2種の過誤と検出力（α・β）", "第4章", "inference", 10.2, scene_18_errors_power),
    ("19-choosing-tests", "代表的な仮説検定の使い分け4パターン", "第4章", "inference", 10.6, scene_19_choosing_tests),
]
