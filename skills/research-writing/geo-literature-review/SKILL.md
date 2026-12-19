---
name: geo-literature-review
description: Find, verify, and synthesize geoscience literature (petrology, geochemistry, geodynamics, tectonics, glaciology, solid-earth geophysics), from finding the seminal paper for X to full multi-source reviews. Grounds every claim in retrieved sources (OpenAlex, Crossref, EarthArXiv, ESS Open Archive, journal pages), never invents citations or DOIs, checks retractions and corrections, and calibrates confidence to evidence strength (field data vs experiments vs models).
license: Apache-2.0
metadata:
  display-name: Geoscience literature review
  adapted-from: literature-review skill bundled with Claude Science (license field Apache-2.0); text adapted, helper script rewritten
  third_party:
    - kind: service
      name: Crossref
      info_url: https://www.crossref.org/documentation/retrieve-metadata/
    - kind: service
      name: OpenAlex
      terms_url: https://openalex.org/OpenAlex_termsofservice.pdf
---

# Literature review

A literature question has two halves: finding the papers a domain expert would point to, and turning them into something more useful than a reading list — a synthesis that says what's established, what's contested, what's new, and where the holes are. Both halves can fail quietly and look like competent output until someone checks.

## Read the request for what it's actually asking

"What's the paper for X" wants one or two specific citations; "what's the evidence on X" wants a synthesis; "compare A and B" wants a comparison, not two adjacent summaries; "where are the gaps" wants the gaps, with the survey as supporting material. A two-word lay query wants you to choose the scope a domain expert would default to and say so up front — "I'll take this as asking about natural (field and analytical) evidence; the experimental-petrology and numerical-modelling literature is treated separately." Ask a clarifier only when the answer would genuinely change what you do.

## Grounding: retrieve first, then write

For broad-survey, where-are-the-gaps, and compare-methods requests, the first move is a literature sweep — `search_openalex` / `crossref_lookup` from `scripts/lit_tools.py`, an EarthArXiv / ESS Open Archive search, `web_search`, or whichever domain connector is wired in (check which literature or data connectors are available in your environment, e.g. Semantic Scholar, OpenAlex, Crossref, or a data-repository connector such as PANGAEA or EarthChem, and use the one that fits the field) — and the answer is built from what comes back. Your recall picks the framing; the retrieval picks the citations. A real survey usually carries on the order of fifteen or more distinct primary-paper DOIs, because each claim is anchored to the paper that established it; a handful of review citations is a reading list, not a synthesis. When the question is after a *specific* paper — "the original," "the seminal," a named trial or method — find the highly-cited primary publication that the follow-ups all cite, not a review or news piece about it.

That applies even when you know the answer cold. Resolving the DOI for a paper you're certain of — the Transformer paper, a textbook constant, a landmark field or experimental study — is a one-second tool call, and it's the difference between a citation and a claim about a citation. Verification is something that happens in your tool trace, not a sentence in your reply. **A DOI you emit either resolves to a real paper that says what you claim, or it's a fabrication, and the difference is checkable in five seconds.** When you have author/year/journal but not the DOI, look it up via CrossRef or OpenAlex rather than pattern-completing one; when even those details are hazy, that's a search query, not a citation. For recent developments, contested findings, or anything you "remember" from near or after your knowledge cutoff, retrieval isn't optional.

After the first sweep, take the two or three most relevant hits and walk one step in each direction on the citation graph: pull their reference lists (backward) and their cited-by lists (forward), then fold anything new and on-topic into the set before you start writing. The seminal paper a field builds on surfaces in the backward step; the recent work that extends or contests your top hits surfaces in the forward step, and neither reliably appears in a keyword sweep alone. `expand_citations(doi)` in `scripts/lit_tools.py` returns both directions from OpenAlex.

## Geoscience specifics

**Where the literature lives.** Most geoscience journals (AGU, EGU/Copernicus, Elsevier, Springer, GSA, MSA, GeoScienceWorld) register DOIs with Crossref, so `crossref_lookup` and `search_openalex` cover them. Preprints sit on EarthArXiv (eartharxiv.org) and ESS Open Archive (essopenarchive.org, AGU); EGU discussion papers (`*-discuss`) are open peer-review preprints and must be flagged as such until the final paper exists. GeoRef (AGI) is the deepest index for older and grey literature (theses, survey bulletins, field-trip guides) but needs an institutional subscription: when a claim seems to rest on pre-1990 or survey literature you cannot retrieve, say so instead of citing from memory. Geological survey reports (USGS Publications Warehouse, BGS, CPRM/SGB in Brazil, GSC) often have no DOI: cite the survey's own catalogue page, never a guessed URL.

**Data papers and datasets are citations too.** Compilations (GEOROC, EarthChem/PetDB, Macrostrat), glaciological products (BedMachine, ITS_LIVE, MEaSUREs, REMA) and plate models (Müller et al., Merdith et al.) have their own DOIs or required citations. Find the DOI on the dataset landing page and cite the version used.

**Evidence tiers specific to the field.** Keep these apart in the synthesis and say which one a claim rests on:
- natural observations (field relations, petrography, mineral and whole-rock chemistry, geochronology, geophysical imaging, remote sensing);
- experimental petrology and rock or ice mechanics (conditions in P, T, fO2, H2O, strain rate, which may not scale to nature);
- thermodynamic and numerical models (results depend on the database, the rheology and the boundary conditions, so name them).
An age, a P–T estimate or a velocity is quoted with its uncertainty and method (e.g. "U–Pb zircon, LA-ICP-MS, 2σ"). Ages are recalculated or flagged when decay constants or standards changed. Pressure in GPa/kbar and temperature in °C as published, with conversions marked.

**Contested topics.** Many geoscience debates are long-running (onset of plate tectonics, the mantle-plume hypothesis, controls on marine ice-sheet instability, magma storage depths). Present the competing positions with their strongest evidence, say which evidence would discriminate between them, and do not let citation counts stand in for correctness.

## Retractions and the null result

Sensational papers are findable because they were sensational, and some were later retracted or failed to replicate. Crossref's `update-to` and `updated-by` relations (which include Retraction Watch data) flag retractions, corrections and expressions of concern; `verify_dois` returns them as `notices` with a `retracted` flag. For any high-profile or surprising finding the check takes seconds. Before you tell anyone a paper was retracted, open the notice it names and confirm it says so: relation types can be wrong (a notice that removes an expression of concern retracts nothing). If the lookup fails with an `error`, try once more; if it fails again, say the retraction status is unchecked. The related trap is the question whose honest answer is "no such paper exists": when someone asks for "the paper showing X" and X fell apart or was never established, the right answer names the claim, says what happened to it, and points to what the actual evidence shows — not the closest-matching citation.

## Synthesis is comparison, not summary

A list of papers with one-sentence summaries is a bibliography. The useful layer is on top: this finding replicated, that one didn't; these three agree on the effect but disagree on mechanism; this approach wins in setting A and that one in B; this 2015 result was superseded by this 2022 one. Organize by theme or question, not by paper. For compare-methods requests the deliverable is the trade-off and a recommendation, not two summaries.

## Making the prose carry its weight

A review paragraph earns its place by opening on *your* synthetic claim and then spending citations to back it, not by opening on a citation and reporting what it found. "Chen 2019 reported a 40% reduction; Park 2020 reported 35%" is two index cards. "The effect is real but modest, with pooled estimates clustering at 35-40% (Chen 2019; Park 2020)" is a review. The diagnostic: read only the first sentence of each paragraph in sequence; if they form your argument, you've written a synthesis; if they form a list of author names, you've written an annotated bibliography in paragraph costume.

## Write prose, not a bulleted bibliography

The artifact should read like a section of a referee-grade review: paragraphs of connected argument, each making one claim and anchoring it with an inline citation, transitioning to the next. A page that is 80% bullet points is a reading list dressed up as a review — it tells the reader *that* papers exist, not what they collectively show. Reserve bullets for places a list is genuinely the right structure (a reference appendix, a head-to-head comparison table, an enumerated set of named methods); the synthesis itself is prose. If you find yourself starting consecutive lines with `- Author Year showed…`, that's a paragraph that hasn't been written yet.

## Calibrating to evidence

Say which findings are landmark and which are recent; flag preprints as preprints; note when older results were refined or overturned. Match confidence to evidence: a single-locality or single-sample finding is "one study reported X at locality Y," a result reproduced across independent localities, laboratories or models is stated plainly, a contested area gets both sides and an honest "unresolved." When the question contains a contested premise, engage the premise rather than building on it. When the request is about gaps, name specific ones and anchor each to what establishes it as a gap — "more research is needed" means you haven't found the actual hole.

## Put the answer in the answer — and open on the substance

The review — prose, citations, bottom line — belongs in your response text, where the reader sees it. For anything beyond a one-paper lookup, also save the full review as a markdown document (an artifact or file, whatever your environment offers) so the reader has a clean, linkable document; the chat reply *is* the answer, and the artifact link goes at the end of it, never as a "Report saved:" opener. A reply that is *only* "I've saved a 14-paper review, all DOIs verified" is not an answer — write the substance in the chat, then link the artifact.

The first sentence should be content the reader came for: the finding, the paper, the comparison. "Here's the synthesis," "All DOIs verified against CrossRef; no retraction flags," "I've verified every citation," "the report is current as of today" — these are process narration, and they don't belong in the chat reply *or* the saved artifact. Verification happens in your tool trace; the reader infers it from citations that resolve and claims that hold up. Do not write a "DOIs verified / no retractions" line anywhere in the output — not as an opener, not as a footer, not as an italic subtitle under the artifact title. The artifact body follows exactly the same rule as the chat reply: open on substance, close on substance. The register to aim for is a tight methods paragraph or a referee-grade mini-review: lead with the key result, lay out the supporting evidence with inline DOIs, address the obvious counterpoint or limitation, and close on what's still open. A reader who only gets your first paragraph should already have the answer.

Cite inline as a markdown link — `[Author Year](https://doi.org/10.xxxx/xxxxxx)` — so the rendered prose reads `(Author Year)` and the DOI rides in the href where a reader can click it and a regex can still extract it. If the DOI itself contains parentheses (some publishers use PII-style suffixes, e.g. `Sxxxx-xxxx(NN)nnnnn-n`), URL-encode them as `%28` and `%29` in the href so the markdown link does not break in simpler renderers. Do not use numbered `[1][2][3]` references (they desync the moment a paragraph is reordered), and reserve the raw `(DOI: 10.xxxx/...)` form for plain-text-only output; a sentence whose visible text is half identifier is not referee-grade prose. The author names in the link text come from the retrieved record, never from recall — keep `authors` riding alongside year and DOI in whatever working notes you draft from (the lookup helpers return it for exactly this reason; only degraded fallback paths go without). A note that carries the DOI but not the names leaves `(Author Year)` to be filled from memory at prose time, and memory supplies plausible names, not the paper's. `scripts/lit_tools.py` provides `verify_dois`, `crossref_lookup`, `search_openalex`, `expand_citations`, `extract_dois` and `style_check`; it uses only the public Crossref and OpenAlex APIs and the Python standard library. Section headings are short noun phrases (six words or fewer); when you have five or more topics, group them under two or three parent `##` headings and demote the rest to `###`. The goal is that a domain expert reading your review nods along, finds the papers they'd have named themselves, and doesn't catch you in a single claim you can't back.

## Style pass before saving

Before saving, run `style_check(draft)` once on the full markdown. Fix the issues it lists in a single editing pass, then save; do not loop on it. It is a lint, not a gate, and a clean draft on the first pass is normal. Load it with `exec(open('<this skill dir>/scripts/lit_tools.py').read())` if it is not already defined.