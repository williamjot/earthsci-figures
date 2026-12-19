# geo-skills — Agent Skills for the geosciences

A set of 22 [Agent Skills](https://docs.claude.com/) that give Claude working
knowledge for earth-science research: petrology and geochemistry, geochronology,
geodynamics and tectonics, glaciology, maps and data sources. They mirror the
life-science skill set that ships with Claude Science as closely as possible:
each geo skill takes one original skill as its template and keeps its frontmatter
fields, section layout, tone, rigour rules (no invented citations or data,
uncertainties with every number, verification steps) and, where a passage is
domain-neutral, its wording. Only the domain content is replaced. `NOTICE` lists
which original each skill follows.

> This is an independent community project. It is **not** an official Anthropic
> product and is not endorsed by Anthropic. "Claude" and "Claude Science" are
> Anthropic product names.

*Versão em português mais abaixo.*

## Skills by area

**Petrology, geochemistry, geochronology**

| Skill | What it does |
|---|---|
| `phase-equilibria` | Pseudosections and assemblage modelling with MAGEMin and Perple_X (notes on THERMOCALC, Theriak-Domino) |
| `magma-modelling` | Crystallization, melting and decompression paths with MELTS via PetThermoTools; trace-element fractionation |
| `geothermobarometry` | P–T–H2O from mineral and mineral–melt compositions with Thermobar; equilibrium tests and error propagation |
| `mineral-formula-recalc` | Structural formulae, Fe3+ by charge balance, quality filters (tested helper) |
| `geochem-data-analysis` | Compositional data analysis (log-ratios), normalisation, REE/spider/TAS diagrams with pyrolite |
| `geochronology` | U–Pb, Ar–Ar, isochrons, detrital zircon, thermochronology and diffusion chronometry (IsoplotR) |

**Geodynamics and tectonics**

| Skill | What it does |
|---|---|
| `geodynamic-modelling` | ASPECT, LaMEM, Underworld3: scaling, rheology, boundary conditions, benchmarks, resolution tests |
| `plate-reconstruction` | GPlately / pyGPlates with EarthByte plate models: reconstruct samples, boundary kinematics |
| `lithosphere-flexure-thermal` | Geotherms, yield-strength envelopes, flexure, first-order GIA (tested helpers) |
| `structural-geology` | Stereonets (mplstereonet), fault-slip and paleostress inversion, strain, kinematics |
| `seismotectonics` | Earthquake catalogues (ObsPy FDSN), completeness and b-value, focal mechanisms, stress |
| `gnss-strain` | GNSS time series, reference frames, Euler poles, strain-rate fields (tested helper) |

**Glaciology**

| Skill | What it does |
|---|---|
| `ice-sheet-data` | BedMachine, ITS_LIVE, MEaSUREs, REMA/ArcticDEM, ICESat-2 (earthaccess, icepyx), imagery |
| `ice-flow-modelling` | Glen's law, SIA/SSA/Stokes, sliding laws, inversions, grounding lines; PISM, Elmer/Ice, ISSM, icepack, Úa |
| `crevasse-and-fracture-mapping` | Strain rates from velocity grids, fracture criteria, damage, crevasse and calving-front mapping (tested helper) |

**General** (template original in brackets for every skill: see `NOTICE`)

| Skill | What it does |
|---|---|
| `geo-literature-review` | Grounded literature reviews with a self-contained Crossref/OpenAlex helper script |
| `geo-figure-style` | Publication figure checklist (near-verbatim adaptation of Claude Science's figure-style) with geoscience conventions and a self-written helper script |
| `geo-figure-r` | The same figure rules in R (ggplot2 + patchwork), with Python equivalents side by side: TAS, Harker, REE and spider diagrams, ternaries, isochrons (York regression), P-T paths, rose diagrams, time series; tested helper script |
| `regional-geology-dossier` | Five-phase, resumable research dossier on a terrane, orogen, basin, volcano or glacier |
| `geo-maps` | Publication maps and sections with PyGMT and cartopy; polar stereographic (EPSG:3031/3413) |
| `geo-data-sources` | GEOROC, EarthChem, Macrostrat, national surveys, ETOPO/GEBCO, World Stress Map, Slab2 |
| `geo-compute-env` | Conda environment for the geoscience stack, smoke test, R and Julia stacks, containers |

Optional: `_profile/GEOSCIENTIST.md` describes an agent profile for Claude Science
that shows only these skills plus general-purpose ones.

## Install

- **Claude apps (claude.ai / desktop)**: Settings → Capabilities (Customize) → Skills →
  Upload skill, one zip at a time from `_zips/`.
- **Claude Code**: copy the skill folders into `~/.claude/skills/` (personal) or
  `.claude/skills/` inside a project.
- **Claude Science**: upload through claude.ai so your organization syncs them, or ask
  Claude Science to create them with its `customize` skill.

Python packages are not installed by the skills; see `geo-compute-env`.

## Verification status (checked 2026-12-19)

- Package names checked on PyPI: Thermobar 1.0.75, PetThermoTools 1.3.12 (import
  `petthermotools`), pyrolite 0.3.10, mplstereonet 0.6.3, gplately 2.0.0, pygplates 1.1.0,
  plate-model-manager 1.4.0, icepyx 2.0.2, obspy 1.5.2, cmcrameri 2.0.2, pygmt 0.19.0,
  oggm 1.6.3, itslive 0.7.4. `underworld3` is not on PyPI (conda/source install).
- Function names used in the skills checked by import in a clean environment: Thermobar,
  PetThermoTools, pyrolite, mplstereonet, ObsPy, earthaccess, icepyx, GPlately.
- Executed: a Thermobar cpx-only P–T calculation, a stereonet, pyrolite diagrams, a full
  GPlately run (model download, point reconstruction, subduction-zone tessellation), the
  literature helper against live Crossref/OpenAlex, and every self-written helper against
  synthetic cases with known answers.
- **Not executed**: MAGEMin_C (Julia), IsoplotR (R), PyGMT and cartopy plotting, MELTS
  calculations (need alphaMELTS for Python), and the install routes of ASPECT, PISM,
  Elmer/Ice, ISSM and icepack. Each skill's `metadata.verification` field says what was
  and was not checked.
- No dataset URL is hard-coded: the skills tell Claude to take links from provider
  pages at run time and to record versions.

## How close to the originals

Each skill keeps its template's frontmatter fields (`name`, `description`,
`license: Apache-2.0`, `category`, `metadata` with `display-name` and
`third_party`; `requirements` only where hardware matters, as in the originals) and
its standard section headings in the same order (e.g. *Running it* → tool-specific
gotchas → *Errors worth recognizing* → **Next**, or *Prerequisites* → *How to run* →
*Output format* → *Remote compute* → *Gotchas* → *Troubleshooting*). Tool-specific
headings necessarily differ. The three skills adapted from domain-neutral originals
keep most of the wording: `geo-figure-style` (≈86 % text similarity to
figure-style), `geo-literature-review` (≈74 % to literature-review) and
`regional-geology-dossier` (same five-phase waypoint workflow and reference layout
as indication-dossier).

Not reproduced, because they depend on the Claude Science app's internal SDK or
services: figure-composer, paper-narrative, pdf-explore, remote-compute-ssh,
remote-compute-modal, managed-model-endpoints, using-model-endpoint, customize,
self-awareness and product-self-knowledge. skill-creator is not copied because
Anthropic publishes it separately. Inside Claude Science these stay available as
bundled skills and work alongside this set.

## Licence

The licence of this repository is the owner's choice and is not set here. Three skills
adapt text from Claude Science skills whose frontmatter declares `license: Apache-2.0`
(`literature-review`, `indication-dossier`, `figure-style`), and the others follow
the section layout of Apache-2.0 originals; `NOTICE` lists them and every skill
says so in `metadata.adapted-from`. Apache-2.0 allows
redistribution of modified versions provided a copy of the licence is included and
modified files carry a notice that they were changed. No code from the Claude Science
app is included; all helper scripts were written from scratch.

---

## Português

**geo-skills** é um conjunto de 22 skills que dão ao Claude conhecimento prático para
pesquisa em geociências: petrologia e geoquímica, geocronologia, geodinâmica e
tectônica, glaciologia, mapas e fontes de dados. As skills seguem o mais de perto possível
as skills de ciências da vida que vêm com o Claude Science: cada skill geo usa uma
original como molde e mantém os campos do cabeçalho, a ordem das seções, o tom, as
regras de rigor (nada de citações ou dados inventados, incerteza em todo número,
passos de verificação) e, onde o trecho não depende da área, o próprio texto. Só o
conteúdo de domínio foi trocado. O arquivo `NOTICE` diz qual original cada skill segue.

Para figuras em R há a `geo-figure-r` (ggplot2 + patchwork, com o equivalente em Python
ao lado): TAS, Harker, ETR e spider, ternários, isócronas com regressão de York,
trajetórias P-T, rosetas e séries temporais, com script testado.

Ficaram de fora as skills que dependem do SDK interno do app (figure-composer,
paper-narrative, pdf-explore, remote-compute-ssh/modal, managed-model-endpoints,
using-model-endpoint, customize, self-awareness, product-self-knowledge) e a
skill-creator, que a Anthropic já publica à parte. Dentro do Claude Science elas
continuam disponíveis e funcionam junto com este conjunto.

É um projeto independente da comunidade, **não** um produto oficial da Anthropic.

**Instalação**
- Apps do Claude (claude.ai / desktop): Configurações → Capacidades → Skills → Upload
  skill, enviando os zips de `_zips/` um por vez.
- Claude Code: copie as pastas das skills para `~/.claude/skills/` ou para
  `.claude/skills/` dentro de um projeto.
- Claude Science: envie pelo claude.ai (a organização sincroniza) ou peça ao Claude
  Science que as crie com a skill `customize`.

**O que foi verificado**: a lista acima, em inglês. Resumo: nomes dos pacotes no
PyPI, funções conferidas por importação, trechos principais executados. MAGEMin,
IsoplotR, PyGMT, cartopy, MELTS e a instalação de ASPECT, PISM, Elmer/Ice, ISSM e
icepack não foram executados. Cada skill diz o que foi verificado no campo
`metadata.verification`.

**Licença**: fica a critério do dono do repositório. Três skills adaptam texto de
skills do Claude Science marcadas como Apache-2.0 e as demais seguem a estrutura
delas (veja `NOTICE`); essa é uma licença que permite redistribuir
versões modificadas desde que se inclua uma cópia da licença e se indique o que foi
alterado.
