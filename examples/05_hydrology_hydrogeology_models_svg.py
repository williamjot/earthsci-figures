"""05_hydrology_hydrogeology_models_svg.py — Regional Aquifer 2D & Catchment 3D Models (SVG).

Part of `earthsci-figures` (MIT License).
Inspired by Jasechko et al. (2024, Nature) & Nature Water hydrogeological cross-sections.
Usage: python examples/05_hydrology_hydrogeology_models_svg.py [2d|3d|all]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from svg_engine import BLUE, FOREST, GREEN, INDIGO, MUTED, RED, SVG, TXT, VERM, Block3D, pchip  # noqa: E402

OUT = ROOT / "gallery"


def fig_2d() -> None:
    """2D Hydrogeological Cross-Section: Mountain Recharge, Pumping Drawdown & MAR Recovery."""
    W, H = 260.0, 124.0
    s = SVG(W, H)
    s.add_usgs_patterns()
    YB, YZ0, YZ1 = 99.0, 104.0, 116.5

    xs = np.linspace(0, W, 800)
    # Ground surface sloping from recharge uplands -> agricultural valley -> MAR basin -> river
    ground = pchip([0, 35, 68, 120, 175, 210, 224, 236, W],
                   [18.0, 24.0, 42.0, 46.5, 48.0, 49.0, 53.5, 49.0, 48.5])
    # Clay aquitard separating unconfined and confined aquifers (x >= 55)
    aq_top = pchip([55, 115, 185, W], [64.0, 68.5, 71.0, 72.0])
    aq_bot = pchip([55, 115, 185, W], [71.5, 76.5, 78.5, 79.5])
    base_k = pchip([0, 50, 115, 195, W], [58.0, 82.0, 89.0, 91.5, 92.5])

    # Pre-pumping water table (t0, dashed blue) vs. depleted water table with drawdown cone (t1) & MAR mound
    wt_t0 = pchip([0, 40, 75, 125, 178, 224, W], [29.0, 35.0, 47.0, 51.0, 52.0, 51.5, 51.5])
    wt_t1 = pchip([0, 40, 75, 108, 124, 140, 170, 192, 224, W],
                  [29.5, 36.0, 48.5, 56.5, 63.0, 56.5, 54.0, 50.2, 52.0, 52.2])

    # ---- 1. Geological layers ----
    # Low-permeability crystalline bedrock at base
    s.path([(x, float(base_k(x))) for x in xs] + [(W, YB), (0, YB)], fill="url(#pat_base)", stroke="#444444", sw=0.35)
    # Saturated confined & unconfined sandy aquifer
    s.path([(x, float(ground(x))) for x in xs] + [(x, float(base_k(x))) for x in xs[::-1]],
           fill="url(#pat_aquifer)", stroke="#444444", sw=0.30)
    # Unsaturated vadose zone (above current water table t1)
    s.path([(x, float(ground(x))) for x in xs] + [(x, float(wt_t1(x))) for x in xs[::-1]],
           fill="#ebe3cf", stroke="#6e6552", sw=0.25)
    # Confining clay aquitard layer (x >= 55)
    xa = xs[xs >= 55]
    s.path([(x, float(aq_top(x))) for x in xa] + [(x, float(aq_bot(x))) for x in xa[::-1]],
           fill="url(#pat_aquitard)", stroke="#44505c", sw=0.32)

    # River channel at x = 216..232 & MAR infiltration pond at x = 183..200
    s.path([(216, 49.8), (232, 49.8), (228, 53.5), (220, 53.5)], fill="#64b5e5", stroke="#2c6f99", sw=0.35)
    s.path([(183, 48.2), (200, 48.2), (198, 50.4), (185, 50.4)], fill="#5cc2a6", stroke="#1e7a60", sw=0.35)

    # Water table traces (t0 dashed blue, t1 bold blue)
    s.path([(x, float(wt_t0(x))) for x in xs], stroke=BLUE, sw=0.48, closed=False, dash="1.8 1.2")
    s.path([(x, float(wt_t1(x))) for x in xs], stroke=BLUE, sw=0.80, closed=False)

    # ---- 2. Pumping well at x = 124 (creating cone of depression) + deep confined well at x = 154 ----
    s.rect(123.0, 42.0, 2.0, 23.0, fill="#333333")
    s.line(124.0, 42.0, 124.0, 32.0, stroke=RED, sw=0.85, m_end=s.marker(RED, "mpump", 1.1))
    s.rect(153.2, 43.0, 1.6, 42.0, fill="#444444")
    s.line(154.0, 43.0, 154.0, 35.0, stroke=VERM, sw=0.68, m_end=s.marker(VERM, "mpump2", 0.95))

    # ---- 3. Hydrological flux arrows (mountain precipitation, subsurface flow, MAR infiltration) ----
    m_b = s.marker(BLUE, "mhy", 0.95)
    m_g = s.marker(GREEN, "mmar", 0.95)
    for rx in (18, 30, 42):
        s.line(rx, 12.2, rx, float(ground(rx)) - 1.5, stroke=BLUE, sw=0.55, dash="1.0 0.8", m_end=m_b)
    # Groundwater flowlines in unconfined & confined aquifers
    s.path([(32, 43), (62, 53), (95, 59), (118, 63)], stroke=BLUE, sw=0.55, closed=False, m_end=m_b)
    s.path([(38, 60), (74, 77), (125, 84.5), (180, 86.5), (224, 86.5)], stroke=INDIGO, sw=0.55, closed=False, m_end=s.marker(INDIGO, "mcf", 0.95))
    # MAR recharge mound arrows downward
    for mx in (188, 194):
        s.line(mx, 50.8, mx, 55.8, stroke=GREEN, sw=0.60, m_end=m_g)

    # ---- 4. Clean non-overlapping labels ----
    s.text(30, 4.8, "Precipitation\nrecharge", size=3.2, cor=BLUE, bold=True, anchor="middle")
    s.text(124, 26.5, "Intensive pumping\n(cone of depression)", size=3.2, cor=RED, bold=True, anchor="middle")
    s.callout(191.5, 48.0, 192.0, 30.0, "Managed Aquifer\nRecharge (MAR)", anchor="middle", cor=FOREST, size=3.15, bold=True)
    s.callout(224.0, 50.0, 240.0, 33.0, "River\nexchange", anchor="middle", cor="#2c6f99", size=3.1)
    s.callout(96.0, float(wt_t0(96.0)), 86.0, 32.0, "Water table t\u2080\n(pre-depletion)", anchor="middle", cor=BLUE, size=3.0)
    s.text(172, 74.6, "Confining clay aquitard", size=3.0, cor="#222a33", anchor="middle", bold=True, halo=True)
    s.text(178, 83.4, "Confined deep aquifer", size=3.1, cor=INDIGO, anchor="middle", halo=True)
    s.text(178, 96.2, "Low-permeability bedrock", size=3.05, cor="#333333", anchor="middle", halo=True)

    # Bottom hydrogeological zone bar
    s.zone_bar(YZ0, YZ1, [
        (0, 64, "Upland recharge zone", "#cfe4f2", TXT),
        (64, 168, "Irrigated depletion basin (drawdown)", "#f4d1c2", TXT),
        (168, 212, "MAR recovery", "#cde8dc", TXT),
        (212, W, "River", "#b8daf0", TXT),
    ], w=W, size=3.25)
    s.text(1.5, H - 1.2, "Conceptual 2D regional aquifer cross-section (not to scale; after Jasechko et al., Nature).",
           size=2.8, cor=MUTED, ital=True)
    s.save(OUT / "fig05_hydrology_model_2d")


def fig_3d() -> None:
    """3D Catchment & Multilayer Aquifer Block Model with Drawdown-Cone Inset."""
    W, H = 290.0, 174.0
    s = SVG(W, H)
    s.add_usgs_patterns()
    b = Block3D(ox=76.0, oy=78.0, kx=0.72, ks=0.28, kz=0.55, kd=0.72, kdy=0.40)
    L, DM, ZB = 182.0, 74.0, -48.0
    LN = "#333333"

    # Surface elevation: upland hills on left (x < 55) -> irrigated agricultural plain (x >= 55)
    z_top = pchip([0, 28, 56, 110, 182], [22.0, 17.0, 2.0, 0.0, -1.5])
    xs = np.linspace(0, L, 160)

    # ---- 1. Top topographic surface ----
    s.path(b.pts(xs, 0, z_top(xs)) + b.pts(xs[::-1], DM, z_top(xs[::-1])), fill="#dce6c8", stroke=LN, sw=0.35)
    # Upland forested hill shade on x < 55
    xh = np.linspace(0, 56, 50)
    s.path(b.pts(xh, 0, z_top(xh)) + b.pts(xh[::-1], DM, z_top(xh[::-1])), fill="#a8c79a", stroke="#55704a", sw=0.28)
    # Irrigated crop grid patches on valley floor (x = 76..136, d = 12..56)
    for px0, pd0, pw, pd in [(78, 12, 24, 18), (106, 12, 24, 18), (78, 34, 24, 20), (106, 34, 24, 20)]:
        s.path([b.P(px0, pd0, 0.2), b.P(px0 + pw, pd0, 0.2), b.P(px0 + pw, pd0 + pd, 0.2), b.P(px0, pd0 + pd, 0.2)],
               fill="#c7d88f", stroke="#7d9148", sw=0.25)
    # MAR infiltration basin at (144, 46)
    th = np.linspace(0, 2 * np.pi, 32)
    s.path(b.pts(144 + 10 * np.cos(th), 48 + 7 * np.sin(th), 0.2), fill="#60c4a8", stroke="#1e7a60", sw=0.32)
    # Sinuous river along x = 158..172
    dr_v = np.linspace(0, DM, 60)
    xr_v = 164 + 6 * np.sin(dr_v * 0.09)
    s.path(b.pts(xr_v - 3.5, dr_v, -0.8) + b.pts(xr_v[::-1] + 3.5, dr_v[::-1], -0.8),
           fill="#6cbbe6", stroke="#2c6f99", sw=0.28)

    # Pumping well towers on irrigated fields
    for wx, wd in [(96, 18), (118, 28)]:
        Xw, Yw = b.P(wx, wd, 0.3)
        s.line(Xw, Yw, Xw, Yw - 8.5, stroke="#222222", sw=0.60)
        s.line(Xw, Yw - 8.5, Xw, Yw - 14.5, stroke=RED, sw=0.70, m_end=s.marker(RED, "mw3", 0.85))

    # ---- 2. Front & right subsurface hydrogeological cut faces ----
    wt0 = pchip([0, 50, 100, 150, L], [10.0, -4.0, -7.0, -7.5, -7.0])
    wt1 = pchip([0, 50, 82, 98, 114, 144, L], [9.5, -5.0, -13.0, -21.0, -13.5, -7.0, -7.5])
    z_aq_t, z_aq_b = -25.0, -32.0
    # Front face: base bedrock -> confined aquifer -> aquitard -> saturated unconfined -> vadose
    s.path(b.pts(xs, 0, z_top(xs)) + [b.P(L, 0, ZB), b.P(0, 0, ZB)], fill="url(#pat_aquifer)", stroke=LN, sw=0.35)
    s.path(b.pts(xs, 0, z_top(xs)) + b.pts(xs[::-1], 0, wt1(xs[::-1])), fill="#ebe3cf", stroke="#6e6552", sw=0.25)
    s.path([b.P(42, 0, z_aq_t), b.P(L, 0, z_aq_t), b.P(L, 0, z_aq_b), b.P(42, 0, z_aq_b)],
           fill="url(#pat_aquitard)", stroke="#44505c", sw=0.30)
    s.path([b.P(0, 0, -41), b.P(L, 0, -41), b.P(L, 0, ZB), b.P(0, 0, ZB)],
           fill="url(#pat_base)", stroke=LN, sw=0.32)
    # Right face (x = L)
    s.path([b.P(L, 0, -1.5), b.P(L, DM, -1.5), b.P(L, DM, ZB), b.P(L, 0, ZB)], fill="url(#pat_aquifer)", stroke=LN, sw=0.35)
    s.path([b.P(L, 0, -1.5), b.P(L, DM, -1.5), b.P(L, DM, -7.5), b.P(L, 0, -7.5)], fill="#ded6c1", stroke="#6e6552", sw=0.25)
    s.path([b.P(L, 0, z_aq_t), b.P(L, DM, z_aq_t), b.P(L, DM, z_aq_b), b.P(L, 0, z_aq_b)], fill="url(#pat_aquitard)", stroke="#44505c", sw=0.28)
    s.path([b.P(L, 0, -41), b.P(L, DM, -41), b.P(L, DM, ZB), b.P(L, 0, ZB)], fill="url(#pat_base)", stroke=LN, sw=0.32)

    # Water tables on front face (t0 dashed vs t1 depressed) + groundwater flow arrow
    s.path(b.pts(xs, 0, wt0(xs)), stroke=BLUE, sw=0.45, closed=False, dash="1.6 1.0")
    s.path(b.pts(xs, 0, wt1(xs)), stroke=BLUE, sw=0.75, closed=False)
    s.line(*b.P(98, 0, 0.2), *b.P(98, 0, -23.0), stroke="#333333", sw=0.65)
    s.path(b.pts([52, 95, 145], 0, [-36.5, -36.5, -36.5]), stroke=INDIGO, sw=0.60, closed=False, m_end=s.marker(INDIGO, "mf3", 0.9))

    # Numbered badges + left legend
    for X, Y, n, c in [
        (*b.P(24, 38, 20.0), 1, "#1a1a1a"),
        (*b.P(96, 18, 12.0), 2, "#1a1a1a"),
        (*b.P(144, 48, 5.0), 3, "#1a1a1a"),
        (*b.P(164, 54, 4.0), 4, "#1a1a1a"),
        (*b.P(98, 0, -18.0), 5, "#6f6f6f"),
        (*b.P(122, 0, -28.5), 6, "#6f6f6f"),
        (*b.P(115, 0, -36.5), 7, "#6f6f6f"),
    ]:
        s.badge(X, Y, n, fill=c, r=2.0)

    lx, ly = 3.5, 9.0
    s.text(lx, ly, "Aquifer system 3D synthesis", size=3.8, bold=True)
    ly += 6.0
    for n, txt, c in [
        (1, "Upland precipitation recharge", "#1a1a1a"),
        (2, "Irrigated pumping wells", "#1a1a1a"),
        (3, "MAR infiltration basin", "#1a1a1a"),
        (4, "River\u2013aquifer exchange", "#1a1a1a"),
        (5, "Cone of depression (t\u2080 \u2192 t\u2081)", "#6f6f6f"),
        (6, "Confining clay aquitard", "#6f6f6f"),
        (7, "Deep confined flow", "#6f6f6f"),
    ]:
        s.badge(lx + 2.4, ly - 0.9, n, fill=c, r=1.85)
        s.text(lx + 5.6, ly, txt, size=3.15)
        ly += 4.7

    # ---- 3. Inset Zoom: Pumping Cone of Depression & MAR Recovery (bottom-left) ----
    ex, ey, ew, eh = 3.5, 108.0, 74.0, 58.0
    s.rect(ex, ey, ew, eh, fill="white", stroke="#333333", sw=0.35)
    s.text(ex + 2.5, ey + 5.0, "Inset: pumping drawdown cone", size=3.05, bold=True)
    u = np.linspace(0, 1, 160)
    gx = lambda v: ex + 4 + v * (ew - 8)
    y_g = ey + 15.0
    y_t0 = ey + 24.0
    y_t1 = lambda v: y_t0 + 18.0 * np.exp(-((v - 0.5) / 0.16) ** 2)
    s.rect(ex + 4, y_g, ew - 8, 34.0, fill="#ebe3cf", stroke="#6e6552", sw=0.30)
    s.path([(gx(v), y_t1(v)) for v in u] + [(gx(1), y_g + 34), (gx(0), y_g + 34)], fill="#b9d7ee", stroke=BLUE, sw=0.55)
    s.line(gx(0), y_t0, gx(1), y_t0, stroke=BLUE, sw=0.45, dash="1.4 0.9")
    s.rect(gx(0.5) - 1.0, y_g - 3.5, 2.0, 32.0, fill="#333333")
    s.line(gx(0.5), y_g - 3.5, gx(0.5), y_g - 9.0, stroke=RED, sw=0.70, m_end=s.marker(RED, "minp", 0.8))
    s.text(gx(0.16), y_t0 - 1.8, "t\u2080 (static)", size=2.65, cor=BLUE)
    s.text(gx(0.70), y_t0 + 11.5, "t\u2081 (pumping)", size=2.65, cor=RED)
    s.text(ex + 3.0, ey + eh - 3.5, "Drawdown \u0394h controlled by Q / T", size=2.65, cor="#333333")
    s.line(ex + ew, ey + 6, *b.P(98, 0, -18), stroke="#555555", sw=0.25, dash="0.8 0.7")

    s.text(W - 2.0, H - 1.5, "Conceptual 3D catchment & aquifer block (not to scale).",
           size=2.8, cor=MUTED, ital=True, anchor="end")
    s.save(OUT / "fig05_hydrology_block_3d")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("2d", "all"):
        fig_2d()
    if target in ("3d", "all"):
        fig_3d()
