"""
Statistics Atlas — High-precision PyCairo + PangoCairo + FFmpeg Motion Graphics Engine.

Renders crisp 1280x720 30fps H.264 MP4 explainer videos with warm editorial
design matching 統計学アトラス, ending every video with a clean icon-and-text-only
HisatorNotebook advertisement outro.
"""

import math
import os
import subprocess
import cairo
import numpy as np
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo

# ---------------------------------------------------------------------------
# Video Constants
# ---------------------------------------------------------------------------
WIDTH = 1280
HEIGHT = 720
FPS = 30
CONTENT_DUR = 13.0   # Main animated statistics explainer duration (seconds)
TRANS_DUR = 0.5      # Smooth transition to outro (seconds)
AD_DUR = 3.5         # HisatorNotebook icon + text outro duration (seconds)
TOTAL_DUR = CONTENT_DUR + TRANS_DUR + AD_DUR  # 17.0 seconds

# ---------------------------------------------------------------------------
# Editorial Palette (matched to styles.css)
# ---------------------------------------------------------------------------
C_PAPER       = (0.965, 0.953, 0.925)   # #F6F3EC
C_SURFACE     = (1.000, 1.000, 1.000)   # #FFFFFF
C_ELEVATED    = (0.980, 0.973, 0.957)   # #FAF8F4
C_SUBTLE      = (0.937, 0.922, 0.890)   # #EFEBE3
C_GRID        = (0.875, 0.847, 0.796)   # #DFD8CB
C_BORDER      = (0.824, 0.788, 0.725)   # #D2C9B9

C_INK         = (0.071, 0.125, 0.212)   # #122036
C_TEXT_SUB    = (0.282, 0.337, 0.416)   # #48566A
C_TEXT_MUTED  = (0.431, 0.482, 0.557)   # #6E7B8E

C_TEAL        = (0.122, 0.431, 0.451)   # #1F6E73
C_TEAL_LIGHT  = (0.220, 0.620, 0.640)   # #389EA3
C_TEAL_SOFT   = (0.890, 0.953, 0.957)   # #E3F3F4

C_WARM        = (0.788, 0.290, 0.188)   # #C94A30
C_WARM_SOFT   = (0.988, 0.918, 0.902)   # #FCEAE6

C_AMBER       = (0.773, 0.514, 0.125)   # #C58320
C_AMBER_SOFT  = (0.984, 0.949, 0.875)   # #FBF2DF

C_SUCCESS     = (0.149, 0.482, 0.333)   # #267B55
C_SUCCESS_SOFT= (0.898, 0.961, 0.925)   # #E5F5EC

C_DANGER      = (0.776, 0.169, 0.208)   # #C62B35
C_PURPLE      = (0.435, 0.314, 0.655)   # #6F50A7
C_PURPLE_SOFT = (0.937, 0.918, 0.973)   # #EFEAF8

# Outro Dark Ink Palette
C_OUTRO_BG1   = (0.055, 0.098, 0.169)   # #0E192B
C_OUTRO_BG2   = (0.094, 0.157, 0.255)   # #182841
C_GOLD        = (0.878, 0.710, 0.424)   # #E0B56C
C_GOLD_SOFT   = (0.953, 0.859, 0.686)   # #F3DBAF
C_OUTRO_WHITE = (0.973, 0.961, 0.933)   # #F8F5EE
C_OUTRO_SUB   = (0.831, 0.867, 0.918)   # #D4DDEA
C_OUTRO_CYAN  = (0.545, 0.816, 0.827)   # #8BD0D3

# Font families verified installed on VM
FONT_SERIF = "Noto Serif CJK JP"
FONT_SANS  = "Noto Sans CJK JP"
FONT_MONO  = "JetBrains Mono"

# Load HisatorNotebook icon once
_LOGO_SURFACE = None
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_LOGO_PATH = os.path.join(_REPO_ROOT, "assets", "hisator-logo.png")


def get_logo_surface():
    global _LOGO_SURFACE
    if _LOGO_SURFACE is None:
        _LOGO_SURFACE = cairo.ImageSurface.create_from_png(_LOGO_PATH)
    return _LOGO_SURFACE


# ---------------------------------------------------------------------------
# Easing & Math Utilities
# ---------------------------------------------------------------------------
def clamp01(x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return x


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, t0, t1):
    """Normalized progress [0, 1] over interval [t0, t1]."""
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return clamp01((t - t0) / (t1 - t0))


def ease_out(x):
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x):
    x = clamp01(x)
    if x < 0.5:
        return 4.0 * x * x * x
    return 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0


def ease_back(x):
    x = clamp01(x)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def normal_pdf(x, mu=0.0, sigma=1.0):
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))


def normal_cdf(x, mu=0.0, sigma=1.0):
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))


def student_t_pdf(x, df):
    c = math.exp(math.lgamma((df + 1.0) / 2.0) - math.lgamma(df / 2.0)) / math.sqrt(df * math.pi)
    return c * ((1.0 + (x * x) / df) ** (-(df + 1.0) / 2.0))


def chisq_pdf(x, df):
    if x <= 1e-6:
        return 0.0
    k2 = df / 2.0
    log_p = (k2 - 1.0) * math.log(x) - x / 2.0 - k2 * math.log(2.0) - math.lgamma(k2)
    return math.exp(log_p)


def poisson_pmf(k, lam):
    if k < 0:
        return 0.0
    return math.exp(k * math.log(max(lam, 1e-9)) - lam - math.lgamma(k + 1.0))


def binomial_pmf(k, n, p):
    if k < 0 or k > n:
        return 0.0
    log_c = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    p = max(1e-9, min(1.0 - 1e-9, p))
    return math.exp(log_c + k * math.log(p) + (n - k) * math.log(1.0 - p))


def exp_pdf(x, lam):
    if x < 0:
        return 0.0
    return lam * math.exp(-lam * x)


# ---------------------------------------------------------------------------
# Drawing Primitives
# ---------------------------------------------------------------------------
def set_rgb(ctx, color, alpha=1.0):
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)


def rounded_rect(ctx, x, y, w, h, r):
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_card(ctx, x, y, w, h, r=14, fill=C_SURFACE, border=C_BORDER, border_w=1.5, shadow=True, alpha=1.0):
    if shadow and alpha > 0.05:
        rounded_rect(ctx, x, y + 4, w, h, r)
        ctx.set_source_rgba(0.07, 0.12, 0.21, 0.06 * alpha)
        ctx.fill()
    rounded_rect(ctx, x, y, w, h, r)
    set_rgb(ctx, fill, alpha)
    ctx.fill_preserve()
    if border is not None and border_w > 0:
        set_rgb(ctx, border, alpha)
        ctx.set_line_width(border_w)
        ctx.stroke()
    else:
        ctx.new_path()


def draw_pill(ctx, x, y, text, bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_SANS, size=14, bold=True,
              pad_x=12, pad_y=5, align="left", alpha=1.0, border=None):
    tw, th = measure_text(ctx, text, font=font, size=size, bold=bold)
    w = tw + pad_x * 2
    h = th + pad_y * 2
    px = x
    if align == "center":
        px = x - w / 2.0
    elif align == "right":
        px = x - w
    rounded_rect(ctx, px, y, w, h, h / 2.0)
    set_rgb(ctx, bg, alpha)
    ctx.fill_preserve()
    if border is not None:
        set_rgb(ctx, border, alpha)
        ctx.set_line_width(1.2)
        ctx.stroke()
    else:
        ctx.new_path()
    draw_text(ctx, text, px + w / 2.0, y + h / 2.0, font=font, size=size, bold=bold,
              color=fg, align="center", valign="middle", alpha=alpha)
    return w, h


def _make_layout(ctx, text, font=FONT_SANS, size=20, bold=False, italic=False, max_width=None, align="left", line_spacing=1.3):
    layout = PangoCairo.create_layout(ctx)
    weight = "Bold" if bold else "Normal"
    style = " Italic" if italic else ""
    desc = Pango.FontDescription.from_string(f"{font} {weight}{style} {size}px")
    layout.set_font_description(desc)
    if max_width is not None:
        layout.set_width(int(max_width * Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)
    if align == "center":
        layout.set_alignment(Pango.Alignment.CENTER)
    elif align == "right":
        layout.set_alignment(Pango.Alignment.RIGHT)
    else:
        layout.set_alignment(Pango.Alignment.LEFT)
    layout.set_line_spacing(line_spacing)
    layout.set_text(str(text), -1)
    return layout


def measure_text(ctx, text, font=FONT_SANS, size=20, bold=False, max_width=None):
    layout = _make_layout(ctx, text, font=font, size=size, bold=bold, max_width=max_width)
    w, h = layout.get_pixel_size()
    return w, h


def draw_text(ctx, text, x, y, font=FONT_SANS, size=20, bold=False, italic=False,
              color=C_INK, align="left", valign="top", max_width=None, alpha=1.0, line_spacing=1.3):
    if alpha <= 0.005:
        return 0, 0
    layout = _make_layout(ctx, text, font=font, size=size, bold=bold, italic=italic,
                          max_width=max_width, align=align, line_spacing=line_spacing)
    w, h = layout.get_pixel_size()
    # When max_width is set, Pango aligns within max_width; otherwise within w
    box_w = max_width if max_width is not None else w
    px = x
    if align == "center":
        px = x - box_w / 2.0
    elif align == "right":
        px = x - box_w
    py = y
    if valign == "middle":
        py = y - h / 2.0
    elif valign == "bottom":
        py = y - h
    ctx.save()
    ctx.new_path()
    ctx.move_to(px, py)
    set_rgb(ctx, color, alpha)
    PangoCairo.show_layout(ctx, layout)
    ctx.new_path()
    ctx.restore()
    return w, h


def draw_arrow(ctx, x1, y1, x2, y2, color=C_TEAL, width=3.0, head=12.0, alpha=1.0, dashed=False):
    if alpha <= 0.005:
        return
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    ux, uy = dx / length, dy / length
    ctx.save()
    ctx.new_path()
    set_rgb(ctx, color, alpha)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if dashed:
        ctx.set_dash([8, 6])
    ctx.move_to(x1, y1)
    ctx.line_to(x2 - ux * (head * 0.7), y2 - uy * (head * 0.7))
    ctx.stroke()
    ctx.set_dash([])
    # Arrowhead triangle
    px, py = -uy, ux
    ctx.move_to(x2, y2)
    ctx.line_to(x2 - ux * head + px * head * 0.52, y2 - uy * head + py * head * 0.52)
    ctx.line_to(x2 - ux * head - px * head * 0.52, y2 - uy * head - py * head * 0.52)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def draw_line(ctx, x1, y1, x2, y2, color=C_BORDER, width=2.0, alpha=1.0, dashed=None):
    ctx.save()
    ctx.new_path()
    set_rgb(ctx, color, alpha)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if dashed:
        ctx.set_dash(dashed)
    ctx.move_to(x1, y1)
    ctx.line_to(x2, y2)
    ctx.stroke()
    ctx.restore()


def draw_circle(ctx, cx, cy, r, fill=C_TEAL, stroke=None, stroke_w=2.0, alpha=1.0):
    if r <= 0 or alpha <= 0.005:
        return
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    if fill is not None:
        set_rgb(ctx, fill, alpha)
        if stroke is not None:
            ctx.fill_preserve()
        else:
            ctx.fill()
    if stroke is not None:
        set_rgb(ctx, stroke, alpha)
        ctx.set_line_width(stroke_w)
        ctx.stroke()
    ctx.restore()


def draw_curve(ctx, pts, color=C_TEAL, width=3.5, alpha=1.0, dashed=None, fill_to_y=None, fill_alpha=0.18):
    if len(pts) < 2 or alpha <= 0.005:
        return
    ctx.save()
    if fill_to_y is not None:
        ctx.new_path()
        ctx.move_to(pts[0][0], fill_to_y)
        for px, py in pts:
            ctx.line_to(px, py)
        ctx.line_to(pts[-1][0], fill_to_y)
        ctx.close_path()
        set_rgb(ctx, color, fill_alpha * alpha)
        ctx.fill()
    ctx.new_path()
    ctx.move_to(pts[0][0], pts[0][1])
    for px, py in pts[1:]:
        ctx.line_to(px, py)
    set_rgb(ctx, color, alpha)
    ctx.set_line_width(width)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if dashed:
        ctx.set_dash(dashed)
    ctx.stroke()
    ctx.restore()


def draw_axes(ctx, x0, y0, x1, y1, xlabel=None, ylabel=None, grid_x=0, grid_y=0, alpha=1.0):
    """Draw clean plot axes with optional subtle gridlines. (x0, y1) is bottom-left origin."""
    ctx.save()
    if grid_y > 0:
        for i in range(1, grid_y + 1):
            gy = lerp(y1, y0, i / grid_y)
            draw_line(ctx, x0, gy, x1, gy, color=C_GRID, width=1.0, alpha=0.65 * alpha, dashed=[4, 4])
    if grid_x > 0:
        for i in range(1, grid_x + 1):
            gx = lerp(x0, x1, i / grid_x)
            draw_line(ctx, gx, y0, gx, y1, color=C_GRID, width=1.0, alpha=0.55 * alpha, dashed=[4, 4])
    draw_line(ctx, x0, y1, x1, y1, color=C_TEXT_MUTED, width=2.0, alpha=alpha)
    draw_line(ctx, x0, y0, x0, y1, color=C_TEXT_MUTED, width=2.0, alpha=alpha)
    if xlabel:
        draw_text(ctx, xlabel, x1, y1 + 25, font=FONT_SANS, size=13, color=C_TEXT_MUTED, align="right", alpha=alpha)
    if ylabel:
        draw_text(ctx, ylabel, x0 + 6, y0 - 22, font=FONT_SANS, size=14, color=C_TEXT_MUTED, align="left", alpha=alpha)
    ctx.restore()


# ---------------------------------------------------------------------------
# Standard Frame Chrome (Background, Header, Caption Bar, Progress Line)
# ---------------------------------------------------------------------------
_BG_SURFACE = None


def draw_editorial_bg(ctx):
    """Warm editorial paper background with subtle dot grid (cached surface)."""
    global _BG_SURFACE
    if _BG_SURFACE is None:
        _BG_SURFACE = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
        bctx = cairo.Context(_BG_SURFACE)
        set_rgb(bctx, C_PAPER)
        bctx.paint()
        pat = cairo.RadialGradient(WIDTH * 0.5, -80, 40, WIDTH * 0.5, 160, 760)
        pat.add_color_stop_rgba(0.0, 0.122, 0.431, 0.451, 0.06)
        pat.add_color_stop_rgba(1.0, 0.122, 0.431, 0.451, 0.0)
        bctx.set_source(pat)
        bctx.rectangle(0, 0, WIDTH, HEIGHT)
        bctx.fill()
        set_rgb(bctx, C_BORDER, 0.35)
        for gx in range(36, WIDTH, 48):
            for gy in range(36, HEIGHT, 48):
                bctx.new_path()
                bctx.arc(gx, gy, 1.05, 0, 2 * math.pi)
                bctx.fill()
        _BG_SURFACE.flush()
    ctx.save()
    ctx.set_source_surface(_BG_SURFACE, 0, 0)
    ctx.paint()
    ctx.restore()


def draw_header(ctx, chapter_tag, title, subtitle=None, t=0.0):
    a = ease_out(seg(t, 0.0, 0.45))
    # Top accent hairline
    set_rgb(ctx, C_TEAL, 0.9)
    ctx.rectangle(0, 0, WIDTH, 4)
    ctx.fill()

    # Left chapter eyebrow + title
    draw_pill(ctx, 48, 22, chapter_tag, bg=C_TEAL_SOFT, fg=C_TEAL, font=FONT_MONO, size=13, bold=True, pad_x=11, pad_y=4, alpha=a)
    draw_text(ctx, title, 48, 56, font=FONT_SERIF, size=30, bold=True, color=C_INK, alpha=a)
    if subtitle:
        draw_text(ctx, subtitle, 48, 96, font=FONT_SANS, size=16, color=C_TEXT_SUB, alpha=a)

    # Top-right subtle site watermark
    draw_text(ctx, "統計学アトラス", WIDTH - 48, 26, font=FONT_SERIF, size=15, bold=True, color=C_TEXT_MUTED, align="right", alpha=0.85 * a)
    draw_text(ctx, "STATISTICS ATLAS", WIDTH - 48, 46, font=FONT_MONO, size=11, bold=True, color=C_TEXT_MUTED, align="right", alpha=0.65 * a)


def draw_caption_bar(ctx, text, badge=None, badge_color=C_TEAL, t=0.0):
    """Crisp editorial bottom takeaway / explanation bar."""
    bar_x, bar_y, bar_w, bar_h = 48, HEIGHT - 76, WIDTH - 96, 52
    draw_card(ctx, bar_x, bar_y, bar_w, bar_h, r=12, fill=C_SURFACE, border=C_BORDER, border_w=1.4, shadow=True)
    # Left color strip
    rounded_rect(ctx, bar_x, bar_y, 7, bar_h, 3)
    set_rgb(ctx, badge_color)
    ctx.fill()

    tx = bar_x + 22
    if badge:
        pw, _ = draw_pill(ctx, tx, bar_y + 12, badge, bg=C_TEAL_SOFT if badge_color == C_TEAL else (C_WARM_SOFT if badge_color == C_WARM else C_AMBER_SOFT),
                          fg=badge_color, font=FONT_SANS, size=13, bold=True, pad_x=10, pad_y=4)
        tx += pw + 14
    draw_text(ctx, text, tx, bar_y + bar_h / 2.0, font=FONT_SANS, size=18, bold=True,
              color=C_INK, valign="middle", max_width=(bar_x + bar_w - tx - 18))


def draw_progress_bar(ctx, t):
    p = clamp01(t / CONTENT_DUR)
    set_rgb(ctx, C_GRID, 0.55)
    ctx.rectangle(0, HEIGHT - 5, WIDTH, 5)
    ctx.fill()
    set_rgb(ctx, C_TEAL, 0.92)
    ctx.rectangle(0, HEIGHT - 5, WIDTH * p, 5)
    ctx.fill()


# ---------------------------------------------------------------------------
# Official HisatorNotebook Advertisement Outro (STRICTLY Icon + Text Only!)
# ---------------------------------------------------------------------------
def draw_hisator_outro(ctx, local_t):
    """
    Renders the end-of-video HisatorNotebook advertisement.
    Strictly shows ONLY the official icon and clean text — NO app interior,
    NO UI screens, NO mockups, NO device frames.
    """
    # Deep refined ink-navy backdrop with subtle warm radial ambient light
    pat_bg = cairo.LinearGradient(0, 0, WIDTH, HEIGHT)
    pat_bg.add_color_stop_rgb(0.0, *C_OUTRO_BG1)
    pat_bg.add_color_stop_rgb(1.0, *C_OUTRO_BG2)
    ctx.set_source(pat_bg)
    ctx.rectangle(0, 0, WIDTH, HEIGHT)
    ctx.fill()

    # Subtle warm ambient glow centered behind the icon (pure light, zero UI)
    glow_a = ease_out(seg(local_t, 0.0, 0.8))
    pat_glow = cairo.RadialGradient(WIDTH / 2.0, 245, 18, WIDTH / 2.0, 245, 310)
    pat_glow.add_color_stop_rgba(0.0, 0.878, 0.710, 0.424, 0.20 * glow_a)
    pat_glow.add_color_stop_rgba(0.55, 0.122, 0.431, 0.451, 0.08 * glow_a)
    pat_glow.add_color_stop_rgba(1.0, 0.055, 0.098, 0.169, 0.0)
    ctx.set_source(pat_glow)
    ctx.rectangle(0, 0, WIDTH, HEIGHT)
    ctx.fill()

    # Thin gold accent hairline at top and bottom
    line_p = ease_out(seg(local_t, 0.05, 0.65))
    lw = WIDTH * line_p
    set_rgb(ctx, C_GOLD, 0.75)
    ctx.rectangle((WIDTH - lw) / 2.0, 0, lw, 4)
    ctx.fill()

    # 1. PR / 広告 small label at top center
    a_badge = ease_out(seg(local_t, 0.05, 0.45))
    draw_pill(
        ctx, WIDTH / 2.0, 96, "PR · 広告",
        bg=(0.145, 0.215, 0.325), fg=C_GOLD_SOFT,
        font=FONT_MONO, size=14, bold=True, pad_x=16, pad_y=6,
        align="center", alpha=a_badge, border=(0.35, 0.42, 0.52)
    )

    # 2. Official HisatorNotebook Icon (native crisp 160x160 -> drawn at 156x156)
    a_icon = ease_out(seg(local_t, 0.12, 0.68))
    s_icon = lerp(0.86, 1.0, ease_back(seg(local_t, 0.12, 0.72)))
    icon_cx, icon_cy = WIDTH / 2.0, 246.0
    logo = get_logo_surface()
    lw_px, lh_px = logo.get_width(), logo.get_height()
    draw_size = 156.0
    scale = (draw_size / lw_px) * s_icon

    ctx.save()
    ctx.translate(icon_cx, icon_cy)
    # Soft circular halo ring around the round emblem
    ctx.new_path()
    ctx.arc(0, 0, (draw_size * 0.5 + 8) * s_icon, 0, 2 * math.pi)
    set_rgb(ctx, C_GOLD, 0.24 * a_icon)
    ctx.set_line_width(1.6)
    ctx.stroke()

    ctx.scale(scale, scale)
    ctx.set_source_surface(logo, -lw_px / 2.0, -lh_px / 2.0)
    ctx.paint_with_alpha(a_icon)
    ctx.restore()

    # 3. Brand Title: HisatorNotebook
    a_title = ease_out(seg(local_t, 0.28, 0.80))
    dy_title = lerp(14, 0, a_title)
    draw_text(
        ctx, "HisatorNotebook",
        WIDTH / 2.0, 354 + dy_title,
        font=FONT_SERIF, size=50, bold=True, color=C_OUTRO_WHITE,
        align="center", valign="top", alpha=a_title
    )

    # Subtle short gold divider line between title and tagline
    div_p = ease_out(seg(local_t, 0.42, 0.90))
    div_w = 120 * div_p
    draw_line(ctx, WIDTH / 2.0 - div_w / 2.0, 434, WIDTH / 2.0 + div_w / 2.0, 434,
              color=C_GOLD, width=2.0, alpha=0.75 * div_p)

    # 4. Main Tagline Text (concise, clean, no app UI)
    a_sub = ease_out(seg(local_t, 0.46, 0.98))
    dy_sub = lerp(12, 0, a_sub)
    draw_text(
        ctx, "マインドマップ・ノート・PDF・AI を 1 つのアプリに",
        WIDTH / 2.0, 458 + dy_sub,
        font=FONT_SANS, size=27, bold=True, color=C_OUTRO_SUB,
        align="center", valign="top", alpha=a_sub
    )

    # 5. Secondary Text Line
    a_note = ease_out(seg(local_t, 0.62, 1.15))
    dy_note = lerp(10, 0, a_note)
    draw_text(
        ctx, "統計学の学習ノートや知識の整理に — Windows / Android 対応",
        WIDTH / 2.0, 512 + dy_note,
        font=FONT_SANS, size=19, bold=False, color=C_GOLD_SOFT,
        align="center", valign="top", alpha=0.92 * a_note
    )

    # 6. Clean URL text
    a_url = ease_out(seg(local_t, 0.78, 1.28))
    draw_text(
        ctx, "hisator-notebook.com",
        WIDTH / 2.0, 576,
        font=FONT_MONO, size=22, bold=True, color=C_OUTRO_CYAN,
        align="center", valign="top", alpha=a_url
    )


# ---------------------------------------------------------------------------
# Video & Poster Renderer (Pipes raw BGRA straight into FFmpeg!)
# ---------------------------------------------------------------------------
def render_video(out_mp4, out_poster, draw_content_fn, poster_t=7.5):
    """
    Renders a complete 17.0s 1280x720 30fps H.264 MP4 video and a crisp poster JPEG.
    `draw_content_fn(ctx, t)` draws the animated statistics content for t in [0, CONTENT_DUR].
    """
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    os.makedirs(os.path.dirname(out_poster), exist_ok=True)

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)

    # Render poster frame first at poster_t
    draw_editorial_bg(ctx)
    draw_content_fn(ctx, poster_t)
    draw_progress_bar(ctx, poster_t)
    surface.flush()

    # Save crisp 960x540 poster JPEG via ffmpeg from raw single frame
    poster_cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{WIDTH}x{HEIGHT}", "-i", "-",
        "-vf", "scale=960:540:flags=lanczos",
        "-frames:v", "1", "-q:v", "4",
        out_poster
    ]
    p_poster = subprocess.Popen(poster_cmd, stdin=subprocess.PIPE)
    p_poster.communicate(bytes(surface.get_data()))
    if p_poster.returncode != 0:
        raise RuntimeError(f"Poster ffmpeg failed for {out_poster}")

    # Stream all frames of the video directly to ffmpeg
    total_frames = int(round(TOTAL_DUR * FPS))
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-profile:v", "main",
        "-level", "3.1",
        "-crf", "24",
        "-preset", "fast",
        "-movflags", "+faststart",
        "-an",
        out_mp4
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    outro_surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    outro_ctx = cairo.Context(outro_surface)
    outro_ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    static_outro_bytes = None

    for frame_idx in range(total_frames):
        t = frame_idx / float(FPS)
        if t < CONTENT_DUR:
            draw_editorial_bg(ctx)
            draw_content_fn(ctx, t)
            draw_progress_bar(ctx, t)
            surface.flush()
            proc.stdin.write(surface.get_data())
        elif t < CONTENT_DUR + TRANS_DUR:
            # Smooth crossfade from final content state into HisatorNotebook outro
            alpha = ease_in_out((t - CONTENT_DUR) / TRANS_DUR)
            draw_editorial_bg(ctx)
            draw_content_fn(ctx, CONTENT_DUR)
            draw_progress_bar(ctx, CONTENT_DUR)

            draw_hisator_outro(outro_ctx, (t - CONTENT_DUR))
            ctx.save()
            ctx.set_source_surface(outro_surface, 0, 0)
            ctx.paint_with_alpha(alpha)
            ctx.restore()
            surface.flush()
            proc.stdin.write(surface.get_data())
        else:
            local_t = t - CONTENT_DUR
            if local_t >= 1.35:
                if static_outro_bytes is None:
                    draw_hisator_outro(ctx, 1.40)
                    surface.flush()
                    static_outro_bytes = bytes(surface.get_data())
                proc.stdin.write(static_outro_bytes)
            else:
                draw_hisator_outro(ctx, local_t)
                surface.flush()
                proc.stdin.write(surface.get_data())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Video ffmpeg failed for {out_mp4} (rc={rc})")


def save_debug_frame(out_png, draw_content_fn, t):
    """Helper to save any frame (content or outro) as PNG for visual inspection."""
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    if t < CONTENT_DUR:
        draw_editorial_bg(ctx)
        draw_content_fn(ctx, t)
        draw_progress_bar(ctx, t)
    else:
        draw_hisator_outro(ctx, t - CONTENT_DUR)
    surface.flush()
    surface.write_to_png(out_png)
