#!/usr/bin/env python3
"""EP31 aggregate: same model as sim.py, seeds 1000-1099 (featured excluded).
Winner grouped by strongest START trait; stance tallies + head-to-head saved."""
import json, statistics, sys
sys.path.insert(0, ".")
import sim

SEEDS = list(range(1000, 1100))
FEATURED = None
try:
    FEATURED = json.load(open("scan_results.json"))["top_candidates"][0]["seed"]
except Exception:
    pass
assert FEATURED not in SEEDS
TRAITS = ("skill", "grit", "risk", "honesty", "luck")
STRATS = ("gambler", "schemer", "grinder", "scholar", "trader", "worker")
STANCES = ("adapter", "specialist", "gamer", "steady")
trait_wins = {t: 0 for t in TRAITS}; strat_wins = {s: 0 for s in STRATS}
stance_wins = {s: 0 for s in STANCES}
best_money = {s: [] for s in STANCES}; best_rank = {s: [] for s in STANCES}
beats = {s: 0 for s in STANCES}
margins, margin_pcts, runs = [], [], []
rule_med = {k: [] for k in ("borrowed", "wiped", "expired", "given")}
winner_given, winner_expired = [], []
for s in SEEDS:
    log = sim.run(seed=s); w = log["winner"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    stance_wins[w["stance"]] += 1
    best = {}
    for st in STANCES:
        c = [a for a in log["agents"] if a["stance"] == st]
        if c:
            b = max(c, key=lambda a: a["final_money"]); best[st] = b
            best_money[st].append(b["final_money"]); best_rank[st].append(b["final_rank"])
    if best:
        beats[max(best, key=lambda st: best[st]["final_money"])] += 1
    margins.append(log["winning_margin"]); margin_pcts.append(log["winning_margin_pct"])
    for k in rule_med: rule_med[k].append(log["rule_totals"][k])
    winner_given.append(w["given_total"]); winner_expired.append(w["expired_total"])
    runs.append({"seed": s, "winner": w["name"], "winner_stance": w["stance"],
                 "winner_strategy": w["strategy"],
                 "winner_strongest_trait": w["strongest_trait"],
                 "winner_money": w["final_money"],
                 "winning_margin": log["winning_margin"],
                 "rule_totals": log["rule_totals"],
                 "stance_counts": log["stance_counts"],
                 "best_by_stance": {st: {"name": b["name"], "money": b["final_money"],
                                         "rank": b["final_rank"]} for st, b in best.items()}})
out = {"n_runs": 100, "seeds": [1000, 1099],
       "model": f"sim.py run(seed), identical parameters; featured seed {FEATURED} excluded",
       "grouping_method": "winner classified by strongest START trait (ties: skill, grit, risk, honesty, luck)",
       "wins_by_strongest_trait": trait_wins,
       "wins_by_strategy_raw": strat_wins,
       "wins_by_stance": stance_wins,
       "stance_head_to_head": {
           "best_finisher_won_town_runs": beats,
           "median_best_finisher_money": {s: round(statistics.median(v)) if v else None for s, v in best_money.items()},
           "median_best_finisher_rank": {s: statistics.median(v) if v else None for s, v in best_rank.items()}},
       "median_rule_totals": {k: round(statistics.median(v)) for k, v in rule_med.items()},
       "median_winner_given": round(statistics.median(winner_given)),
       "median_winner_expired": round(statistics.median(winner_expired)),
       "median_winning_margin": round(statistics.median(margins)),
       "median_winning_margin_pct": round(statistics.median(margin_pcts), 2),
       "runs": runs}
json.dump(out, open("aggregate_log.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))
