"""04_ecology_environmental_models_svg.py — Forest Carbon Balance 2D & Landscape 3D Models (SVG).

Part of `earthsci-figures` (MIT License).
Inspired by Gatti et al. (2021, Nature) Amazonia carbon balance & flux-tower syntheses.
Usage: python examples/04_ecology_environmental_models_svg.py [2d|3d|all]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from svg_engine import BLUE, FOREST, GOLD, GREEN, MUTED, RED, SVG, TXT, VERM, Block3D, pchip  # noqa: E402

OUT = ROOT / "gallery"


def draw_tree(s: SVG, x: float, y: float, h: float = 11.0, crown_r: float = 4.2, col: str = "#3d8553") -> None:
    s.rect(x - 0.65, y - h * 0.45, 1.3, h * 0.45, fill="#6e4b30")
    s.raw(f'<circle cx="{x:.2f}" cy="{y - h * 0.65:.2f}" r="{crown_r:.2f}" fill="{col}" stroke="#234f32" stroke-width="0.22"/>')
    s.raw(f'<circle cx="{x - crown_r * 0.55:.2f}" cy="{y - h * 0.48:.2f}" r="{crown_r * 0.68:.2f}" fill="{col}" stroke="#234f32" stroke-width="0.18"/>')
    s.raw(f'<circle cx="{x + crown_r * 0.55:.2f}" cy="{y - h * 0.48:.2f}" r="{crown_r * 0.68:.2f}" fill="{col}" stroke="#234f32" stroke-width="0.18"/>')


def fig_2d() -> None:
    """2D Forest Ecosystem Carbon Balance: Intact Sink (West) vs. Deforested Source (SE)."""
    W, H = 260.0, 124.0
    s = SVG(W, H)
    YG, YB, YZ0, YZ1 = 76.0, 100.0, 105.0, 117.5

    # Sky atmospheric gradient (moist blue-green on left -> warm dry amber on right)
    sky_g = s.grad("sky_eco", [(0, "#e4f1f8", 1), (0.55, "#eef4f0", 1), (1, "#f8e8d8", 1)], x1=0, y1=0, x2=1, y2=0)
    s.rect(0, 0, W, YG, fill=sky_g)
    # Soil carbon horizons (deep organic soil under intact forest -> degraded shallow soil on right)
    xs = np.linspace(0, W, 300)
    z_org = pchip([0, 95, 130, 175, W], [89.0, 88.0, 84.5, 81.5, 80.5])(xs)
    s.rect(0, YG, W, YB - YG, fill="#b08e6e", stroke="#554433", sw=0.30)
    s.path([(0, YG), (W, YG)] + list(zip(xs[::-1], z_org[::-1])), fill="#5c432d", stroke="#3d2b1c", sw=0.25)
    s.line(0, YG, W, YG, stroke="#333333", sw=0.40)

    # Dashed boundary separating Intact Forest (x < 130) vs. Deforested/Fire Frontier (x > 130)
    s.line(130, 10.0, 130, YZ1, stroke="#444444", sw=0.30, dash="1.5 1.0")

    # ---- Left: Intact closed-canopy forest + eddy-covariance flux tower ----
    for tx, th, cr, col in [
        (14, 16, 5.2, "#2f7a49"), (26, 19, 5.8, "#388c56"), (39, 17, 5.4, "#2c7344"),
        (52, 20, 6.0, "#3b915a"), (66, 18, 5.6, "#2f7a49"), (80, 19, 5.8, "#358551"),
        (94, 17, 5.2, "#2c7344"), (108, 18, 5.4, "#388c56"), (121, 15, 4.6, "#469460"),
    ]:
        draw_tree(s, tx, YG, th, cr, col)
    # Eddy-covariance tower at x = 62
    s.rect(60.6, 44.0, 2.8, YG - 44.0, fill="none", stroke="#333333", sw=0.35)
    for yk in range(47, int(YG), 5):
        s.line(60.6, yk, 63.4, yk + 3.5, stroke="#444444", sw=0.22)
        s.line(63.4, yk, 60.6, yk + 3.5, stroke="#444444", sw=0.22)
    s.line(58.0, 44.5, 66.0, 44.5, stroke="#222222", sw=0.45)

    # Carbon & moisture arrows on Intact side (large GPP uptake, moderate TER, strong ET recycling)
    m_gpp = s.marker(BLUE, "mgpp", 1.25)
    m_ter = s.marker("#6e4b30", "mter", 1.0)
    m_et  = s.marker("#2e86ab", "met", 1.05)
    s.line(34, 24.0, 34, 52.0, stroke=BLUE, sw=1.55, m_end=m_gpp)
    s.text(32, 34.0, "GPP\n(uptake)", size=3.3, cor=BLUE, bold=True, anchor="end")
    s.line(90, 52.0, 90, 31.0, stroke="#6e4b30", sw=0.85, m_end=m_ter)
    s.text(92, 41.0, "TER\n(resp.)", size=3.15, cor="#6e4b30", anchor="start")
    s.path([(48, 51), (56, 36), (74, 26), (98, 22)], stroke="#2e86ab", sw=0.75, closed=False, dash="1.5 1.0", m_end=m_et)
    s.text(74, 18.0, "Moisture recycling (ET)", size=3.1, cor="#2e86ab", ital=True, anchor="middle")
    s.text(64, 9.0, "Intact forest: net carbon sink (NBE < 0)", size=3.55, cor=BLUE, bold=True, anchor="middle")
    s.text(62, 85.0, "Deep soil organic carbon & root network", size=3.1, cor="white", anchor="middle")

    # ---- Right: Fragmented edge, pasture, biomass burning & dry-season heat stress ----
    # Scattered remnant trees + pasture grass
    draw_tree(s, 144, YG, 13, 4.0, "#6c8c4a")
    draw_tree(s, 158, YG, 12, 3.6, "#7d9250")
    s.rect(168, YG - 1.5, 86, 1.5, fill="#c4b26a")
    # Fire flames & smoke plume around x = 194..216
    for fx, fh in [(194, 9.5), (201, 12.5), (208, 10.5), (215, 8.0)]:
        s.path([(fx - 3.2, YG), (fx - 1.0, YG - fh * 0.7), (fx, YG - fh),
                (fx + 1.2, YG - fh * 0.65), (fx + 3.2, YG)], fill="#e04f1a", stroke="#9c2408", sw=0.22)
        s.path([(fx - 1.5, YG), (fx, YG - fh * 0.55), (fx + 1.5, YG)], fill="#f6c844")
    # Translucent smoke plume rising upward-right
    s.path([(195, YG - 10), (190, 48), (198, 30), (222, 20), (242, 24), (230, 46), (214, YG - 10)],
           fill="#948f8b", fop=0.42, stroke="#6e6965", sw=0.25)

    # Large upward fire & respiration emission arrows + small GPP
    m_red = s.marker(RED, "mfir", 1.25)
    s.line(206, 54.0, 206, 24.0, stroke=RED, sw=1.55, m_end=m_red)
    s.text(209, 36.0, "Fire emissions\n(CO\u2082, CO)", size=3.3, cor=RED, bold=True, anchor="start")
    s.line(174, 62.0, 174, 38.0, stroke=VERM, sw=0.95, m_end=s.marker(VERM, "mvm", 1.05))
    s.text(171, 47.0, "High TER +\nstress", size=3.1, cor=VERM, anchor="end")
    s.line(148, 44.0, 148, 58.0, stroke=BLUE, sw=0.60, m_end=s.marker(BLUE, "mg2", 0.85))
    s.text(146, 48.0, "Reduced\nGPP", size=2.95, cor=BLUE, anchor="end")
    s.text(196, 9.0, "Deforested frontier: net carbon source (NBE > 0)", size=3.55, cor=RED, bold=True, anchor="middle")
    s.text(196, 94.0, "Degraded topsoil & lower water retention", size=3.05, cor="#3d2b1c", anchor="middle")

    # Bottom zone bar
    s.zone_bar(YZ0, YZ1, [
        (0, 130, "Intact closed-canopy forest (<10% deforestation)", "#cfe6d3", TXT),
        (130, 182, "Fragmented edge", "#efe0bd", TXT),
        (182, W, "Cleared pasture & fire frontier (>30% deforestation)", "#f2c6b6", TXT),
    ], w=W, size=3.25)
    s.text(1.5, H - 1.2, "Conceptual 2D ecosystem carbon-balance model (not to scale; after Gatti et al., Nature).",
           size=2.8, cor=MUTED, ital=True)
    s.save(OUT / "fig04_ecology_model_2d")


def fig_3d() -> None:
    """3D Forest-Frontier Carbon Watershed Block Model with Vertical Atmospheric Profile Inset."""
    W, H = 290.0, 174.0
    s = SVG(W, H)
    b = Block3D(ox=76.0, oy=78.0, kx=0.72, ks=0.28, kz=0.55, kd=0.72, kdy=0.40)
    L, DM, ZB = 182.0, 74.0, -28.0
    XF = 98.0   # deforestation frontier
    LN = "#333333"

    # ---- 1. Top landscape surface: intact forest (left) vs. cleared pasture (right) ----
    # Intact forest floor
    s.path([b.P(0, 0, 0), b.P(XF, 0, 0), b.P(XF, DM, 0), b.P(0, DM, 0)], fill="#4a8c58", stroke=LN, sw=0.30)
    # Cleared agricultural / pasture frontier
    s.path([b.P(XF, 0, 0), b.P(L, 0, 0), b.P(L, DM, 0), b.P(XF, DM, 0)], fill="#d9c688", stroke=LN, sw=0.30)
    # Meandering river running across block
    xr = np.linspace(0, L, 90)
    dr = 26.0 + 10.0 * np.sin(xr * 0.045)
    s.path(b.pts(xr, dr - 3.2, 0.2) + b.pts(xr[::-1], dr[::-1] + 3.2, 0.2), fill="#7cbce0", stroke="#3d7ea3", sw=0.25)

    # Dense canopy crowns on intact forest side (avoiding river channel)
    rng = np.random.default_rng(404)
    for _ in range(95):
        tx = rng.uniform(5, XF - 5); td = rng.uniform(4, DM - 4)
        if abs(td - (26.0 + 10.0 * np.sin(tx * 0.045))) < 6.0:
            continue
        Xc, Yc = b.P(tx, td, 3.5)
        r_c = rng.uniform(2.0, 3.2)
        col_c = rng.choice(["#2f7546", "#398a54", "#27663c", "#42965d"])
        s.raw(f'<circle cx="{Xc:.2f}" cy="{Yc:.2f}" r="{r_c:.2f}" fill="{col_c}" stroke="#1d4d2c" stroke-width="0.16"/>')

    # Burn scars & rising smoke plumes on deforested side
    for bx, bd in [(126, 48), (154, 18), (160, 56)]:
        th = np.linspace(0, 2 * np.pi, 24)
        s.path(b.pts(bx + 7 * np.cos(th), bd + 5 * np.sin(th), 0.3), fill="#594a42", stroke="#2b221e", sw=0.22)
        Xf, Yf = b.P(bx, bd, 1.0)
        s.path([(Xf - 2.2, Yf), (Xf, Yf - 7.0), (Xf + 2.2, Yf)], fill="#e04f1a")
        s.path([(Xf - 2.0, Yf - 6), (Xf + 4, Yf - 18), (Xf + 14, Yf - 23), (Xf + 9, Yf - 12)],
               fill="#948f8b", fop=0.45)

    # Eddy-covariance flux tower on intact side + atmospheric aircraft vertical spiral above frontier
    Xt, Yt = b.P(54, 52, 0.5)
    s.line(Xt, Yt, Xt, Yt - 18.0, stroke="#222222", sw=0.55)
    s.line(Xt - 2.5, Yt - 17.0, Xt + 2.5, Yt - 17.0, stroke="#222222", sw=0.45)

    # Aircraft vertical CO2 profiling spiral (Gatti et al. 2021 Nature style)
    th_sp = np.linspace(0, 5.2 * np.pi, 110)
    z_sp = np.linspace(10, 48, 110)
    x_sp = 135 + 10 * np.cos(th_sp)
    d_sp = 36 + 7 * np.sin(th_sp)
    s.path(b.pts(x_sp, d_sp, z_sp), stroke=BLUE, sw=0.55, closed=False, dash="1.4 0.9")
    Xa, Ya = b.P(x_sp[-1], d_sp[-1], z_sp[-1])
    s.path([(Xa - 4, Ya), (Xa + 4, Ya), (Xa + 1, Ya - 1.5), (Xa - 1, Ya - 1.5)], fill="#222222")
    s.callout(Xa + 4.5, Ya - 0.5, Xa + 16.0, Ya - 8.0, "Aircraft vertical\nCO\u2082 profile (0.3\u20134.4 km)",
              anchor="start", size=2.95, cor=BLUE, bold=True, lcor=BLUE)

    # ---- 2. Subsurface Soil Carbon & Bedrock Cut Faces ----
    # Front face (d = 0): thicker organic soil under forest -> thinner under pasture
    xf_s = np.linspace(0, L, 120)
    z_org_f = pchip([0, XF - 10, XF + 15, L], [-11.5, -10.5, -5.0, -4.5])(xf_s)
    s.path([b.P(0, 0, 0), b.P(L, 0, 0), b.P(L, 0, ZB), b.P(0, 0, ZB)], fill="#b39272", stroke=LN, sw=0.35)
    s.path(b.pts(xf_s, 0, 0) + b.pts(xf_s[::-1], 0, z_org_f[::-1]), fill="#5a412c", stroke="#382719", sw=0.28)
    # Right face (x = L)
    s.path([b.P(L, 0, 0), b.P(L, DM, 0), b.P(L, DM, ZB), b.P(L, 0, ZB)], fill="#9c7e60", stroke=LN, sw=0.35)
    s.path([b.P(L, 0, 0), b.P(L, DM, 0), b.P(L, DM, -4.5), b.P(L, 0, -4.5)], fill="#4a3524", stroke="#382719", sw=0.25)

    # Numbered badges + left legend
    for X, Y, n, c in [
        (*b.P(34, 48, 8.0), 1, "#1a1a1a"),
        (*b.P(54, 52, 24.0), 2, "#1a1a1a"),
        (*b.P(126, 48, 12.0), 3, "#1a1a1a"),
        (*b.P(136, 36, 36.0), 4, "#1a1a1a"),
        (*b.P(52, 0, -6.5), 5, "#6f6f6f"),
        (*b.P(145, 0, -3.0), 6, "#6f6f6f"),
    ]:
        s.badge(X, Y, n, fill=c, r=2.0)

    lx, ly = 3.5, 9.0
    s.text(lx, ly, "Forest carbon 3D synthesis", size=3.8, bold=True)
    ly += 6.0
    for n, txt, c in [
        (1, "Intact canopy (carbon sink)", "#1a1a1a"),
        (2, "Eddy-covariance flux tower", "#1a1a1a"),
        (3, "Deforestation & fire plumes", "#1a1a1a"),
        (4, "Aircraft CO\u2082/CO profiling", "#1a1a1a"),
        (5, "Deep soil carbon stock", "#6f6f6f"),
        (6, "Degraded pasture topsoil", "#6f6f6f"),
    ]:
        s.badge(lx + 2.4, ly - 0.9, n, fill=c, r=1.85)
        s.text(lx + 5.6, ly, txt, size=3.15)
        ly += 5.0

    # ---- 3. Inset Zoom: Tropospheric CO2 Vertical Profile (bottom-left) ----
    ex, ey, ew, eh = 3.5, 108.0, 72.0, 58.0
    s.rect(ex, ey, ew, eh, fill="white", stroke="#333333", sw=0.35)
    s.text(ex + 2.5, ey + 5.0, "Inset: vertical CO\u2082 profile", size=3.05, bold=True)
    # Mini axes inside inset
    ax0, ax1, ay0, ay1 = ex + 14.0, ex + ew - 6.0, ey + eh - 12.0, ey + 11.0
    s.line(ax0, ay0, ax1, ay0, stroke="#333333", sw=0.35)
    s.line(ax0, ay0, ax0, ay1, stroke="#333333", sw=0.35)
    s.text(0.5 * (ax0 + ax1), ay0 + 6.5, "CO\u2082 mole fraction (ppm)", size=2.65, anchor="middle")
    s.text(ex + 5.5, 0.5 * (ay0 + ay1), "Alt. (km)", size=2.65, anchor="middle", rot=-90)
    # Background vertical line (upper troposphere) + lower-troposphere drawdown (West) vs enhancement (SE)
    xm_bg = ax0 + 0.50 * (ax1 - ax0)
    s.line(xm_bg, ay0, xm_bg, ay1, stroke="#888888", sw=0.28, dash="1.0 0.8")
    zy = np.linspace(0, 1, 30)
    pts_w  = [(xm_bg - 11.0 * (1 - u) ** 1.8, ay0 - u * (ay0 - ay1)) for u in zy]
    pts_se = [(xm_bg + 14.0 * (1 - u) ** 1.8, ay0 - u * (ay0 - ay1)) for u in zy]
    s.path(pts_w, stroke=BLUE, sw=0.80, closed=False)
    s.path(pts_se, stroke=RED, sw=0.80, closed=False)
    s.text(ax0 + 2, ay0 - 4, "Sink\n(West)", size=2.55, cor=BLUE, bold=True)
    s.text(ax1 - 2, ay0 - 4, "Source\n(SE)", size=2.55, cor=RED, bold=True, anchor="end")
    s.line(ex + ew, ey + 4, *b.P(135, 36, 26), stroke="#555555", sw=0.25, dash="0.8 0.7")

    s.text(W - 2.0, H - 1.5, "Conceptual 3D ecosystem-atmosphere block (not to scale).",
           size=2.8, cor=MUTED, ital=True, anchor="end")
    s.save(OUT / "fig04_ecology_block_3d")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("2d", "all"):
        fig_2d()
    if target in ("3d", "all"):
        fig_3d()
