"""03_igneous_petrology_models_svg.py — Transcrustal Magmatic 2D & Volcanic Arc 3D Models (SVG).

Part of `earthsci-figures` (MIT License).
Inspired by Cashman, Sparks & Blundy (2017, Science) & Sparks et al. (2019).
Usage: python examples/03_igneous_petrology_models_svg.py [2d|3d|all]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from svg_engine import BLUE, GOLD, MUTED, RED, SVG, TXT, VERM, Block3D, pchip  # noqa: E402

OUT = ROOT / "gallery"


def blob_pts(cx, cy, rx, ry, wob=0.11, n=90, seed=1):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    mod = 1.0 + wob * np.sin(2 * th + seed) + 0.5 * wob * np.cos(3 * th + 1.7 * seed)
    return list(zip(cx + rx * mod * np.cos(th), cy + ry * mod * np.sin(th)))


def fig_2d() -> None:
    """Depth-calibrated 2D Transcrustal Magmatic System (0-40 km, Cashman et al. 2017)."""
    W, H = 220.0, 158.0
    s = SVG(W, H)

    # Coordinate frame for depth section (title cleanly above frame at y=6.5; box y=10..132)
    X0, X1, Y0, Y1 = 22.0, 198.0, 28.0, 132.0
    y_of_km = lambda km: Y0 + (km / 40.0) * (Y1 - Y0)
    xc = 0.5 * (X0 + X1)

    # Geothermal crustal gradient + lithospheric mantle below Moho (34 km)
    crust_g = s.grad("crust_g", [(0, "#e9e7e2", 1), (0.40, "#efe1d4", 1), (0.82, "#edc6ad", 1), (1, "#e5b093", 1)])
    s.rect(X0, Y0, X1 - X0, y_of_km(34.5) - Y0, fill=crust_g)
    s.rect(X0, y_of_km(34.5), X1 - X0, Y1 - y_of_km(34.5), fill="#c7d0c3")

    # Wavy Moho + BDT (14 km)
    xm = np.linspace(X0, X1, 140)
    ym_moho = y_of_km(34.5) + 0.85 * np.sin(xm * 0.14) + 0.4 * np.cos(xm * 0.35)
    s.path(list(zip(xm, ym_moho)), stroke="#2b2b2b", sw=0.65, closed=False)
    s.line(X0, y_of_km(14.0), X1, y_of_km(14.0), stroke="#666666", sw=0.38, dash="2.0 1.4")
    s.line(X0, Y0, X1, Y0, stroke="#333333", sw=0.50)

    # Stratovolcano edifice & degassing plume above surface
    s.path(blob_pts(xc + 4, Y0 - 11.5, 9.5, 2.2, 0.16, seed=2), fill="#e2e5ea", stroke="#99a0aa", sw=0.25)
    s.path(blob_pts(xc + 12, Y0 - 14.5, 13.0, 2.5, 0.16, seed=5), fill="#ebedf0", stroke="#a4aab2", sw=0.22)
    s.path([(xc - 36, Y0), (xc - 18, Y0 - 3.0), (xc - 4, Y0 - 9.8), (xc, Y0 - 8.6),
            (xc + 4, Y0 - 9.8), (xc + 18, Y0 - 3.0), (xc + 36, Y0)], fill="#b8afa4", stroke="#333333", sw=0.4)
    s.path([(xc - 24, Y0 - 1.5), (xc - 4, Y0 - 7.8), (xc + 4, Y0 - 7.8), (xc + 24, Y0 - 1.5)],
           fill="#d0c8be", stroke="#666666", sw=0.22)

    # Mantle basalt ascent arrows
    m_up = s.marker("#a32e1c", "mbas", 1.1)
    for dx in (-18, 0, 18):
        s.line(xc + dx, y_of_km(39.4), xc + dx, y_of_km(35.3), stroke="#a32e1c", sw=0.85, m_end=m_up)

    # Vertically extensive crystal mush column (7.5 - 30 km)
    zk = np.linspace(7.5, 29.8, 70)
    wl = xc - 18.0 - 12.0 * ((zk - 7.5) / 22.3) ** 0.9 + 3.4 * np.sin((zk - 7) * 0.65)
    wr = xc + 18.0 + 12.0 * ((zk - 7.5) / 22.3) ** 0.9 + 3.2 * np.cos((zk - 8) * 0.55)
    mush_pts = list(zip(wl, y_of_km(zk))) + list(zip(wr[::-1], y_of_km(zk[::-1])))
    mush_g = s.grad("mush_g", [(0, "#ecc2a0", 1), (1, "#d88e64", 1)])
    s.path(mush_pts, fill=mush_g, stroke="#854b2a", sw=0.48)

    # Prismatic crystal texture inside mush (deterministic clean packing)
    rng = np.random.default_rng(602)
    for _ in range(260):
        zk_i = rng.uniform(8.2, 28.8)
        xl_i = float(np.interp(zk_i, zk, wl)) + 2.0
        xr_i = float(np.interp(zk_i, zk, wr)) - 2.0
        if xr_i <= xl_i:
            continue
        cx_i, cy_i = rng.uniform(xl_i, xr_i), y_of_km(zk_i)
        ang = rng.uniform(0, np.pi)
        lx, ly = rng.uniform(1.8, 3.0), rng.uniform(0.75, 1.25)
        ca, sa = math.cos(ang), math.sin(ang)
        pts_c = [(cx_i + dx * ca - dy * sa, cy_i + dx * sa + dy * ca)
                 for dx, dy in [(-lx / 2, -ly / 2), (lx / 2, -ly / 2), (lx / 2, ly / 2), (-lx / 2, ly / 2)]]
        s.path(pts_c, fill="#f7e4cf", stroke="#9c623d", sw=0.16)

    # Anastomosing mafic recharge dykes
    s.path([(xc - 11, y_of_km(32.5)), (xc - 13, y_of_km(26)), (xc - 9, y_of_km(20)),
            (xc - 12, y_of_km(14)), (xc - 7, y_of_km(9.5)), (xc - 4, y_of_km(7.0))],
           stroke="#b5331e", sw=1.35, closed=False)
    s.path([(xc + 10, y_of_km(31.5)), (xc + 14, y_of_km(25)), (xc + 10, y_of_km(19)),
            (xc + 12, y_of_km(13)), (xc + 6, y_of_km(7.0))],
           stroke="#b5331e", sw=1.10, closed=False)

    # Segregated high-melt-fraction lenses inside mush
    melt_g = s.grad("melt_g", [(0, "#fce488", 1), (1, "#f2b644", 1)])
    for dx, km_c, rx, ry, sd in [(5, 22.8, 15.5, 2.7, 1), (-6, 17.5, 14.0, 2.6, 2), (5, 12.6, 13.0, 2.4, 3)]:
        s.path(blob_pts(xc + dx, y_of_km(km_c), rx, ry, 0.11, seed=sd), fill=melt_g, stroke="#a65214", sw=0.40)

    # Deep crustal hot zone (MASH) stacked basaltic sills
    for dx, km_c, rx, ry, sd in [(0, 34.0, 33, 2.6, 1), (-9, 32.0, 23, 2.2, 2),
                                 (10, 31.0, 22, 2.1, 3), (-2, 29.4, 24, 2.2, 4)]:
        s.path(blob_pts(xc + dx, y_of_km(km_c), rx, ry, 0.08, seed=sd), fill="#b83822", stroke="#6b1a0e", sw=0.38)

    # Shallow ephemeral melt cap + mingling enclaves + exsolved volatiles + conduit
    s.path([(xc - 1.3, y_of_km(3.2)), (xc + 1.3, y_of_km(3.2)), (xc + 1.0, Y0 - 8.7), (xc - 1.0, Y0 - 8.7)],
           fill="#e05d2c", stroke="#333333", sw=0.30)
    s.path([(xc + 1.1, y_of_km(1.6)), (xc + 7.0, Y0 - 0.5), (xc + 12.0, Y0 - 3.8)], stroke="#b5331e", sw=0.65, closed=False)
    s.path(blob_pts(xc, y_of_km(5.2), 18.5, 5.4, 0.09, seed=4), fill="#fae29e", stroke="#9e4d12", sw=0.45)
    for dx, km_e, rx, ry in [(-6, 6.6, 2.5, 1.0), (0, 6.8, 3.0, 1.1), (6.5, 6.4, 2.4, 1.0)]:
        s.path(blob_pts(xc + dx, y_of_km(km_e), rx, ry, 0.12), fill="#b83822", stroke="#6b1a0e", sw=0.25)
    for dx, km_v in [(-8, 4.1), (-4, 3.7), (0, 3.5), (4.5, 3.7), (8.5, 4.2), (-2, 4.5), (3, 4.5)]:
        s.raw(f'<circle cx="{xc + dx:.2f}" cy="{y_of_km(km_v):.2f}" r="1.05" fill="white" stroke="#7a3e0e" stroke-width="0.3"/>')

    # Frame & depth axis ticks (0-40 km)
    s.rect(X0, Y0 - 17.5, X1 - X0, Y1 - (Y0 - 17.5), fill="none", stroke="#222222", sw=0.45)
    for km in (0, 10, 20, 30, 40):
        yk = y_of_km(km)
        s.line(X0, yk, X0 + 2.2, yk, stroke="#222222", sw=0.35)
        s.text(X0 - 2.0, yk + 1.2, f"{km}", size=3.4, anchor="end")
    s.text(6.5, 0.5 * (Y0 + Y1), "Depth (km)", size=3.8, anchor="middle", rot=-90)

    # Clean title outside top frame & lateral annotations strictly outside the central magmatic column
    s.text(xc, 6.8, "Transcrustal magmatic system (Cashman, Sparks & Blundy style; not to scale)",
           size=3.45, cor="#333333", bold=True, anchor="middle")
    # Left labels
    s.callout(xc - 7, Y0 - 11.5, X0 + 36, Y0 - 11.5, "Degassing plume", anchor="end", size=3.15, cor="#444444")
    s.callout(xc - 20, y_of_km(5.2), X0 + 32, y_of_km(5.2), "Shallow\nmelt cap", anchor="end", size=3.2, cor="#8a400a")
    s.callout(xc - 24, y_of_km(12.2), X0 + 34, y_of_km(11.0), "Crystal mush\n(50\u201385% xtals)", anchor="end", size=3.15, cor="#7a4020")
    s.callout(xc - 15, y_of_km(21.5), X0 + 32, y_of_km(21.5), "Mafic recharge\ndyke", anchor="end", size=3.15, cor="#a32e1c")
    s.callout(xc - 33, y_of_km(31.8), X0 + 34, y_of_km(31.8), "Deep hot zone\n(basaltic sills)", anchor="end", size=3.15, cor="#8c2414")
    s.text(X0 + 4, y_of_km(38.0), "Mantle basalt", size=3.15, cor="#5a3c2c")

    # Right labels
    s.callout(xc + 11, y_of_km(3.9), X1 - 36, y_of_km(3.4), "Exsolved\nvolatiles", anchor="start", size=3.15, cor="#333333")
    s.callout(xc + 10, y_of_km(6.6), X1 - 34, y_of_km(8.6), "Mafic mingling\n(enclaves)", anchor="start", size=3.15, cor="#a32e1c")
    s.text(X1 - 3.5, y_of_km(13.2), "BDT", size=3.15, cor="#555555", anchor="end", ital=True)
    s.callout(xc + 14, y_of_km(17.5), X1 - 38, y_of_km(17.5), "Segregated\nmelt lenses", anchor="start", size=3.15, cor="#994e0c")
    s.callout(xc + 28, y_of_km(24.5), X1 - 36, y_of_km(24.8), "Compaction &\nAFC", anchor="start", size=3.15, cor="#444444")
    s.text(X1 - 3.5, y_of_km(33.4), "Moho", size=3.3, cor="#222222", anchor="end", bold=True)
    s.text(X1 - 3.5, y_of_km(38.0), "Lithospheric mantle", size=3.15, cor="#3a4538", anchor="end")

    # Bottom clean symbol legend strip
    ly = 140.0
    for x0_l, fl, st, lab in [
        (26, "#e5b08a", "#854b2a", "Crystal mush"),
        (72, "#f6ca5e", "#a65214", "Segregated melt lens"),
        (132, "#b83822", "#6b1a0e", "Basaltic sill / dyke"),
    ]:
        s.rect(x0_l, ly, 7.5, 4.4, fill=fl, stroke=st, sw=0.35)
        s.text(x0_l + 9.5, ly + 3.4, lab, size=3.15)
    s.raw(f'<circle cx="184.0" cy="{ly + 2.2:.2f}" r="1.4" fill="white" stroke="#7a3e0e" stroke-width="0.35"/>')
    s.text(187.5, ly + 3.4, "Volatiles", size=3.15)
    s.save(OUT / "fig03_igneous_model_2d")


def fig_3d() -> None:
    """3D Volcanic Arc & Transcrustal Magmatic Block Model with Plagioclase Zoning Inset."""
    W, H = 290.0, 174.0
    s = SVG(W, H)
    b = Block3D(ox=84.0, oy=78.0, kx=0.72, ks=0.26, kz=0.60, kd=0.72, kdy=0.40)
    L, DM, Z_MOHO, Z_BOT = 170.0, 74.0, -56.0, -72.0
    LN = "#333333"

    # ---- 1. Top topographic surface + stratovolcano cone ----
    s.path([b.P(0, 0, 0), b.P(L, 0, 0), b.P(L, DM, 0), b.P(0, DM, 0)],
           fill="#ddd6c8", stroke=LN, sw=0.35)
    # Subtle relief contours & parasitic cone
    vx, vd = 86.0, 38.0
    # Stratovolcano cone (lit left flank, shaded right flank, summit crater)
    p_pk_l = b.P(vx - 3.5, vd, 29.0)
    p_pk_r = b.P(vx + 3.5, vd, 29.0)
    p_base = [b.P(vx + 34 * math.cos(t), vd + 24 * math.sin(t), 0.0) for t in np.linspace(0, 2 * np.pi, 40)]
    s.path(p_base, fill="#c4bbb0", stroke="#777068", sw=0.25)
    # Lit western flank + shaded eastern flank
    fl_l = [b.P(vx - 34, vd, 0), b.P(vx - 24, vd - 17, 0), b.P(vx, vd - 24, 0), p_pk_r, p_pk_l, b.P(vx - 24, vd + 17, 0)]
    fl_r = [b.P(vx, vd - 24, 0), b.P(vx + 24, vd - 17, 0), b.P(vx + 34, vd, 0), b.P(vx + 24, vd + 17, 0), b.P(vx, vd + 24, 0), p_pk_r]
    s.path(fl_l, fill="#b7aea2", stroke="#4d4842", sw=0.30)
    s.path(fl_r, fill="#8b8278", stroke="#4d4842", sw=0.30)
    # Lava flow lobe down front flank
    s.path([b.P(vx + 1, vd - 2, 26), b.P(vx + 14, vd - 12, 10), b.P(vx + 24, vd - 19, 1),
            b.P(vx + 18, vd - 22, 1), b.P(vx + 9, vd - 14, 10), b.P(vx - 1, vd - 3, 26)],
           fill="#b83822", stroke="#6b1a0e", sw=0.25)
    # Summit crater + degassing plume
    s.path([b.P(vx + 4.0 * math.cos(t), vd + 2.8 * math.sin(t), 29.0) for t in np.linspace(0, 2 * np.pi, 24)],
           fill="#5c2a1d", stroke="#222222", sw=0.28)
    Xcr, Ycr = b.P(vx, vd, 30.0)
    s.path(blob_pts(Xcr + 6, Ycr - 8, 8.0, 2.8, 0.16, seed=1), fill="#e3e6eb", stroke="#99a0aa", sw=0.25)
    s.path(blob_pts(Xcr + 18, Ycr - 13, 12.0, 3.2, 0.16, seed=3), fill="#eceef2", stroke="#a4aab2", sw=0.22)

    # ---- 2. Front crustal face (d = 0) and right crustal face (x = L) ----
    # Front face: upper crust (0..-24), lower crust (-24..Z_MOHO), lithospheric mantle (Z_MOHO..Z_BOT)
    s.path([b.P(0, 0, 0), b.P(L, 0, 0), b.P(L, 0, -24), b.P(0, 0, -24)], fill="#e6e1d8", stroke=LN, sw=0.32)
    s.path([b.P(0, 0, -24), b.P(L, 0, -24), b.P(L, 0, Z_MOHO), b.P(0, 0, Z_MOHO)], fill="#ecc9b2", stroke=LN, sw=0.32)
    s.path([b.P(0, 0, Z_MOHO), b.P(L, 0, Z_MOHO), b.P(L, 0, Z_BOT), b.P(0, 0, Z_BOT)], fill="#bac6b6", stroke=LN, sw=0.35)
    # Right face (darker shade for 3D depth cue)
    s.path([b.P(L, 0, 0), b.P(L, DM, 0), b.P(L, DM, -24), b.P(L, 0, -24)], fill="#d4cec4", stroke=LN, sw=0.32)
    s.path([b.P(L, 0, -24), b.P(L, DM, -24), b.P(L, DM, Z_MOHO), b.P(L, 0, Z_MOHO)], fill="#ddb59c", stroke=LN, sw=0.32)
    s.path([b.P(L, 0, Z_MOHO), b.P(L, DM, Z_MOHO), b.P(L, DM, Z_BOT), b.P(L, 0, Z_BOT)], fill="#a5b2a0", stroke=LN, sw=0.35)

    # BDT dashed horizon on both faces
    s.line(*b.P(0, 0, -24), *b.P(L, 0, -24), stroke="#666666", sw=0.35, dash="1.8 1.2")
    s.line(*b.P(L, 0, -24), *b.P(L, DM, -24), stroke="#666666", sw=0.35, dash="1.8 1.2")

    # ---- 3. Transcrustal Magmatic Plumbing Cut on Front Face (projected cleanly at d = 0) ----
    # Crystal mush column on front cut
    zf = np.linspace(-13, -52, 50)
    xf_l = vx - 16 - 14 * ((-zf - 13) / 39) + 2.5 * np.sin(zf * 0.4)
    xf_r = vx + 16 + 14 * ((-zf - 13) / 39) + 2.5 * np.cos(zf * 0.35)
    s.path(b.pts(xf_l, 0, zf) + b.pts(xf_r[::-1], 0, zf[::-1]), fill="#e2a57d", stroke="#854b2a", sw=0.40)
    # Recharge dykes on front cut
    s.path(b.pts([vx - 8, vx - 11, vx - 6, vx - 3], 0, [-54, -38, -22, -12]), stroke="#b83822", sw=1.05, closed=False)
    s.path(b.pts([vx + 9, vx + 12, vx + 7, vx + 4], 0, [-54, -36, -20, -12]), stroke="#b83822", sw=0.90, closed=False)
    # Melt lenses inside mush
    for dx_l, zl, rx_l, rz_l in [(4, -38, 12, 2.5), (-5, -27, 11, 2.4)]:
        th = np.linspace(0, 2 * np.pi, 36)
        s.path(b.pts(vx + dx_l + rx_l * np.cos(th), 0, zl + rz_l * np.sin(th)),
               fill="#f7ca5e", stroke="#a65214", sw=0.35)
    # Stacked basaltic sills along Moho
    for dx_s, zs_c, rx_s, rz_s in [(0, -55, 28, 2.6), (-8, -51.5, 20, 2.2), (10, -50.5, 19, 2.1)]:
        th = np.linspace(0, 2 * np.pi, 36)
        s.path(b.pts(vx + dx_s + rx_s * np.cos(th), 0, zs_c + rz_s * np.sin(th)),
               fill="#b83822", stroke="#6b1a0e", sw=0.32)
    # Shallow melt cap on front cut + dashed conduit linking to summit
    th = np.linspace(0, 2 * np.pi, 40)
    s.path(b.pts(vx + 15 * np.cos(th), 0, -10 + 4.6 * np.sin(th)), fill="#fae29e", stroke="#9e4d12", sw=0.40)
    s.line(*b.P(vx, 0, -5.4), *b.P(vx, vd, 28.5), stroke="#b83822", sw=0.85, dash="1.8 1.2")
    # Mantle ascent arrows on front mantle slab
    m_up = s.marker("#a32e1c", "m3u", 0.95)
    for dx in (-16, 0, 16):
        s.line(*b.P(vx + dx, 0, -69), *b.P(vx + dx, 0, -58.5), stroke="#a32e1c", sw=0.75, m_end=m_up)

    # Labels on right side of block
    s.text(*b.P(L + 4, DM, -12), "Upper crust", size=3.05)
    s.text(*b.P(L + 4, DM, -24), "BDT", size=3.0, cor="#555555", ital=True)
    s.text(*b.P(L + 4, DM, -40), "Lower crust", size=3.05)
    s.text(*b.P(L + 4, DM, Z_MOHO), "Moho", size=3.15, bold=True)
    s.text(*b.P(L + 4, DM, -65), "Mantle", size=3.05)

    # Numbered badges + left legend
    nums = [
        (*b.P(vx - 12, vd, 22), 1, "#1a1a1a"),
        (*b.P(vx - 19, 0, -10), 2, "#1a1a1a"),
        (*b.P(vx + 22, 0, -27), 3, "#1a1a1a"),
        (*b.P(vx - 25, 0, -39), 4, "#1a1a1a"),
        (*b.P(vx + 31, 0, -53), 5, "#1a1a1a"),
        (*b.P(vx - 26, 0, -64), 6, "#6f6f6f"),
    ]
    for X, Y, n, c in nums:
        s.badge(X, Y, n, fill=c, r=2.0)

    lx, ly = 3.5, 9.0
    s.text(lx, ly, "Volcanic arc 3D synthesis", size=3.8, bold=True)
    ly += 6.0
    for n, txt, c in [
        (1, "Stratovolcano & lava lobe", "#1a1a1a"),
        (2, "Ephemeral shallow melt cap", "#1a1a1a"),
        (3, "Segregated melt lenses", "#1a1a1a"),
        (4, "Transcrustal crystal mush", "#1a1a1a"),
        (5, "Deep basaltic sills (MASH)", "#1a1a1a"),
        (6, "Mantle basalt supply", "#6f6f6f"),
    ]:
        s.badge(lx + 2.4, ly - 0.9, n, fill=c, r=1.85)
        s.text(lx + 5.6, ly, txt, size=3.15)
        ly += 5.0

    # ---- 4. Inset Zoom: Plagioclase Crystal Zoning Texture (bottom-left) ----
    ex, ey, ew, eh = 3.5, 108.0, 74.0, 58.0
    s.rect(ex, ey, ew, eh, fill="white", stroke="#333333", sw=0.35)
    s.text(ex + 2.5, ey + 5.0, "Inset: plagioclase recharge rim", size=3.05, bold=True)
    cx_p, cy_p = ex + 37.0, ey + 31.5
    # Concentric faceted crystal zones (oscillatory core -> sieve zone -> An-rich rim)
    def hex_pts(rx, ry):
        return [(cx_p + rx * math.cos(t), cy_p + ry * math.sin(t))
                for t in np.linspace(0, 2 * np.pi, 7, endpoint=False)]
    s.path(hex_pts(26, 15.5), fill="#d96b38", stroke="#444444", sw=0.40)     # High-An recharge rim
    s.path(hex_pts(19.5, 11.5), fill="#f5d9c6", stroke="#7a3e20", sw=0.30, dash="0.9 0.6")  # Sieve zone
    s.path(hex_pts(13.0, 7.6), fill="#7da9cc", stroke="#2c4f6b", sw=0.32)    # Oscillatory core
    s.path(hex_pts(7.5, 4.4), fill="#b2cde0", stroke="#2c4f6b", sw=0.22)
    # Tiny melt inclusions inside sieve ring
    for t in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        s.raw(f'<circle cx="{cx_p + 16.2 * math.cos(t):.2f}" cy="{cy_p + 9.5 * math.sin(t):.2f}" r="0.6" fill="#6b1a0e"/>')
    s.text(cx_p, cy_p + 1.0, "Core", size=2.65, anchor="middle", bold=True)
    s.text(ex + 3.0, ey + eh - 4.0, "Core (An52) \u2192 sieve \u2192 rim (An71)", size=2.7, cor="#333333")
    s.line(ex + ew, ey + 6, *b.P(vx - 15, 0, -10), stroke="#555555", sw=0.25, dash="0.8 0.7")

    s.text(W - 2.0, H - 1.5, "Conceptual 3D magmatic block (not to scale).", size=2.8, cor=MUTED, ital=True, anchor="end")
    s.save(OUT / "fig03_igneous_block_3d")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("2d", "all"):
        fig_2d()
    if target in ("3d", "all"):
        fig_3d()
