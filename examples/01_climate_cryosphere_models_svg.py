"""01_climate_cryosphere_models_svg.py — Local-to-Regional 2D & 3D Ice-Ocean Schematics (SVG).

Part of `earthsci-figures` (MIT License).
Inspired by Smith et al. (2019, Nature Communications) & Antarctic ice-shelf conceptual frameworks.
Usage: python examples/01_climate_cryosphere_models_svg.py [2d|3d|all]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from svg_engine import BLUE, FOREST, GOLD, GREEN, INDIGO, MUTED, RED, SVG, TXT, Block3D, pchip  # noqa: E402

OUT = ROOT / "gallery"


def fig_2d() -> None:
    W, H = 260.0, 122.0
    s = SVG(W, H)
    SL, XF, XG = 40.0, 62.0, 184.0
    YB, YZ0, YZ1 = 100.0, 104.0, 116.5

    xs = np.linspace(0, W, 900)
    sup_pl = lambda x: 34.8 - 2.8 * (x - XF) / (XG - XF)
    sup_ap = lambda x: 32.0 - 15.8 * np.clip((x - XG) / (W - XG), 0, 1) ** 0.72
    base_pl = lambda x: 49.0 + 23.5 * np.clip((x - XF) / (XG - XF), 0, 1) ** 1.65
    bed = pchip(
        [0, 30, 60, 95, 130, 160, 174, XG, 198, 225, W],
        [77.0, 79.0, 82.0, 86.0, 90.0, 93.0, 86.0, 73.0, 77.5, 84.5, 91.0],
    )

    # Ocean gradient
    oce_grad = s.grad("oce2d", [(0, "#dfe4f5", 1), (1, "#b4bce3", 1)])
    xo = xs[xs <= XG]
    s.path([(0, SL)] + [(x, float(bed(x))) for x in xo] + [(XG, SL)], fill=oce_grad)
    s.path([(0, SL), (W, SL), (W, 0), (0, 0)], fill="white")

    # Warm deep water (mCDW) inflow ribbon along retrograde bed
    xc = xs[(xs >= 0) & (xs <= XG - 3)]
    lo = [float(bed(x)) - 2.0 for x in xc]
    esp = np.clip((XG - 3 - xc) / 25, 0.35, 1.0) * 7.2
    hi = [min(max(l - e, float(base_pl(x)) + 6.0 if XF <= x <= XG else l - e), l - 1.2)
          for x, l, e in zip(xc, lo, esp)]
    s.path(list(zip(xc, lo)) + list(zip(xc[::-1], hi[::-1])), fill="#e9a3ae", fop=0.90)
    mid = [(x, 0.5 * (a + b)) for x, a, b in zip(xc, lo, hi)]
    mk = s.marker(RED, "mv2d", 1.1)
    for a0, a1 in [(4, 22), (105, 126), (134, 156), (161, 176)]:
        seg = [p for p in mid if a0 <= p[0] <= a1]
        if len(seg) >= 2:
            s.path(seg, stroke=RED, sw=0.58, closed=False, m_end=mk)
    ang_c = math.degrees(math.atan2(float(bed(96)) - float(bed(30)), 66))
    s.text(62, float(bed(62)) - 3.8, "Warm Circumpolar Deep Water (mCDW)", size=3.45,
           cor=RED, ital=True, anchor="middle", rot=ang_c)

    # Bedrock
    s.path([(x, float(bed(x))) for x in xs] + [(W, YB), (0, YB)], fill="#5c5c5c", stroke="#3a3a3a", sw=0.3)
    s.path([(x, float(bed(x))) for x in xs], stroke="#8e8e8e", sw=0.45, closed=False)

    # Buoyant meltwater outflow plume beneath ice shelf
    xm = xs[(xs >= XF) & (xs <= XG - 1.5)]
    up = [(x, float(base_pl(x)) + 0.6) for x in xm]
    dn = [(x, float(base_pl(x)) + 4.9) for x in xm]
    sai_up = [(XF - 22, 52.4), (XF - 12, 50.8), (XF - 3, 49.5)]
    sai_dn = [(XF - 3, 53.9), (XF - 12, 55.6), (XF - 22, 57.0)]
    s.path(sai_up + up + dn[::-1] + sai_dn, fill="#5468b3", fop=0.92)
    s.path([(XF - 22, 50.8), (XF - 29.5, 54.7), (XF - 22, 58.6)], fill="#5468b3", fop=0.92)
    ang_m = math.degrees(math.atan2(float(base_pl(120)) - float(base_pl(88)), 32))
    s.text(104, float(base_pl(104)) + 3.8, "Buoyant meltwater plume", size=3.35,
           cor="white", ital=True, anchor="middle", rot=ang_m)

    # Ice shelf + grounded ice sheet
    xp = xs[(xs >= XF) & (xs <= XG)]
    xa = xs[xs >= XG]
    s.path([(x, sup_pl(x)) for x in xp] + [(x, float(sup_ap(x))) for x in xa] +
           [(x, float(bed(x))) for x in xa[::-1]] + [(x, float(base_pl(x))) for x in xp[::-1]],
           fill="white", stroke="#555555", sw=0.35)
    # Firn layer
    s.path([(x, float(sup_ap(x)) + 1.6) for x in xa], stroke="#9aa6b2", sw=0.3, closed=False, dash="0.6 0.7")
    # Flexure zone highlight
    s.path([(XG - 6, sup_pl(XG - 6)), (XG + 5, float(sup_ap(XG + 5))), (XG + 5, float(bed(XG + 5))),
            (XG - 6, float(base_pl(XG - 6)))], fill="#f3e2a6", fop=0.55)

    # Surface & basal crevasses
    rng = np.random.default_rng(7)
    for x in np.sort(rng.uniform(XF + 2, XF + 26, 18)):
        L = rng.uniform(2.0, 6.8) * (1.2 if x < XF + 13 else 1.0)
        s.line(x, sup_pl(x), x, sup_pl(x) + L, stroke="#777777", sw=0.20)
    for x in np.sort(rng.uniform(XG - 32, XG - 9, 14)):
        s.line(x, float(base_pl(x)), x, float(base_pl(x)) - rng.uniform(2.0, 5.4), stroke="#777777", sw=0.20)
    s.line(XF, sup_pl(XF), XF, float(base_pl(XF)), stroke="#555555", sw=0.35)

    # Peak basal melt strip near grounding line
    xr = xs[(xs >= XG - 28) & (xs <= XG)]
    s.path([(x, float(base_pl(x)) + 0.1) for x in xr], stroke="#d7262e", sw=1.25, closed=False)

    # Sea level, icebergs, melange, sea ice
    s.line(0, SL, XF, SL, stroke="#5a6fb5", sw=0.35)
    for x0, w, a, b in [(35.0, 8.5, 4.6, 8.8), (47.0, 5.5, 3.0, 6.5)]:
        pol = [(x0, SL - a), (x0 + w, SL - a + 0.5), (x0 + w + 0.5, SL + b * 0.6),
               (x0 + w - 0.9, SL + b), (x0 + 1.1, SL + b - 0.7), (x0 - 0.4, SL + b * 0.5)]
        s.path(pol, fill="white", stroke="#555555", sw=0.3)
    for x0 in np.arange(54.5, XF - 0.6, 1.45):
        hh = rng.uniform(0.8, 1.6)
        s.rect(x0, SL - hh * 0.4, 1.1, hh * 1.4, fill="white", stroke="#777777", sw=0.18)
    for x0 in np.arange(2.0, 30.0, 3.4):
        s.rect(x0, SL - 0.45, rng.uniform(1.8, 2.7), 1.0, fill="white", stroke="#777777", sw=0.18)

    # Dashed reference boundaries
    s.line(XF, 16.5, XF, YZ1, stroke="#333333", sw=0.25, dash="1.2 0.9")
    s.line(XG, 16.5, XG, YZ1, stroke="#333333", sw=0.25, dash="1.2 0.9")
    s.text(XF + 1.2, 18.8, "Calving front", size=3.4)
    s.text(XG + 1.2, 18.8, "Grounding line (GL)", size=3.4)

    # Lagrangian mass-balance column
    CX, cw = 142.0, 4.4
    s.path([(CX - cw, sup_pl(CX - cw)), (CX + cw, sup_pl(CX + cw)),
            (CX + cw, float(base_pl(CX + cw))), (CX - cw, float(base_pl(CX - cw)))],
           stroke=RED, sw=0.45, dash="1.1 0.7")
    s.line(CX, float(base_pl(CX)) + 0.6, CX, float(base_pl(CX)) + 9.5, stroke=RED, sw=0.68, m_end=s.marker(RED, "mrb", 1.05))
    s.text(CX + 1.6, float(base_pl(CX)) + 10.2, "m_b", size=3.5, cor=RED, ital=True)
    yh = 0.5 * (sup_pl(CX) + float(base_pl(CX))) - 1.5
    mkb = s.marker("#222222", "mhu", 0.95)
    s.line(CX - cw - 7.5, yh, CX - cw - 0.5, yh, stroke="#222222", sw=0.68, m_end=mkb)
    s.line(CX + cw + 0.5, yh, CX + cw + 6.5, yh, stroke="#222222", sw=0.45, m_end=mkb)
    s.text(CX + cw + 7.2, yh + 1.1, "Hu", size=3.4, ital=True)
    s.text(CX - cw - 8.2, yh + 1.1, "Hu", size=3.4, ital=True, anchor="end")
    s.line(CX, sup_pl(CX) - 6.6, CX, sup_pl(CX) - 0.6, stroke=INDIGO, sw=0.58, m_end=s.marker(INDIGO, "msmb", 0.95))
    s.text(CX, sup_pl(CX) - 7.6, "SMB", size=3.3, cor=INDIGO, anchor="middle")

    # Governing equation box (cleanly at top-left)
    s.rect(42.0, 2.2, 62.0, 6.8, rx=1.0, fill="white", stroke=RED, sw=0.30)
    s.text(73.0, 6.8, "m_b = SMB \u2212 DH/Dt \u2212 H \u2207\u00b7u", size=3.55, cor=RED, anchor="middle")
    s.text(73.0, 11.8, "Lagrangian ice-column mass balance", size=2.95, cor=RED, anchor="middle")

    # Satellite altimetry
    for sx, sy, targets, txt in [
        (228.0, 5.8, [221.0, 228.0, 235.0], "Satellite altimetry:\ndh/dt \u2192 Gt yr\u207b\u00b9"),
        (158.0, 5.8, [152.0, 158.0, 164.0], "Freeboard \u2192 H\n(hydrostatic)"),
    ]:
        for k, ax in enumerate(targets):
            ay = sup_pl(ax) if ax <= XG else float(sup_ap(ax))
            s.line(sx + (k - 1) * 1.2, sy + 2.0, ax, ay - 0.3, stroke=FOREST, sw=0.34, dash="1.3 0.9")
        s.satellite(sx, sy, 0.85)
        s.text(sx - 8.8, sy - 0.5, txt, size=3.2, anchor="end")

    # Flow, labels & callouts
    s.line(250, 38, 210, 38, stroke="#222222", sw=0.75, m_end=s.marker("#222222", "mflw", 1.3))
    s.text(230, 35.4, "Ice flow, u", size=3.45, anchor="middle")
    s.text(226, 51, "Grounded ice sheet\n(contributes to sea level)", size=3.35, anchor="middle")
    s.text(104, 39.2, "Floating ice shelf\n(buttresses inland flow)", size=3.3, anchor="middle")
    s.text(115, 96.5, "Retrograde bedrock slope (deepens inland toward GL)", size=3.35, cor="white", anchor="middle")
    s.line(248, 98.5, 248, 92.5, stroke="white", sw=0.58, m_end=s.marker("white", "mgia", 1.0))
    s.text(246, 97.2, "GIA", size=3.25, cor="white", anchor="end")
    s.callout(82, sup_pl(82) + 0.6, 97, 25.5, "Crevasses", size=3.35)
    s.callout(39, SL - 4.8, 39, 25.0, "Icebergs & m\u00e9lange", anchor="end", size=3.35)
    s.text(15, 36.2, "Sea ice", size=3.3, anchor="middle")
    s.callout(XG - 7, float(base_pl(XG - 7)) - 0.5, 166, 46.0, "Peak basal\nmelt", anchor="middle", cor="#d7262e", size=3.2)

    # Bottom zone bar
    s.zone_bar(YZ0, YZ1, [
        (0, 44, "Open ocean", "#4f8169", "white"),
        (44, XF, "M\u00e9lange", "#d4e7dc", TXT),
        (XF, 118, "Distal ice shelf", "#e2eecb", TXT),
        (118, XG - 6, "Proximal ice shelf", "#e2eecb", TXT),
        (XG - 6, XG + 5, "GZ", "#ecefc0", TXT),
        (XG + 5, W, "Grounded ice sheet", "#f5c6a8", TXT),
    ], w=W, size=3.4)
    s.text(1.5, H - 1.2, "Conceptual 2D cross-section (not to scale; vertical exaggeration applied).",
           size=2.85, cor=MUTED, ital=True)
    s.save(OUT / "fig01_climate_model_2d")


def fig_3d() -> None:
    W, H = 290.0, 168.0
    s = SVG(W, H)
    b = Block3D(ox=60.0, oy=66.0, kx=0.76, ks=0.24, kz=0.50, kd=0.76, kdy=0.43)
    L, XG, XF, XM, DM = 208.0, 60.0, 145.0, 174.0, 54.0
    LN = "#3b3b3b"

    bed = pchip([0, 40, XG, 78, 105, 132, XF, 175, L], [-44, -44, -44, -50, -54, -56, -56, -56, -56])
    ZB = -66.0
    sup_ap = pchip([0, 18, 40, XG], [42, 35, 22, 13.0])
    sup_base = lambda x: np.where(x <= XG, sup_ap(np.minimum(x, XG)), 13.0 - 5.2 * np.maximum(0.0, (x - XG) / (XF - XG)) ** 0.92)
    sup = lambda x: sup_base(x) + (0.55 * np.sin(0.21 * x + 0.4) + 0.28 * np.sin(0.55 * x + 1.6)) * np.where(x <= XG, 1.1, 0.6)
    sup_tr = lambda x: sup_base(x) + (0.58 * np.sin(0.19 * x + 1.2) + 0.30 * np.sin(0.51 * x + 0.3)) * np.where(x <= XG, 1.1, 0.6)
    base_pl = pchip([XG, XG + 7, XG + 22, 102, 128, XF], [-44.0, -31.0, -23.8, -20.5, -19.0, -18.0])
    base = lambda x: np.where(x <= XG, bed(np.minimum(x, XG)), base_pl(np.clip(x, XG, XF)))

    xi = np.linspace(0, XF, 420); xl = np.linspace(0, L, 520); dd = np.linspace(0, DM, 140)
    DC, AMP, WC = DM * 0.50, 7.6, 6.0
    canal = lambda d, f=1.0: f * AMP * np.exp(-((d - DC) / WC) ** 2)

    # Bedrock right face & open-sea top
    s.path([b.P(L, 0, float(bed(L))), b.P(L, DM, float(bed(L))), b.P(L, DM, ZB), b.P(L, 0, ZB)], fill="#7a6855", stroke=LN, sw=0.35)
    xo = np.linspace(XF, L, 70)
    s.path(b.pts(xo, 0.0, bed(xo)) + b.pts(xo[::-1], DM, bed(xo[::-1])), fill="#b59f88", stroke=LN, sw=0.25)

    # Ice top surface
    topo = b.pts(xi, 0.0, sup(xi)) + [b.P(XF, DM, float(sup_tr(XF)))] + b.pts(xi[::-1], DM, sup_tr(xi[::-1]))
    s.path(topo, fill="#ffffff", stroke=LN, sw=0.36)

    # Shaded nunatak mountains on grounded ice rear corner
    d_m = DM - 2.0
    zb1, zb2 = float(sup(9.0)), float(sup(21.0))
    mb0, mb1, mb2 = b.P(0.5, d_m + 1.5, float(sup(0.5))), b.P(6.0, d_m - 2.5, float(sup(6.0))), b.P(14.0, d_m - 3.5, float(sup(14.0)))
    mb3, mb4, mb5 = b.P(18.0, d_m - 1.5, float(sup(18.0))), b.P(23.5, d_m - 2.8, float(sup(23.5))), b.P(28.0, DM, float(sup(28.0)))
    pk1, pk2 = b.P(9.2, d_m - 0.5, zb1 + 20.0), b.P(21.5, d_m - 0.5, zb2 + 17.0)
    sel = b.P(16.5, d_m, zb1 + 5.5)
    c1, c2 = b.P(9.2, d_m - 2.2, zb1 + 8.0), b.P(21.0, d_m - 1.8, zb2 + 7.0)
    s.path([mb0, b.P(4.5, d_m, zb1 + 11), pk1, b.P(13.5, d_m - 0.6, zb1 + 12), sel,
            b.P(19.0, d_m - 0.2, zb2 + 11), pk2, b.P(25.5, d_m + 0.2, zb2 + 9), mb5, mb4, mb3, mb2, mb1],
           fill="#9e9e9e", stroke="#333333", sw=0.25)
    s.path([pk1, b.P(13.5, d_m - 0.6, zb1 + 12), sel, mb3, mb2, c1], fill="#2f2f2f")
    s.path([pk2, b.P(25.5, d_m + 0.2, zb2 + 9), mb5, mb4, c2], fill="#2b2b2b")

    # Flow lines, GL trace, surface channel depression & satellite tracks
    for frac in (0.25, 0.5, 0.75):
        xx = np.linspace(6, XF - 2, 100)
        s.path(b.pts(xx, DM * frac + 1.8 * np.sin(xx / 30), sup(xx) + 0.05), stroke="#d5dae0", sw=0.18, closed=False)
    s.path(b.pts(XG, dd, sup(XG) + 0.05), stroke="#222222", sw=0.38, closed=False, dash="1.2 0.9")
    xc = np.linspace(XG + 10, XF, 100)
    s.path(b.pts(xc, DC - WC * 0.55, sup(xc) + 0.05) + b.pts(xc[::-1], DC + WC * 0.55, sup(xc[::-1]) + 0.05),
           fill="#cfd9e8", fop=0.55)
    tracks = []
    for x0 in (84.0, 104.0, 124.0):
        dl = np.linspace(0.5, DM - 0.5, 50); xx = x0 + (dl - DC) * 0.7
        s.path(b.pts(xx, dl, sup(xx) + 0.12), stroke=FOREST, sw=0.60, closed=False)
        tracks.append((xx, dl))

    # Calving cliff face with basal channel arch
    zb_f = float(bed(XF))
    s.path(b.pts(XF, dd, float(base_pl(XF)) + canal(dd)) + [b.P(XF, DM, zb_f), b.P(XF, 0, zb_f)], fill="#c3c8ea")
    s.path(b.pts(XF, dd, float(sup(XF)) - 0.28 * canal(dd)) + b.pts(XF, dd[::-1], float(base_pl(XF)) + canal(dd[::-1])),
           fill="#f4f6fa", stroke=LN, sw=0.35)
    s.path(b.pts(XF, dd, float(base_pl(XF)) + canal(dd, 1.28)), stroke=RED, sw=0.40, closed=False, dash="0.9 0.6")

    # Translucent open ocean
    otop = s.grad("otop3d", [(0, "#c8cef0", 0.62), (1, "#e1e5f8", 0.42)], x1=0, y1=0, x2=1, y2=0)
    odir = s.grad("odir3d", [(0, "#c5cbf0", 0.52), (1, "#9ea6dc", 0.70)])
    s.path([b.P(XF, 0, 0), b.P(L, 0, 0), b.P(L, DM, 0), b.P(XF, DM, 0)], fill=otop, stroke=LN, sw=0.25)
    s.path([b.P(L, 0, 0), b.P(L, DM, 0), b.P(L, DM, float(bed(L))), b.P(L, 0, float(bed(L)))], fill=odir, stroke=LN, sw=0.3)

    # Calved iceberg + sea-ice floes
    ib_x0, ib_x1, ib_d0, ib_d1 = XF + 4.0, XF + 15.5, DM * 0.54, DM - 2.0
    s.path([b.P(ib_x0 + 0.5, ib_d0, 0), b.P(ib_x1 - 0.5, ib_d0, 0), b.P(ib_x0 + 5.0, ib_d0, -18), b.P(ib_x0 + 1.0, ib_d0, -12)],
           fill="#d5daf2", stroke="#555b75", sw=0.24)
    s.path([b.P(ib_x0, ib_d0, 0), b.P(ib_x1, ib_d0, 0), b.P(ib_x1 - 0.5, ib_d0, 7.5), b.P(ib_x0 + 4.8, ib_d0, 9.0), b.P(ib_x0 + 0.6, ib_d0, 6.8)],
           fill="#f2f4f8", stroke=LN, sw=0.28)
    s.path([b.P(ib_x0 + 0.6, ib_d0, 6.8), b.P(ib_x0 + 4.8, ib_d0, 9.0), b.P(ib_x1 - 0.5, ib_d0, 7.5),
            b.P(ib_x1 - 1.0, ib_d1, 7.0), b.P(ib_x0 + 4.0, ib_d1, 8.5), b.P(ib_x0 + 0.4, ib_d1, 6.3)],
           fill="#ffffff", stroke=LN, sw=0.28)
    for fx, fd, rx, rd in ((XM + 2, 16, 4.8, 3.5), (XM + 10, 34, 4.2, 3.0), (XM + 18, 12, 4.0, 2.8), (XM + 22, 38, 3.8, 2.6)):
        ang_f = np.linspace(0, 2 * np.pi, 7, endpoint=False)
        rm = np.array([1.0, 1.18, 0.85, 1.12, 0.9, 1.05, 0.92])
        xs_f, ds_f = fx + rx * rm * np.cos(ang_f), fd + rd * rm * np.sin(ang_f)
        s.path(b.pts(xs_f, ds_f, -0.4), fill="#4a4f59", stroke=LN, sw=0.2)
        s.path(b.pts(xs_f, ds_f, 0.35), fill="#ffffff", stroke=LN, sw=0.25)

    # Front ocean cut + warm mCDW inflow + cold meltwater outflow
    ofront = s.grad("ofront3d", [(0, "#e5e8f8", 0.88), (0.65, "#c5caec", 0.92), (1, "#aeb5e2", 0.95)])
    x_oce = np.linspace(XG, L, 300)
    z_top_oce = np.where(x_oce <= XF, base_pl(np.minimum(x_oce, XF)), 0.0)
    s.path(b.pts(x_oce, 0.0, z_top_oce) + b.pts(x_oce[::-1], 0.0, bed(x_oce[::-1])), fill=ofront)

    x_in = np.linspace(XG + 8.0, 192.0, 180)
    u_in = (x_in - (XG + 8.0)) / (192.0 - (XG + 8.0))
    z_in_c = (1.0 - u_in) * (float(base_pl(XG + 8.0)) - 4.5) + u_in * (float(bed(192.0)) + 7.2) - 3.0 * np.sin(u_in * np.pi)
    hw_in = 2.5 + 1.0 * np.sin(u_in * np.pi)
    s.path(b.pts(x_in, 0.0, z_in_c + hw_in) + b.pts(x_in[::-1], 0.0, z_in_c[::-1] - hw_in[::-1]), fill="#eea6b5", fop=0.80)
    Xi_t, Yi_t = b.P(144.0, 0, float(np.interp(144.0, x_in, z_in_c)))
    rot_in = math.degrees(math.atan2(b.P(168, 0, z_in_c[140])[1] - b.P(122, 0, z_in_c[85])[1],
                                     b.P(168, 0, z_in_c[140])[0] - b.P(122, 0, z_in_c[85])[0]))
    s.text(Xi_t, Yi_t + 0.9, "Warm mCDW inflow", size=2.95, cor="#b82434", anchor="middle", rot=rot_in)

    x_out = np.linspace(XG + 4.0, XF + 14.0, 180)
    z_out_top = np.where(x_out <= XF, base_pl(np.minimum(x_out, XF)) - 0.6, float(base_pl(XF)) - 0.6 - 0.25 * (x_out - XF))
    s.path(b.pts(x_out, 0.0, z_out_top) + b.pts(x_out[::-1], 0.0, z_out_top[::-1] - 4.4), fill="#c8cef0", fop=0.84)
    s.path(b.pts(x_out, 0.0, z_out_top - 4.4), stroke="#4d57a6", sw=0.40, closed=False, m_end=s.marker("#4d57a6", "mo3", 0.9))
    Xo_t, Yo_t = b.P(118.0, 0, float(base_pl(118.0)) - 2.8)
    s.text(Xo_t, Yo_t + 0.8, "Cold meltwater outflow", size=2.8, cor="#2d387a", anchor="middle", rot=b.ang_x - 3.5)

    # Front bedrock + front ice body
    s.path(b.pts(xl, 0.0, bed(xl)) + b.pts(xl[::-1], 0.0, np.full_like(xl, ZB)), fill="#917b63", stroke=LN, sw=0.36)
    s.path(b.pts(xi, 0.0, sup(xi)) + b.pts(xi[::-1], 0.0, base(xi)[::-1]), fill="white", stroke=LN, sw=0.42)
    xr = np.linspace(XG, XG + 17, 50)
    s.path(b.pts(xr, 0.0, base_pl(xr) - 0.15), stroke="#c92a3a", sw=0.9, closed=False)

    # Projected zone strip along front base
    BAR = 9.0
    for xz0, xz1, name, bg in [
        (0, XG - 6, "Grounded ice", "#f5c6a8"), (XG - 6, XG + 5, "GZ", "#ecefc0"),
        (XG + 5, XF, "Floating ice shelf", "#e2eecb"), (XF, XM, "M\u00e9lange", "#c5dfd4"),
        (XM, L, "Sea ice", "#a9cfbd"),
    ]:
        s.path([b.P(xz0, 0, ZB + BAR), b.P(xz1, 0, ZB + BAR), b.P(xz1, 0, ZB), b.P(xz0, 0, ZB)],
               fill=bg, stroke="#555555", sw=0.22)
        Xt, Yt = b.P(0.5 * (xz0 + xz1), 0, ZB + BAR * 0.45)
        s.text(Xt, Yt + 0.9, name, size=2.45, anchor="middle", rot=b.ang_x, ital=True)

    # Satellite + top labels
    SX, SY = 202.0, 9.0
    for k, (xx, dl) in enumerate(tracks):
        i = len(xx) // 2
        s.line(SX + (k - 1) * 1.2, SY + 2.2, *b.P(xx[i], dl[i], float(sup(xx[i]))), stroke=FOREST, sw=0.30, dash="1.2 0.8")
    s.satellite(SX, SY, 0.95)
    s.text(SX + 8.5, SY + 1.2, "Laser altimetry", size=3.35)

    X_dep, Y_dep = b.P(104, DC, float(sup(104)))
    X_dlb, Y_dlb = b.P(74, DM + 6, float(sup(74)) + 16)
    s.line(X_dep, Y_dep, X_dlb + 6.0, Y_dlb + 2.5, stroke="#222222", sw=0.24)
    s.text(X_dlb, Y_dlb - 1.5, "Basal-channel\nsurface trough", size=3.05, anchor="middle", halo=True)

    # Numbered badges on block + legend on left
    nums = [
        (*b.P(XG - 10, 0, float(bed(XG)) - 3.0), 1, "#1a1a1a"),
        (*b.P(24, 12, float(sup(24)) + 3.0), 2, "#1a1a1a"),
        (*b.P(82, 0, float(base_pl(82)) - 8.0), 3, "#1a1a1a"),
        (*b.P(XF, DC, float(base_pl(XF)) + AMP + 4.2), 4, "#1a1a1a"),
        (*b.P(XF + 18, DM * 0.50, 3.0), 5, "#1a1a1a"),
        (*b.P(XM + 14, DM * 0.45, 3.0), 6, "#1a1a1a"),
        (*b.P(182, 0, float(bed(182)) + 7.2), 7, "#6f6f6f"),
        (*b.P(XF + 8, 0, float(base_pl(XF)) - 4.2), 8, "#6f6f6f"),
    ]
    for X, Y, n, c in nums:
        s.badge(X, Y, n, fill=c, r=2.0)

    lx, ly = 3.0, 7.0
    s.text(lx, ly, "Ice-shelf\u2013ocean 3D synthesis", size=3.8, bold=True)
    ly += 5.8
    legend_items = [
        (1, "Grounding line (GL)", "#1a1a1a"),
        (2, "Grounded-ice thinning", "#1a1a1a"),
        (3, "Peak basal melting", "#1a1a1a"),
        (4, "Incised basal channel", "#1a1a1a"),
        (5, "Icebergs & m\u00e9lange", "#1a1a1a"),
        (6, "Sea-ice floes", "#1a1a1a"),
        (7, "Warm mCDW inflow", "#6f6f6f"),
        (8, "Meltwater outflow", "#6f6f6f"),
    ]
    for n, txt, c in legend_items:
        s.badge(lx + 2.4, ly - 0.9, n, fill=c, r=1.85)
        s.text(lx + 5.6, ly, txt, size=3.15)
        ly += 4.6

    # Inset zoom: Basal channel cross-section (bottom-left)
    ex, ey, ew, eh = 3.0, 108.0, 82.0, 52.0
    s.rect(ex, ey, ew, eh, fill="white", stroke="#333333", sw=0.35)
    u = np.linspace(0, 1, 180)
    gx = lambda v: ex + 3 + v * (ew - 6)
    zs = lambda v, f=1.0: ey + 14.5 + 5.4 * f * np.exp(-((v - 0.5) / 0.12) ** 2)
    zb = lambda v, f=1.0: ey + 37.5 - 15.0 * f * np.exp(-((v - 0.5) / 0.10) ** 2)
    s.path([(gx(v), ey + 45) for v in u] + [(gx(v), zb(v)) for v in u[::-1]], fill="#c3c8ea")
    s.path([(gx(v), ey + 45) for v in u] + [(gx(1), ey + 49), (gx(0), ey + 49)], fill="#e9a3ae", fop=0.65)
    s.path([(gx(v), zs(v)) for v in u] + [(gx(v), zb(v)) for v in u[::-1]], fill="#f2f5fa", stroke=LN, sw=0.38)
    s.path([(gx(v), zb(v, 1.24)) for v in u], stroke=RED, sw=0.45, closed=False, dash="0.9 0.6")
    s.path([(gx(v), zs(v, 1.24)) for v in u], stroke=RED, sw=0.45, closed=False, dash="0.9 0.6")
    s.path([(gx(v), zs(v) - 0.3) for v in u], stroke=FOREST, sw=0.85, closed=False)
    s.text(ex + 2.5, ey + 4.8, "Inset: basal channel (t\u2080 \u2192 t\u2081)", size=3.1, bold=True)
    s.text(gx(0.14), ey + 28.5, "Keel", size=2.8, anchor="middle")
    s.text(gx(0.86), ey + 28.5, "Keel", size=2.8, anchor="middle")
    s.text(gx(0.50), ey + 32.5, "Channel", size=2.8, anchor="middle", bold=True)
    s.text(gx(0.67), ey + 20.0, "t\u2081 (deepening)", size=2.65, cor=RED)
    s.line(ex + ew, ey, *b.P(XF, DC, float(base_pl(XF)) + AMP), stroke="#555555", sw=0.25, dash="0.8 0.7")

    s.text(W - 2.0, H - 1.5, "Conceptual 3D block diagram (not to scale; vertical exaggeration applied).",
           size=2.8, cor=MUTED, ital=True, anchor="end")
    s.save(OUT / "fig01_climate_block_3d")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("2d", "all"):
        fig_2d()
    if target in ("3d", "all"):
        fig_3d()
