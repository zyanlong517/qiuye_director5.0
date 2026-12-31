#!/usr/bin/env python3
"""Rank internal cases by topic, problem, method and project query."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "references" / "case-routing-index.jsonl"
EVIDENCE = ROOT / "references" / "method-card-evidence.jsonl"


def tokens(text: str) -> set[str]:
    text = text.lower()
    parts = set(re.findall(r"[a-z0-9_-]+", text))
    for chunk in re.findall(r"[\u4e00-\u9fff]+", text):
        parts.update(chunk[i:i + 2] for i in range(max(0, len(chunk) - 1)))
        parts.update(chunk[i:i + 3] for i in range(max(0, len(chunk) - 2)))
    return {part for part in parts if part}


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def rank(args: argparse.Namespace) -> list[tuple[float, dict]]:
    records = load_jsonl(INDEX)
    query_text = " ".join(filter(None, [args.query, args.topic, args.problem, args.methods]))
    query_tokens = tokens(query_text)
    methods = {item.strip() for item in (args.methods or "").split(",") if item.strip()}
    results = []
    for record in records:
        if args.case_id and record["case_id"] != args.case_id:
            continue
        score = 0.0
        if args.case_id == record["case_id"]:
            score += 10000
        topic_text = " ".join([record["topic"], *record.get("topic_aliases", [])])
        if args.topic:
            topic_overlap = tokens(args.topic) & tokens(topic_text)
            score += 12 * len(topic_overlap)
            if args.topic in topic_text or record["topic"] in args.topic:
                score += 45
        problem_text = " ".join(record.get("problem_tags", []))
        if args.problem:
            score += 8 * len(tokens(args.problem) & tokens(problem_text))
        method_hits = methods & set(record.get("method_candidates", []))
        score += 24 * len(method_hits)
        title_tokens = tokens(record.get("source_file", ""))
        search_tokens = tokens(" ".join(record.get("search_terms", [])))
        evidence_tokens = tokens(" ".join(item.get("text", "") for item in record.get("representative_evidence", [])))
        score += 7 * len(query_tokens & title_tokens)
        score += 3 * len(query_tokens & search_tokens)
        score += 1 * len(query_tokens & evidence_tokens)
        if not args.case_id and score <= 0:
            continue
        results.append((score, record))
    results.sort(key=lambda item: (-item[0], item[1]["case_id"]))
    deduped = []
    seen_sources = set()
    for item in results:
        source_key = item[1].get("source_file") or item[1].get("source_relative")
        if source_key in seen_sources:
            continue
        seen_sources.add(source_key)
        deduped.append(item)
        if len(deduped) == args.top_k:
            break
    return deduped


def best_evidence(case_id: str, query: str, limit: int = 4) -> list[dict]:
    qtokens = tokens(query)
    candidates = []
    for row in load_jsonl(EVIDENCE):
        if row.get("case_id") != case_id:
            continue
        text = row.get("text", "")
        if len(text.strip()) < 12:
            continue
        score = len(qtokens & tokens(text))
        if "|" in text:
            score += 1
        candidates.append((score, row))
    candidates.sort(key=lambda item: (-item[0], item[1].get("row", 0)))
    return [
        {"sheet": row.get("sheet"), "row": row.get("row"), "text": row.get("text", "")[:320]}
        for _, row in candidates[:limit]
    ]


def validate_all() -> None:
    records = load_jsonl(INDEX)
    ids = {record["case_id"] for record in records}
    sources = {record["source_relative"] for record in records}
    if len(records) != 95 or len(ids) != 95 or len(sources) != 95:
        raise SystemExit(f"FAIL cases={len(records)} ids={len(ids)} sources={len(sources)}")
    if any(str(record.get("source_relative", "")).startswith("/") for record in records):
        raise SystemExit("FAIL absolute path detected")
    for record in records:
        ns = argparse.Namespace(query="", topic="", problem="", methods="", case_id=record["case_id"], top_k=1)
        found = rank(ns)
        if not found or found[0][1]["case_id"] != record["case_id"]:
            raise SystemExit(f"FAIL exact lookup {record['case_id']}")
    print("PASS | 95 cases are indexed, path-free, and exact-retrievable")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", default="")
    parser.add_argument("--topic", default="")
    parser.add_argument("--problem", default="")
    parser.add_argument("--methods", default="")
    parser.add_argument("--case-id", default="")
    parser.add_argument("--top-k", type=int, default=6)
    parser.add_argument("--validate-all", action="store_true")
    args = parser.parse_args()
    if args.validate_all:
        validate_all()
        return
    query = " ".join(filter(None, [args.query, args.topic, args.problem, args.methods]))
    for score, record in rank(args):
        result = {
            "score": round(score, 2),
            "case_id": record["case_id"],
            "topic": record["topic"],
            "source_file": record["source_file"],
            "matched_methods": [m for m in (args.methods or "").split(",") if m in record.get("method_candidates", [])],
            "problem_tags": record.get("problem_tags", []),
            "evidence": best_evidence(record["case_id"], query),
        }
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
