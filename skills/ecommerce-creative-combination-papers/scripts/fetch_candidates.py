#!/usr/bin/env python3
"""Fetch candidate papers for e-commerce creative-combination scans.

The script intentionally returns broad candidates. The Codex skill should still
filter, rank, summarize, and export the final workbook.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


ARXIV_ENDPOINT = "https://export.arxiv.org/api/query"
S2_ENDPOINT = "https://api.semanticscholar.org/graph/v1/paper/search"

QUERY_FAMILIES = [
    '"e-commerce" AND ("creative" OR "product card" OR "ad creative")',
    '"e-commerce" AND ("slate recommendation" OR "bundle recommendation" OR "combinatorial recommendation")',
    '"ad creative" AND ("optimization" OR "selection" OR "ranking")',
    '"multimodal" AND ("product" OR "e-commerce") AND ("ranking" OR "recommendation")',
    '"personalized search" AND ("diversity" OR "constraints" OR "re-ranking")',
    '"recommendation" AND ("mutual exclusion" OR "incompatibility" OR "deduplication")',
]


def parse_iso(value: str) -> dt.datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def ymdhm(value: dt.datetime) -> str:
    return value.strftime("%Y%m%d%H%M")


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "CodexPaperScout/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "CodexPaperScout/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8")


def normalize_text(text: str | None) -> str:
    return " ".join((text or "").split())


def arxiv_candidates(start: dt.datetime, end: dt.datetime, max_results: int) -> list[dict]:
    candidates: list[dict] = []
    seen: set[str] = set()
    date_filter = f"submittedDate:[{ymdhm(start)} TO {ymdhm(end)}]"
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

    for query in QUERY_FAMILIES:
        search_query = f"({query}) AND {date_filter}"
        params = urllib.parse.urlencode(
            {
                "search_query": "all:" + search_query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
        try:
            xml_text = fetch_text(f"{ARXIV_ENDPOINT}?{params}")
        except Exception as exc:
            print(f"arXiv query failed for {query}: {exc}", file=sys.stderr)
            continue

        root = ET.fromstring(xml_text)
        for entry in root.findall("atom:entry", ns):
            url = normalize_text(entry.findtext("atom:id", namespaces=ns))
            if not url or url in seen:
                continue
            published = normalize_text(entry.findtext("atom:published", namespaces=ns))
            updated = normalize_text(entry.findtext("atom:updated", namespaces=ns))
            title = normalize_text(entry.findtext("atom:title", namespaces=ns))
            summary = normalize_text(entry.findtext("atom:summary", namespaces=ns))
            categories = [cat.attrib.get("term", "") for cat in entry.findall("atom:category", ns)]
            authors = [
                normalize_text(author.findtext("atom:name", namespaces=ns))
                for author in entry.findall("atom:author", ns)
            ]
            seen.add(url)
            candidates.append(
                {
                    "source": "arXiv",
                    "url": url,
                    "title": title,
                    "abstract": summary,
                    "published": published,
                    "updated": updated,
                    "categories": categories,
                    "authors": authors,
                    "query": query,
                }
            )
        time.sleep(0.5)
    return candidates


def semantic_scholar_candidates(start: dt.datetime, end: dt.datetime, limit: int) -> list[dict]:
    candidates: list[dict] = []
    seen: set[str] = set()
    fields = ",".join(
        [
            "title",
            "url",
            "abstract",
            "year",
            "publicationDate",
            "venue",
            "citationCount",
            "influentialCitationCount",
            "externalIds",
            "authors",
        ]
    )

    for query in QUERY_FAMILIES:
        params = urllib.parse.urlencode({"query": query, "limit": limit, "fields": fields})
        try:
            payload = fetch_json(f"{S2_ENDPOINT}?{params}")
        except Exception as exc:
            print(f"Semantic Scholar query failed for {query}: {exc}", file=sys.stderr)
            continue

        for item in payload.get("data", []):
            url = item.get("url") or ""
            if not url or url in seen:
                continue
            pub_date = item.get("publicationDate")
            if pub_date:
                try:
                    pub_dt = parse_iso(pub_date)
                except ValueError:
                    pub_dt = None
                if pub_dt and not (start <= pub_dt < end):
                    continue
            seen.add(url)
            candidates.append(
                {
                    "source": "Semantic Scholar",
                    "url": url,
                    "title": normalize_text(item.get("title")),
                    "abstract": normalize_text(item.get("abstract")),
                    "published": pub_date,
                    "updated": None,
                    "venue": item.get("venue"),
                    "citationCount": item.get("citationCount"),
                    "influentialCitationCount": item.get("influentialCitationCount"),
                    "externalIds": item.get("externalIds"),
                    "authors": [author.get("name") for author in item.get("authors", [])],
                    "query": query,
                }
            )
        time.sleep(0.5)
    return candidates


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="Inclusive UTC ISO timestamp")
    parser.add_argument("--end", required=True, help="Exclusive UTC ISO timestamp")
    parser.add_argument("--output", required=True, help="Output JSON path")
    parser.add_argument("--max-results", type=int, default=25)
    args = parser.parse_args()

    start = parse_iso(args.start)
    end = parse_iso(args.end)
    results = {
        "window_utc": {"start": start.isoformat(), "end": end.isoformat()},
        "candidates": [],
    }
    results["candidates"].extend(arxiv_candidates(start, end, args.max_results))
    results["candidates"].extend(semantic_scholar_candidates(start, end, args.max_results))

    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    print(f"Wrote {len(results['candidates'])} candidates to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
