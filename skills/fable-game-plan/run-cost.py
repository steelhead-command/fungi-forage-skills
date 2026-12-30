#!/usr/bin/env python3
"""fable-game-plan: what did a workflow run cost?

Reads the run's own records (one transcript per agent) and prints tokens,
list-price dollars and agents per role. Read-only. Never edited by the improve loop.

  python3 run-cost.py wf_571f4c9e-273                 one run, by id
  python3 run-cost.py wf_aaa wf_bbb --score 8.3       plan run + its fix round, with the critic score
  python3 run-cost.py /path/to/subagents/workflows/wf_aaa

The dollars are a yardstick (API list price), not a bill.
"""
import glob
import json
import os
import sys
from datetime import datetime

# Dollars per million tokens: (input, output, cache read, cache write).
# Source: claude-api skill price table (cached 2026-10-06). Marked [p] = not in that table:
#   Fable 5.2 is assumed to cost what Fable 5.1 does [p]; cache write = 1.25 x input [p];
#   Haiku cache read = 0.1 x input [p]. Haiku prompts over 100K cost more; ignored here.
PRICES = {
    "fable": (10.00, 50.00, 0.25, 12.50),
    "opus": (4.00, 20.00, 0.20, 5.00),
    "sonnet": (2.00, 10.00, 0.20, 2.50),
    "haiku": (0.10, 0.50, 0.01, 0.125),
}
ROLES = ["root", "explorer", "worker", "tester", "integrate", "stuck", "critic"]


def tier_of(model):
    m = (model or "").lower()
    if "fable" in m or "mythos" in m:
        return "fable"
    for t in ("opus", "sonnet", "haiku"):
        if t in m:
            return t
    return "unknown"


def role_of(label):
    low = (label or "").lower()
    for r in ROLES:
        if low.startswith(r):
            return r
    for r in ROLES:  # v0.1 labels, e.g. "blind critic (Opus medium)"
        if r in low:
            return r
    return "other"


def find_run(arg):
    if os.path.isdir(arg):
        return arg
    hits = glob.glob(os.path.expanduser(f"~/.claude/projects/*/*/subagents/workflows/{arg}"))
    if not hits:
        sys.exit(f"run-cost: no run folder found for {arg}")
    if len(hits) > 1:
        print(f"WARNING: {len(hits)} folders match {arg}; using {hits[0]}. Give the full path to pick another.")
    return hits[0]


def read_agent(path):
    """Return (label, model, usage totals, first time, last time) for one agent transcript."""
    label, model = "", ""
    meta = path.replace(".jsonl", ".meta.json")
    if os.path.exists(meta):
        try:
            with open(meta) as fh:
                label = json.load(fh).get("description", "")
        except (OSError, ValueError):
            pass
    by_msg, times = {}, []
    with open(path, errors="replace") as fh:
        for line in fh:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("timestamp"):
                times.append(row["timestamp"])
            msg = row.get("message")
            if row.get("type") != "assistant" or not isinstance(msg, dict) or not msg.get("usage"):
                continue
            # One reply is stored as several lines with the same id; count it once (last wins).
            by_msg[msg.get("id") or len(by_msg)] = msg["usage"]
            model = msg.get("model") or model
    tot = {"in": 0, "out": 0, "read": 0, "write": 0}
    for u in by_msg.values():
        tot["in"] += u.get("input_tokens") or 0
        tot["out"] += u.get("output_tokens") or 0
        tot["read"] += u.get("cache_read_input_tokens") or 0
        tot["write"] += u.get("cache_creation_input_tokens") or 0
    return label, model, tot, (min(times) if times else None), (max(times) if times else None)


def dollars(tier, tot):
    p = PRICES.get(tier)
    if not p:
        return 0.0
    return (tot["in"] * p[0] + tot["out"] * p[1] + tot["read"] * p[2] + tot["write"] * p[3]) / 1e6


def parse_time(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def main(argv):
    score, runs = None, []
    it = iter(argv)
    for a in it:
        if a == "--score":
            score = float(next(it))
        elif a in ("-h", "--help"):
            print(__doc__)
            return
        else:
            runs.append(a)
    if not runs:
        sys.exit(__doc__)

    rows, unfinished, minutes = [], 0, 0.0
    for arg in runs:
        folder = find_run(arg)
        journal = os.path.join(folder, "journal.jsonl")
        if os.path.exists(journal):
            with open(journal, errors="replace") as fh:
                kinds = [json.loads(x).get("type") for x in fh if x.strip()]
            unfinished += max(0, kinds.count("started") - kinds.count("result"))
        first, last = None, None
        for path in sorted(glob.glob(os.path.join(folder, "agent-*.jsonl"))):
            label, model, tot, t0, t1 = read_agent(path)
            rows.append((os.path.basename(folder), label, model, tot))
            first = min(filter(None, [first, t0]), default=None)
            last = max(filter(None, [last, t1]), default=None)
        if first and last:
            minutes += (parse_time(last) - parse_time(first)).total_seconds() / 60

    by_tier = {t: 0.0 for t in ("fable", "opus", "haiku")}
    by_role = {r: 0 for r in ROLES}
    other, tokens, cost, unknown = 0, 0, 0.0, 0
    print(f"{'run':<16} {'agent':<34} {'model':<18} {'tokens_k':>9} {'usd':>7}")
    for run, label, model, tot in rows:
        tier = tier_of(model)
        usd = dollars(tier, tot)
        n = sum(tot.values())
        tokens += n
        cost += usd
        if tier in by_tier:
            by_tier[tier] += usd
        elif tier == "unknown":
            unknown += 1
        role = role_of(label)
        if role == "other":
            other += 1
        else:
            by_role[role] += 1
        print(f"{run:<16} {label[:34]:<34} {model[:18]:<18} {n / 1000:>9.0f} {usd:>7.2f}")

    agents = "/".join(str(by_role[r]) for r in ROLES)
    split = "/".join(f"{by_tier[t]:.2f}" for t in ("fable", "opus", "haiku"))
    print()
    print(f"minutes (agents' first to last line, summed over runs): {minutes:.0f}")
    print(f"tokens_k (all kinds, all models): {tokens / 1000:.0f}")
    print(f"cost_usd (list price): {cost:.2f}   split fable/opus/haiku: {split}")
    print(f"agents root/explorer/worker/tester/integrate/stuck/critic: {agents}" + (f"   other: {other}" if other else ""))
    if score is not None and score > 0:
        print(f"usd_per_point (cost_usd / critic score {score}): {cost / score:.2f}")
    if by_role["critic"] > 3:
        print(f"WARNING: {by_role['critic']} critic runs for one plan. The rule: one after the plan, one after the fix round, one re-run only for 'unscored'.")
    if by_role["integrate"] > 2:
        print(f"WARNING: {by_role['integrate']} integrator runs for one plan. The rule is one fix round, ever.")
    if unknown:
        print(f"WARNING: {unknown} agent(s) on a model with no price here; their cost counts as 0.")
    if unfinished:
        print(f"WARNING: {unfinished} agent(s) had not finished when this was read; numbers are partial.")
    per_point = f"{cost / score:.2f}" if score is not None and score > 0 else ""
    print()
    print("METRICS.csv middle columns (minutes,tokens_k,cost_usd,cost_split,agents ... usd_per_point):")
    print(f"{minutes:.0f},{tokens / 1000:.0f},{cost:.2f},{split},{agents}  ...  {per_point}")


if __name__ == "__main__":
    main(sys.argv[1:])
