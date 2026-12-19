# Contributing to `natsci-figures-r`

Contributions are welcome across all Natural Sciences!

## How to add a new discipline or figure archetype
1. **Start with a Figure Contract**: define the one-sentence quantitative claim, panel map, statistical method, and reviewer risks.
2. **Use synthetic or open-licensed data** with a fixed `set.seed(...)` so anyone can run your script with zero external downloads.
3. **Follow the visual grammar** in `skills/figures/earthsci-figures/SKILL.md`:
   - Full frame (`theme_natsci()`), inward ticks (`ticks_in()` or `theme_natsci_native_ticks()`), no gridlines;
   - Colourblind-safe palettes (`pal_okabe()`, `pal_seq()`, `pal_div()`);
   - Explicit uncertainty and `*_source_*.csv` exports;
   - Conceptual diagrams explicitly labelled *"not to scale"*.
4. **Add your script to `examples/`**, render it via `Rscript examples/<your_script>.R`, visually inspect the 300-dpi `*_preview.png`, and register it in `scripts/build_notebooks.py` to generate the corresponding Jupyter notebook.
5. **Open a Pull Request** including the rendered `*_preview.png` in the PR description.
