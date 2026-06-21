"""Collect real Chinese Wikipedia sentences for CROSSDOMAIN-CORPUS-1.

No sentence is generated or rewritten. The collector stores page text
sentences verbatim with page/revision attribution and a reproducible query
receipt under the gitignored corpus/external tree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from urllib.error import HTTPError
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, Iterator, List


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_QUERIES = ROOT / "corpus" / "crossdomain_m6b_1" / "wikimedia_queries.json"
DEFAULT_OUTPUT = ROOT / "corpus" / "external" / "m6b_crossdomain_zhwiki_api"
SENTENCE_SPLIT = re.compile(r"(?<=[。！？!?])")


def _request(api: str, params: dict, user_agent: str) -> dict:
    query = urllib.parse.urlencode(
        {**params, "format": "json", "formatversion": 2, "maxlag": 5}
    )
    for attempt in range(7):
        request = urllib.request.Request(
            f"{api}?{query}",
            headers={"User-Agent": user_agent, "Accept-Encoding": "identity"},
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8"))
            time.sleep(0.35)
            return payload
        except HTTPError as exc:
            if exc.code not in (429, 503) or attempt == 6:
                raise
            retry_after = exc.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else min(60.0, 2.0 ** (attempt + 1))
            time.sleep(delay)
    raise AssertionError("unreachable")


def _search_pages(api: str, query: str, user_agent: str, limit: int = 100) -> List[dict]:
    output: List[dict] = []
    continuation = None
    while len(output) < limit:
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srnamespace": 0,
            "srlimit": min(50, limit - len(output)),
        }
        if continuation is not None:
            params["sroffset"] = continuation
        payload = _request(api, params, user_agent)
        output.extend(payload.get("query", {}).get("search", []))
        continuation = payload.get("continue", {}).get("sroffset")
        if continuation is None:
            break
    return output


def _chunks(values: List[int], size: int) -> Iterator[List[int]]:
    for start in range(0, len(values), size):
        yield values[start:start + size]


def _fetch_pages(api: str, page_ids: List[int], user_agent: str) -> Iterator[dict]:
    for chunk in _chunks(page_ids, 20):
        payload = _request(
            api,
            {
                "action": "query",
                "pageids": "|".join(str(page_id) for page_id in chunk),
                "prop": "extracts|revisions|info",
                "explaintext": 1,
                "rvprop": "ids|timestamp",
                "inprop": "url",
                "redirects": 1,
            },
            user_agent,
        )
        yield from payload.get("query", {}).get("pages", [])


def _sentences(text: str) -> Iterable[str]:
    for paragraph in text.splitlines():
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        for sentence in SENTENCE_SPLIT.split(paragraph):
            sentence = sentence.strip()
            if sentence and "波动" in sentence:
                yield sentence


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def collect(query_path: Path, output_dir: Path) -> dict:
    config = json.loads(query_path.read_text(encoding="utf-8"))
    api = config["api"]
    user_agent = config["user_agent"]
    page_to_queries: Dict[int, set[str]] = {}
    search_counts = {}
    normalised_queries = []
    for entry in config["queries"]:
        if isinstance(entry, str):
            normalised_queries.append((entry, 100))
        else:
            normalised_queries.append((entry["query"], int(entry.get("limit", 100))))
    for query, limit in normalised_queries:
        results = _search_pages(api, query, user_agent, limit=limit)
        search_counts[query] = len(results)
        for result in results:
            page_to_queries.setdefault(int(result["pageid"]), set()).add(query)

    pages = sorted(_fetch_pages(api, sorted(page_to_queries), user_agent), key=lambda page: page["pageid"])
    output_dir.mkdir(parents=True, exist_ok=True)
    sentences_path = output_dir / "sentences.txt"
    sources_path = output_dir / "sources.txt"
    map_path = output_dir / "inv_so.txt"
    sentence_rows: List[str] = []
    source_rows: List[str] = []
    map_rows: List[str] = []
    exact_seen: set[str] = set()
    sentence_id = 0
    pages_with_sentences = 0

    for source_id, page in enumerate(pages, start=1):
        revision = (page.get("revisions") or [{}])[0]
        url = page.get("fullurl") or f"https://zh.wikipedia.org/?curid={page['pageid']}"
        timestamp = revision.get("timestamp", "")
        source_rows.append(f"{source_id}\t{url}\t{timestamp}\n")
        page_sentence_count = 0
        for sentence in _sentences(page.get("extract", "")):
            digest = hashlib.sha256(sentence.encode("utf-8")).hexdigest()
            if digest in exact_seen:
                continue
            exact_seen.add(digest)
            sentence_id += 1
            page_sentence_count += 1
            sentence_rows.append(f"{sentence_id}\t{sentence}\n")
            map_rows.append(f"{source_id}\t{sentence_id}\n")
        if page_sentence_count:
            pages_with_sentences += 1

    sentences_path.write_text("".join(sentence_rows), encoding="utf-8")
    sources_path.write_text("".join(source_rows), encoding="utf-8")
    map_path.write_text("".join(map_rows), encoding="utf-8")
    receipt = {
        "schema_version": "m6b_wikimedia_collection_receipt_v1",
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "api": api,
        "user_agent": user_agent,
        "license": "CC BY-SA 4.0/GFDL; page URLs and revision timestamps retained",
        "query_config": str(query_path.relative_to(ROOT)).replace("\\", "/"),
        "queries": [
            {"query": query, "limit": limit}
            for query, limit in normalised_queries
        ],
        "search_result_counts": search_counts,
        "unique_pages_fetched": len(pages),
        "pages_with_matching_sentences": pages_with_sentences,
        "sentences_written": sentence_id,
        "selection_rule": (
            "MediaWiki search pages from pre-registered queries; fetch plaintext extracts; "
            "split only at source punctuation; retain verbatim sentences containing 波动; "
            "exact-text deduplicate; no generation or rewriting"
        ),
        "checksums": {
            "sentences.txt": _sha256(sentences_path),
            "sources.txt": _sha256(sources_path),
            "inv_so.txt": _sha256(map_path),
        },
    }
    (output_dir / "receipt.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", type=Path, default=DEFAULT_QUERIES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    receipt = collect(args.queries.resolve(), args.output.resolve())
    print(
        "PASS crossdomain_wikimedia_collect_m6b "
        f"pages={receipt['unique_pages_fetched']} sentences={receipt['sentences_written']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
