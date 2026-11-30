"""Reusable vector 2D & 3D scientific schematic engine in pure SVG (mm print units).

Part of `earthsci-figures` (MIT License).
Inspired by publication-grade Nature / Nature Communications / Nature Geoscience
conceptual models (Smith et al. 2019; Cashman et al. 2017) and CorelDRAW/Illustrator
3D geological block diagrams.

Outputs editable vector `.svg` (Arial/Helvetica text, native `<linearGradient>` and
USGS `<pattern>` fills) plus high-resolution `.png` previews via R::magick (or CairoSVG).
"""
from __future__ import annotations

import glob
import math
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import numpy as np
from scipy.interpolate import PchipInterpolator

FONT = "Arial, Helvetica, sans-serif"
FONT_MATH = "'Cambria Math', 'Segoe UI Symbol', Arial, sans-serif"

# Harmonised publication palette (Okabe-Ito + Earth-science muted tones)
TXT = "#1a1a1a"
MUTED = "#666666"
RED = "#b8323f"
VERM = "#d55e00"
BLUE = "#0072b2"
INDIGO = "#3c4f9e"
GREEN = "#009e73"
FOREST = "#2e7d4f"
GOLD = "#b0820a"


def find_rscript() -> str | None:
    """Locate Rscript across PATH and standard Windows/macOS/Linux locations."""
    found = shutil.which("Rscript")
    if found:
        return found
    for pattern in (
        r"C:\Program Files\R\R-*\bin\x64\Rscript.exe",
        r"C:\Program Files\R\R-*\bin\Rscript.exe",
        "/usr/local/bin/Rscript",
        "/opt/homebrew/bin/Rscript",
    ):
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[-1]
    return None


def pchip(xs, ys) -> PchipInterpolator:
    return PchipInterpolator(np.asarray(xs, dtype=float), np.asarray(ys, dtype=float))


class Block3D:
    """Oblique 3D projection helper mapping (x, d, z) -> 2D SVG (X, Y) in mm.

    Conventions:
      - x runs down-right along the main cross-section / flow direction
      - d runs up-right into block depth (width)
      - z runs vertically upward (elevation / stratigraphy; SVG Y decreases upward)
    """

    def __init__(self, ox: float, oy: float, kx: float = 0.80, ks: float = 0.25,
                 kz: float = 0.52, kd: float = 0.80, kdy: float = 0.45):
        self.ox, self.oy = ox, oy
        self.kx, self.ks, self.kz = kx, ks, kz
        self.kd, self.kdy = kd, kdy
        self.ang_x = math.degrees(math.atan2(ks, kx))
        self.ang_d = math.degrees(math.atan2(-kdy, kd))

    def P(self, x: float, d: float, z: float) -> tuple[float, float]:
        return (
            self.ox + self.kx * x + self.kd * d,
            self.oy + self.ks * x - self.kz * z - self.kdy * d,
        )

    def pts(self, xs, ds, zs) -> list[tuple[float, float]]:
        return [self.P(float(a), float(b), float(c)) for a, b, c in np.broadcast(xs, ds, zs)]


class SVG:
    """Pure vector SVG canvas in print millimetres with gradients, USGS patterns & callouts."""

    def __init__(self, w: float, h: float, bg: str = "white"):
        self.w, self.h, self.bg = float(w), float(h), bg
        self.el: list[str] = []
        self.defs: list[str] = []
        self._marks: set[str] = set()
        self._pats: set[str] = set()

    def add(self, s: str) -> None:
        self.el.append(s)

    def raw(self, s: str) -> None:
        self.el.append(s)

    def def_raw(self, s: str) -> None:
        self.defs.append(s)

    def marker(self, cor: str, nome: str | None = None, tam: float = 1.0) -> str:
        nome = nome or "m_" + cor.strip("#") + "_" + str(tam).replace(".", "p")
        if nome not in self._marks:
            self._marks.add(nome)
            self.defs.append(
                f'<marker id="{nome}" viewBox="0 0 10 10" refX="7" refY="5" markerUnits="userSpaceOnUse" '
                f'markerWidth="{2.6 * tam:.2f}" markerHeight="{2.6 * tam:.2f}" orient="auto-start-reverse">'
                f'<path d="M0,0.8 L10,5 L0,9.2 L2.6,5 z" fill="{cor}"/></marker>'
            )
        return nome

    def grad(self, gid: str, stops: list[tuple[float, str, float]],
             x1: float = 0, y1: float = 0, x2: float = 0, y2: float = 1) -> str:
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
        return f"url(#{gid})"

    def add_usgs_patterns(self) -> None:
        """Register native SVG `<pattern>` definitions for geological lithologies."""
        if "usgs_loaded" in self._pats:
            return
        self._pats.add("usgs_loaded")
        # 1. Sandstone fine stipple (USGS 607)
        self.defs.append(
            '<pattern id="pat_sand" width="3.2" height="3.2" patternUnits="userSpaceOnUse">'
            '<rect width="3.2" height="3.2" fill="#f5de93"/>'
            '<circle cx="0.7" cy="0.8" r="0.24" fill="#6e5a2b"/>'
            '<circle cx="2.3" cy="1.1" r="0.22" fill="#6e5a2b"/>'
            '<circle cx="1.5" cy="2.3" r="0.25" fill="#6e5a2b"/>'
            '<circle cx="2.8" cy="2.7" r="0.20" fill="#6e5a2b"/>'
            '</pattern>'
        )
        # 2. Conglomerate / glutenite (USGS 601)
        self.defs.append(
            '<pattern id="pat_congl" width="5.6" height="4.4" patternUnits="userSpaceOnUse">'
            '<rect width="5.6" height="4.4" fill="#ecc465"/>'
            '<ellipse cx="1.4" cy="1.3" rx="0.95" ry="0.62" transform="rotate(-14 1.4 1.3)" '
            'fill="#f6ebd0" stroke="#5c4824" stroke-width="0.22"/>'
            '<ellipse cx="4.1" cy="1.4" rx="0.78" ry="0.52" transform="rotate(12 4.1 1.4)" '
            'fill="#e4d2aa" stroke="#5c4824" stroke-width="0.22"/>'
            '<ellipse cx="2.7" cy="3.2" rx="1.05" ry="0.65" transform="rotate(-8 2.7 3.2)" '
            'fill="#f6ebd0" stroke="#5c4824" stroke-width="0.22"/>'
            '<circle cx="0.6" cy="3.3" r="0.20" fill="#5c4824"/>'
            '<circle cx="4.9" cy="3.4" r="0.22" fill="#5c4824"/>'
            '</pattern>'
        )
        # 3. Shale / mudstone dashes (USGS 620)
        self.defs.append(
            '<pattern id="pat_shale" width="5.0" height="2.6" patternUnits="userSpaceOnUse">'
            '<rect width="5.0" height="2.6" fill="#cfd8df"/>'
            '<line x1="0.4" y1="0.7" x2="2.4" y2="0.7" stroke="#55616d" stroke-width="0.22"/>'
            '<line x1="2.8" y1="2.0" x2="4.7" y2="2.0" stroke="#55616d" stroke-width="0.22"/>'
            '</pattern>'
        )
        # 4. Limestone brickwork (USGS 627)
        self.defs.append(
            '<pattern id="pat_lime" width="6.0" height="3.6" patternUnits="userSpaceOnUse">'
            '<rect width="6.0" height="3.6" fill="#cfe0ec"/>'
            '<line x1="0" y1="1.8" x2="6.0" y2="1.8" stroke="#4c6478" stroke-width="0.22"/>'
            '<line x1="0" y1="3.6" x2="6.0" y2="3.6" stroke="#4c6478" stroke-width="0.22"/>'
            '<line x1="1.5" y1="0" x2="1.5" y2="1.8" stroke="#4c6478" stroke-width="0.22"/>'
            '<line x1="4.5" y1="1.8" x2="4.5" y2="3.6" stroke="#4c6478" stroke-width="0.22"/>'
            '</pattern>'
        )
        # 5. Crystalline basement / igneous bedrock (chevrons / crosses)
        self.defs.append(
            '<pattern id="pat_base" width="5.0" height="4.6" patternUnits="userSpaceOnUse">'
            '<rect width="5.0" height="4.6" fill="#dcdad4"/>'
            '<path d="M1.1,1.6 L1.6,0.9 L2.1,1.6" fill="none" stroke="#66625a" stroke-width="0.22"/>'
            '<path d="M3.5,3.8 L4.0,3.1 L4.5,3.8" fill="none" stroke="#66625a" stroke-width="0.22"/>'
            '</pattern>'
        )
        # 6. Aquitard clay (blue-grey fine dashes)
        self.defs.append(
            '<pattern id="pat_aquitard" width="4.8" height="2.4" patternUnits="userSpaceOnUse">'
            '<rect width="4.8" height="2.4" fill="#9eaab6"/>'
            '<line x1="0.3" y1="0.6" x2="2.2" y2="0.6" stroke="#44505c" stroke-width="0.22"/>'
            '<line x1="2.5" y1="1.8" x2="4.4" y2="1.8" stroke="#44505c" stroke-width="0.22"/>'
            '</pattern>'
        )
        # 7. Aquifer sand/gravel saturated (soft blue-sand stipple)
        self.defs.append(
            '<pattern id="pat_aquifer" width="3.6" height="3.6" patternUnits="userSpaceOnUse">'
            '<rect width="3.6" height="3.6" fill="#b9d7ee"/>'
            '<circle cx="0.8" cy="0.9" r="0.22" fill="#3a6b94"/>'
            '<circle cx="2.5" cy="1.3" r="0.20" fill="#3a6b94"/>'
            '<circle cx="1.6" cy="2.6" r="0.24" fill="#3a6b94"/>'
            '<circle cx="3.1" cy="3.0" r="0.18" fill="#3a6b94"/>'
            '</pattern>'
        )

    def path(self, pts, fill: str = "none", stroke: str = "none", sw: float = 0.3,
             closed: bool = True, op: float = 1.0, dash: str | None = None,
             cap: str = "round", join: str = "round", m_end: str | None = None,
             m_start: str | None = None, fop: float | None = None) -> None:
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if closed else "")
        a = [
            f'd="{d}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw}"',
            f'stroke-linecap="{cap}"', f'stroke-linejoin="{join}"',
        ]
        if op != 1.0:
            a.append(f'opacity="{op}"')
        if fop is not None:
            a.append(f'fill-opacity="{fop}"')
        if dash:
            a.append(f'stroke-dasharray="{dash}"')
        if m_end:
            a.append(f'marker-end="url(#{m_end})"')
        if m_start:
            a.append(f'marker-start="url(#{m_start})"')
        self.add("<path " + " ".join(a) + "/>")

    def line(self, x1: float, y1: float, x2: float, y2: float, stroke: str = TXT,
             sw: float = 0.25, dash: str | None = None, m_end: str | None = None,
             m_start: str | None = None, op: float = 1.0) -> None:
        self.path([(x1, y1), (x2, y2)], stroke=stroke, sw=sw, closed=False,
                  dash=dash, m_end=m_end, m_start=m_start, op=op)

    def rect(self, x: float, y: float, w: float, h: float, fill: str = "none",
             stroke: str = "none", sw: float = 0.3, rx: float = 0.0, fop: float | None = None) -> None:
        extra = f' rx="{rx:.2f}"' if rx > 0 else ""
        if fop is not None:
            extra += f' fill-opacity="{fop}"'
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def text(self, x: float, y: float, s: str, size: float = 3.8, anchor: str = "start",
             cor: str = TXT, ital: bool = False, bold: bool = False, rot: float = 0.0,
             fam: str = FONT, lh: float = 1.15, halo: bool = False) -> None:
        linhas = s.split("\n")
        st = (' font-style="italic"' if ital else "") + (' font-weight="bold"' if bold else "")
        tr = f' transform="rotate({rot:.2f} {x:.2f} {y:.2f})"' if abs(rot) > 1e-4 else ""
        hal = (f' stroke="white" stroke-width="{size * 0.30:.2f}" stroke-linejoin="round" paint-order="stroke"'
               if halo else "")
        tsp = "".join(f'<tspan x="{x:.2f}" dy="{0 if i == 0 else size * lh:.2f}">{xml_escape(l)}</tspan>'
                      for i, l in enumerate(linhas))
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-size="{size:.2f}" fill="{cor}" '
                 f'text-anchor="{anchor}"{st}{tr}{hal}>{tsp}</text>')

    def callout(self, x: float, y: float, tx: float, ty: float, txt: str, anchor: str = "start",
                cor: str = TXT, size: float = 3.4, ital: bool = False, bold: bool = False,
                lcor: str = "#333333", dot: bool = False, halo: bool = False) -> None:
        n_lines = txt.count("\n") + 1
        if anchor == "middle":
            if ty < y:
                # Text sits above target: terminate leader cleanly below last line of text
                ly_end = ty + (n_lines - 1) * size * 1.15 + size * 0.85
            else:
                # Text sits below target: terminate leader cleanly above first line of text
                ly_end = ty - size * 0.95
            self.line(x, y, tx, ly_end, stroke=lcor, sw=0.22)
        else:
            self.line(x, y, tx, ty, stroke=lcor, sw=0.22)
        if dot:
            self.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.65" fill="{lcor}"/>')
        dx = 0.9 if anchor == "start" else (-0.9 if anchor == "end" else 0.0)
        self.text(tx + dx, ty + size * 0.32, txt, size=size, anchor=anchor, cor=cor,
                  ital=ital, bold=bold, halo=halo)

    def badge(self, x: float, y: float, n: int | str, fill: str = "#1a1a1a", r: float = 2.05) -> None:
        self.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}"/>')
        self.raw(f'<text x="{x:.2f}" y="{y + r * 0.44:.2f}" font-family="{FONT}" '
                 f'font-size="{r * 1.32:.2f}" font-weight="bold" fill="white" text-anchor="middle">{n}</text>')

    def zone_bar(self, y0: float, y1: float, zones: list[tuple[float, float, str, str, str]],
                 w: float | None = None, size: float = 3.4) -> None:
        w = w or self.w
        for x0, x1, name, bg, fg in zones:
            self.rect(x0, y0, x1 - x0, y1 - y0, fill=bg)
            nlin = name.count("\n")
            fz = size * (0.82 if (x1 - x0) < 24 else 1.0)
            self.text((x0 + x1) / 2, (y0 + y1) / 2 + fz * 0.34 - nlin * fz * 0.52, name,
                      size=fz, anchor="middle", cor=fg, ital=True, lh=1.05)
        for _, x1, _, _, _ in zones[:-1]:
            self.line(x1, y0, x1, y1, stroke="#333333", sw=0.24, dash="1.0 0.8")
        self.rect(0.15, y0, w - 0.30, y1 - y0, fill="none", stroke="#333333", sw=0.30)

    def compass_3d(self, cx: float, cy: float, s: float = 7.5) -> None:
        """Perspective 3D compass cross (N-S / E-W) styled after geological block diagrams."""
        m = self.marker("#444444", "mcomp", 0.85)
        # NW-SE (N-S axis tilted) and SW-NE (W-E axis tilted)
        self.line(cx - s * 0.9, cy - s * 0.55, cx + s * 0.9, cy + s * 0.55, stroke="#444444", sw=0.55, m_start=m, m_end=m)
        self.line(cx - s * 0.85, cy + s * 0.45, cx + s * 0.85, cy - s * 0.45, stroke="#444444", sw=0.55, m_start=m, m_end=m)
        self.text(cx - s * 1.15, cy - s * 0.55, "N", size=3.3, bold=True, anchor="end")
        self.text(cx + s * 1.15, cy + s * 0.78, "S", size=3.1, anchor="start")
        self.text(cx + s * 1.10, cy - s * 0.42, "E", size=3.1, anchor="start")
        self.text(cx - s * 1.10, cy + s * 0.68, "W", size=3.1, anchor="end")

    def satellite(self, x: float, y: float, k: float = 1.0) -> None:
        self.rect(x - 1.6 * k, y - 1.9 * k, 3.2 * k, 3.8 * k, fill="#3a3a3a")
        for sg in (-1, 1):
            x0 = x + sg * 2.1 * k
            self.rect(min(x0, x0 + sg * 5.6 * k), y - 1.1 * k, 5.6 * k, 2.2 * k,
                      fill="#3f6fb0", stroke="#24364f", sw=0.2)
            for j in range(1, 4):
                xx = x0 + sg * 1.4 * j * k
                self.line(xx, y - 1.1 * k, xx, y + 1.1 * k, stroke="#24364f", sw=0.12)

    def save(self, out_stem: str | Path, preview_dpi: int = 300, write_600dpi: bool = False) -> tuple[Path, Path]:
        """Write editable `.svg` and rasterised `_preview.png` (and optional `_600dpi.png`)."""
        out_stem = Path(out_stem)
        out_stem.parent.mkdir(parents=True, exist_ok=True)
        svg_path = out_stem.with_suffix(".svg")
        svg_path.write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<defs>{"".join(self.defs)}</defs>\n'
            f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>\n'
            + "\n".join(self.el)
            + "\n</svg>\n",
            encoding="utf-8",
        )
        prev_path = out_stem.parent / f"{out_stem.name}_preview.png"
        rscript = find_rscript()
        if rscript is None:
            raise RuntimeError("Rscript not found; install R with 'magick' or rasterise SVG externally.")
        r_code = (
            f'library(magick); '
            f'img <- image_read("{svg_path.as_posix()}", density = {preview_dpi}); '
            f'img <- image_background(image_convert(img, format = "png"), "white"); '
            f'image_write(img, "{prev_path.as_posix()}", format = "png", density = {preview_dpi})'
        )
        subprocess.run([rscript, "-e", r_code], check=True, capture_output=True)
        if write_600dpi:
            hi_path = out_stem.parent / f"{out_stem.name}_600dpi.png"
            r_hi = (
                f'library(magick); '
                f'img <- image_read("{svg_path.as_posix()}", density = 600); '
                f'img <- image_background(image_convert(img, format = "png"), "white"); '
                f'image_write(img, "{hi_path.as_posix()}", format = "png", density = 600)'
            )
            subprocess.run([rscript, "-e", r_hi], check=True, capture_output=True)
        print(f"Exported SVG + PNG: {out_stem.name} (.svg, _preview.png)")
        return svg_path, prev_path
