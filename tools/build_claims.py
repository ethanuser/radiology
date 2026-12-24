"""Build data/claims/*.csv from public CMS and AHRQ files (see data/claims/README.md).

    python tools/build_claims.py fetch RAW_DIR        # download and reduce: ~16 x 1.2 GB streamed, nothing large is kept
    python tools/build_claims.py build RAW_DIR        # RAW_DIR -> data/claims/*.csv (about a minute)

RAW_DIR holds the reduced files and must be outside the repository. Sources:

* CMS Physician/Supplier Procedure Summary (PSPS), 2010-2025: every Medicare Part B fee-for-service claim line, summed by
  code, modifier, specialty and place of service.
* CMS physician fee schedule relative value files, 2011-2026: work RVU of each code.
* CMS Medicare Monthly Enrollment: Part B fee-for-service beneficiaries by age.
* CMS Program Statistics, Medicare Advantage physician tables, 2016-2023: imaging services per enrollee.
* AHRQ Medical Expenditure Panel Survey (MEPS), 2013-2023: imaging at office, outpatient and emergency visits, all ages.
"""
from __future__ import annotations

import csv
import glob
import io
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "claims"
RAD = {"30", "94", "36"}  # diagnostic radiology, interventional radiology, nuclear medicine
CATALOG = "https://data.cms.gov/data.json"
MEPS = {2013: ("h160", "h163"), 2014: ("h168", "h171"), 2015: ("h178", "h181"), 2016: ("h188", "h192"), 2017: ("h197", "h201"),
        2018: ("h206", "h209"), 2019: ("h213", "h216"), 2020: ("h220", "h224"), 2021: ("h229", "h233"), 2022: ("h239", "h243"),
        2023: ("h248", "h251")}
AI_CODES = {"92229": ("Autonomous retinal AI", 2021), "75580": ("AI blood-flow estimate from coronary CT (FFR-CT)", 2024),
            "0501T": ("AI blood-flow estimate from coronary CT (FFR-CT)", 2018), "0503T": ("AI blood-flow estimate from coronary CT (FFR-CT)", 2018),
            "0623T": ("AI coronary plaque analysis", 2021), "0625T": ("AI coronary plaque analysis", 2021)}
DENOM = {"75574": "Coronary CT angiography", "77067": "Screening mammography", "77063": "Screening tomosynthesis",
         "92227": "Remote retinal imaging, staff review", "92228": "Remote retinal imaging, physician read"}


# ------------------------------------------------------------------------------------------------ which codes, which modality
def keep(c):
    """Imaging codes billed by any specialty (radiation oncology planning excluded)."""
    if c[:1] == "7" and c[1:2].isdigit():
        n = c[:5]
        return n.isdigit() and not ("77014" <= n <= "77799" and n not in {"77021","77022","77046","77047","77048","77049","77051","77052","77053","77054","77055","77056","77057","77058","77059","77061","77062","77063","77065","77066","77067","77071","77072","77073","77074","77075","77076","77077","77078","77080","77081","77082","77084","77085","77086","77089","77090","77091","77092"})
    if c.isdigit():
        n = int(c)
        return 93303 <= n <= 93356 or 93880 <= n <= 93998 or n in (92132,92133,92134,92137,92227,92228,92229,92250,92235) or n in (91200,)
    if c.endswith("T"): return True
    return c in {"G0202","G0204","G0206","G0279","G0297","G0389","G0130","G9145"} or c[:2] in {"G0"} and c in {"G0235","G0252","G0219"}


def modality(c):
    if c in {"G0202","G0204","G0206","G0279"}: return "Mammography"
    if c in {"G0297"}: return "CT"
    if c in {"G0389"}: return "Ultrasound"
    if c in {"G0130"}: return "Bone density"
    if c in {"G0235","G0252","G0219"}: return "Nuclear/PET"
    if not c.isdigit(): return None
    n = int(c)
    R = lambda *rs: any(a <= n <= b for a, b in rs)
    if 93303 <= n <= 93356: return "Echocardiography"
    if 93880 <= n <= 93998: return "Vascular ultrasound"
    if not 70010 <= n <= 78999: return None
    if R((70450,70498),(71250,71275),(72125,72133),(72191,72194),(73200,73206),(73700,73706),(74150,74178),(74261,74263),(75571,75574),(75635,75635),(76380,76380)): return "CT"
    if R((70336,70336),(70540,70559),(71550,71555),(72141,72149),(72156,72159),(72195,72198),(73218,73225),(73718,73725),(74181,74185),(75557,75565),(76390,76391),(77021,77022),(77046,77049),(77058,77059),(77084,77084)): return "MRI"
    if R((77051,77057),(77061,77067)): return "Mammography"
    if R((77078,77086),(77089,77092)): return "Bone density"
    if 78000 <= n <= 78999: return "Nuclear/PET"
    if 76506 <= n <= 76999: return "Ultrasound"
    if R((75600, 75989), (77001, 77012)): return "Angio/IR guidance"
    return "Radiography/fluoro"


# ------------------------------------------------------------------------------------------------ fetch
def curl(url, dest=None):
    r = subprocess.run(["curl", "-sS", "-L", "--fail", "--retry", "2", url] + (["-o", str(dest)] if dest else []), check=True, capture_output=not dest)
    return r.stdout


def reduce_psps(job):
    """Stream one PSPS year and keep sums by code, modifiers, specialty and place of service."""
    year, url, dest = job
    num = lambda x: None if x.strip() in ("", "*") else float(x.strip().lstrip("+"))
    agg = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])  # submitted, denied, payment, payment on suppressed rows
    p = subprocess.Popen(["curl", "-sS", "--fail", "--retry", "3", url], stdout=subprocess.PIPE, text=True, encoding="latin-1")
    rows = csv.reader(p.stdout)
    next(rows)
    for row in rows:
        if len(row) < 18:
            continue
        c, m1, spec, pos, m2 = row[0], row[1], row[2], row[6], row[7]
        if not (spec in RAD or keep(c)):
            continue
        a, sub, pay = agg[(c, m1, m2, spec, pos)], num(row[8]), num(row[14]) or 0.0
        if sub is None:
            a[3] += pay  # counts under 11 beneficiaries are withheld, payments are not
        else:
            a[0] += sub
            a[1] += num(row[11]) or 0.0
            a[2] += pay
    if p.wait():
        raise RuntimeError(f"download failed: {url}")
    with open(dest, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow("hcpcs mod1 mod2 spec pos submitted denied payment supp_payment".split())
        w.writerows([*k, *(round(x, 2) for x in v)] for k, v in agg.items())
    return year


def fetch(raw: Path):
    if ROOT in raw.resolve().parents or raw.resolve() == ROOT:
        raise SystemExit("choose a folder outside the repository")
    for d in ("psps", "rvu", "ma", "meps"):
        (raw / d).mkdir(parents=True, exist_ok=True)
    cat = json.loads(curl(CATALOG))["dataset"]
    links = lambda title: [(d, q) for d in cat if d["title"].startswith(title) for q in d["distribution"] if q.get("downloadURL")]
    psps = {int(re.search(r"PSPS_(20\d\d)", q["downloadURL"]).group(1)): q["downloadURL"]
            for _, q in links("Physician/Supplier Procedure Summary") if re.search(r"PSPS_20\d\d", q["downloadURL"])}
    curl(links("Medicare Monthly Enrollment")[0][1]["downloadURL"], raw / "enroll.csv")
    for d, q in links("CMS Program Statistics - Medicare Advantage - Physician"):
        curl(q["downloadURL"], raw / "ma" / f"{d['temporal'][0]['startDate'][:4]}.zip" if isinstance(d["temporal"], list) else raw / "ma" / f"{d['temporal'][:4]}.zip")
    for y, (ev, fy) in MEPS.items():
        kind = "dta" if y >= 2017 else "ssp"
        for tag, stem in (("g", ev + "g"), ("f", ev + "f"), ("e", ev + "e"), ("fyc", fy)):
            curl(f"https://meps.ahrq.gov/mepsweb/data_files/pufs/{stem}/{stem}{kind}.zip", raw / "meps" / f"{y}_{tag}.zip")
    print("Fee schedule files: save each January 'RVUyyA' zip from cms.gov (PFS Relative Value Files) as", raw / "rvu" / "rYY.zip")
    with get_context("spawn").Pool(4) as pool:
        for y in pool.imap_unordered(reduce_psps, [(y, u, raw / "psps" / f"{y}.csv") for y, u in psps.items() if y >= 2010]):
            print("PSPS", y, flush=True)


# ------------------------------------------------------------------------------------------------ claims
def work_rvus(raw: Path) -> dict:
    out = {}
    for z in sorted((raw / "rvu").glob("r*.zip")):
        zf = zipfile.ZipFile(z)
        names = sorted((n for n in zf.namelist() if re.search(r"PPRRVU.*\.csv$", n, re.I)), key=lambda n: ("nonqpp" not in n.lower(), n))
        d = {}
        for r in csv.reader(io.TextIOWrapper(zf.open(names[0]), "latin-1")):
            if len(r) > 6 and re.fullmatch(r"[0-9A-Z]{5}", r[0].strip()) and r[1].strip() in ("26", "", "TC"):
                try:
                    d[r[0].strip()] = max(d.get(r[0].strip(), 0.0), float(r[5]))
                except ValueError:
                    pass
        out[2000 + int(re.search(r"r(\d\d)\.zip", z.name).group(1))] = d
    return out


def nearest(rvu: dict, code: str, year: int) -> float:
    return next((rvu[y][code] for y in sorted(rvu, key=lambda y: abs(y - year)) if rvu[y].get(code, 0) > 0), 0.0)


def load_year(path: str):
    d = pd.read_csv(path, dtype={k: str for k in ("hcpcs", "mod1", "mod2", "spec", "pos")}, keep_default_na=False)
    d["year"] = int(Path(path).stem)
    d["svc"] = (d.submitted - d.denied).clip(lower=0)
    tc, pc = [(d.mod1 == m) | (d.mod2 == m) for m in ("TC", "26")]
    # services withheld for privacy are recovered from their payment, at the code's average payment per service
    g = d.groupby(["hcpcs", tc.rename("tc"), pc.rename("pc")])[["svc", "payment"]].transform("sum")
    pps = g.payment / g.svc.where(g.svc > 0)
    d["svc"] += (d.supp_payment / pps.where(pps > 0)).fillna(0)
    return d[~tc].groupby(["year", "hcpcs", "spec"])["svc"].sum().reset_index()


def claims(raw: Path) -> pd.DataFrame:
    with get_context("spawn").Pool(5) as pool:
        a = pd.concat(pool.map(load_year, sorted(glob.glob(str(raw / "psps" / "20*.csv")))))
    rvu, codes = work_rvus(raw), a.hcpcs.unique()
    a["work"] = a.hcpcs.map({c: nearest(rvu, c, 2025) for c in codes}) * a.svc  # every year valued at 2025 work RVUs
    a["modality"] = a.hcpcs.map({c: modality(c) for c in codes})
    a["rad"] = a.spec.isin(RAD)
    return a


def shift(im: pd.DataFrame, by: str) -> dict:
    """Cumulative log change in radiologists' share of imaging work, holding the mix of `by` fixed (chained, work-weighted)."""
    piv = lambda d: d.pivot_table(index=by, columns="year", values="work", aggfunc="sum", fill_value=0)
    t = piv(im)
    r = piv(im[im.rad]).reindex(t.index).fillna(0)
    out = {int(t.columns[0]): 0.0}
    for y in t.columns[1:]:
        ok = (t[y - 1] > 0) & (t[y] > 0) & (r[y - 1] > 0) & (r[y] > 0)
        w = 0.5 * (r[y - 1] / r[y - 1].sum() + r[y] / r[y].sum())[ok]
        out[int(y)] = out[y - 1] + float((w * np.log((r[y] / t[y])[ok] / (r[y - 1] / t[y - 1])[ok])).sum() / w.sum())
    return out


# ------------------------------------------------------------------------------------------------ Medicare Advantage tables
def book(path: Path) -> dict:
    """Minimal .xlsx reader (values only), so the project needs no spreadsheet package."""
    ns, z = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}", zipfile.ZipFile(path)
    z = zipfile.ZipFile(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(".xlsx")))))
    text = lambda e: "".join(t.text or "" for t in e.iter(ns + "t"))
    shared = [text(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out = {}
    for i, s in enumerate(ET.fromstring(z.read("xl/workbook.xml")).iter(ns + "sheet"), 1):
        cell = lambda c: text(c) if c.get("t") == "inlineStr" else "" if c.find(ns + "v") is None else \
            shared[int(c.find(ns + "v").text)] if c.get("t") == "s" else c.find(ns + "v").text
        out[s.get("name")] = [[cell(c) for c in r.iter(ns + "c")] for r in ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml")).iter(ns + "row")]
    return out


def advantage(raw: Path) -> dict:
    out = {}
    for z in sorted((raw / "ma").glob("20*.zip")):
        b = book(z)
        sheet = lambda k: next(v for n, v in b.items() if k in n)
        n = next(float(r[1]) for r in sheet("MA 2") if r and r[0] == "Total")
        on, d = False, {}
        for r in sheet("MA 5"):
            name = r[0].strip() if r else ""
            if name == "Imaging":
                on = True
            elif on and name and r[2] == "":
                break
            elif on and name:
                d[name] = float(r[2]) / n * 1000
        out[int(z.stem)] = d
    return out


# ------------------------------------------------------------------------------------------------ MEPS
ITEMS = ("MRI", "SONOGRAM", "XRAYS", "MAMMOG")  # MEPS records CT and MRI as one item, named MRI
BANDS = [0, 18, 30, 45, 55, 65, 70, 75, 80, 200]


def meps_year(job):
    raw, y, wt = job
    yy = str(y)[2:]

    def read(tag, want):
        z = zipfile.ZipFile(raw / "meps" / f"{y}_{tag}.zip")
        n = next(n for n in z.namelist() if n.lower().endswith((".dta", ".ssp")))
        b = io.BytesIO(z.read(n))
        if n.lower().endswith(".dta"):
            cols = [v for v in pd.read_stata(b, iterator=True, convert_categoricals=False).variable_labels() if want(v.upper())]
            b.seek(0)
            d = pd.read_stata(b, columns=cols, convert_categoricals=False)
        else:
            d = pd.read_sas(b, format="xport")
            d = d[[v for v in d.columns if want(v.upper())]]
        d.columns = [c.upper() for c in d.columns]
        d["DUPERSID"] = d.DUPERSID.map(lambda x: x.decode() if isinstance(x, bytes) else str(x))
        return d

    w = f"PERWT{yy}F"
    p = read("fyc", lambda v: v in ("DUPERSID", "VARSTR", "VARPSU", "AGELAST", w))
    p = p[p[w] > 0]
    ev = []
    for tag in "gfe":
        d = read(tag, lambda v: v == "DUPERSID" or any(v == k or v.startswith(k + "_M") for k in ITEMS))
        d = d.rename(columns=lambda c: re.sub(r"_M\d+$", "", c))
        ev.append(d.set_index("DUPERSID")[list(ITEMS)].eq(1).astype(float))
    ev = pd.concat(ev).groupby(level=0).sum()
    p = p.merge(ev, left_on="DUPERSID", right_index=True, how="left").fillna(dict.fromkeys(ITEMS, 0.0))
    work = sum(p[k] * v for k, v in wt.items())
    c = pd.DataFrame(dict(stratum=p.VARSTR.astype(int), psu=p.VARPSU.astype(int), band=np.digitize(p.AGELAST, BANDS) - 1,
                          w=p[w], work=p[w] * work, n=1))
    return c.groupby(["stratum", "psu", "band"]).sum().reset_index().assign(year=y)


def meps(raw: Path, wt: dict, reps: int = 200):
    """Age-standardized imaging work per person by year and group, and its trend with survey-design standard errors."""
    with get_context("spawn").Pool(5) as pool:
        cell = pd.concat(pool.map(meps_year, [(raw, y, wt) for y in MEPS], chunksize=1)).reset_index(drop=True)
    std = cell[cell.year == 2023].groupby("band").w.sum()
    groups = {"all": list(range(9)), "65+": [5, 6, 7, 8], "<65": [0, 1, 2, 3, 4]}

    def rates(m):
        g = pd.DataFrame(dict(year=cell.year, band=cell.band, w=cell.w * m, work=cell.work * m)).groupby(["year", "band"]).sum()
        q = (g.work / g.w).unstack()
        return pd.DataFrame({k: (q[b] * std[b] / std[b].sum()).sum(axis=1) for k, b in groups.items()})

    def slopes(r):
        r = r.drop(index=2020)  # pandemic year
        x = r.index.values.astype(float)
        out = {}
        for brk in (0, 1):  # the survey was redesigned in 2018: with and without a level shift that year
            X = np.array([np.ones_like(x), x - 2018] + ([(x >= 2018).astype(float)] if brk else [])).T
            out.update({(k, brk): 100 * np.linalg.lstsq(X, np.log(r[k].values), rcond=None)[0][1] for k in r})
        return pd.Series(out)

    base = rates(np.ones(len(cell)))
    rng, psu, boots = np.random.default_rng(1), cell.psu.values, []
    strata = list(cell.groupby(["year", "stratum"]).indices.values())
    for _ in range(reps):  # Rao-Wu bootstrap over sampling units within strata
        m = np.zeros(len(cell))
        for ix in strata:
            u = np.unique(psu[ix])
            if len(u) < 2:
                m[ix] = 1
                continue
            for q in rng.choice(u, len(u) - 1):
                m[ix[psu[ix] == q]] += len(u) / (len(u) - 1)
        boots.append(slopes(rates(m)))
    tr = pd.DataFrame({"slope": slopes(base), "se": pd.DataFrame(boots).std()}).rename_axis(["group", "level_shift_2018"]).reset_index()
    g = cell[cell.year >= 2021].groupby("band")[["w", "work"]].sum()
    n = cell.groupby("year").n.sum()
    return base, tr, g.work / g.w, float(g.work[5:].sum() / g.work.sum()), n


# ------------------------------------------------------------------------------------------------ build
def build(raw: Path):
    OUT.mkdir(parents=True, exist_ok=True)
    a = claims(raw)
    im = a[a.modality.notna()]
    en = pd.read_csv(raw / "enroll.csv", dtype=str)
    en = en[(en.BENE_GEO_LVL == "National") & (en.MONTH == "Year")]
    en.index = en.YEAR.astype(int)
    ben = en.B_ORGNL_MDCR_BENES.astype(float)

    m = im.assign(reader=np.where(im.rad, "radiologist", "other")).groupby(["year", "modality", "reader"])[["work", "svc"]].sum()
    m = m.rename(columns={"work": "work_rvu", "svc": "services"}).round(0).astype(int)
    m.to_csv(OUT / "imaging_by_reader.csv")

    r25 = im[(im.year == 2025) & im.rad].groupby("modality")[["work", "svc"]].sum()
    per = lambda *k: float(r25.loc[list(k)].work.sum() / r25.loc[list(k)].svc.sum())
    wt = {"MRI": per("CT", "MRI"), "SONOGRAM": per("Ultrasound", "Vascular ultrasound"), "XRAYS": per("Radiography/fluoro"), "MAMMOG": per("Mammography")}
    base, tr, rate, share65, n = meps(raw, wt)
    base.round(5).assign(people=n).rename_axis("year").to_csv(OUT / "meps_work_per_person.csv")
    tr.round(3).to_csv(OUT / "meps_trend.csv", index=False)

    # beneficiaries, and how much of the trend is only the fee-for-service population changing age
    ages = en[[c for c in en if c.startswith("AGE_")]].astype(float)
    ages = ages.div(ages.sum(axis=1), axis=0)
    k = np.array([rate[1], rate[2], rate[[3, 4]].mean(), rate[5], rate[6], rate[7], rate[8], rate[8], 0.95 * rate[8], 0.8 * rate[8]])
    age = (ages * k).sum(axis=1)
    rad = a[a.rad].groupby("year").work.sum()
    sh = {b: shift(im, b) for b in ("modality", "hcpcs")}
    y = pd.DataFrame({"part_b_ffs_beneficiaries": ben, "age_mix_index": age / age.loc[2013]}).reindex(range(2010, 2026))
    y["radiologist_work_rvu_all_services"] = rad.round(0)
    y["share_shift_within_modality"] = pd.Series(sh["modality"])
    y["share_shift_within_code"] = pd.Series(sh["hcpcs"])
    y.round(5).rename_axis("year").to_csv(OUT / "medicare_by_year.csv")

    ma = advantage(raw)
    kinds = {"CT": ("CT Scan", ["CT"]), "MRI": ("Magnetic Resonance", ["MRI"]), "Radiography": ("Standard X-ray", ["Radiography/fluoro"]),
             "Ultrasound": ("Ultrasound", ["Ultrasound", "Vascular ultrasound", "Echocardiography"])}
    s = im.groupby(["year", "modality"]).svc.sum()
    rows = [dict(year=yy, kind=kk, advantage_per_1000=round(ma[yy][n1], 1), ffs_per_1000=round(sum(s[(yy, q)] for q in mods) / ben[yy] * 1000, 1))
            for yy in sorted(ma) for kk, (n1, mods) in kinds.items()]
    pd.DataFrame(rows).to_csv(OUT / "advantage_vs_ffs.csv", index=False)

    c = a[a.hcpcs.isin([*AI_CODES, *DENOM])].groupby(["hcpcs", "year"]).svc.sum().round(0).astype(int).reset_index()
    c["service"] = c.hcpcs.map(lambda h: AI_CODES[h][0] if h in AI_CODES else DENOM[h])
    c[["service", "hcpcs", "year", "svc"]].rename(columns={"svc": "services"}).to_csv(OUT / "paid_ai.csv", index=False)
    json.dump(dict(meps_share_65_plus=round(share65, 4), work_rvu_per_exam={k: round(v, 3) for k, v in wt.items()}), open(OUT / "constants.json", "w"), indent=1)
    print("wrote", *sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("fetch", "build"):
        raise SystemExit(__doc__)
    {"fetch": fetch, "build": build}[sys.argv[1]](Path(sys.argv[2]))
