"""Self-contained literature helpers for the geo-literature-review skill.

Uses only the public Crossref and OpenAlex REST APIs through the standard
library (no third-party packages, no host SDK). Load with:

    exec(open("<skill dir>/scripts/lit_tools.py").read())

or `python -m` / import it from its folder. Functions:

    search_openalex(query, n=10, filters="")  -> list of works
    crossref_lookup(reference_string)          -> best Crossref match or None
    verify_dois(dois)                          -> {doi: record or error}
    expand_citations(doi, n_backward=50, n_forward=15) -> {"backward": [...], "forward": [...]}
    extract_dois(text)                         -> list of DOIs found in text
    style_check(markdown)                      -> list of style warnings

Set the environment variable LIT_CONTACT_EMAIL to identify yourself to Crossref
(their "polite pool"); set OPENALEX_API_KEY if you have one. Nothing is sent
unless you set them.
"""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>\]\)}]+")
_UA = "geo-literature-review/1.0"


def _ua():
    mail = os.environ.get("LIT_CONTACT_EMAIL")
    return f"{_UA} (mailto:{mail})" if mail else _UA


def _get(url, params=None, timeout=20):
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": _ua(), "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"_error": f"HTTP {e.code}"}
    except Exception as e:  # network errors, timeouts, bad JSON
        return {"_error": f"{type(e).__name__}: {e}"}


def _short_authors(names):
    names = [n for n in names if n]
    if not names:
        return None
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} & {names[1]}"
    return f"{names[0]} et al."


def _crossref_record(m):
    fam = [a.get("family") or a.get("name") for a in m.get("author", [])]
    year = None
    for k in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(k) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            year = parts[0][0]
            break
    title = (m.get("title") or [""])[0]
    notices = []
    for rel in m.get("update-to", []) + m.get("updated-by", []):
        notices.append({"type": rel.get("type"), "doi": rel.get("DOI"),
                        "source": rel.get("source"), "label": rel.get("label")})
    retracted = any((n.get("type") or "").lower() in ("retraction", "withdrawal", "removal")
                    for n in notices) or title.upper().startswith(("RETRACTED", "WITHDRAWN"))
    return {"doi": (m.get("DOI") or "").lower(), "title": title, "year": year,
            "authors": _short_authors(fam), "author_list": fam,
            "journal": (m.get("container-title") or [None])[0], "type": m.get("type"),
            "retracted": retracted, "notices": notices[:10]}


def verify_dois(dois):
    """Resolve each DOI on Crossref. Returns {doi: record} where a record has
    title, year, authors, journal, type, retracted, notices; or {"error": ...}.
    `retracted` comes from Crossref update relations and the title; open the
    notice before telling anyone a paper was retracted."""
    out = {}
    for d in dois:
        d = d.strip().lower().removeprefix("https://doi.org/").removeprefix("doi:")
        j = _get("https://api.crossref.org/works/" + urllib.parse.quote(d, safe="/"))
        out[d] = {"error": j["_error"]} if "_error" in j else _crossref_record(j["message"])
    return out


def crossref_lookup(reference_string):
    """Best Crossref match for a free-text reference. Check the returned title
    and authors against the reference before using the DOI."""
    j = _get("https://api.crossref.org/works", {"query.bibliographic": reference_string, "rows": 3})
    if "_error" in j or not j["message"]["items"]:
        return None
    rec = _crossref_record(j["message"]["items"][0])
    rec["score"] = j["message"]["items"][0].get("score")
    return rec


def _oa_params(extra):
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        extra["api_key"] = key
    mail = os.environ.get("LIT_CONTACT_EMAIL")
    if mail:
        extra["mailto"] = mail
    return extra


def _oa_work(w):
    names = [a["author"].get("display_name") for a in w.get("authorships", [])]
    fam = [n.split()[-1] if n else n for n in names]
    return {"doi": (w.get("doi") or "").lower().removeprefix("https://doi.org/") or None,
            "title": w.get("title"), "year": w.get("publication_year"),
            "authors": _short_authors(fam), "author_list": names,
            "journal": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
            "cited_by": w.get("cited_by_count"), "type": w.get("type"),
            "openalex_id": w.get("id"), "is_retracted": w.get("is_retracted")}


def search_openalex(query, n=10, filters=""):
    """Keyword search on OpenAlex works. `filters` uses OpenAlex filter syntax,
    e.g. "from_publication_year:2015,type:article"."""
    p = {"search": query, "per-page": min(n, 200)}
    if filters:
        p["filter"] = filters
    j = _get("https://api.openalex.org/works", _oa_params(p))
    if "_error" in j:
        return [{"error": j["_error"]}]
    return [_oa_work(w) for w in j.get("results", [])]


def expand_citations(doi, n_backward=50, n_forward=15):
    """One step on the citation graph: works this DOI cites (backward) and
    works citing it (forward, most cited first)."""
    doi = doi.lower().removeprefix("https://doi.org/")
    w = _get("https://api.openalex.org/works/https://doi.org/" + doi, _oa_params({}))
    if "_error" in w:
        return {"error": w["_error"]}
    refs = w.get("referenced_works", [])[:n_backward]
    back = []
    for i in range(0, len(refs), 50):
        ids = "|".join(r.rsplit("/", 1)[-1] for r in refs[i:i + 50])
        j = _get("https://api.openalex.org/works", _oa_params({"filter": f"openalex_id:{ids}", "per-page": 50}))
        back += [_oa_work(x) for x in j.get("results", [])]
    wid = w["id"].rsplit("/", 1)[-1]
    j = _get("https://api.openalex.org/works", _oa_params({"filter": f"cites:{wid}", "sort": "cited_by_count:desc",
                                                           "per-page": min(n_forward, 200)}))
    fwd = [_oa_work(x) for x in j.get("results", [])]
    return {"work": _oa_work(w), "backward": back, "forward": fwd}


def extract_dois(text):
    seen, out = set(), []
    for m in DOI_RE.findall(text):
        d = m.rstrip(".,;:").lower()
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def style_check(md):
    """Light lint for a review draft. Returns a list of warnings; fix them in one
    pass and move on (it is a lint, not a gate)."""
    warn = []
    if re.search(r"\[\d+\](?!\()", md):
        warn.append("numbered [n] references: use inline [Author Year](https://doi.org/...) links")
    if re.search(r"(?i)\b(all )?dois? (were |have been )?verified|no retraction flags|i have verified", md):
        warn.append("process narration about verification: remove it")
    lines = [l for l in md.splitlines() if l.strip()]
    bullets = sum(1 for l in lines if l.lstrip().startswith(("- ", "* ")))
    if lines and bullets / len(lines) > 0.5:
        warn.append(f"{bullets}/{len(lines)} lines are bullets: write the synthesis as prose")
    if re.search(r"\(DOI: ?10\.", md):
        warn.append("raw (DOI: ...) citations: use markdown links")
    for h in re.findall(r"^#{2,3} (.+)$", md, re.M):
        if len(h.split()) > 6:
            warn.append(f"long heading: '{h}'")
    return warn
