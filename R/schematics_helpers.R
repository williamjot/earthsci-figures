# ==============================================================================
# schematics_helpers.R — Vector 2D & 3D Conceptual Diagram Primitives in ggplot2
# Part of natsci-figures-r (MIT License)
# ==============================================================================

# Styled compartment / node box for pathways, energy diagrams, and experimental schematics
box_node <- function(xmin, xmax, ymin, ymax, label = NULL, fill = "#F2F5F8",
                     colour = "grey25", lw = 0.45, text_size = 2.35, text_colour = "black",
                     fontface = "plain") {
  out <- list(
    annotate("rect", xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax,
             fill = fill, colour = colour, linewidth = lw)
  )
  if (!is.null(label)) {
    out <- c(out, list(
      annotate("text", x = 0.5 * (xmin + xmax), y = 0.5 * (ymin + ymax),
               label = label, size = text_size, family = FONT,
               colour = text_colour, fontface = fontface, lineheight = 0.92)
    ))
  }
  out
}

# Process arrow (straight or curved) with consistent scientific arrowhead
proc_arrow <- function(x, y, xend, yend, colour = "#0072B2", lw = 0.65,
                       curv = 0, len_mm = 1.6, type = "closed", linetype = "solid") {
  if (abs(curv) < 1e-6) {
    annotate("segment", x = x, y = y, xend = xend, yend = yend,
             colour = colour, linewidth = lw, linetype = linetype,
             arrow = arrow(length = unit(len_mm, "mm"), type = type, angle = 22))
  } else {
    annotate("curve", x = x, y = y, xend = xend, yend = yend, curvature = curv,
             colour = colour, linewidth = lw, linetype = linetype,
             arrow = arrow(length = unit(len_mm, "mm"), type = type, angle = 22))
  }
}

# Double-headed dimension / gap bracket (e.g., activation energy, band gap, thickness)
dim_bracket <- function(x, y0, y1, label = NULL, label_dx = 1.5, hjust = 0,
                        colour = "grey30", lw = 0.45, text_size = 2.3) {
  out <- list(
    annotate("segment", x = x, xend = x, y = y0, yend = y1, colour = colour, linewidth = lw,
             arrow = arrow(ends = "both", length = unit(1.2, "mm"), type = "closed", angle = 22))
  )
  if (!is.null(label)) {
    out <- c(out, list(
      annotate("text", x = x + label_dx, y = 0.5 * (y0 + y1), label = label,
               hjust = hjust, size = text_size, family = FONT, colour = colour, lineheight = 0.92)
    ))
  }
  out
}

# Oblique 3D projection helper: maps (x, y_depth, z_elev) -> 2D screen (u, v)
proj_oblique <- function(x, y_depth, z_elev, sx = 0.42, sy = 0.28) {
  tibble(u = x + sx * y_depth, v = z_elev + sy * y_depth)
}

# ==============================================================================
# Geological & Petrological Vector Primitives (USGS/FGDC & Cashman/Sparks style)
# ==============================================================================

# Smooth organic closed polygon (melt lenses, mush bodies, sills, enclaves)
blob_poly <- function(cx, cy, rx, ry, wob = 0.12, harmonics = c(2, 3, 5),
                      phase = c(0.4, 1.7, 2.9), n = 120, id = "blob") {
  th <- seq(0, 2 * pi, length.out = n)
  mod <- 1
  for (i in seq_along(harmonics)) {
    mod <- mod + (wob / i) * sin(harmonics[i] * th + phase[i])
  }
  tibble(x = cx + rx * mod * cos(th), y = cy + ry * mod * sin(th), id = id)
}

# Pure-R ray-casting point-in-polygon helper (no external dependencies)
point_in_poly <- function(px, py, vx, vy) {
  n <- length(vx)
  inside <- logical(length(px))
  j <- n
  for (i in seq_len(n)) {
    cond <- ((vy[i] > py) != (vy[j] > py)) &
      (px < (vx[j] - vx[i]) * (py - vy[i]) / ((vy[j] - vy[i]) + 1e-12) + vx[i])
    inside[cond] <- !inside[cond]
    j <- i
  }
  inside
}

# Generate rotated prismatic crystal polygons strictly inside a mush polygon
crystal_mush_df <- function(poly_df, n_cryst = 160, lx = 1.4, ly = 0.55, seed = 42, margin = 0.0) {
  set.seed(seed)
  xr <- range(poly_df$x); yr <- range(poly_df$y)
  cx_cand <- runif(n_cryst * 4, xr[1] + margin, xr[2] - margin)
  cy_cand <- runif(n_cryst * 4, yr[1] + margin, yr[2] - margin)
  ok <- point_in_poly(cx_cand, cy_cand, poly_df$x, poly_df$y)
  idx <- which(ok)
  if (length(idx) > n_cryst) idx <- idx[seq_len(n_cryst)]
  if (!length(idx)) return(tibble(x = numeric(), y = numeric(), cid = character()))

  out <- vector("list", length(idx))
  for (k in seq_along(idx)) {
    cx <- cx_cand[idx[k]]; cy <- cy_cand[idx[k]]
    ang <- runif(1, 0, pi)
    sc <- runif(1, 0.7, 1.35)
    hx <- 0.5 * lx * sc; hy <- 0.5 * ly * sc
    rx <- c(-hx, hx, hx, -hx); ry <- c(-hy, -hy, hy, hy)
    px <- cx + rx * cos(ang) - ry * sin(ang)
    py <- cy + rx * sin(ang) + ry * cos(ang)
    out[[k]] <- tibble(x = px, y = py, cid = paste0("c", seed, "_", k))
  }
  bind_rows(out)
}

# Stratigraphic bed polygon supporting grading (w_bot -> w_top) and wavy scoured base
bed_polygon <- function(z0, z1, w_bot, w_top, bed_id, scour_bot = FALSE,
                        scour_amp = 0.28, n_scour = 24) {
  if (scour_bot) {
    xs <- seq(0, w_bot, length.out = n_scour)
    zb <- z0 - scour_amp * abs(sin(pi * xs / (w_bot / 3.5)))
    tibble(
      x = c(xs, w_top, 0),
      z = c(zb, z1, z1),
      bed_id = bed_id
    )
  } else {
    tibble(
      x = c(0, w_bot, w_top, 0),
      z = c(z0, z0, z1, z1),
      bed_id = bed_id
    )
  }
}

# USGS/FGDC-style high-resolution vector lithologic ornaments clipped inside graded beds
litho_ornament_df <- function(beds_df, seed = 701) {
  set.seed(seed)
  safe_seq <- function(from, to, by) if (from <= to) seq(from, to, by = by) else numeric(0)
  segs <- list(); segs_light <- list(); pts <- list(); pebbles <- list()

  for (i in seq_len(nrow(beds_df))) {
    b <- beds_df[i, ]
    w_at <- function(z) b$w_bot + (b$w_top - b$w_bot) * ((z - b$z0) / max(1e-6, b$z1 - b$z0))
    dz <- b$z1 - b$z0

    if (b$pattern %in% c("shale", "black_shale")) {
      zs <- safe_seq(b$z0 + 0.18, b$z1 - 0.14, by = 0.34)
      for (k in seq_along(zs)) {
        wmax <- w_at(zs[k]) - 0.06
        if (wmax <= 0.22) next
        x_start <- safe_seq(0.08 + (k %% 2) * 0.22, wmax - 0.24, by = 0.56)
        if (length(x_start)) {
          df_s <- tibble(x = x_start, xend = pmin(x_start + 0.30, wmax), z = zs[k], zend = zs[k])
          if (b$pattern == "black_shale") {
            segs_light[[length(segs_light) + 1]] <- df_s
          } else {
            segs[[length(segs) + 1]] <- df_s
          }
        }
      }
    } else if (b$pattern == "siltstone") {
      zs <- safe_seq(b$z0 + 0.18, b$z1 - 0.14, by = 0.36)
      for (k in seq_along(zs)) {
        wmax <- w_at(zs[k]) - 0.08
        if (wmax <= 0.22) next
        xs <- safe_seq(0.10 + (k %% 2) * 0.24, wmax - 0.18, by = 0.62)
        if (length(xs)) {
          segs[[length(segs) + 1]] <- tibble(
            x = xs, xend = pmin(xs + 0.20, wmax), z = zs[k], zend = zs[k]
          )
          xp <- xs + 0.38
          xp <- xp[xp < wmax]
          if (length(xp)) pts[[length(pts) + 1]] <- tibble(x = xp, z = zs[k], sz = 0.18)
        }
      }
    } else if (b$pattern == "sandstone") {
      # Staggered regular fine stipple (publication USGS 607/608 style, no clumping)
      dz_step <- if (!is.null(b$dot_step)) b$dot_step else 0.30
      dx_step <- if (!is.null(b$dot_step)) b$dot_step * 1.12 else 0.34
      zs <- safe_seq(b$z0 + 0.14, b$z1 - 0.12, by = dz_step)
      for (k in seq_along(zs)) {
        wmax <- w_at(zs[k]) - 0.10
        if (wmax <= 0.16) next
        xs <- safe_seq(0.12 + (k %% 2) * (0.5 * dx_step), wmax, by = dx_step)
        if (length(xs)) {
          pts[[length(pts) + 1]] <- tibble(
            x = pmin(wmax, pmax(0.08, xs + runif(length(xs), -0.04, 0.04))),
            z = pmin(b$z1 - 0.06, pmax(b$z0 + 0.06, zs[k] + runif(length(xs), -0.04, 0.04))),
            sz = if (!is.null(b$dot_sz)) b$dot_sz else 0.22
          )
        }
      }
    } else if (b$pattern == "conglomerate") {
      # Well-proportioned imbricated pebbles + fine sandy matrix stipple
      z_rows <- safe_seq(b$z0 + 0.30, b$z1 - 0.26, by = 0.56)
      pid <- 0
      for (k in seq_along(z_rows)) {
        zr <- z_rows[k]
        wmax <- w_at(zr) - 0.30
        if (wmax <= 0.40) next
        xc_seq <- safe_seq(0.35 + (k %% 2) * 0.34, wmax, by = 0.72)
        for (xc in xc_seq) {
          pid <- pid + 1
          th <- seq(0, 2 * pi, length.out = 20)
          rx <- runif(1, 0.18, 0.26); ry <- runif(1, 0.13, 0.20)
          ang <- runif(1, 0.12, 0.45)
          ex <- rx * cos(th); ey <- ry * sin(th)
          pebbles[[length(pebbles) + 1]] <- tibble(
            x = xc + ex * cos(ang) - ey * sin(ang),
            z = zr + runif(1, -0.06, 0.06) + ex * sin(ang) + ey * cos(ang),
            pid = paste0("p", i, "_", pid)
          )
        }
      }
      # Matrix stipple
      zs <- safe_seq(b$z0 + 0.16, b$z1 - 0.14, by = 0.34)
      for (k in seq_along(zs)) {
        wmax <- w_at(zs[k]) - 0.12
        xs <- safe_seq(0.16 + (k %% 2) * 0.20, wmax, by = 0.44)
        if (length(xs)) pts[[length(pts) + 1]] <- tibble(x = xs, z = zs[k], sz = 0.18)
      }
    } else if (b$pattern == "limestone") {
      # Standard USGS 627 brickwork pattern
      zs <- safe_seq(b$z0 + 0.42, b$z1 - 0.15, by = 0.46)
      z_bounds <- c(b$z0, zs, b$z1)
      for (k in seq_along(zs)) {
        wmax <- w_at(zs[k])
        segs[[length(segs) + 1]] <- tibble(x = 0, xend = wmax, z = zs[k], zend = zs[k])
      }
      for (k in seq_len(length(z_bounds) - 1)) {
        zm <- 0.5 * (z_bounds[k] + z_bounds[k + 1])
        wmax <- w_at(zm) - 0.14
        xv <- safe_seq(0.32 + (k %% 2) * 0.36, wmax, by = 0.72)
        if (length(xv)) {
          segs[[length(segs) + 1]] <- tibble(x = xv, xend = xv, z = z_bounds[k], zend = z_bounds[k + 1])
        }
      }
    }
  }
  list(
    segs       = if (length(segs))       bind_rows(segs)       else tibble(x = numeric(), xend = numeric(), z = numeric(), zend = numeric()),
    segs_light = if (length(segs_light)) bind_rows(segs_light) else tibble(x = numeric(), xend = numeric(), z = numeric(), zend = numeric()),
    pts        = if (length(pts))        bind_rows(pts)        else tibble(x = numeric(), z = numeric(), sz = numeric()),
    pebbles    = if (length(pebbles))    bind_rows(pebbles)    else tibble(x = numeric(), z = numeric(), pid = character())
  )
}

# Standard vector sedimentary structure glyphs (Nichols / Tucker / Sedimentology)
sed_glyph_df <- function(type, cx, cy, w = 1.05, h = 1.15, gid = "g") {
  hw <- 0.5 * w; hh <- 0.5 * h
  if (type == "parallel_lam") {
    ys <- cy + c(-0.55, 0, 0.55) * hh
    bind_rows(lapply(seq_along(ys), function(k) {
      tibble(x = c(cx - hw, cx + hw), y = c(ys[k], ys[k]), grp = paste0(gid, "_", k))
    }))
  } else if (type == "wave_ripple") {
    t <- seq(0, 2 * pi, length.out = 30)
    bind_rows(
      tibble(x = cx + hw * (t / pi - 1), y = cy + 0.30 * hh + 0.26 * hh * sin(2 * t), grp = paste0(gid, "_1")),
      tibble(x = cx + hw * (t / pi - 1), y = cy - 0.30 * hh + 0.26 * hh * sin(2 * t), grp = paste0(gid, "_2"))
    )
  } else if (type == "current_ripple") {
    # Asymmetric ripples migrating to the right
    x1 <- cx + c(-1.0, -0.25, -0.05, 0.65, 0.90) * hw
    y1 <- c(-0.3, 0.25, -0.3, 0.25, -0.3) * hh
    bind_rows(
      tibble(x = x1, y = cy + 0.34 * hh + y1, grp = paste0(gid, "_1")),
      tibble(x = x1, y = cy - 0.34 * hh + y1, grp = paste0(gid, "_2"))
    )
  } else if (type == "hcs") {
    # Hummocky cross-stratification: low-angle intersecting curved laminae
    t <- seq(-1, 1, length.out = 25)
    bind_rows(
      tibble(x = cx + t * hw, y = cy - 0.50 * hh + 0.45 * hh * (1 - t^2), grp = paste0(gid, "_1")),
      tibble(x = cx + t * hw * 0.95, y = cy + 0.05 * hh + 0.42 * hh * (1 - (t - 0.15)^2), grp = paste0(gid, "_2")),
      tibble(x = cx + t * hw * 0.85, y = cy - 0.20 * hh + 0.36 * hh * (1 - (t + 0.25)^2), grp = paste0(gid, "_3"))
    )
  } else if (type == "planar_xbed") {
    # Horizontal bounding surfaces + diagonal foresets
    bind_rows(
      tibble(x = c(cx - hw, cx + hw), y = c(cy - 0.65 * hh, cy - 0.65 * hh), grp = paste0(gid, "_b")),
      tibble(x = c(cx - hw, cx + hw), y = c(cy + 0.65 * hh, cy + 0.65 * hh), grp = paste0(gid, "_t")),
      tibble(x = c(cx - 0.80 * hw, cx - 0.20 * hw), y = c(cy - 0.65 * hh, cy + 0.65 * hh), grp = paste0(gid, "_f1")),
      tibble(x = c(cx - 0.25 * hw, cx + 0.35 * hw), y = c(cy - 0.65 * hh, cy + 0.65 * hh), grp = paste0(gid, "_f2")),
      tibble(x = c(cx + 0.30 * hw, cx + 0.90 * hw), y = c(cy - 0.65 * hh, cy + 0.65 * hh), grp = paste0(gid, "_f3"))
    )
  } else if (type == "trough_xbed") {
    # Nested concave-upward festoon troughs
    t <- seq(-1, 1, length.out = 22)
    bind_rows(
      tibble(x = cx + t * hw, y = cy + 0.55 * hh - 0.85 * hh * (1 - t^2), grp = paste0(gid, "_1")),
      tibble(x = cx + (t * 0.72) * hw, y = cy + 0.55 * hh - 0.52 * hh * (1 - t^2), grp = paste0(gid, "_2")),
      tibble(x = cx + (t * 0.85 - 0.12) * hw, y = cy - 0.10 * hh - 0.55 * hh * (1 - t^2), grp = paste0(gid, "_3"))
    )
  } else if (type == "rootlets") {
    # Downward-branching vertical root traces
    bind_rows(
      tibble(x = c(cx, cx - 0.05 * hw, cx + 0.06 * hw), y = c(cy + 0.75 * hh, cy, cy - 0.75 * hh), grp = paste0(gid, "_m")),
      tibble(x = c(cx - 0.02 * hw, cx - 0.55 * hw), y = c(cy + 0.25 * hh, cy - 0.30 * hh), grp = paste0(gid, "_l1")),
      tibble(x = c(cx + 0.01 * hw, cx + 0.55 * hw), y = c(cy + 0.10 * hh, cy - 0.45 * hh), grp = paste0(gid, "_r1")),
      tibble(x = c(cx - 0.03 * hw, cx - 0.38 * hw), y = c(cy - 0.25 * hh, cy - 0.70 * hh), grp = paste0(gid, "_l2"))
    )
  } else if (type == "bivalve") {
    # Stylized marine bivalve shell icon
    t <- seq(0.15 * pi, 0.85 * pi, length.out = 20)
    bind_rows(
      tibble(x = cx + 0.62 * hw * cos(t), y = cy - 0.30 * hh + 0.85 * hh * sin(t), grp = paste0(gid, "_arc")),
      tibble(x = c(cx - 0.55 * hw, cx, cx + 0.55 * hw), y = c(cy + 0.08 * hh, cy - 0.45 * hh, cy + 0.08 * hh), grp = paste0(gid, "_v"))
    )
  } else {
    tibble(x = numeric(), y = numeric(), grp = character())
  }
}
