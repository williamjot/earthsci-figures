"""02_sedimentology_stratigraphy_models_svg.py — Regional 2D & 3D Fan-Delta / Basin Models (SVG).

Part of `earthsci-figures` (MIT License).
Inspired by publication-grade CorelDRAW / Nature Geoscience depositional models:
  - fig_2d(): source-to-sink 2D stratigraphic cross-section (mountain -> fan-delta -> lake/shelf)
  - fig_3d(): oblique 3D fan-delta / lake block diagram with shaded mountains, braided distributary
              channels, sandbars, subsurface USGS stratigraphic faces, 3D compass, core insets & key.
Usage: python examples/02_sedimentology_stratigraphy_models_svg.py [2d|3d|all]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from svg_engine import BLUE, GOLD, MUTED, RED, SVG, TXT, VERM, Block3D, pchip  # noqa: E402

OUT = ROOT / "gallery"


def fig_2d() -> None:
    W, H = 260.0, 122.0
    s = SVG(W, H)
    s.add_usgs_patterns()
    WL = 48.0   # lake / sea level
    YB, YZ0, YZ1 = 98.0, 103.0, 115.5

    xs = np.linspace(0, W, 800)
    # Basement top sloping basinward from mountain uplift
    base_top = pchip([0, 28, 52, 90, 145, 205, W], [16, 26, 46, 68, 82, 89, 92])
    # Topographic / depositional surface from fan-delta plain into shallow lake
    surf = pchip([0, 25, 48, 88, 138, 168, 200, W], [15, 25, 40, 44.5, 48.0, 56.5, 66.0, 71.0])

    # Lake water column (x >= 138)
    w_grad = s.grad("lake2d", [(0, "#b8e0f5", 0.92), (1, "#7ab8dc", 0.95)])
    xw = xs[xs >= 138]
    s.path([(138, WL), (W, WL)] + [(x, float(surf(x))) for x in xw[::-1]], fill=w_grad, stroke="#4c88ab", sw=0.35)

    # Crystalline basement (left mountain + deep substratum)
    s.path([(x, float(base_top(x))) for x in xs] + [(W, YB), (0, YB)], fill="url(#pat_base)", stroke="#444444", sw=0.35)

    # Deep lacustrine / marine mudstone-shale unit (HST/TST fill)
    s.path([(x, float(surf(x))) for x in xs[xs >= 52]] +
           [(x, float(base_top(x))) for x in xs[xs >= 52][::-1]],
           fill="url(#pat_shale)", stroke="#444444", sw=0.32)

    # Anoxic organic-rich black shale wedge in basin centre (OAE / MFS horizon)
    x_an = np.linspace(155, W, 120)
    z_an_top = np.array([float(surf(x)) + 10.5 for x in x_an])
    z_an_bot = np.minimum(z_an_top + 4.2, np.array([float(base_top(x)) - 1.0 for x in x_an]))
    s.path(list(zip(x_an, z_an_top)) + list(zip(x_an[::-1], z_an_bot[::-1])),
           fill="#3f454c", stroke="#222222", sw=0.25)

    # Proximal fan-delta conglomerate / glutenite wedge (x = 46..118)
    x_cg = np.linspace(46, 118, 160)
    z_cg_top = np.array([float(surf(x)) for x in x_cg])
    z_cg_bot = pchip([46, 65, 92, 118], [43.0, 56.5, 62.0, 52.0])(x_cg)
    s.path(list(zip(x_cg, z_cg_top)) + list(zip(x_cg[::-1], z_cg_bot[::-1])),
           fill="url(#pat_congl)", stroke="#5a4520", sw=0.35)

    # Fan-delta front prograding sandstone lobes (x = 92..182)
    x_sd = np.linspace(92, 182, 160)
    z_sd_top = np.array([float(surf(x)) for x in x_sd])
    z_sd_bot = pchip([92, 122, 152, 182], [62.0, 64.0, 66.0, float(surf(182)) + 1.5])(x_sd)
    s.path(list(zip(x_sd, z_sd_top)) + list(zip(x_sd[::-1], z_sd_bot[::-1])),
           fill="url(#pat_sand)", stroke="#6e5a2b", sw=0.35)

    # Detached beachbar / sandbar lenses in shallow lake (x = 192..246)
    for cx, cy, rx, ry in [(196, 67.5, 11.5, 2.8), (225, 72.0, 12.5, 2.9), (210, 77.0, 10.0, 2.4)]:
        th = np.linspace(0, 2 * np.pi, 60)
        s.path(list(zip(cx + rx * np.cos(th), cy + ry * np.sin(th))),
               fill="url(#pat_sand)", stroke="#6e5a2b", sw=0.30)

    # Progradational clinoform lines inside sandstone front
    for x0 in (110, 126, 142):
        xc_l = np.linspace(x0, x0 + 26, 30)
        u = (xc_l - x0) / 26.0
        zc_l = float(surf(x0)) + 1.0 + u ** 1.35 * 14.0
        s.path(list(zip(xc_l, zc_l)), stroke="#8a6c2e", sw=0.25, closed=False, dash="1.0 0.7")

    # Key sequence stratigraphic surfaces (MFS blue dashed, SB red wavy)
    s.path(list(zip(x_an, z_an_top - 0.5)), stroke=BLUE, sw=0.65, closed=False, dash="2.0 1.2")
    x_sb = np.linspace(46, 152, 90)
    z_sb = pchip([46, 85, 125, 152], [43.0, 51.0, 56.5, 59.0])(x_sb) + 0.55 * np.sin(x_sb * 1.1)
    s.path(list(zip(x_sb, z_sb)), stroke=RED, sw=0.72, closed=False)

    # Base-level & transgression arrows + clean non-overlapping annotations
    s.line(184, 38.0, 156, 38.0, stroke=RED, sw=0.95, m_end=s.marker(RED, "mtr", 1.15))
    s.text(170, 35.2, "Lake transgression", size=3.4, cor=RED, bold=True, anchor="middle")
    s.line(86, 32.0, 118, 36.2, stroke="#5c4218", sw=0.80, m_end=s.marker("#5c4218", "msed", 1.05))
    s.text(102, 29.2, "Sediment supply", size=3.25, cor="#5c4218", anchor="middle")

    s.text(18, 12.0, "Source\nmountain", size=3.45, bold=True, anchor="middle")
    s.callout(76, 49.0, 62, 12.0, "Braided channel\nconglomerate", anchor="middle", size=3.15, dot=True)
    s.callout(135, 54.0, 134, 15.0, "Distributary mouth\nbar sandstone", anchor="middle", size=3.15, dot=True)
    s.callout(196, 66.0, 206, 37.5, "Shallow-lake\nbeachbars", anchor="middle", size=3.15, dot=True)
    s.callout(230, 81.0, 236, 54.0, "Anoxic shale\n(MFS / OAE)", anchor="middle", cor=BLUE, size=3.1, dot=True)
    s.text(255, 45.8, "Water level", size=3.0, cor="#336b8c", anchor="end", ital=True)
    s.text(108, 93.0, "Crystalline basement", size=3.35, cor="#333333", anchor="middle", halo=True)
    s.text(102, 57.5, "SB", size=3.2, cor=RED, bold=True, halo=True)

    # Bottom depositional environment bar
    s.zone_bar(YZ0, YZ1, [
        (0, 46, "Source uplift", "#dcdad4", TXT),
        (46, 102, "Fan-delta plain", "#dce8b4", TXT),
        (102, 162, "Fan-delta front", "#f4cca6", TXT),
        (162, 215, "Shallow lake & beachbars", "#bfe1f4", TXT),
        (215, W, "Deep lake / prodelta", "#8bbdd8", "white"),
    ], w=W, size=3.3)
    s.text(1.5, H - 1.2, "Conceptual 2D source-to-sink depositional model (not to scale; USGS lithologic patterns).",
           size=2.85, cor=MUTED, ital=True)
    s.save(OUT / "fig02_sedimentology_model_2d")


def fig_3d() -> None:
    """3D Fan-Delta & Shallow-Lake Depositional Block Model (inspired by CorelDRAW Fig. 12)."""
    W, H = 296.0, 186.0
    s = SVG(W, H)
    s.add_usgs_patterns()

    # Oblique 3D block: x = source (0) -> basin (205); d = block width (0..82); z = elevation
    b = Block3D(ox=54.0, oy=56.0, kx=0.72, ks=0.40, kz=0.52, kd=0.72, kdy=0.28)
    L, DM, ZB = 205.0, 82.0, -34.0
    XM, XP, XF = 58.0, 96.0, 146.0   # mountain edge, fan-delta plain edge, fan-delta front/shoreline
    LN = "#333333"

    # Surface elevation z(x): mountain high -> gentle delta plain -> flat lake level (0)
    z_mtn_edge = 16.0
    z_surf_x = pchip([0, 18, 38, XM, XP, XF, L], [28.0, 31.0, 24.0, 10.5, 4.5, 0.0, 0.0])

    # ---- 1. Top surfaces of block (back-to-front) ----
    # Shallow lake water surface (x = XF..L, z = 0)
    s.path([b.P(XF, 0, 0), b.P(L, 0, 0), b.P(L, DM, 0), b.P(XF, DM, 0)],
           fill="#95d4f2", stroke=LN, sw=0.35)

    # Fan-delta front apron (lobate shoreline protruding into lake around XF)
    d_sh = np.linspace(0, DM, 90)
    x_shore = XF + 10.0 * np.sin(np.pi * d_sh / DM) + 5.5 * np.sin(3 * np.pi * d_sh / DM)
    x_plain_e = XP + 4.5 * np.sin(2 * np.pi * d_sh / DM)
    s.path(b.pts(x_plain_e, d_sh, z_surf_x(x_plain_e)) + b.pts(x_shore[::-1], d_sh[::-1], np.zeros_like(d_sh)),
           fill="#f6cfa6", stroke="#9e6d3d", sw=0.28)

    # Fan-delta plain (greenish-olive alluvial apron between mountain front & delta front)
    x_mtn_e = XM + 3.5 * np.sin(2.5 * np.pi * d_sh / DM)
    s.path(b.pts(x_mtn_e, d_sh, z_surf_x(x_mtn_e)) + b.pts(x_plain_e[::-1], d_sh[::-1], z_surf_x(x_plain_e[::-1])),
           fill="#d6e89e", stroke="#7f9446", sw=0.28)

    # ---- 2. Shaded Source Mountains at top-left (x = 0..XM) ----
    # Base polygon of mountain block
    s.path([b.P(0, 0, float(z_surf_x(0))), b.P(0, DM, float(z_surf_x(0)))] +
           b.pts(x_mtn_e[::-1], d_sh[::-1], z_surf_x(x_mtn_e[::-1])),
           fill="#c2c4c7", stroke=LN, sw=0.32)
    # Sculpted mountain ridges with light/shadow faces (3 main ridges across d = 0..DM)
    for d_c, z_pk, x_pk, dw in [(16, 40, 22, 16), (43, 45, 28, 19), (68, 39, 24, 15)]:
        p_pk = b.P(x_pk, d_c, z_pk)
        p_l  = b.P(x_pk - 16, max(1, d_c - dw * 0.7), float(z_surf_x(max(0, x_pk - 16))) + 3)
        p_r  = b.P(x_pk + 20, max(1, d_c - dw * 0.5), float(z_surf_x(x_pk + 20)) + 2)
        p_b  = b.P(x_pk + 22, min(DM - 1, d_c + dw * 0.6), float(z_surf_x(x_pk + 22)) + 2)
        p_t  = b.P(x_pk - 14, min(DM - 1, d_c + dw * 0.7), float(z_surf_x(max(0, x_pk - 14))) + 3)
        # Lit NW slope
        s.path([p_l, p_pk, p_t], fill="#cfd2d6", stroke="#7a7d82", sw=0.22)
        # Mid crest
        s.path([p_l, p_pk, p_r], fill="#b8bcc2", stroke="#7a7d82", sw=0.22)
        # Shaded SE slope
        s.path([p_pk, p_r, p_b, p_t], fill="#9ca1a8", stroke="#6e7278", sw=0.22)
    # Subtle mountain drainage incisions & vegetation cues
    for d_v in (28, 56):
        xv = np.linspace(18, XM + 2, 20)
        s.path(b.pts(xv, d_v + 2.5 * np.sin(xv * 0.12), z_surf_x(xv) + 2.0), stroke="#555a60", sw=0.35, closed=False)

    # ---- 3. Braided & Distributary Channels (bold warm orange-amber bifurcating network) ----
    def draw_channel(x_pts, d_pts, w_start, w_end):
        xs_c = np.linspace(x_pts[0], x_pts[-1], 45)
        ds_c = pchip(x_pts, d_pts)(xs_c)
        ws_c = np.linspace(w_start, w_end, 45)
        zs_c = np.maximum(0.0, z_surf_x(xs_c)) + 0.25
        poly = b.pts(xs_c, ds_c - ws_c, zs_c) + b.pts(xs_c[::-1], ds_c[::-1] + ws_c[::-1], zs_c[::-1])
        s.path(poly, fill="#e87d24", stroke="#a64f0e", sw=0.25)

    # System 1 (front-left braided feeder -> 4 distributary fingers)
    draw_channel([XM, 82, 108, 134, 154], [25, 23, 21, 16, 12], 3.2, 1.3)
    draw_channel([95, 118, 138, 152],     [22, 27, 32, 36],     2.1, 1.1)
    draw_channel([105, 126, 148],         [21, 12,  7],         1.9, 1.0)
    draw_channel([112, 132, 150],         [25, 24, 24],         1.7, 0.9)
    # System 2 (rear feeder -> 3 distributary fingers)
    draw_channel([XM, 86, 114, 138, 155], [58, 55, 52, 48, 45], 3.0, 1.2)
    draw_channel([98, 122, 145],          [54, 62, 68],         2.0, 1.0)
    draw_channel([116, 135, 152],         [52, 57, 60],         1.6, 0.9)

    # ---- 4. Elliptical Shallow-Lake Sandbars / Beachbars (leaving clean blue corridor for transgression label) ----
    sandbars = [(178, 30, 8.0, 4.8), (166, 47, 7.0, 4.2),
                (185, 53, 7.8, 4.6), (174, 68, 7.2, 4.2), (194, 25, 6.5, 3.8)]
    for cx, cd, rx, rd in sandbars:
        th = np.linspace(0, 2 * np.pi, 36)
        s.path(b.pts(cx + rx * np.cos(th), cd + rd * np.sin(th), 0.2),
               fill="url(#pat_sand)", stroke="#9e7b24", sw=0.28, dash="0.7 0.5")

    # Lake transgression arrow & label in clean open water (d = 7..16)
    p_tr0, p_tr1 = b.P(182, 8.5, 0.4), b.P(158, 8.5, 0.4)
    s.line(*p_tr0, *p_tr1, stroke=RED, sw=1.45, m_end=s.marker(RED, "mltr", 1.25))
    Xt, Yt = b.P(170, 15.5, 0.5)
    s.text(Xt, Yt, "Lake transgression", size=3.25, cor="#1a1a1a", bold=True, anchor="middle", rot=b.ang_x)

    # ---- 5. Subsurface Cut Faces (Front d = 0 and Right Basin Face x = L) ----
    # Front-left face (d = 0, x = 0..L)
    x_fr = np.linspace(0, L, 240)
    z_top_fr = z_surf_x(x_fr)
    s.path(b.pts(x_fr, 0, z_top_fr) + [b.P(L, 0, ZB), b.P(0, 0, ZB)], fill="#95c8e2", stroke=LN, sw=0.35)
    # Basement wedge on left of front face (flush with z_surf_x on x = 0..XM)
    x_bs = np.linspace(0, 108, 120)
    z_bs_top = np.where(x_bs <= XM, z_surf_x(x_bs), pchip([XM, 84, 108], [float(z_surf_x(XM)), -18.0, ZB])(x_bs))
    s.path(b.pts(x_bs, 0, z_bs_top) + [b.P(108, 0, ZB), b.P(0, 0, ZB)],
           fill="url(#pat_base)", stroke=LN, sw=0.32)
    # Fan-delta conglomerate / glutenite wedge in front cut (x = XM..146)
    x_fg = np.linspace(XM, 148, 100)
    z_fg_top = z_surf_x(x_fg)
    z_fg_bot = pchip([XM, 85, 118, 148], [10.5, -17.0, -24.0, -14.0])(x_fg)
    s.path(b.pts(x_fg, 0, z_fg_top) + b.pts(x_fg[::-1], 0, z_fg_bot[::-1]),
           fill="url(#pat_congl)", stroke="#6e5620", sw=0.30)
    # Sandstone prograding tongue in front cut (x = 115..182)
    x_fs = np.linspace(115, 185, 90)
    z_fs_top = pchip([115, 145, 168, 185], [-6.0, -2.0, -5.0, -9.0])(x_fs)
    z_fs_bot = pchip([115, 145, 168, 185], [-23.0, -17.0, -13.0, -10.0])(x_fs)
    s.path(b.pts(x_fs, 0, z_fs_top) + b.pts(x_fs[::-1], 0, z_fs_bot[::-1]),
           fill="url(#pat_sand)", stroke="#6e5620", sw=0.28)
    # Right basin cut face (x = L, d = 0..DM): lake mud with buried sandbar lenses
    s.path([b.P(L, 0, 0), b.P(L, DM, 0), b.P(L, DM, ZB), b.P(L, 0, ZB)],
           fill="#a5d2ea", stroke=LN, sw=0.35)
    for dc_l, zc_l, rd_l, rz_l in [(18, -24, 13, 5.2), (48, -14, 15, 4.5), (68, -26, 11, 4.8)]:
        th = np.linspace(0, 2 * np.pi, 36)
        s.path(b.pts(L, dc_l + rd_l * np.cos(th), zc_l + rz_l * np.sin(th)),
               fill="url(#pat_sand)", stroke="#6e5620", sw=0.26)

    # ---- 6. 3D Compass, Mountain Title & Synthetic Core Microfacies Callouts ----
    s.compass_3d(132.0, 17.5, s=8.0)
    s.text(65.0, 19.0, "Source\nMountains", size=4.1, bold=True, anchor="middle", rot=-22)

    def core_inset(x0, y0, title, desc, fill_pat, target_pt):
        cw, ch = 15.0, 21.0
        # Core cylinder frame + lithology pattern
        s.rect(x0, y0, cw, ch, fill=fill_pat, stroke="#444444", sw=0.35, rx=1.2)
        # Subtle core scale bar inside bottom-right
        s.line(x0 + cw - 5.5, y0 + ch - 2.0, x0 + cw - 1.2, y0 + ch - 2.0, stroke="#f0d34b", sw=0.75)
        s.text(x0 + cw / 2, y0 + ch + 3.6, title, size=2.95, bold=True, anchor="middle")
        s.text(x0 + cw / 2, y0 + ch + 6.9, desc, size=2.75, cor="#333333", anchor="middle", lh=1.08)
        # Leader arrow anchored cleanly without crossing caption below core
        if target_pt[1] > y0 + ch + 14 and abs(target_pt[0] - (x0 + cw / 2)) < 32:
            sx, sy = x0 + cw / 2, y0 + ch + 11.8
        else:
            sx = x0 + cw + 0.8 if target_pt[0] > x0 + cw else x0 - 0.8
            sy = y0 + ch * 0.55
        s.line(sx, sy, target_pt[0], target_pt[1], stroke=RED, sw=0.32, m_end=s.marker(RED, "mcor", 0.85))

    # Left margin cores (cleanly outside front-left block edge)
    core_inset(14.0, 56.0, "Core C1 (550 m)", "Sandy conglomerate\nBraided channel", "url(#pat_congl)", b.P(84, 22, 6.0))
    core_inset(28.0, 108.0, "Core C2 (625 m)", "Fine sandstone\nDistributary channel", "url(#pat_sand)", b.P(124, 15, 2.0))
    # Top-right & right margin cores (cleanly outside rear/right block edge)
    core_inset(198.0, 11.0, "Core C3 (249 m)", "Well-sorted sandstone\nLake beachbar", "url(#pat_sand)", b.P(176, 52, 0.5))
    core_inset(256.0, 48.0, "Core C4 (148 m)", "Grey laminated mud\nShallow-lake facies", "url(#pat_shale)", b.P(194, 42, 0.5))

    # ---- 7. Clean Horizontal Facies Legend Bar at Bottom ----
    leg_y = 166.0
    leg_items = [
        ("#e87d24",           "Distributary\nchannel"),
        ("#d6e89e",           "Fan-delta\nplain"),
        ("#f6cfa6",           "Fan-delta\nfront"),
        ("url(#pat_sand)",    "Beachbar /\nsandbar"),
        ("url(#pat_congl)",   "Glutenite /\nconglomerate"),
        ("url(#pat_shale)",   "Lacustrine\nmudstone"),
        ("#95d4f2",           "Shallow\nlake"),
    ]
    xs_leg = np.linspace(18.0, 246.0, len(leg_items))
    for x_l, (fl, lab) in zip(xs_leg, leg_items):
        s.rect(x_l, leg_y, 17.5, 7.2, fill=fl, stroke="#444444", sw=0.30)
        s.text(x_l + 8.75, leg_y + 11.2, lab, size=3.05, anchor="middle", lh=1.08)

    s.text(W - 2.0, H - 1.5, "Conceptual 3D depositional model (not to scale; USGS lithologic patterns).",
           size=2.75, cor=MUTED, ital=True, anchor="end")
    s.save(OUT / "fig02_sedimentology_block_3d")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("2d", "all"):
        fig_2d()
    if target in ("3d", "all"):
        fig_3d()
