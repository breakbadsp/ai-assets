#!/usr/bin/env python3
"""Measure the cost of KaizenFlow runs from Claude Code transcripts.

Usage: python3 scripts/flow-cost.py [--since YYYY-MM-DD] [--detail] [--root DIR]

Weighted tokens = input + 1.25 * cache write + 0.1 * cache read + 5 * output.
They are relative to input price and ignore the price of each model. Active
minutes are the gaps between events in a session, each capped at 15 minutes,
so a long user pause counts as 15 minutes.
"""
import argparse
import datetime as dt
import glob
import json
import os
import statistics

ROOT = os.path.expanduser("~/.claude/projects")
GAP_CAP_SECONDS = 900


def context_size(u):
    return (
        (u.get("input_tokens") or 0)
        + (u.get("cache_creation_input_tokens") or 0)
        + (u.get("cache_read_input_tokens") or 0)
    )


def read_transcript(path):
    """Return usage per API message, event times, compaction count, and whether KaizenFlow was invoked."""
    usage, times = {}, []
    compactions = 0
    invoked = False
    with open(path, errors="replace") as lines:
        for line in lines:
            if "<command-name>/kaizenflow" in line:
                invoked = True
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("timestamp"):
                times.append(event["timestamp"])
            if event.get("subtype") == "compact_boundary":
                compactions += 1
            message = event.get("message")
            if event.get("type") == "assistant" and isinstance(message, dict) and message.get("usage"):
                usage[message.get("id") or event.get("uuid")] = message["usage"]
    return list(usage.values()), times, compactions, invoked


def weighted(usage):
    return sum(
        (u.get("input_tokens") or 0)
        + 1.25 * (u.get("cache_creation_input_tokens") or 0)
        + 0.1 * (u.get("cache_read_input_tokens") or 0)
        + 5 * (u.get("output_tokens") or 0)
        for u in usage
    )


def active_minutes(times):
    points = sorted(dt.datetime.fromisoformat(t.replace("Z", "+00:00")) for t in times)
    gaps = ((b - a).total_seconds() for a, b in zip(points, points[1:]))
    return sum(min(gap, GAP_CAP_SECONDS) for gap in gaps) / 60


def role_of(agent_path):
    try:
        with open(agent_path[: -len(".jsonl")] + ".meta.json") as meta:
            return json.load(meta).get("agentType", "")
    except (OSError, ValueError):
        return ""


def measure(session_path):
    """Return one row for a KaizenFlow session, or None."""
    main_usage, times, compactions, invoked = read_transcript(session_path)
    usage = list(main_usage)
    folder = session_path[: -len(".jsonl")] + "/subagents"
    reviewed = False
    subagents = 0
    top_sub_weighted = 0.0
    for agent in glob.glob(folder + "/**/agent-*.jsonl", recursive=True):
        agent_usage, agent_times, agent_compacts, _ = read_transcript(agent)
        usage += agent_usage
        times += agent_times
        compactions += agent_compacts
        subagents += 1
        top_sub_weighted = max(top_sub_weighted, weighted(agent_usage))
        if role_of(agent) == "kaizen-reviewer":
            reviewed = True
    if not times or not (invoked or reviewed):
        return None
    total_weighted = weighted(usage)
    max_ctx = max((context_size(u) for u in usage), default=0)
    return {
        "start": min(times)[:10],
        "project": os.path.basename(os.path.dirname(session_path)),
        "session": os.path.basename(session_path)[: -len(".jsonl")][:8],
        "weighted": total_weighted,
        "main_share": weighted(main_usage) / max(1, total_weighted),
        "minutes": active_minutes(times),
        "main_calls": len(main_usage),
        "total_calls": len(usage),
        "max_ctx": max_ctx,
        "compactions": compactions,
        "subagents": subagents,
        "top_sub": top_sub_weighted,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since", default="0000-00-00")
    parser.add_argument("--detail", action="store_true", help="List each session sorted by weighted tokens.")
    parser.add_argument("--root", default=ROOT, help="Directory of Claude Code project logs.")
    args = parser.parse_args()
    rows = []
    for path in glob.glob(os.path.join(args.root, "*", "*.jsonl")):
        result = measure(path)
        if result and result["start"] >= args.since:
            rows.append(result)
    print(
        "flow        runs  weighted M  active min  main calls  main share"
        "  max ctx K  compacts  (medians)"
    )
    if rows:
        def median(key):
            return statistics.median(row[key] for row in rows)

        print(
            f"{'kaizenflow':11} {len(rows):4}  {median('weighted') / 1e6:10.2f}  {median('minutes'):10.0f}"
            f"  {median('main_calls'):10.0f}  {median('main_share'):10.0%}"
            f"  {median('max_ctx') / 1e3:9.0f}  {median('compactions'):8.0f}"
        )
    if args.detail and rows:
        print()
        print(
            "start       weighted M  active min  calls  max ctx K  compacts"
            "  subs  top sub M  session  project"
        )
        for row in sorted(rows, key=lambda r: r["weighted"], reverse=True):
            print(
                f"{row['start']:10}  {row['weighted'] / 1e6:10.2f}  {row['minutes']:10.0f}"
                f"  {row['total_calls']:5}  {row['max_ctx'] / 1e3:9.0f}  {row['compactions']:8}"
                f"  {row['subagents']:4}  {row['top_sub'] / 1e6:9.2f}"
                f"  {row['session']:8}  {row['project']}"
            )


if __name__ == "__main__":
    main()
