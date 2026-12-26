"""Open every reference of the paper, and compare our words with what the DOI registry or the page itself says.

    python tools/check_refs.py         needs the internet -> paper/references_checked.csv, exit code 1 if a reference fails
    python tools/check_refs.py KEY     only this one, and every reference whose text or link has changed since it was checked

For a DOI: the registry's own record is asked through doi.org. Title, year, first author, volume and first page must fit our text.
For every link: the page must open. A web page is checked for words that must stand in it, the page behind a DOI for the title.
Some servers refuse programs, and some of them refuse Claude's browser as well. The column page_opened says for each reference whether
the page behind the link was opened, and how. Where it could not be opened, read_instead names the copy or the record that we read, and
this program opens that one and looks for the title in it.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import html
import io
import pathlib
import re
import sys
import time
import unicodedata

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "references_checked.csv"
AGENT = {"User-Agent": "research-script/1.0"}
# words that must stand in the page or document behind a link that is not a DOI
WORDS = {"telegadas": ["HASL-328", "0600 GMT", "4 megatons"], "unscear": ["Annex C", "man-made sources", "17 November 1976"], "epa": ["EPA-520/5-77-002", "four million tons", "largest device yet tested"],
         "peking": ["New Hydrogen Bomb Test"], "zhang": ["Untold Story", "Nuclear Weapon Development"], "zimmerman": ["Study of the Nevada Test Site", "have not healed"], "memo": ["Chinese Nuclear Test", "little surface contact"], "thesis": ["Remote sensing", "Chinese nuclear test site"],
         "planetary": ["Landsat"], "google": ["Landsat"], "arco": ["ARCO-ERA5"], "gsod": ["Global Surface Summary of the Day"], "zhang2024": ["short march", "64.8 meters", "3.3 megatons"],
         "pdb": ["President"], "wiki": ["Operation 21-75", "40°47′12″N", "236–240"], "hu2008": ["nuclear test field in Lop Nur region", "41°43", "88°44"], "china1967": ["罗布泊", "315米"], "gt": ["GT5", "95% confidence level"], "afrl2015": ["Digitization of Nuclear Explosion", "11 17 1976 6:00:12.700 40.6960 89.6270"], "cableaug": ["CIA-RDP78B03824A000700020004-4"], "cablesep": ["CIA-RDP78B03824A000800030029-5"]}
# pages that refuse programs or are built by a script: opened by hand in a browser on 24 December 2026, and what was seen there
BY_HAND = {"landsat": "the page describes the pictures that we used and gives this citation", "kh9": "the page describes the film, its details of 2 to 4 feet and the price of a scan",
           "planetary": "the page describes the copy of the pictures that we read", "openmeteo": "the record of the weather service that we used"}
# where the work, its abstract or its record can be read when the page of the publisher does not open for us
INSTEAD = {"gupta": "https://scienceandglobalsecurity.org/archive/sgs05gupta.pdf", "guptarich": "https://api.openalex.org/works/doi:10.1080/01431169608948752", "era5": "https://api.crossref.org/works/10.1002/qj.3803"}
NOTE = {}
# only a part of the work was opened: what this program opens, and what was read by eye
PART = {"zhang": ", but only the main page of the book. The passages that we use were read by eye in the extracts of the public search on the same page, on 24 and 25 December 2026. The whole pages are not open to us",
        "thesis": ", but only the record of the library. The beginning of the text, up to page 60, was read by eye on 24 December 2026. The rest needs a login"}
# long documents: the pages (counted from 1) in which the words are looked for; otherwise the first twelve
PAGES = {"hu2008": [1, 3], "afrl2015": [1, 101], "telegadas": [1, 5, 58], "unscear": [1, 2, 54], "epa": [1, 2, 15], "zimmerman": [3, 9], "memo": [3]}
# scans without a text layer: number of pages, and what was read by eye
SCANS = {"inr": (4, "a scan without text; read by eye on 24 December 2026")}
SMALL = set("a an the of on in at to for from and with by or its as is no de".split())


def plain(s):
    s = unicodedata.normalize("NFKD", html.unescape(re.sub(r"<[^>]+>", " ", s or "")))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", plain(s)) if w not in SMALL]


def references():
    return re.findall(r'\(key: "([^"]+)", text: \[(.*?)\], url: "([^"]+)"\)', (ROOT / "paper" / "refs.typ").read_text())


def get(url, tries=3, most=60_000_000, **kw):
    """Open a link, with patience when the server asks for it. Reads at most this many bytes, for at most two minutes."""
    for k in range(tries):
        try:
            r = requests.get(url, headers={**AGENT, **kw.get("headers", {})}, timeout=60, stream=True)
            t, parts, n = time.time(), [], 0
            for part in r.iter_content(65536):
                parts.append(part)
                n += len(part)
                if n > most or time.time() - t > 120:
                    break
            r.close()
            r._content, r._content_consumed = b"".join(parts), True
            if r.status_code not in (429, 503):
                return r
        except requests.RequestException as e:
            r = e
        time.sleep(15 * (k + 1))
    return r


def record(doi):
    r = get("https://doi.org/" + doi, headers={"Accept": "application/vnd.citationstyles.csl+json"})
    if isinstance(r, Exception) or r.status_code != 200:
        return None
    d = r.json()
    first = (d.get("author") or [{}])[0]
    year = str(((d.get("issued") or d.get("published") or {}).get("date-parts") or [[""]])[0][0] or "")
    title = d.get("title") or ""
    return dict(title=title if isinstance(title, str) else " ".join(title), author=first.get("family") or first.get("literal") or first.get("name") or "", year=year, volume=str(d.get("volume") or ""),
                page=str(d.get("page") or "").split("-")[0], publisher=d.get("publisher") or "")


def text_of(r, key=None):
    if "pdf" in r.headers.get("content-type", "") or r.content[:4] == b"%PDF":
        from pypdf import PdfReader
        pages = PdfReader(io.BytesIO(r.content)).pages
        take = [n - 1 for n in PAGES.get(key, range(1, 13)) if n <= len(pages)]
        return " ".join((pages[n].extract_text() or "") for n in take)
    if not r.encoding or r.encoding.lower() == "iso-8859-1":
        r.encoding = r.apparent_encoding
    return r.text


def title_in(r, title):
    """Share of the words of a title that stand in a page or document."""
    t, w = set(words(text_of(r))), words(re.sub(r"\[.*?\]", " ", title))
    return sum(x in t for x in w) / max(1, len(w))


def check(key, text, url):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = dict(key=key, our_text=text, link=url, checked_utc=now, registry_title="", registry_says="", fits="", page_status="", page_address="", page_opened="", read_instead="", result="")
    ours, problems = set(words(text)), []
    m = re.match(r"https://doi\.org/(.+)", url)
    if m:
        d = record(m[1])
        time.sleep(2)
        if d is None:
            problems.append("no record at the DOI registry")
        else:
            w = words(re.sub(r"\[.*?\]", " ", d["title"]))             # some registries add a description in brackets
            share = sum(x in ours for x in w) / max(1, len(w))
            row.update(registry_title=re.sub(r"\s+", " ", html.unescape(d["title"])).strip(), registry_says="; ".join(x for x in (d["author"], d["year"], d["volume"], d["page"], d["publisher"]) if x))
            fits = [f"title {100 * share:.0f} %"]
            if share < 0.8:
                problems.append("the title differs")
            for name in ("author", "year", "volume", "page"):
                if d[name]:
                    ok = all(x in ours for x in words(d[name])) if name != "author" else any(x in ours for x in words(d[name]) if x != "jr")
                    fits.append(f"{name} {'fits' if ok else 'DIFFERS'}")
                    if not ok:
                        problems.append(f"{name} {d[name]}")
            row["fits"] = ", ".join(fits)
    r = get(url, tries=2)
    if isinstance(r, Exception):
        row["page_status"] = "no answer"
        if not m:
            problems.append("the page does not open")
    else:
        row["page_status"], row["page_address"] = r.status_code, r.url
        if r.status_code == 200:
            row["page_opened"] = "yes, by this program"
        if m and r.status_code == 200:
            seen = title_in(r, row["registry_title"])
            row["page_opened"] += ", the title is there" if seen >= 0.8 else f", but it gets only {100 * seen:.0f} % of the title's words"
        elif r.status_code != 200 and not m and key not in BY_HAND:
            problems.append("the page does not open")
        elif key in SCANS:
            from pypdf import PdfReader
            n = len(PdfReader(io.BytesIO(r.content)).pages)
            row["fits"] = f"{n} pages; {SCANS[key][1]}"
            if n != SCANS[key][0]:
                problems.append(f"{n} pages, not {SCANS[key][0]}")
        elif not m and r.status_code == 200 and key not in BY_HAND:
            t = plain(text_of(r, key))
            miss = [w for w in WORDS[key] if re.sub(r"\s+", "", plain(w)) not in re.sub(r"\s+", "", t)]
            row["fits"] = "the words looked for are there" if not miss else f"words not found: {miss}"
            problems += [f"not in the page: {w}" for w in miss]
    if key in BY_HAND and "the title is there" not in row["page_opened"]:
        row["page_opened"] = f"yes, in a browser: {BY_HAND[key]}"
    row["page_opened"] = row["page_opened"] or "no"
    if key in PART and row["page_opened"] != "no":
        row["page_opened"] += PART[key]
    if key in INSTEAD and row["page_opened"] == "no":
        q = get(INSTEAD[key], tries=2)
        seen = 0 if isinstance(q, Exception) or q.status_code != 200 else title_in(q, row["registry_title"])
        row["read_instead"] = f"{INSTEAD[key]}, " + ("the title is there" if seen >= 0.8 else "NOT CONFIRMED")
        if seen < 0.8:
            problems.append("the copy does not open or has another title")
    if row["page_opened"] == "no":
        row["read_instead"] += NOTE.get(key, "")
        if not row["read_instead"]:
            problems.append("neither the page nor a copy was opened")
    row["result"] = "good" if not problems else "LOOK: " + "; ".join(problems)
    return row


def main():
    want = sys.argv[1:]
    old = {r["key"]: r for r in csv.DictReader(open(OUT))} if OUT.exists() else {}
    fresh = lambda key, text, url: not want or key in want or key not in old or (old[key]["our_text"], old[key]["link"]) != (text, url)
    rows = []
    with cf.ThreadPoolExecutor(10) as ex:                                             # ten links at a time
        for row in ex.map(lambda r: check(*r) if fresh(*r) else old[r[0]], references()):
            rows.append(row)
            print(f"{row['key']:12} {str(row['page_status'])[:3]:>4}  {row['result']}", flush=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    bad = [r["key"] for r in rows if r["result"] != "good"]
    print(f"{len(rows)} references, {len(rows) - len(bad)} good" + (f", to look at: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
