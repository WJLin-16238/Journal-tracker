#!/usr/bin/env python3
"""Fetch new articles for the journals in journals.json from the Crossref API
and write them to docs/data.json for the web page.

Uses only the Python standard library, so it runs on GitHub Actions without
installing anything.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(ROOT, "journals.json")
DATA = os.path.join(ROOT, "docs", "data.json")
# Full abstracts live in their own file, loaded by the page in the background,
# so data.json stays small enough to open quickly on a phone.
ABSTRACTS = os.path.join(ROOT, "docs", "abstracts.json")
PREVIEW_CHARS = 400
# Bump when the way dates are worked out changes: the next run re-fetches the
# full look-back window and re-dates articles that were back-filled.
DATA_VERSION = 5

API = os.environ.get("CROSSREF_API", "https://api.crossref.org")
MAILTO = os.environ.get("CROSSREF_MAILTO", "")
ROWS = 200
MAX_PER_JOURNAL = 1500
SKIP_TITLE = re.compile(
    r"^(author correction|publisher correction|correction|corrigendum|erratum|"
    r"retraction|retracted|expression of concern|editorial expression|"
    r"withdrawal|addendum|issue information|in this issue|cover image|"
    r"table of contents|masthead|editorial board|front matter|back matter)\b",
    re.I,
)


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def http_json(url, tries=3):
    ua = "journal-tracker/1.0"
    if MAILTO:
        ua += f" (mailto:{MAILTO})"
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            last = e
        except Exception as e:  # network hiccup
            last = e
        time.sleep(3 * (i + 1))
    raise last


def date_from_parts(obj, need_day=True):
    """YYYY-MM-DD from a Crossref date. Month-only dates (common for Cell Press
    and other issue-based journals) are rejected unless need_day is False."""
    try:
        p = obj["date-parts"][0]
        if need_day and len(p) < 3:
            return None
        y = p[0]
        m = p[1] if len(p) > 1 else 1
        d = p[2] if len(p) > 2 else 1
        return f"{y:04d}-{m:02d}-{d:02d}"
    except (KeyError, IndexError, TypeError):
        return None


def clean_text(s, limit=None):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^(abstract|summary)\s*", "", s, flags=re.I)
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def format_authors(authors):
    names = []
    for a in authors or []:
        if a.get("family"):
            names.append((a.get("given", "") + " " + a["family"]).strip())
        elif a.get("name"):
            names.append(a["name"])
    if len(names) > 3:
        return ", ".join(names[:3]) + " et al."
    return ", ".join(names)


# Journals whose short pieces (editorials, perspectives, letters, news) are
# registered like research articles; 1-2 authors there usually means one of those.
FEW_AUTHOR_NEWS = {"Science", "PNAS", "Cell", "Current Biology", "PLOS Biology"}


def article_kind(doi, n_authors, journal_name):
    """'news' for news, comment, editorials, book reviews, careers; else 'research'."""
    if re.match(r"10\.1038/d4\d{4}-", doi):  # Nature family news and comment
        return "news"
    if n_authors == 0:
        return "news"
    if journal_name in FEW_AUTHOR_NEWS and n_authors <= 2:
        return "news"
    return "research"


def to_article(item, journal):
    title = clean_text(" ".join(item.get("title") or []))
    if not title or SKIP_TITLE.search(title):
        return None
    doi = item.get("DOI", "").lower()
    if not doi:
        return None
    # Some journals (e.g. Current Opinion in Insect Science) list a future
    # issue date; skip any date later than tomorrow.
    latest = (now_utc() + dt.timedelta(days=1)).date().isoformat()
    candidates = [
        date_from_parts(item.get("published-online")),
        date_from_parts(item.get("published")),
        date_from_parts(item.get("created")),
        date_from_parts(item.get("published"), need_day=False),
    ]
    date = next((d for d in candidates if d and d <= latest), None)
    return {
        "doi": doi,
        "url": f"https://doi.org/{doi}",
        "title": title,
        "journal": journal["name"],
        "category": journal["category"],
        "authors": format_authors(item.get("author")),
        "date": date,
        "abstract": clean_text(item.get("abstract")),
        "kind": article_kind(doi, len(item.get("author") or []), journal["name"]),
    }


def fetch_journal(journal, since):
    """Return (articles, status) for one journal. Every ISSN is queried and the
    results merged, because Crossref often files a journal's articles under
    only one of its ISSNs (and returns an empty list for the other)."""
    errors, used, by_doi = [], [], {}
    for issn in journal["issn"]:
        params = {
            "filter": f"from-created-date:{since},type:journal-article",
            "sort": "created",
            "order": "desc",
            "rows": ROWS,
            "cursor": "*",
            "select": "DOI,title,author,created,published,published-online,abstract,type",
        }
        if MAILTO:
            params["mailto"] = MAILTO
        items = []
        try:
            while True:
                url = f"{API}/journals/{issn}/works?" + urllib.parse.urlencode(params)
                msg = http_json(url)["message"]
                batch = msg.get("items", [])
                items.extend(batch)
                cursor = msg.get("next-cursor")
                if not batch or not cursor or len(items) >= MAX_PER_JOURNAL:
                    break
                params["cursor"] = cursor
        except urllib.error.HTTPError as e:
            errors.append(f"{issn}: HTTP {e.code}")
            continue
        except Exception as e:
            errors.append(f"{issn}: {e}")
            continue
        used.append(issn)
        for a in (to_article(i, journal) for i in items):
            if a and a["doi"] not in by_doi:
                by_doi[a["doi"]] = a
    if not used:
        return [], {"ok": False, "error": "; ".join(errors)}
    arts = list(by_doi.values())
    return arts, {"ok": True, "issn": ",".join(used), "count": len(arts)}


def main():
    with open(CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)

    old = {"articles": [], "last_run": None}
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            old = json.load(f)

    # Put full abstracts back on the stored articles.
    if os.path.exists(ABSTRACTS):
        with open(ABSTRACTS, encoding="utf-8") as f:
            full = json.load(f)
        for a in old.get("articles", []):
            if a.get("doi") in full:
                a["abstract"] = full[a["doi"]]
            a.pop("abs_more", None)

    now = now_utc()
    first_run = not old.get("last_run")
    rebuild = old.get("version", 1) < DATA_VERSION
    if rebuild:
        print("Data format changed: re-fetching the full look-back window.")
    if first_run:
        since_dt = now - dt.timedelta(days=cfg.get("lookback_days", 30))
    else:
        since_dt = dt.datetime.fromisoformat(old["last_run"]) - dt.timedelta(days=3)
    since = since_dt.date().isoformat()

    names = {j["name"] for j in cfg["journals"]}
    cat_of = {j["name"]: j["category"] for j in cfg["journals"]}
    # keep stored articles in step with any category changes in journals.json
    for a in old.get("articles", []):
        if a.get("journal") in cat_of:
            a["category"] = cat_of[a["journal"]]
    # Drop articles from journals that were removed from journals.json.
    by_doi = {a["doi"]: a for a in old.get("articles", []) if a.get("journal") in names}
    known = set(old.get("status", {}).keys())
    full_since = (now - dt.timedelta(days=cfg.get("lookback_days", 30))).date().isoformat()
    stamp = now.isoformat(timespec="seconds")
    status = {}
    added = 0
    for j in cfg["journals"]:
        # A newly added journal gets the full look-back window.
        is_new_journal = first_run or rebuild or j["name"] not in known
        arts, st = fetch_journal(j, full_since if is_new_journal else since)
        status[j["name"]] = st
        mark = "OK " if st["ok"] else "ERR"
        print(f"[{mark}] {j['name']}: {st.get('count', st.get('error'))}", flush=True)
        for a in arts:
            if a["doi"] in by_doi:
                old_seen = by_doi[a["doi"]].get("first_seen", stamp)
                if rebuild and a["date"] and old_seen.endswith("T00:00:00+00:00"):
                    old_seen = a["date"] + "T00:00:00+00:00"  # fix old back-filled date
                if rebuild and old_seen > stamp:
                    old_seen = (a["date"] + "T00:00:00+00:00") if a["date"] else stamp  # fix future dates
                a["first_seen"] = old_seen
            else:
                # On a journal's first fetch nothing is "new", so date it by publication.
                a["first_seen"] = (a["date"] + "T00:00:00+00:00") if (is_new_journal and a["date"]) else stamp
                added += 1
            by_doi[a["doi"]] = a
        time.sleep(0.5)

    cutoff = (now - dt.timedelta(days=cfg.get("keep_days", 90))).isoformat()
    articles = [a for a in by_doi.values() if a.get("first_seen", stamp) >= cutoff]
    articles.sort(key=lambda a: (a.get("first_seen", ""), a.get("date") or ""), reverse=True)

    abstracts = {}
    slim = []
    for a in articles:
        b = dict(a)
        if len(b.get("abstract") or "") > PREVIEW_CHARS:
            abstracts[b["doi"]] = b["abstract"]
            b["abstract"] = clean_text(b["abstract"], PREVIEW_CHARS)
            b["abs_more"] = True
        slim.append(b)
    articles = slim

    out = {
        "version": DATA_VERSION,
        "last_run": stamp,
        "keywords": cfg.get("keywords", []),
        "categories": list(dict.fromkeys(j["category"] for j in cfg["journals"])),
        "journals": [{"name": j["name"], "category": j["category"]} for j in cfg["journals"]],
        "status": status,
        "articles": articles,
    }
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    with open(ABSTRACTS, "w", encoding="utf-8") as f:
        json.dump(abstracts, f, ensure_ascii=False, separators=(",", ":"))

    failed = [n for n, s in status.items() if not s["ok"]]
    print(f"\nNew articles: {added}. Total kept: {len(articles)}.")
    if failed:
        print("Journals that failed (check ISSN in journals.json): " + ", ".join(failed))
    if len(failed) == len(status):
        sys.exit(1)


if __name__ == "__main__":
    main()
