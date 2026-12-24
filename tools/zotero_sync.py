#!/usr/bin/env python3
"""Push the bibliography in model/references.py into Zotero, which auto-exports paper/references.bib.

Zotero holds the LaTeX paper's bibliography. The collection "Radiology Workforce Forecast" (My Library) has a
Better BibTeX auto-export to paper/references.bib, so do not edit that file by hand: the next export overwrites it.
model/references.py stays the source for the website and REPORT.md (AMA text); this script copies any entry that
is not yet in the exported .bib into the collection. Better BibTeX assigns its own keys on import
(e.g. christensenProjectedUSImaging2025), so `source_to_bib()` maps each references.py key to its .bib key by DOI,
then URL, then title; paper/build_tex.py uses it to turn `[@christensen_util]` into `\\cite{...}`.

Zotero must be running with Better BibTeX installed. The first run creates the collection and the auto-export.

    python tools/zotero_sync.py            # add missing entries, wait for the auto-export
    python tools/zotero_sync.py --dry-run  # list what would be added
    python tools/zotero_sync.py --doi 10.1016/j.jacr.2024.10.017 ...   # add papers by DOI only (Crossref)

Entries added with --doi get Better BibTeX keys (e.g. christensenProjectedUSImaging2025); add them to
model/references.py too if the website should cite them.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.references import ACCESSED, REFERENCES  # noqa: E402

BIB = ROOT / "paper" / "references.bib"
ZOTERO = "http://127.0.0.1:23119"
COLLECTION = "Radiology Workforce Forecast"


# ------------------------------------------------------------------------------------------- references.py -> CSL
def _person(a: str) -> dict:
    """'Christensen EW' -> family/given; 'Duszak R Jr' -> suffix; anything else is an organization."""
    t = a.split()
    suffix = None
    if len(t) >= 3 and t[-1] in ("Jr", "Sr", "II", "III"):
        suffix, t = t[-1], t[:-1]
    if len(t) >= 2 and re.fullmatch(r"[A-Z]{1,4}", t[-1]):
        p = {"family": " ".join(t[:-1]), "given": " ".join(f"{c}." for c in t[-1])}
        if suffix:
            p["suffix"] = suffix
        return p
    return {"literal": a}


def _date(s) -> dict | None:
    """'February 5, 2026' / 'June 2026' / '2022' / 2022 -> CSL date-parts."""
    if s in (None, ""):
        return None
    s = str(s).strip()
    for fmt, n in (("%B %d, %Y", 3), ("%B %Y", 2), ("%Y", 1)):
        try:
            d = datetime.strptime(s, fmt)
            return {"date-parts": [[d.year, d.month, d.day][:n]]}
        except ValueError:
            pass
    return {"raw": s}


def to_csl(key: str, r: dict) -> dict:
    t = r["type"]
    c: dict = {"id": key, "title": r["title"]}
    if r.get("authors"):
        c["author"] = [_person(a) for a in r["authors"]]
    if r.get("group"):
        c.setdefault("author", []).append({"literal": r["group"]})
    if r.get("doi"):
        c["DOI"] = r["doi"]
    if r.get("url"):
        c["URL"] = r["url"]
    if t == "journal":
        c.update({"type": "article-journal", "container-title": r["journal"], "journalAbbreviation": r["journal"],
                  "issued": _date(r["year"])})
        for f, csl in (("vol", "volume"), ("issue", "issue"), ("pages", "page")):
            if r.get(f) is not None:
                c[csl] = str(r[f]).replace("-", "–") if f == "pages" else str(r[f])
    elif t == "preprint":
        c.update({"type": "article", "publisher": r["server"], "issued": _date(r["posted"]), "genre": "Preprint"})
    elif t == "workingpaper":
        m = re.match(r"(.*?)\s+([\w.-]*\d[\w.-]*)$", r["series"])
        c.update({"type": "report", "genre": m.group(1) if m else r["series"], "publisher": r["publisher"],
                  "issued": _date(r["year"])})
        if m:
            c["number"] = m.group(2)
    elif t == "report":
        c.update({"type": "report", "publisher": r["publisher"], "issued": _date(r.get("published") or r["year"])})
        if r.get("number"):
            c["number"] = str(r["number"])
    elif t == "book":
        c.update({"type": "book", "publisher": r["publisher"], "issued": _date(r["year"])})
    elif t in ("web", "video"):
        c.update({"type": "webpage", "container-title": r["site"]})
        d = _date(r.get("published") or r.get("updated"))
        if d:
            c["issued"] = d
        if t == "video":
            c["note"] = f"Video. {r['event']}"
        elif r.get("updated") and not r.get("published"):
            c["note"] = f"Updated {r['updated']}"
    else:
        raise ValueError(f"{key}: unknown type {t}")
    if r.get("url") or t in ("web", "video", "report"):
        c["accessed"] = _date(r.get("accessed") or ACCESSED)
    return {k: v for k, v in c.items() if v is not None}


# ------------------------------------------------------------------------------------------------------ Zotero
def bib_keys() -> set[str]:
    return set(re.findall(r"(?m)^@\w+\{([^,\s]+),", BIB.read_text())) if BIB.exists() else set()


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\[a-zA-Z]+|[{}]", "", t.lower()))


def _bib_index() -> dict[str, str]:
    """'doi:...', 'url:...', 'title:...' -> .bib key, from the auto-exported bibliography."""
    out: dict[str, str] = {}
    if not BIB.exists():
        return out
    for entry in re.split(r"(?m)^(?=@)", BIB.read_text())[1:]:
        key = re.match(r"@\w+\{([^,\s]+),", entry)
        if not key:
            continue
        for field, tag in (("doi", "doi"), ("url", "url"), ("title", "title")):
            m = re.search(rf"(?mi)^\s*{field}\s*=\s*\{{(.*)\}},?\s*$", entry)
            if m:
                v = m.group(1).strip().lower() if tag != "title" else _norm(m.group(1))
                out.setdefault(f"{tag}:{v}", key.group(1))
    return out


def source_to_bib(keys=None) -> dict[str, str]:
    """references.py key -> .bib key for every entry already in the auto-exported bibliography."""
    idx, out = _bib_index(), {}
    for k in keys or REFERENCES:
        r = REFERENCES[k]
        for probe in (f"doi:{(r.get('doi') or '').lower()}", f"url:{(r.get('url') or '').lower()}",
                      f"title:{_norm(r['title'])}"):
            if probe in idx and not probe.endswith(":"):
                out[k] = idx[probe]
                break
    return out


def rpc(method: str, *params):
    r = requests.post(f"{ZOTERO}/better-bibtex/json-rpc", json={"jsonrpc": "2.0", "method": method,
                                                                  "params": list(params), "id": 1}, timeout=60)
    out = r.json()
    if "error" in out:
        raise SystemExit(f"Better BibTeX {method}: {out['error']['message']}")
    return out["result"]


def collection_target() -> str:
    r = requests.post(f"{ZOTERO}/connector/getSelectedCollection", json={}, timeout=10)
    for t in r.json().get("targets", []):
        if t["name"] == COLLECTION:
            return t["id"]
    raise SystemExit(f'Zotero collection "{COLLECTION}" not found.')


def import_items(payload: str, content_type: str) -> None:
    session = f"radiology-{uuid.uuid4().hex[:8]}"
    requests.post(f"{ZOTERO}/connector/import", params={"session": session}, data=payload.encode(),
                  headers={"Content-Type": content_type}, timeout=120).raise_for_status()
    requests.post(f"{ZOTERO}/connector/updateSession", json={"sessionID": session, "target": collection_target()},
                  timeout=30).raise_for_status()


def wait_for(keys, timeout=120) -> dict[str, str]:
    end = time.time() + timeout
    while time.time() < end:
        have = source_to_bib(keys)
        if set(keys) <= set(have):
            return have
        time.sleep(3)
    return source_to_bib(keys)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--doi", nargs="+", help="add these DOIs (Crossref metadata) instead of syncing references.py")
    args = ap.parse_args()

    try:
        requests.get(f"{ZOTERO}/connector/ping", timeout=5)
    except requests.RequestException:
        raise SystemExit("Zotero is not running. Start Zotero (with Better BibTeX) and retry.")

    have = bib_keys()
    if args.doi:
        raw = [requests.get(f"https://doi.org/{d}", headers={"Accept": "application/x-bibtex; charset=utf-8"},
                            timeout=30).text for d in args.doi]
        raw = [b for b in raw if b.lstrip().startswith("@")]
        if raw and not args.dry_run:
            import_items("\n\n".join(raw), "application/x-bibtex")
            time.sleep(6)
            print("new keys:", ", ".join(sorted(bib_keys() - have)) or "none yet (check the auto-export)")
        return

    mapped = source_to_bib()
    missing = [k for k in REFERENCES if k not in mapped]
    print(f"{len(REFERENCES)} entries in references.py, {len(have)} in {BIB.relative_to(ROOT)}, {len(missing)} to add")
    if args.dry_run or not missing:
        print("\n".join(missing))
        return
    BIB.parent.mkdir(exist_ok=True)
    # Creates the collection (if needed) and its auto-export; a no-op once both exist.
    rpc("autoexport.add", f"//{COLLECTION}", "Better BibTeX", str(BIB), {"useJournalAbbreviation": True})
    import_items(json.dumps([to_csl(k, REFERENCES[k]) for k in missing], ensure_ascii=False), "application/vnd.citationstyles.csl+json")
    now = wait_for(missing)
    still = [k for k in missing if k not in now]
    print(f"added {len(missing) - len(still)}" + (f"; not yet exported: {', '.join(still)}" if still else ""))


if __name__ == "__main__":
    main()
