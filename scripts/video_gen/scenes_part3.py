"""
Statistics Atlas — Video Scenes Part 3 (Videos 20–29):
  20: Correlation Patterns, Nonlinear U-Shape Trap & Single-Outlier Hijack
  21: Spurious Correlation vs Causation (Confounder & RCT)
  22: OLS Regression & Coefficient of Determination R² (Literal Residual Squares!)
  23: Multiple Regression, Multicollinearity (VIF) & Logistic Regression Sigmoid
  24: A/B Testing Practice & Peeking Trap
  25: Profiling Your Dataset (Histogram + Boxplot + Skewness)
  26: Pitfalls ①② — Truncated Y-Axis & Survivorship Bias
  27: Pitfalls ③④ — Simpson's Paradox & Multiple Comparisons (p-hacking)
  28: Pitfalls ⑤⑥ — Average Trap & Statistical vs Practical Significance
  29: Full Statistics Review Map (From Raw Data to Sound Decisions)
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
    normal_pdf,
    set_rgb, rounded_rect, draw_card, draw_pill, draw_text,
    draw_arrow, draw_line, draw_circle, draw_curve, draw_axes,
    draw_header, draw_caption_bar,
)


def _pearson_ols(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    r = sxy / math.sqrt(max(1e-9, sxx * syy))
    slope = sxy / max(1e-9, sxx)
    intercept = my - slope * mx
    return r, slope, intercept


# ---------------------------------------------------------------------------
# 20. Correlation Coefficient r, Nonlinear U-Shape & Single Outlier Trap
# ---------------------------------------------------------------------------
def scene_20_correlation(ctx, t):
    draw_header(ctx, "CHAPTER 05 · CORRELATION", "相関係数 r の正体と「非線形・外れ値の罠」",
                "相関係数 r は「直線的な連動」しか測れない。数値だけでなく必ず散布図を目視する", t)

    # 16 deterministic points morphing smoothly across 4 classic datasets!
    rng = random.Random(55)
    base_x = [lerp(0.12, 0.88, i / 15.0) for i in range(16)]
    noise = [rng.uniform(-0.07, 0.07) for _ in range(16)]

    # State 0: Strong positive (r ~ +0.96)
    s0 = [(x, clamp01(0.12 + 0.78 * x + n)) for x, n in zip(base_x, noise)]
    # State 1: Strong negative (r ~ -0.95)
    s1 = [(x, clamp01(0.88 - 0.78 * x + n)) for x, n in zip(base_x, noise)]
    # State 2: U-shaped parabola (r ~ 0.00 despite exact law!)
    s2 = [(x, clamp01(0.14 + 2.8 * ((x - 0.5) ** 2))) for x in base_x]
    # State 3: Uncorrelated cluster + 1 extreme outlier hijacking r to ~+0.88!
    rng_c = random.Random(88)
    s3 = [(rng_c.uniform(0.12, 0.36), rng_c.uniform(0.16, 0.42)) for _ in range(15)] + [(0.92, 0.90)]

    if t < 3.0:
        pts = s0
        mode_lbl = "① 強い正の相関（X↑ で Y↑）"
        mode_col = C_TEAL
        warn = None
    elif t < 6.0:
        u = ease_in_out(seg(t, 3.0, 4.4))
        pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(s0, s1)]
        mode_lbl = "② 強い負の相関（X↑ で Y↓）"
        mode_col = C_TEAL
        warn = None
    elif t < 9.2:
        u = ease_in_out(seg(t, 6.0, 7.4))
        pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(s1, s2)]
        mode_lbl = "③ 非線形の罠（U字型の明確な法則）"
        mode_col = C_WARM
        warn = "強い法則があるのに r ≈ 0.00！"
    else:
        u = ease_in_out(seg(t, 9.2, 10.6))
        pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(s2, s3)]
        mode_lbl = "④ 外れ値1点の罠（無相関 → 偽の高相関）"
        mode_col = C_WARM
        warn = "隅の1点だけで r が +0.88 に暴走！"

    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    r_val, slope, intercept = _pearson_ols(xs, ys)

    lx, ly, lw, lh = 48, 140, 704, 480
    rx, ry, rw, rh = 776, 140, 456, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_pill(ctx, lx + 24, ly + 18, mode_lbl, bg=C_WARM_SOFT if mode_col == C_WARM else C_TEAL_SOFT, fg=mode_col, size=15)

    ax0, ay0, ax1, ay1 = lx + 64, ly + 74, lx + lw - 42, ly + 422
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="変数 X", ylabel="変数 Y", grid_x=4, grid_y=4)

    # Regression line
    y_l0 = clamp01(intercept + slope * 0.04)
    y_l1 = clamp01(intercept + slope * 0.96)
    draw_line(ctx, lerp(ax0, ax1, 0.04), lerp(ay1, ay0, y_l0), lerp(ax0, ax1, 0.96), lerp(ay1, ay0, y_l1),
              color=C_WARM, width=3.2, dashed=[7, 5])

    # Data dots
    for i, (ux, uy) in enumerate(pts):
        px_i = lerp(ax0, ax1, ux)
        py_i = lerp(ay1, ay0, uy)
        is_outlier = (t >= 9.6 and i == 15)
        draw_circle(ctx, px_i, py_i, 10.5 if is_outlier else 7.2,
                    fill=C_WARM if (is_outlier or (6.8 <= t < 9.2)) else C_TEAL,
                    stroke=C_SURFACE, stroke_w=2.0)
        if is_outlier:
            draw_pill(ctx, px_i - 10, py_i - 42, "外れ値1点!", bg=C_WARM, fg=C_SURFACE, size=12, align="right")

    # Right Gauge Panel
    draw_text(ctx, "相関係数 r（−1 〜 +1）", rx + 24, ry + 24, font=FONT_SERIF, size=21, bold=True, color=C_INK)
    r_col = C_WARM if warn else C_TEAL
    draw_card(ctx, rx + 24, ry + 68, rw - 48, 108, r=14, fill=C_WARM_SOFT if warn else C_TEAL_SOFT, border=r_col, border_w=2.0, shadow=False)
    draw_text(ctx, f"r = {r_val:+.2f}", rx + rw / 2, ry + 114, font=FONT_MONO, size=44, bold=True, color=r_col, align="center", valign="middle")

    # Gauge bar -1 to +1
    gx0, gx1, gy_bar = rx + 34, rx + rw - 34, ry + 216
    draw_line(ctx, gx0, gy_bar, gx1, gy_bar, color=C_GRID, width=8.0)
    mid_g = (gx0 + gx1) / 2.0
    cur_g = lerp(gx0, gx1, (r_val + 1.0) / 2.0)
    draw_line(ctx, mid_g, gy_bar, cur_g, gy_bar, color=r_col, width=8.0)
    draw_circle(ctx, cur_g, gy_bar, 10.0, fill=r_col, stroke=C_SURFACE, stroke_w=2.5)
    for rv, rtxt in [(-1, "−1.0"), (0, "0"), (1, "+1.0")]:
        draw_text(ctx, rtxt, lerp(gx0, gx1, (rv + 1.0) / 2.0), gy_bar + 16, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center")

    if warn:
        draw_card(ctx, rx + 24, ry + 272, rw - 48, 86, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=1.8, shadow=False)
        draw_text(ctx, "⚠ 注意ポイント", rx + 40, ry + 286, font=FONT_SANS, size=14, bold=True, color=C_WARM)
        draw_text(ctx, warn, rx + 40, ry + 314, font=FONT_SANS, size=17, bold=True, color=C_INK)
    else:
        draw_card(ctx, rx + 24, ry + 272, rw - 48, 86, r=12, fill=C_ELEVATED, border=C_BORDER, shadow=False)
        draw_text(ctx, "直線的な連動の強さ", rx + 40, ry + 286, font=FONT_SANS, size=14, bold=True, color=C_TEAL)
        draw_text(ctx, "+1 に近いほど右上がり\n−1 に近いほど右下がり", rx + 40, ry + 312, font=FONT_SANS, size=14, color=C_TEXT_SUB)

    draw_card(ctx, rx + 24, ry + 380, rw - 48, 78, r=12, fill=C_INK, border=None, shadow=False)
    draw_text(ctx, "鉄則：r の数字だけで判断しない！\n必ず「散布図」を描いて形を確認する", rx + rw / 2, ry + 419,
              font=FONT_SANS, size=15, bold=True, color=C_SURFACE, align="center", valign="middle")

    if t < 6.0:
        cap = "相関係数 r は −1〜+1 をとり、2変数がどれだけ直線に沿って連動するかを数値化します"
    elif t < 9.2:
        cap = "U字型の放物線のように明確な法則があっても、直線ではないため r ≈ 0 になってしまいます"
    else:
        cap = "無相関の塊に外れ値が1点混ざるだけで r が急上昇するため、散布図の目視が必須です"
    draw_caption_bar(ctx, cap, badge="相関係数 r", badge_color=mode_col, t=t)


# ---------------------------------------------------------------------------
# 21. Spurious Correlation vs Causation (Confounder & RCT)
# ---------------------------------------------------------------------------
def scene_21_spurious(ctx, t):
    draw_header(ctx, "CHAPTER 05 · CORRELATION ≠ CAUSATION", "相関関係 ≠ 因果関係（擬似相関と交絡因子）",
                "「アイスが売れる日ほど水難事故が増える」— アイスを禁止すれば事故は減るか？", t)

    # Left Card: Time series showing Ice Cream & Drowning rising together in Summer
    lx, ly, lw, lh = 48, 140, 560, 480
    rx, ry, rw, rh = 632, 140, 600, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_text(ctx, "① 観測データ：2つがそっくり連動（r = +0.93）", lx + 24, ly + 22, font=FONT_SERIF, size=19, bold=True, color=C_INK)
    ax0, ay0, ax1, ay1 = lx + 56, ly + 82, lx + lw - 32, ly + 362
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="月（1月 → 12月）", ylabel="件数・売上", grid_y=4)

    months = list(range(1, 13))
    ice = [18, 20, 32, 46, 62, 76, 94, 98, 72, 48, 28, 22]
    drown = [14, 17, 26, 40, 56, 72, 91, 95, 66, 42, 24, 18]

    p_line = ease_out(seg(t, 0.6, 3.6))
    k_vis = max(2, int(round(12 * p_line)))
    pts_ice = [(lerp(ax0 + 14, ax1 - 14, i / 11.0), lerp(ay1 - 10, ay0 + 16, ice[i] / 105.0)) for i in range(k_vis)]
    pts_drw = [(lerp(ax0 + 14, ax1 - 14, i / 11.0), lerp(ay1 - 10, ay0 + 16, drown[i] / 105.0)) for i in range(k_vis)]
    draw_curve(ctx, pts_ice, color=C_TEAL, width=3.6)
    draw_curve(ctx, pts_drw, color=C_WARM, width=3.6, dashed=[7, 4])
    for i in range(k_vis):
        draw_circle(ctx, pts_ice[i][0], pts_ice[i][1], 4.5, fill=C_TEAL)
        draw_circle(ctx, pts_drw[i][0], pts_drw[i][1], 4.5, fill=C_WARM)
    for m in [1, 4, 7, 10, 12]:
        draw_text(ctx, f"{m}月", lerp(ax0 + 14, ax1 - 14, (m - 1) / 11.0), ay1 + 8, font=FONT_SANS, size=12, color=C_TEXT_MUTED, align="center")

    draw_pill(ctx, lx + 30, ly + 398, "━━ アイスの売上 (X)", bg=C_TEAL_SOFT, fg=C_TEAL, size=13)
    draw_pill(ctx, lx + 230, ly + 398, "┅┅ 水難事故件数 (Y)", bg=C_WARM_SOFT, fg=C_WARM, size=13)
    draw_text(ctx, "見かけ上は強い正の相関！ しかし X が Y の原因ではない", lx + 24, ly + 438, font=FONT_SANS, size=14, bold=True, color=C_WARM)

    # Right Card: Causal DAG revealing hidden Confounder + RCT solution
    draw_text(ctx, "② 真の因果構造と「交絡因子」の発見", rx + 24, ry + 22, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    # Nodes X and Y
    nx_x, nx_y = rx + 130, ry + 234
    ny_x, ny_y = rx + 470, ry + 234
    draw_card(ctx, nx_x - 100, nx_y - 34, 200, 68, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=2.0, shadow=False)
    draw_text(ctx, "アイスの売上増\n(変数 X)", nx_x, nx_y, font=FONT_SANS, size=15, bold=True, color=C_INK, align="center", valign="middle")

    draw_card(ctx, ny_x - 100, ny_y - 34, 200, 68, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=2.0, shadow=False)
    draw_text(ctx, "水難事故の増加\n(変数 Y)", ny_x, ny_y, font=FONT_SANS, size=15, bold=True, color=C_INK, align="center", valign="middle")

    # Dashed spurious correlation line between X and Y
    draw_line(ctx, nx_x + 104, nx_y, ny_x - 104, ny_y, color=C_WARM, width=2.8, dashed=[6, 5])
    draw_text(ctx, "擬似相関 ×", (nx_x + ny_x) / 2, ny_y - 22, font=FONT_SANS, size=14, bold=True, color=C_WARM, align="center")

    # Reveal Confounder Z (High Temperature) from t = 4.2s
    p_z = ease_back(seg(t, 4.2, 5.4))
    if p_z > 0.02:
        zx, zy = rx + rw / 2, ry + 110
        draw_card(ctx, zx - 135, zy - 38, 270, 76, r=14, fill=C_AMBER_SOFT, border=C_AMBER, border_w=2.5, alpha=p_z)
        draw_text(ctx, "気温が高い（夏）", zx, zy - 12, font=FONT_SERIF, size=19, bold=True, color=C_INK, align="center", valign="middle", alpha=p_z)
        draw_text(ctx, "交絡因子（真の共通原因 Z）", zx, zy + 16, font=FONT_SANS, size=13, bold=True, color=C_AMBER, align="center", valign="middle", alpha=p_z)
        p_arr = ease_out(seg(t, 5.2, 6.4))
        draw_arrow(ctx, zx - 50, zy + 40, nx_x + 20, nx_y - 38, color=C_AMBER, width=3.4, head=11, alpha=p_arr)
        draw_arrow(ctx, zx + 50, zy + 40, ny_x - 20, ny_y - 38, color=C_AMBER, width=3.4, head=11, alpha=p_arr)

    # Bottom RCT / A/B test solution card (t >= 8.0s)
    p_rct = ease_out(seg(t, 8.0, 9.2))
    draw_card(ctx, rx + 24, ry + 314, rw - 48, 144, r=14, fill=C_ELEVATED, border=C_TEAL, border_w=1.8, shadow=False, alpha=p_rct)
    draw_pill(ctx, rx + 42, ry + 328, "因果を確かめる最強の武器", bg=C_TEAL, fg=C_SURFACE, size=13, alpha=p_rct)
    draw_text(ctx, "ランダム化比較試験（RCT / A/Bテスト）", rx + 42, ry + 364, font=FONT_SERIF, size=19, bold=True, color=C_INK, alpha=p_rct)
    draw_text(ctx, "対象をランダムに A群 / B群 へ振り分けることで、\n気温や年齢などの交絡因子を両群で均等に相殺できる！",
              rx + 42, ry + 398, font=FONT_SANS, size=14, color=C_TEXT_SUB, max_width=rw - 84, alpha=p_rct)

    if t < 4.2:
        cap = "アイスの売上と水難事故は夏に同時に増えるため、相関係数 r = +0.93 の強い連動を見せます"
    elif t < 8.0:
        cap = "背後に潜む第3の変数「気温（交絡因子）」が両方を増やすため、見せかけの擬似相関が生まれます"
    else:
        cap = "因果関係を見極めるには、交絡因子を均等に分散させるランダム化比較試験（RCT）が最も強力です"
    draw_caption_bar(ctx, cap, badge="擬似相関・因果", badge_color=C_AMBER if t < 8.0 else C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 22. OLS Regression & Coefficient of Determination R² (Literal Residual Squares!)
# ---------------------------------------------------------------------------
def scene_22_ols(ctx, t):
    draw_header(ctx, "CHAPTER 05 · OLS REGRESSION", "最小二乗法（OLS）と決定係数 R²",
                "各データ点と直線の縦のズレ（残差）の「正方形の面積の合計」が最小になる直線を引く", t)

    # 8 crisp scatter points
    xs = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    ys = [2.1, 2.6, 4.3, 4.2, 6.1, 5.8, 7.4, 8.3]
    r_opt, b_opt, a_opt = _pearson_ols(xs, ys)
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    ss_tot = sum((y - my) ** 2 for y in ys)

    # Rotate candidate line through centroid (mx, my):
    # Starts tilted wrong (slope=0.15 -> swings past to 1.45 -> locks smoothly onto b_opt ~ 0.87!)
    if t < 3.5:
        slope = lerp(0.15, 1.42, ease_in_out(seg(t, 0.5, 3.3)))
        locked = False
    elif t < 7.2:
        slope = lerp(1.42, b_opt, ease_in_out(seg(t, 3.6, 6.8)))
        locked = (t >= 6.8)
    else:
        slope = b_opt
        locked = True
    intercept = my - slope * mx
    ss_res = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    r2_cur = 1.0 - ss_res / ss_tot

    lx, ly, lw, lh = 48, 140, 720, 480
    rx, ry, rw, rh = 792, 140, 440, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_pill(ctx, lx + 24, ly + 18, "最小二乗解にロック！ (残差の正方形面積が最小)" if locked else "直線の傾きを探索中…（正方形の面積合計に注目）",
              bg=C_SUCCESS_SOFT if locked else C_WARM_SOFT, fg=C_SUCCESS if locked else C_WARM, size=14)

    ax0, ay0, ax1, ay1 = lx + 64, ly + 74, lx + lw - 44, ly + 426
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="説明変数 X（例：広告費）", ylabel="目的変数 Y（例：売上）", grid_x=4, grid_y=4)

    def px(x):
        return lerp(ax0, ax1, x / 9.2)
    def py(y):
        return lerp(ay1, ay0, y / 10.0)

    # Draw literal residual SQUARES (y_i - y_hat_i)^2!
    for x, y in zip(xs, ys):
        yh = intercept + slope * x
        px_i, py_i, py_h = px(x), py(y), py(yh)
        side = abs(py_i - py_h)
        sq_top = min(py_i, py_h)
        # Put square to left or right to stay neat inside plot
        sq_x = px_i if (x < 6.5) else (px_i - side)
        if side > 1.5:
            rounded_rect(ctx, sq_x, sq_top, side, side, 2)
            set_rgb(ctx, C_TEAL if locked else C_WARM, 0.22)
            ctx.fill_preserve()
            set_rgb(ctx, C_TEAL if locked else C_WARM, 0.72)
            ctx.set_line_width(1.6)
            ctx.stroke()
        draw_line(ctx, px_i, py_i, px_i, py_h, color=C_WARM, width=2.4)

    # Regression line
    draw_line(ctx, px(0.3), py(intercept + slope * 0.3), px(8.8), py(intercept + slope * 8.8),
              color=C_SUCCESS if locked else C_WARM, width=3.8)
    # Centroid crosshair
    draw_circle(ctx, px(mx), py(my), 8.5, fill=C_AMBER, stroke=C_INK, stroke_w=2.0)
    # Scatter points on top
    for x, y in zip(xs, ys):
        draw_circle(ctx, px(x), py(y), 7.0, fill=C_TEAL, stroke=C_SURFACE, stroke_w=2.0)

    # Right panel: live SS_res meter & R² readout
    draw_text(ctx, "残差平方和と決定係数", rx + 24, ry + 24, font=FONT_SERIF, size=21, bold=True, color=C_INK)
    draw_card(ctx, rx + 24, ry + 68, rw - 48, 86, r=12, fill=C_ELEVATED, border=C_BORDER, shadow=False)
    draw_text(ctx, "現在の回帰直線式", rx + 40, ry + 82, font=FONT_SANS, size=13, bold=True, color=C_TEXT_MUTED)
    draw_text(ctx, f"ŷ = {intercept:.2f} + {slope:.2f}·X", rx + 40, ry + 110, font=FONT_MONO, size=22, bold=True, color=C_INK)

    # SS_res live bar (shrinks dramatically as line locks!)
    draw_card(ctx, rx + 24, ry + 170, rw - 48, 108, r=12, fill=C_SUCCESS_SOFT if locked else C_WARM_SOFT,
              border=C_SUCCESS if locked else C_WARM, border_w=1.8, shadow=False)
    draw_text(ctx, "残差の2乗和 Σ(yᵢ − ŷᵢ)²（正方形の総面積）", rx + 40, ry + 184, font=FONT_SANS, size=13, bold=True, color=C_INK)
    draw_text(ctx, f"{ss_res:.2f}" + ("  ← 最小！" if locked else ""), rx + 40, ry + 208, font=FONT_MONO, size=26, bold=True,
              color=C_SUCCESS if locked else C_WARM)
    bw_max = rw - 80
    bar_fill = clamp01(ss_res / 28.0) * bw_max
    rounded_rect(ctx, rx + 40, ry + 248, bw_max, 14, 7)
    set_rgb(ctx, C_SURFACE)
    ctx.fill()
    rounded_rect(ctx, rx + 40, ry + 248, max(8, bar_fill), 14, 7)
    set_rgb(ctx, C_SUCCESS if locked else C_WARM)
    ctx.fill()

    # R² readout
    draw_card(ctx, rx + 24, ry + 294, rw - 48, 162, r=12, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.6, shadow=False)
    draw_text(ctx, "決定係数 R² = 1 − SS_res / SS_tot", rx + 40, ry + 310, font=FONT_MONO, size=13, bold=True, color=C_TEAL)
    draw_text(ctx, f"R² = {max(0.0, r2_cur):.3f}", rx + 40, ry + 338, font=FONT_MONO, size=34, bold=True, color=C_TEAL)
    draw_text(ctx, f"Yのばらつきの {max(0.0, r2_cur)*100:.1f}% を直線で説明！\n単回帰では R² = r² に等しくなる",
              rx + 40, ry + 392, font=FONT_SANS, size=14, bold=True, color=C_INK)

    if not locked:
        cap = "直線の傾きを変えると、各データ点との縦のズレ（残差）の正方形面積が大きく変化します"
    else:
        cap = "残差の2乗和が最小となる直線が最小二乗法（OLS）。決定係数 R² は当てはまりの良さを表します"
    draw_caption_bar(ctx, cap, badge="最小二乗法", badge_color=C_SUCCESS if locked else C_WARM, t=t)


# ---------------------------------------------------------------------------
# 23. Multiple Regression, Multicollinearity (VIF) & Logistic Regression
# ---------------------------------------------------------------------------
def scene_23_multiple_logistic(ctx, t):
    draw_header(ctx, "CHAPTER 05 · MULTIPLE & LOGISTIC REGRESSION", "重回帰・多重共線性・ロジスティック回帰",
                "複数要因から数値を予測する「重回帰」と、Yes/Noの確率を予測する「ロジスティック回帰」", t)

    lx, ly, lw, lh = 48, 140, 574, 480
    rx, ry, rw, rh = 646, 140, 586, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Left: Multiple regression (Rent prediction) + Multicollinearity VIF warning
    draw_pill(ctx, lx + 22, ly + 18, "① 重回帰分析（複数の説明変数）", bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    draw_text(ctx, "家賃 = a + b₁広さ + b₂駅徒歩 + b₃築年数", lx + 22, ly + 54, font=FONT_MONO, size=16, bold=True, color=C_INK)

    factors = [
        ("部屋の広さ (㎡)", +0.68, C_TEAL, "＋広くなるほど家賃↑"),
        ("駅徒歩 (分)", -0.45, C_WARM, "−遠くなるほど家賃↓"),
        ("築年数 (年)", -0.32, C_AMBER, "−古くなるほど家賃↓"),
    ]
    mid_bar = lx + 290
    for i, (fname, wv, fcol, fnote) in enumerate(factors):
        fp = ease_out(seg(t, 0.7 + i * 0.7, 1.8 + i * 0.7))
        fy = ly + 114 + i * 62
        draw_text(ctx, fname, lx + 24, fy + 16, font=FONT_SANS, size=15, bold=True, color=C_INK, valign="middle", alpha=fp)
        draw_line(ctx, mid_bar, fy - 4, mid_bar, fy + 36, color=C_BORDER, width=1.6)
        bw_i = abs(wv) * 210 * fp
        bx_i = mid_bar if wv >= 0 else (mid_bar - bw_i)
        rounded_rect(ctx, bx_i, fy + 4, bw_i, 24, 6)
        set_rgb(ctx, fcol, 0.82 * fp)
        ctx.fill()
        draw_text(ctx, fnote, lx + 24, fy + 38, font=FONT_SANS, size=12, color=C_TEXT_MUTED, alpha=fp)

    # Multicollinearity warning box (t >= 4.0s)
    p_vif = ease_out(seg(t, 4.0, 5.2))
    draw_card(ctx, lx + 22, ly + 314, lw - 44, 144, r=14, fill=C_WARM_SOFT, border=C_WARM, border_w=1.8, shadow=False, alpha=p_vif)
    draw_pill(ctx, lx + 38, ly + 328, "⚠ 注意：多重共線性（VIF > 10）", bg=C_WARM, fg=C_SURFACE, size=13, alpha=p_vif)
    draw_text(ctx, "「面積(㎡)」と「畳数」のように説明変数同士が強く相関すると、\n回帰係数が不安定になり符号が逆転することもある！\n→ 相関の強い片方を外し、VIF値で確認する",
              lx + 38, ly + 364, font=FONT_SANS, size=14, bold=True, color=C_INK, max_width=lw - 76, alpha=p_vif)

    # Right: Logistic Regression Sigmoid Curve (Yes/No Probability 0% -> 100%)
    p_r = ease_out(seg(t, 5.6, 6.6))
    draw_pill(ctx, rx + 22, ry + 18, "② ロジスティック回帰（Yes / No 予測）", bg=C_PURPLE_SOFT, fg=C_PURPLE, size=14, alpha=p_r)
    draw_text(ctx, "S字シグモイド曲線で「確率 0〜100%」を予測", rx + 22, ry + 54, font=FONT_SERIF, size=19, bold=True, color=C_INK, alpha=p_r)

    ax0, ay0, ax1, ay1 = rx + 68, ry + 106, rx + rw - 36, ry + 356
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="利用頻度・スコア X", ylabel="購入/解約確率 P", grid_y=4, alpha=p_r)
    draw_text(ctx, "1.0 (Yes)", ax0 - 8, ay0 + 8, font=FONT_MONO, size=11, color=C_TEAL, align="right", alpha=p_r)
    draw_text(ctx, "0.5", ax0 - 8, (ay0 + ay1) / 2, font=FONT_MONO, size=11, color=C_TEXT_MUTED, align="right", valign="middle", alpha=p_r)
    draw_text(ctx, "0.0 (No)", ax0 - 8, ay1 - 4, font=FONT_MONO, size=11, color=C_WARM, align="right", alpha=p_r)
    draw_line(ctx, ax0, (ay0 + ay1) / 2, ax1, (ay0 + ay1) / 2, color=C_GRID, width=1.6, dashed=[5, 4], alpha=p_r)

    # Binary dots at y=0 and y=1
    no_xs = [-4.2, -3.5, -2.8, -2.0, -1.4, -0.7, 0.2]
    yes_xs = [-0.4, 0.6, 1.3, 2.0, 2.7, 3.4, 4.1]
    def sx(v):
        return lerp(ax0, ax1, (v + 5.0) / 10.0)
    for xv in no_xs:
        draw_circle(ctx, sx(xv), ay1 - 8, 6.0, fill=C_WARM, stroke=C_SURFACE, stroke_w=1.5, alpha=p_r)
    for xv in yes_xs:
        draw_circle(ctx, sx(xv), ay0 + 8, 6.0, fill=C_TEAL, stroke=C_SURFACE, stroke_w=1.5, alpha=p_r)

    # Sigmoid curve drawing left-to-right!
    sig_p = ease_in_out(seg(t, 6.8, 10.2))
    k_sig = max(2, int(140 * sig_p))
    pts_sig = []
    for j in range(k_sig):
        xv = lerp(-5.0, 5.0, j / 139.0)
        prob = 1.0 / (1.0 + math.exp(-1.15 * xv))
        pts_sig.append((sx(xv), lerp(ay1 - 8, ay0 + 8, prob)))
    if sig_p > 0.02:
        draw_curve(ctx, pts_sig, color=C_PURPLE, width=4.2, alpha=p_r)

    draw_card(ctx, rx + 22, ry + 394, rw - 44, 64, r=12, fill=C_PURPLE_SOFT, border=C_PURPLE, border_w=1.4, shadow=False, alpha=p_r)
    draw_text(ctx, "P(Y=1 | X) = 1 / (1 + e^(−(a + bX)))\n直線では 0〜1 をはみ出すため、S字曲線で確率に変換する",
              rx + rw / 2, ry + 426, font=FONT_MONO, size=13, bold=True, color=C_INK, align="center", valign="middle", alpha=p_r)

    if t < 5.6:
        cap = "重回帰は複数要因の影響を同時に評価できますが、似た変数同士の「多重共線性」に注意します"
    else:
        cap = "購入する/しない等の2値予測には、出力を0〜100%に収めるロジスティック回帰を使います"
    draw_caption_bar(ctx, cap, badge="発展回帰", badge_color=C_PURPLE if t >= 5.6 else C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 24. A/B Testing in Practice & Peeking Trap
# ---------------------------------------------------------------------------
def scene_24_ab_testing(ctx, t):
    draw_header(ctx, "CHAPTER 06 · A/B TESTING", "実務の A/B テスト検定と「ピーキングの罠」",
                "2群比率のz検定でCVR差を判定。途中で結果を見て止める「ピーキング」は偽陽性を急増させる", t)

    lx, ly, lw, lh = 48, 140, 596, 480
    rx, ry, rw, rh = 668, 140, 564, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Left: Pattern A (5.0%, n=1500) vs Pattern B (6.8%, n=1500) distributions separating!
    draw_pill(ctx, lx + 22, ly + 18, "① 2群比率の z検定（A/Bテスト判定）", bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    draw_text(ctx, "現行A (5.00%) vs 新案B (6.80%) — 各 n=1,500", lx + 22, ly + 52, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    ax0, ay0, ax1, ay1 = lx + 56, ly + 102, lx + lw - 32, ly + 318
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="コンバージョン率 (CVR %)", ylabel="推定分布", grid_y=3)
    def px_cvr(v):
        return lerp(ax0, ax1, (v - 2.5) / 7.0)
    def py_cvr(d):
        return ay1 - min(1.0, d / 0.80) * (ay1 - ay0 - 14)

    p_ab = ease_out(seg(t, 0.5, 3.2))
    mu_a, sd_a = 5.00, 0.56
    mu_b, sd_b = lerp(5.00, 6.80, p_ab), 0.65
    pts_a = [(px_cvr(lerp(2.5, 9.5, i / 159.0)), py_cvr(normal_pdf(lerp(2.5, 9.5, i / 159.0), mu_a, sd_a))) for i in range(160)]
    pts_b = [(px_cvr(lerp(2.5, 9.5, i / 159.0)), py_cvr(normal_pdf(lerp(2.5, 9.5, i / 159.0), mu_b, sd_b))) for i in range(160)]
    draw_curve(ctx, pts_a, color=C_TEAL, width=3.5, fill_to_y=ay1, fill_alpha=0.22)
    draw_curve(ctx, pts_b, color=C_WARM, width=3.5, fill_to_y=ay1, fill_alpha=0.22)

    draw_text(ctx, "A: 5.0%", px_cvr(mu_a), py_cvr(normal_pdf(mu_a, mu_a, sd_a)) - 22, font=FONT_MONO, size=14, bold=True, color=C_TEAL, align="center")
    draw_text(ctx, f"B: {mu_b:.1f}%", px_cvr(mu_b), py_cvr(normal_pdf(mu_b, mu_b, sd_b)) - 22, font=FONT_MONO, size=14, bold=True, color=C_WARM, align="center")
    for cv in [3, 4, 5, 6, 7, 8, 9]:
        draw_text(ctx, f"{cv}%", px_cvr(cv), ay1 + 8, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center")

    # Result pill strip
    p_res = ease_out(seg(t, 3.0, 4.0))
    draw_card(ctx, lx + 22, ly + 372, lw - 44, 86, r=12, fill=C_SUCCESS_SOFT, border=C_SUCCESS, border_w=1.8, shadow=False, alpha=p_res)
    draw_text(ctx, "相対リフト +36.0%   |   p値 = 0.0365 < 0.05", lx + 38, ly + 390, font=FONT_MONO, size=16, bold=True, color=C_SUCCESS, alpha=p_res)
    draw_text(ctx, "→ 統計的に有意差あり！ 差の95%CI [+0.11pt, +3.49pt]", lx + 38, ly + 422, font=FONT_SANS, size=14, bold=True, color=C_INK, alpha=p_res)

    # Right: Peeking Trap animation! (Even when TRUE effect = 0, checking p-value daily crosses 0.05!)
    p_pk = ease_out(seg(t, 5.2, 6.2))
    draw_pill(ctx, rx + 22, ry + 18, "② 実務の罠：ピーキング（途中覗き見）", bg=C_WARM_SOFT, fg=C_WARM, size=14, alpha=p_pk)
    draw_text(ctx, "本当は差が 0 なのに、毎日判定すると誤爆する！", rx + 22, ry + 52, font=FONT_SERIF, size=18, bold=True, color=C_INK, alpha=p_pk)

    bx0, by0, bx1, by1 = rx + 64, ry + 102, rx + rw - 28, ry + 318
    draw_axes(ctx, bx0, by0, bx1, by1, xlabel="経過日数（Day 1 → Day 14）", ylabel="p値", grid_y=4, alpha=p_pk)

    # p = 0.05 danger line
    y_05 = lerp(by1, by0, 0.05 / 0.55)
    rounded_rect(ctx, bx0, y_05, bx1 - bx0, by1 - y_05, 0)
    set_rgb(ctx, C_WARM, 0.14 * p_pk)
    ctx.fill()
    draw_line(ctx, bx0, y_05, bx1, y_05, color=C_WARM, width=2.2, dashed=[6, 4], alpha=p_pk)
    draw_text(ctx, "α=0.05", bx0 - 6, y_05, font=FONT_MONO, size=11, bold=True, color=C_WARM, align="right", valign="middle", alpha=p_pk)

    # Simulated daily p-values under H0=true that dips below 0.05 on Day 6 then bounces back to 0.34!
    p_series = [0.46, 0.31, 0.22, 0.14, 0.08, 0.032, 0.07, 0.13, 0.19, 0.26, 0.31, 0.28, 0.37, 0.41]
    prog = ease_out(seg(t, 5.8, 10.6))
    k_d = max(2, int(round(14 * prog)))
    pts_p = [(lerp(bx0 + 10, bx1 - 10, i / 13.0), lerp(by1, by0, min(0.54, p_series[i]) / 0.55)) for i in range(k_d)]
    if prog > 0.02:
        draw_curve(ctx, pts_p, color=C_INK, width=3.0, alpha=p_pk)
        for i, (px_d, py_d) in enumerate(pts_p):
            hit_bad = (p_series[i] < 0.05)
            draw_circle(ctx, px_d, py_d, 7.5 if hit_bad else 4.2, fill=C_WARM if hit_bad else C_TEAL, alpha=p_pk)
            if hit_bad:
                draw_pill(ctx, px_d + 46, py_d - 68, "Day 6で偶然 p=0.03!\nここで止めると偽陽性", bg=C_WARM, fg=C_SURFACE, size=11, align="center", alpha=p_pk)

    draw_card(ctx, rx + 22, ry + 372, rw - 44, 86, r=12, fill=C_AMBER_SOFT, border=C_AMBER, border_w=1.6, shadow=False, alpha=p_pk)
    draw_text(ctx, "対策：事前に必要サンプル数を決めて固定！", rx + 38, ry + 384, font=FONT_SANS, size=14, bold=True, color=C_AMBER, alpha=p_pk)
    draw_text(ctx, "予定期間が終わるまで途中で打ち切らず、\n最後に1回だけ検定を行うのが正しいA/Bテスト", rx + 38, ry + 410, font=FONT_SANS, size=13, color=C_INK, alpha=p_pk)

    if t < 5.2:
        cap = "A/Bテストでは2群のCVR差と95%信頼区間を出し、偶然のブレを超えた改善か検定します"
    else:
        cap = "毎日p値を覗いて「0.05を切ったら終了」にすると、偽陽性率が20〜30%以上に跳ね上がります"
    draw_caption_bar(ctx, cap, badge="A/Bテスト", badge_color=C_WARM if t >= 5.2 else C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 25. Profiling Data Distribution (Histogram + Boxplot + Skewness)
# ---------------------------------------------------------------------------
def scene_25_data_profile(ctx, t):
    draw_header(ctx, "CHAPTER 06 · EXPLORATORY DATA ANALYSIS", "手元データの健康診断：分析前に必ず見る4指標",
                "いきなり検定せず、まずヒストグラム・箱ひげ図・平均と中央値・歪度でデータの形を確かめる", t)

    # Skewed income dataset from data.js
    vals = [310, 340, 360, 380, 400, 410, 420, 440, 450, 470, 490, 510, 540, 580, 620, 680, 750, 890, 1450, 3200]
    arr = np.array(vals, dtype=float)
    mean_v = float(arr.mean())       # 685
    med_v = float(np.median(arr))    # 480
    q1 = float(np.percentile(arr, 25))
    q3 = float(np.percentile(arr, 75))
    iqr = q3 - q1

    lx, ly, lw, lh = 48, 140, 760, 480
    rx, ry, rw, rh = 832, 140, 400, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    draw_text(ctx, "ヒストグラム ＋ 箱ひげ図 の連動チェック（年収データ n=20）", lx + 24, ly + 20, font=FONT_SERIF, size=18, bold=True, color=C_INK)

    ax0, ax1 = lx + 60, lx + lw - 42
    def x_of(v):
        return lerp(ax0, ax1, (v - 200.0) / 3150.0)

    # Upper track: Boxplot (appears at t=3.5..5.5s)
    p_bp = ease_out(seg(t, 3.2, 4.8))
    by_mid = ly + 102
    x_min, x_q1, x_med, x_q3, x_wmax = [x_of(v) for v in (310, q1, med_v, q3, 890)]
    draw_line(ctx, x_min, by_mid, x_q1, by_mid, color=C_INK, width=2.5, alpha=p_bp)
    draw_line(ctx, x_q3, by_mid, x_wmax, by_mid, color=C_INK, width=2.5, alpha=p_bp)
    draw_line(ctx, x_min, by_mid - 14, x_min, by_mid + 14, color=C_INK, width=2.5, alpha=p_bp)
    draw_line(ctx, x_wmax, by_mid - 14, x_wmax, by_mid + 14, color=C_INK, width=2.5, alpha=p_bp)
    rounded_rect(ctx, x_q1, by_mid - 20, x_q3 - x_q1, 40, 5)
    set_rgb(ctx, C_TEAL, 0.24 * p_bp)
    ctx.fill_preserve()
    set_rgb(ctx, C_TEAL, p_bp)
    ctx.set_line_width(2.5)
    ctx.stroke()
    draw_line(ctx, x_med, by_mid - 20, x_med, by_mid + 20, color=C_TEAL, width=4.0, alpha=p_bp)
    for ov in (1450, 3200):
        draw_circle(ctx, x_of(ov), by_mid, 7.5 * p_bp, fill=C_WARM, stroke=C_SURFACE, stroke_w=2.0, alpha=p_bp)
    draw_text(ctx, "箱ひげ図（外れ値2点を即座に検知！）", x_of(1450), by_mid - 32, font=FONT_SANS, size=13, bold=True, color=C_WARM, align="center", alpha=p_bp)

    # Lower track: Histogram (appears at t=0.5..3.0s)
    hy0, hy1 = ly + 168, ly + 412
    draw_axes(ctx, ax0, hy0, ax1, hy1, xlabel="年収（万円）", ylabel="人数", grid_y=4)
    bins_edges = np.linspace(200, 3350, 16)
    counts, _ = np.histogram(arr, bins=bins_edges)
    p_h = ease_out(seg(t, 0.5, 2.8))
    max_c = max(counts)
    for i, c in enumerate(counts):
        if c == 0:
            continue
        bx_l = x_of(bins_edges[i])
        bx_r = x_of(bins_edges[i + 1])
        bh = (c / float(max_c)) * (hy1 - hy0 - 16) * p_h
        is_tail = bins_edges[i] > 1000
        rounded_rect(ctx, bx_l + 2, hy1 - bh, max(4, bx_r - bx_l - 4), bh, 4)
        set_rgb(ctx, C_WARM if is_tail else C_TEAL, 0.80)
        ctx.fill()

    # Mean & Median vertical lines across histogram (t >= 5.2s)
    p_mm = ease_out(seg(t, 5.2, 6.8))
    draw_line(ctx, x_med, hy0 + 8, x_med, hy1, color=C_TEAL, width=3.2, dashed=[6, 4], alpha=p_mm)
    draw_pill(ctx, x_med, hy0 - 4, f"中央値 {med_v:.0f}", bg=C_TEAL, fg=C_SURFACE, font=FONT_MONO, size=12, align="center", alpha=p_mm)
    draw_line(ctx, x_of(mean_v), hy0 + 36, x_of(mean_v), hy1, color=C_WARM, width=3.2, alpha=p_mm)
    draw_pill(ctx, x_of(mean_v) + 6, hy0 + 28, f"平均 {mean_v:.0f}", bg=C_WARM, fg=C_SURFACE, font=FONT_MONO, size=12, align="left", alpha=p_mm)

    for tv in [500, 1000, 1500, 2000, 2500, 3000]:
        draw_text(ctx, f"{tv}", x_of(tv), hy1 + 8, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="center")

    # Right Checklist Panel
    draw_text(ctx, "4つの診断チェック", rx + 24, ry + 22, font=FONT_SERIF, size=20, bold=True, color=C_INK)
    checks = [
        ("① ヒストグラムの形", "右に長い裾（正の歪み）", C_TEAL, C_TEAL_SOFT, 1.2),
        ("② 箱ひげ図と IQR", f"IQR = {iqr:.0f}万 / 外れ値2点", C_AMBER, C_AMBER_SOFT, 3.6),
        ("③ 平均 vs 中央値", f"平均{mean_v:.0f} vs 中央{med_v:.0f}（大乖離!）", C_WARM, C_WARM_SOFT, 5.6),
        ("④ 歪度 (Skewness)", "+3.10（強い右歪み → ノンパラ検討）", C_PURPLE, C_PURPLE_SOFT, 7.8),
    ]
    for i, (ct, cd, ccol, csoft, t_start) in enumerate(checks):
        cp = ease_out(seg(t, t_start, t_start + 1.0))
        cy_i = ry + 72 + i * 94
        draw_card(ctx, rx + 22, cy_i, rw - 44, 80, r=12, fill=csoft, border=ccol, border_w=1.6, shadow=False, alpha=cp)
        draw_text(ctx, ct, rx + 38, cy_i + 14, font=FONT_SANS, size=15, bold=True, color=ccol, alpha=cp)
        draw_text(ctx, cd, rx + 38, cy_i + 44, font=FONT_MONO, size=15, bold=True, color=C_INK, alpha=cp)

    if t < 5.2:
        cap = "まずヒストグラムと箱ひげ図を並べて描くと、データの歪みと外れ値が一瞬で見つかります"
    else:
        cap = "強い歪みや外れ値があれば、平均のt検定ではなく中央値比較（ノンパラメトリック手法）を検討します"
    draw_caption_bar(ctx, cap, badge="データ診断", badge_color=C_TEAL, t=t)


# ---------------------------------------------------------------------------
# 26. Pitfalls 1 & 2: Truncated Y-Axis & Survivorship Bias
# ---------------------------------------------------------------------------
def scene_26_pitfalls_1_2(ctx, t):
    draw_header(ctx, "CHAPTER 07 · STATISTICAL PITFALLS ①②", "統計の落とし穴①②：Y軸カット ＆ 生存者バイアス",
                "グラフの印象操作と「データに含まれない脱落者」を見抜く2つの重要チェック", t)

    lx, ly, lw, lh = 48, 140, 574, 480
    rx, ry, rw, rh = 646, 140, 586, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Left: Animated Y-axis zoom-out from [98..100] -> [0..100]!!
    draw_pill(ctx, lx + 22, ly + 18, "TRAP 01 · Y軸の省略（切り取りグラフ）", bg=C_WARM_SOFT, fg=C_WARM, size=14)

    # Smoothly zoom Y-axis baseline from 98.0 down to 0.0 between t=2.6s and t=5.4s!
    zoom_p = ease_in_out(seg(t, 2.6, 5.4))
    y_min = lerp(98.0, 0.0, zoom_p)
    title_l = "縦軸 98〜100% スタート（5倍以上の差に見える!）" if zoom_p < 0.5 else "縦軸 0〜100% に戻すと…実はほぼ同じ！"
    draw_text(ctx, title_l, lx + 22, ly + 54, font=FONT_SERIF, size=18, bold=True, color=C_WARM if zoom_p < 0.5 else C_TEAL)

    ax0, ay0, ax1, ay1 = lx + 82, ly + 102, lx + lw - 42, ly + 372
    draw_axes(ctx, ax0, ay0, ax1, ay1, grid_y=4)
    for k in range(5):
        v = lerp(y_min, 100.0, k / 4.0)
        gy = lerp(ay1, ay0, k / 4.0)
        draw_text(ctx, f"{v:.1f}%" if y_min > 50 else f"{v:.0f}%", ax0 - 10, gy, font=FONT_MONO, size=12, color=C_TEXT_MUTED, align="right", valign="middle")

    # Two bars: A = 98.2%, B = 99.1%
    for idx, (blbl, bval, bcol) in enumerate([("従来品 A", 98.2, C_TEXT_MUTED), ("新製品 B", 99.1, C_WARM if zoom_p < 0.5 else C_TEAL)]):
        frac = clamp01((bval - y_min) / (100.0 - y_min))
        bh = frac * (ay1 - ay0 - 10)
        bx = ax0 + 74 + idx * 200
        rounded_rect(ctx, bx, ay1 - bh, 110, bh, 8)
        set_rgb(ctx, bcol, 0.85)
        ctx.fill()
        draw_text(ctx, f"{bval:.1f}%", bx + 55, ay1 - bh - 24, font=FONT_MONO, size=16, bold=True, color=bcol, align="center")
        draw_text(ctx, blbl, bx + 55, ay1 + 10, font=FONT_SANS, size=14, bold=True, color=C_INK, align="center")

    draw_card(ctx, lx + 22, ly + 408, lw - 44, 52, r=10, fill=C_ELEVATED, border=C_TEAL, border_w=1.4, shadow=False)
    draw_text(ctx, "チェック：棒グラフを見たら、まず Y軸が「0始まり」か確認！", lx + lw / 2, ly + 434,
              font=FONT_SANS, size=14, bold=True, color=C_TEAL, align="center", valign="middle")

    # Right: Survivorship Bias (Abraham Wald's WWII aircraft armor story)
    p_r = ease_out(seg(t, 5.6, 6.6))
    draw_pill(ctx, rx + 22, ry + 18, "TRAP 02 · 生存者バイアス", bg=C_AMBER_SOFT, fg=C_AMBER, size=14, alpha=p_r)
    draw_text(ctx, "帰還した戦闘機の弾痕データ — どこを補強すべき？", rx + 22, ry + 54, font=FONT_SERIF, size=18, bold=True, color=C_INK, alpha=p_r)

    # Clean geometric top-down airplane silhouette
    cx_p, cy_p = rx + rw / 2, ry + 232
    ctx.save()
    set_rgb(ctx, C_SUBTLE, p_r)
    # Fuselage
    rounded_rect(ctx, cx_p - 24, cy_p - 122, 48, 240, 22)
    ctx.fill_preserve()
    set_rgb(ctx, C_INK, 0.7 * p_r)
    ctx.set_line_width(2.0)
    ctx.stroke()
    # Main Wings
    rounded_rect(ctx, cx_p - 190, cy_p - 36, 380, 62, 18)
    set_rgb(ctx, C_SUBTLE, p_r)
    ctx.fill_preserve()
    set_rgb(ctx, C_INK, 0.7 * p_r)
    ctx.stroke()
    # Tail wings
    rounded_rect(ctx, cx_p - 76, cy_p + 76, 152, 28, 10)
    set_rgb(ctx, C_SUBTLE, p_r)
    ctx.fill_preserve()
    set_rgb(ctx, C_INK, 0.7 * p_r)
    ctx.stroke()
    ctx.restore()

    # Bullet holes concentrated on WINGS and TAIL (planes that SURVIVED!)
    holes = [(-150, -10), (-125, 8), (-95, -18), (-140, 12), (-75, 4), (82, -14), (112, 6),
             (145, -8), (165, 10), (96, 14), (-48, 88), (44, 90), (0, 62), (-10, 44), (12, 74)]
    p_h = ease_out(seg(t, 6.4, 8.2))
    for i, (hx, hy) in enumerate(holes):
        hp = ease_back(seg(t, 6.4 + i * 0.08, 6.9 + i * 0.08))
        draw_circle(ctx, cx_p + hx, cy_p + hy, 6.2 * hp, fill=C_WARM, stroke=C_SURFACE, stroke_w=1.4, alpha=p_r)

    # Reveal Engine/Cockpit zone (NO holes on returned planes -> fatal hits never returned!)
    p_eng = ease_out(seg(t, 8.6, 9.8))
    if p_eng > 0.02:
        draw_circle(ctx, cx_p, cy_p - 68, 36, fill=C_TEAL_SOFT, stroke=C_TEAL, stroke_w=3.2, alpha=0.88 * p_eng)
        draw_arrow(ctx, cx_p + 96, cy_p - 102, cx_p + 38, cy_p - 74, color=C_TEAL, width=2.8, head=10, alpha=p_eng)
        draw_pill(ctx, cx_p + 100, cy_p - 134, "ここを補強すべき！\n(被弾機は帰還できず\nデータから欠落)",
                  bg=C_TEAL, fg=C_SURFACE, size=12, align="left", alpha=p_eng)

    draw_card(ctx, rx + 22, ry + 394, rw - 44, 66, r=10, fill=C_AMBER_SOFT, border=C_AMBER, border_w=1.4, shadow=False, alpha=p_r)
    draw_text(ctx, "生き残った事例だけを集計すると真逆の結論に陥る。\n「データに含まれていない脱落者」を常に想像する！",
              rx + rw / 2, ry + 427, font=FONT_SANS, size=14, bold=True, color=C_INK, align="center", valign="middle", alpha=p_r)

    if t < 5.6:
        cap = "Y軸の0を省略すると、わずか0.9%の差が5倍以上の劇的な差に見せかけられてしまいます"
    else:
        cap = "生存者バイアス：帰還した機体に弾痕がない「エンジン」こそ、被弾すれば戻れない致命傷の部位でした"
    draw_caption_bar(ctx, cap, badge="落とし穴 ①②", badge_color=C_WARM if t < 5.6 else C_AMBER, t=t)


# ---------------------------------------------------------------------------
# 27. Pitfalls 3 & 4: Simpson's Paradox & Multiple Comparisons (p-hacking)
# ---------------------------------------------------------------------------
def scene_27_pitfalls_3_4(ctx, t):
    draw_header(ctx, "CHAPTER 07 · STATISTICAL PITFALLS ③④", "統計の落とし穴③④：シンプソン ＆ 多重比較",
                "合算すると傾向が逆転する「シンプソンのパラドックス」と、検定乱発で起きる「pハッキング」", t)

    lx, ly, lw, lh = 48, 140, 574, 480
    rx, ry, rw, rh = 646, 140, 586, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Left: Simpson's Paradox visual reversal!
    draw_pill(ctx, lx + 22, ly + 18, "TRAP 03 · シンプソンのパラドックス", bg=C_TEAL_SOFT, fg=C_TEAL, size=14)
    draw_text(ctx, "層別では両方「右肩上がり」なのに合算すると「右肩下がり」！", lx + 22, ly + 52, font=FONT_SERIF, size=16, bold=True, color=C_INK)

    ax0, ay0, ax1, ay1 = lx + 56, ly + 96, lx + lw - 34, ly + 362
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="変数 X", ylabel="変数 Y", grid_x=3, grid_y=3)
    def px(u):
        return lerp(ax0, ax1, u)
    def py(v):
        return lerp(ay1, ay0, v)

    # Group 1 (top-left cluster, positive slope) & Group 2 (bottom-right cluster, positive slope)
    g1 = [(0.12, 0.62), (0.18, 0.70), (0.24, 0.74), (0.30, 0.81), (0.36, 0.86), (0.42, 0.90)]
    g2 = [(0.56, 0.14), (0.62, 0.21), (0.68, 0.25), (0.74, 0.32), (0.80, 0.37), (0.86, 0.42)]

    p_grp = ease_out(seg(t, 0.6, 2.8))
    p_all = ease_out(seg(t, 3.4, 5.2))
    for ux, uy in g1:
        draw_circle(ctx, px(ux), py(uy), 7.0 * p_grp, fill=C_TEAL, stroke=C_SURFACE, stroke_w=1.8)
    for ux, uy in g2:
        draw_circle(ctx, px(ux), py(uy), 7.0 * p_grp, fill=C_AMBER, stroke=C_SURFACE, stroke_w=1.8)

    # Individual positive slopes
    draw_line(ctx, px(0.10), py(0.60), px(0.45), py(0.92), color=C_TEAL, width=3.2, alpha=p_grp)
    draw_line(ctx, px(0.53), py(0.12), px(0.89), py(0.45), color=C_AMBER, width=3.2, alpha=p_grp)
    draw_text(ctx, "A層：右上がり ↗", px(0.28), py(0.94), font=FONT_SANS, size=13, bold=True, color=C_TEAL, align="center", alpha=p_grp)
    draw_text(ctx, "B層：右上がり ↗", px(0.76), py(0.49), font=FONT_SANS, size=13, bold=True, color=C_AMBER, align="center", alpha=p_grp)

    # Aggregate NEGATIVE slope crossing both!
    if p_all > 0.02:
        x_end = lerp(px(0.10), px(0.88), p_all)
        y_end = lerp(py(0.78), py(0.26), p_all)
        draw_line(ctx, px(0.10), py(0.78), x_end, y_end, color=C_WARM, width=4.2, dashed=[8, 5], alpha=p_all)
        draw_pill(ctx, px(0.52), py(0.62), "全体合算：右下がり ↘ (逆転!)", bg=C_WARM, fg=C_SURFACE, size=13, align="center", alpha=p_all)

    draw_card(ctx, lx + 22, ly + 400, lw - 44, 60, r=10, fill=C_TEAL_SOFT, border=C_TEAL, border_w=1.4, shadow=False)
    draw_text(ctx, "対策：全体平均だけで結論を出さず、年代・重症度などの「層」で分けて集計する！",
              lx + lw / 2, ly + 430, font=FONT_SANS, size=13, bold=True, color=C_INK, align="center", valign="middle")

    # Right: Multiple Comparisons (20 Jellybean tests at alpha = 0.05!)
    p_r = ease_out(seg(t, 5.6, 6.6))
    draw_pill(ctx, rx + 22, ry + 18, "TRAP 04 · 多重比較の罠（pハッキング）", bg=C_WARM_SOFT, fg=C_WARM, size=14, alpha=p_r)
    draw_text(ctx, "全部デタラメでも20回検定すれば、約64%の確率で偽陽性が出る！", rx + 22, ry + 52, font=FONT_SERIF, size=16, bold=True, color=C_INK, alpha=p_r)

    # 4 x 5 grid of 20 independent hypothesis tests; #14 (index 13) flashes p = 0.031!
    p_vals = [0.62, 0.44, 0.81, 0.19, 0.53, 0.72, 0.28, 0.91, 0.37, 0.12,
              0.66, 0.49, 0.23, 0.031, 0.77, 0.58, 0.34, 0.85, 0.41, 0.16]
    gx0, gy0 = rx + 28, ry + 96
    cw_t, ch_t = 98, 54
    gap_t = 10
    for i, pv in enumerate(p_vals):
        tp = ease_out(seg(t, 6.2 + i * 0.18, 6.6 + i * 0.18))
        col_i = i % 5
        row_i = i // 5
        tx_i = gx0 + col_i * (cw_t + gap_t)
        ty_i = gy0 + row_i * (ch_t + gap_t)
        hit = (pv < 0.05)
        draw_card(ctx, tx_i, ty_i, cw_t, ch_t, r=10,
                  fill=C_WARM if hit else C_ELEVATED,
                  border=C_WARM if hit else C_BORDER, border_w=2.2 if hit else 1.2, shadow=False, alpha=tp)
        draw_text(ctx, f"仮説 #{i+1}", tx_i + cw_t / 2, ty_i + 15, font=FONT_SANS, size=11, bold=True,
                  color=C_SURFACE if hit else C_TEXT_MUTED, align="center", alpha=tp)
        draw_text(ctx, f"p={pv:.2f}" if not hit else "p=0.03!", tx_i + cw_t / 2, ty_i + 35, font=FONT_MONO, size=13, bold=True,
                  color=C_SURFACE if hit else C_INK, align="center", alpha=tp)

    p_fin = ease_out(seg(t, 9.6, 10.6))
    draw_card(ctx, rx + 22, ry + 362, rw - 44, 98, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=1.8, shadow=False, alpha=p_fin)
    draw_text(ctx, "20回検定して1回以上誤爆する確率 = 1 − 0.95²⁰ ≈ 64.2%", rx + rw / 2, ry + 388,
              font=FONT_MONO, size=15, bold=True, color=C_WARM, align="center", alpha=p_fin)
    draw_text(ctx, "対策：ボンフェローニ補正（α/20 = 0.0025）や、\n検定する仮説の事前登録で偶然の「当たり探し」を防ぐ！",
              rx + rw / 2, ry + 428, font=FONT_SANS, size=13, bold=True, color=C_INK, align="center", valign="middle", alpha=p_fin)

    if t < 5.6:
        cap = "シンプソンのパラドックス：層ごとの構成比の偏りで、合算結果が層別結果と真逆になります"
    else:
        cap = "多重比較：p < 0.05 が出るまで仮説を乱発すると、まったく効果がないのに「有意差あり」と誤報します"
    draw_caption_bar(ctx, cap, badge="落とし穴 ③④", badge_color=C_WARM, t=t)


# ---------------------------------------------------------------------------
# 28. Pitfalls 5 & 6: Average Trap & Statistical vs Practical Significance
# ---------------------------------------------------------------------------
def scene_28_pitfalls_5_6(ctx, t):
    draw_header(ctx, "CHAPTER 07 · STATISTICAL PITFALLS ⑤⑥", "統計の落とし穴⑤⑥：平均値の罠 ＆ 有意 ≠ 重要",
                "歪んだ分布の「平均」の危うさと、巨大サンプルで微差が p<0.001 になる罠を見抜く", t)

    lx, ly, lw, lh = 48, 140, 560, 480
    rx, ry, rw, rh = 632, 140, 600, 480
    draw_card(ctx, lx, ly, lw, lh, r=16, fill=C_SURFACE, border=C_BORDER)
    draw_card(ctx, rx, ry, rw, rh, r=16, fill=C_SURFACE, border=C_BORDER)

    # Left: TRAP 05 Skewed Savings Distribution (Average 1,900万 vs Median 1,100万 vs Majority!)
    draw_pill(ctx, lx + 22, ly + 18, "TRAP 05 · 平均値の罠（右歪み分布）", bg=C_AMBER_SOFT, fg=C_AMBER, size=14)
    draw_text(ctx, "「平均貯蓄 1,900万円」は普通の世帯の姿か？", lx + 22, ly + 52, font=FONT_SERIF, size=19, bold=True, color=C_INK)

    ax0, ay0, ax1, ay1 = lx + 48, ly + 104, lx + lw - 32, ly + 356
    draw_axes(ctx, ax0, ay0, ax1, ay1, xlabel="貯蓄額（万円）", ylabel="世帯数", grid_y=3)
    # Log-normal-like right-skewed curve
    p_sk = ease_out(seg(t, 0.5, 2.8))
    pts_sk = []
    for i in range(160):
        u = 0.05 + 4.8 * (i / 159.0)
        # lognormal pdf shape
        y = math.exp(-((math.log(u) - 0.15) ** 2) / (2 * 0.72 * 0.72)) / (u * 0.72)
        pts_sk.append((lerp(ax0, ax1, i / 159.0), ay1 - min(1.0, y / 1.05) * (ay1 - ay0 - 16) * p_sk))
    draw_curve(ctx, pts_sk, color=C_TEAL, width=3.5, fill_to_y=ay1, fill_alpha=0.18)

    # Mode, Median (1,100万), Mean (1,900万) markers
    p_mk = ease_out(seg(t, 2.2, 3.8))
    x_med = lerp(ax0, ax1, 0.26)
    x_mean = lerp(ax0, ax1, 0.48)
    draw_line(ctx, x_med, ay0 + 28, x_med, ay1, color=C_TEAL, width=3.2, alpha=p_mk)
    draw_pill(ctx, x_med, ay0 + 8, "中央値 1,100万", bg=C_TEAL, fg=C_SURFACE, size=12, align="center", alpha=p_mk)
    draw_line(ctx, x_mean, ay0 + 62, x_mean, ay1, color=C_WARM, width=3.2, dashed=[6, 4], alpha=p_mk)
    draw_pill(ctx, x_mean + 8, ay0 + 52, "平均値 1,900万 →", bg=C_WARM, fg=C_SURFACE, size=12, align="left", alpha=p_mk)
    draw_text(ctx, "約3分の2の世帯が\n「平均以下」！", lerp(ax0, ax1, 0.76), ay0 + 132, font=FONT_SANS, size=14, bold=True, color=C_WARM, align="center", alpha=p_mk)

    draw_card(ctx, lx + 22, ly + 398, lw - 44, 62, r=10, fill=C_AMBER_SOFT, border=C_AMBER, border_w=1.4, shadow=False)
    draw_text(ctx, "チェック：平均値を見たら必ず「中央値」と「ばらつき」もセット確認！",
              lx + lw / 2, ly + 429, font=FONT_SANS, size=13, bold=True, color=C_INK, align="center", valign="middle")

    # Right: TRAP 06 Statistical Significance != Practical Importance
    p_r = ease_out(seg(t, 5.2, 6.2))
    draw_pill(ctx, rx + 22, ry + 18, "TRAP 06 · 統計的有意 ≠ 実務的に重要", bg=C_WARM_SOFT, fg=C_WARM, size=14, alpha=p_r)
    draw_text(ctx, "n = 100万件なら、わずか「0.4秒」の差でも p = 0.0002！", rx + 22, ry + 52, font=FONT_SERIF, size=18, bold=True, color=C_INK, alpha=p_r)

    # Visual comparison of 2 A/B tests:
    # Top row: Tiny 0.4s effect with n=1,000,000 -> p = 0.0002 (tiny overlap gap, microscopic effect size d=0.01)
    # Bottom row: Real +15s effect with n=2,000 -> p = 0.008 (large business impact d=0.45!)
    p_c1 = ease_out(seg(t, 6.0, 7.6))
    draw_card(ctx, rx + 22, ry + 98, rw - 44, 134, r=12, fill=C_WARM_SOFT, border=C_WARM, border_w=1.6, shadow=False, alpha=p_c1)
    draw_text(ctx, "ケースA：n = 1,000,000 の巨大テスト（ボタン色を微調整）", rx + 38, ry + 112, font=FONT_SANS, size=14, bold=True, color=C_WARM, alpha=p_c1)
    draw_text(ctx, "滞在時間：120.0秒 → 120.4秒（差わずか +0.4秒！）", rx + 38, ry + 140, font=FONT_MONO, size=16, bold=True, color=C_INK, alpha=p_c1)
    draw_pill(ctx, rx + 38, ry + 180, "p = 0.0002（有意差あり）", bg=C_WARM, fg=C_SURFACE, font=FONT_MONO, size=13, alpha=p_c1)
    draw_pill(ctx, rx + 246, ry + 180, "効果量 d = 0.01（実務差ほぼ0）", bg=C_SURFACE, fg=C_WARM, font=FONT_MONO, size=13, border=C_WARM, alpha=p_c1)

    p_c2 = ease_out(seg(t, 8.2, 9.8))
    draw_card(ctx, rx + 22, ry + 248, rw - 44, 134, r=12, fill=C_SUCCESS_SOFT, border=C_SUCCESS, border_w=1.8, shadow=False, alpha=p_c2)
    draw_text(ctx, "ケースB：n = 2,000 の実務テスト（導線を刷新）", rx + 38, ry + 262, font=FONT_SANS, size=14, bold=True, color=C_SUCCESS, alpha=p_c2)
    draw_text(ctx, "滞在時間：120.0秒 → 138.0秒（+18.0秒・+15%改善！）", rx + 38, ry + 290, font=FONT_MONO, size=16, bold=True, color=C_INK, alpha=p_c2)
    draw_pill(ctx, rx + 38, ry + 330, "p = 0.008（有意差あり）", bg=C_SUCCESS, fg=C_SURFACE, font=FONT_MONO, size=13, alpha=p_c2)
    draw_pill(ctx, rx + 248, ry + 330, "効果量 d = 0.45（実装する価値あり！）", bg=C_SURFACE, fg=C_SUCCESS, font=FONT_MONO, size=13, border=C_SUCCESS, alpha=p_c2)

    draw_card(ctx, rx + 22, ry + 398, rw - 44, 62, r=10, fill=C_INK, border=None, shadow=False, alpha=p_c2)
    draw_text(ctx, "意思決定は p値だけでなく「効果量（差の大きさ）」×「コスト」で判断する！",
              rx + rw / 2, ry + 429, font=FONT_SANS, size=14, bold=True, color=C_SURFACE, align="center", valign="middle", alpha=p_c2)

    if t < 5.2:
        cap = "一部の超富裕層が平均を引き上げるため、平均値と「真ん中の人（中央値）」は大きくズレます"
    else:
        cap = "データ量が膨大なら無意味な微差でも p < 0.001 になります。必ず「効果量」を併せて判断します"
    draw_caption_bar(ctx, cap, badge="落とし穴 ⑤⑥", badge_color=C_WARM, t=t)


# ---------------------------------------------------------------------------
# 29. Full Statistics Review Map (End-to-End Decision Workflow)
# ---------------------------------------------------------------------------
def scene_29_review_map(ctx, t):
    draw_header(ctx, "CHAPTER 08 · COMPLETE REVIEW", "統計学の総復習：データから正しい意思決定までの1本道",
                "全8章で学んだツールを実務の順番につなぎ、クイズと用語辞書で知識を定着させよう", t)

    nodes = [
        ("STEP 1", "尺度と抽出確認", "名義/順序/間隔/比例\n無作為抽出か？", C_TEAL, C_TEAL_SOFT),
        ("STEP 2", "記述統計で可視化", "ヒストグラム・箱ひげ図\n平均 vs 中央値・SD", C_TEAL, C_TEAL_SOFT),
        ("STEP 3", "確率分布の理解", "正規・二項・ポアソン\nt・χ²・指数・ベイズ", C_AMBER, C_AMBER_SOFT),
        ("STEP 4", "区間推定と検定", "95%信頼区間・p値\nWelch t / ANOVA / χ²", C_WARM, C_WARM_SOFT),
        ("STEP 5", "相関と回帰予測", "散布図目視・最小二乗法\n決定係数 R²・交絡警戒", C_PURPLE, C_PURPLE_SOFT),
        ("STEP 6", "6つの罠チェック", "Y軸・生存者・シンプソン\npハッキング・効果量", C_SUCCESS, C_SUCCESS_SOFT),
    ]

    # 2 rows x 3 columns connected in an S-flow!
    nw, nh = 356, 176
    gx, gy = 58, 56
    start_x = (WIDTH - (nw * 3 + gx * 2)) / 2.0
    row1_y = 152
    row2_y = row1_y + nh + gy

    positions = [
        (start_x + 0 * (nw + gx), row1_y),
        (start_x + 1 * (nw + gx), row1_y),
        (start_x + 2 * (nw + gx), row1_y),
        (start_x + 2 * (nw + gx), row2_y),
        (start_x + 1 * (nw + gx), row2_y),
        (start_x + 0 * (nw + gx), row2_y),
    ]

    for i, ((nx, ny), (st, name, desc, col, soft)) in enumerate(zip(positions, nodes)):
        p = ease_out(seg(t, 0.4 + i * 1.5, 1.3 + i * 1.5))
        active = (0.4 + i * 1.5 <= t < 2.2 + i * 1.5) or (t >= 10.2)
        dy = lerp(18, 0, p)
        draw_card(ctx, nx, ny + dy, nw, nh, r=16, fill=C_SURFACE,
                  border=col if active else C_BORDER, border_w=2.6 if active else 1.5, alpha=p)
        # Left accent strip
        rounded_rect(ctx, nx, ny + dy, 8, nh, 4)
        set_rgb(ctx, col, p)
        ctx.fill()

        draw_pill(ctx, nx + 24, ny + dy + 18, st, bg=soft, fg=col, font=FONT_MONO, size=13, alpha=p)
        draw_text(ctx, name, nx + 24, ny + dy + 54, font=FONT_SERIF, size=22, bold=True, color=C_INK, alpha=p)
        draw_text(ctx, desc, nx + 24, ny + dy + 94, font=FONT_SANS, size=15, color=C_TEXT_SUB, max_width=nw - 44, alpha=p)

        # Draw connecting arrows along S-path
        if i < 5:
            ap = ease_out(seg(t, 1.2 + i * 1.5, 1.8 + i * 1.5))
            if i in (0, 1):
                # Right arrow
                draw_arrow(ctx, nx + nw + 6, ny + nh / 2, nx + nw + gx - 6, ny + nh / 2, color=col, width=3.4, head=11, alpha=ap)
            elif i == 2:
                # Down arrow from col 2 row 1 to col 2 row 2
                draw_arrow(ctx, nx + nw / 2, ny + nh + 6, nx + nw / 2, row2_y - 6, color=col, width=3.4, head=11, alpha=ap)
            else:
                # Left arrow along row 2
                draw_arrow(ctx, nx - 6, ny + nh / 2, nx - gx + 6, ny + nh / 2, color=col, width=3.4, head=11, alpha=ap)

    # Final celebration badge at t >= 10.4s
    p_fin = ease_back(seg(t, 10.4, 11.4))
    if p_fin > 0.02:
        draw_pill(ctx, WIDTH / 2, row1_y + nh + gy / 2 - 16, "全8章マスター！ 第8章の16問クイズで実力チェック →",
                  bg=C_INK, fg=C_SURFACE, font=FONT_SANS, size=15, align="center", alpha=p_fin)

    if t < 5.0:
        cap = "まずは尺度・無作為抽出を確認し、ヒストグラムや箱ひげ図で手元のデータを可視化します"
    elif t < 9.5:
        cap = "適切な確率モデルと信頼区間・仮説検定・回帰分析を選び、最後に6つの落とし穴を点検します"
    else:
        cap = "この6ステップを習慣にすれば、数字やグラフに惑わされない本質的な意思決定ができます"
    draw_caption_bar(ctx, cap, badge="総復習", badge_color=C_SUCCESS if t >= 9.5 else C_TEAL, t=t)


SCENES_PART3 = [
    ("20-correlation-patterns", "相関係数 r と非線形・外れ値の罠", "第5章", "correlation", 8.2, scene_20_correlation),
    ("21-spurious-confounder", "相関 ≠ 因果：交絡因子と擬似相関", "第5章", "correlation", 9.6, scene_21_spurious),
    ("22-ols-regression", "最小二乗法（OLS）と決定係数 R²", "第5章", "correlation", 8.4, scene_22_ols),
    ("23-multiple-logistic-regression", "重回帰・多重共線性・ロジスティック回帰", "第5章", "correlation", 10.5, scene_23_multiple_logistic),
    ("24-ab-testing-practice", "実務のA/Bテスト検定とピーキングの罠", "第6章", "lab", 10.8, scene_24_ab_testing),
    ("25-reading-data-distribution", "手元データの健康診断：4指標チェック", "第6章", "lab", 9.6, scene_25_data_profile),
    ("26-pitfalls-axis-survivorship", "落とし穴①②：Y軸カット＆生存者バイアス", "第7章", "guide", 10.4, scene_26_pitfalls_1_2),
    ("27-pitfalls-simpson-phacking", "落とし穴③④：シンプソン＆多重比較", "第7章", "guide", 10.6, scene_27_pitfalls_3_4),
    ("28-pitfalls-significance-vs-effect", "落とし穴⑤⑥：平均値の罠＆有意≠重要", "第7章", "guide", 10.4, scene_28_pitfalls_5_6),
    ("29-statistics-review-map", "統計学の総復習：データから意思決定まで", "第8章", "quiz-glossary", 11.4, scene_29_review_map),
]
