#!/usr/bin/env python3
"""EP28 aggregate: run the same town 100 times (seeds 1000-1099,
featured seed 463 excluded) and summarise who wins."""
import collections, json, statistics
import sim

runs = [sim.run(seed) for seed in range(1000, 1100)]

def med(vals):
    return round(statistics.median(vals), 2) if vals else None

wins_trait = collections.Counter()
wins_strategy = collections.Counter()
wins_stance = collections.Counter()
best_money = collections.defaultdict(list)
best_rank = collections.defaultdict(list)
for log in runs:
    w = log["winner"]
    wins_trait[w["strongest_trait"]] += 1
    wins_strategy[w["strategy"]] += 1
    wins_stance[w["stance"]] += 1
    for s, b in log["best_by_stance"].items():
        best_money[s].append(b["money"])
        best_rank[s].append(b["rank"])

agg = {
    "n_runs": 100,
    "seeds": [1000, 1099],
    "model": "sim.py run(seed), identical parameters to featured run; featured seed 463 not included",
    "grouping_method": "winner classified by strongest START trait (max of the five; ties in order skill, grit, risk, honesty, luck)",
    "wins_by_strongest_trait": {t: wins_trait.get(t, 0) for t in
                                ("skill", "grit", "risk", "honesty", "luck")},
    "wins_by_strategy_raw": {s: wins_strategy.get(s, 0) for s in
                             ("gambler", "schemer", "grinder", "scholar", "trader", "worker")},
    "wins_by_stance": {s: wins_stance.get(s, 0) for s in
                       ("daredevil", "calculator", "cautious", "policer")},
    "stance_head_to_head": {
        "median_best_finisher_money": {s: round(med(best_money[s])) for s in best_money},
        "median_best_finisher_rank": {s: med(best_rank[s]) for s in best_rank},
    },
    "median_winning_margin": round(med([r["winning_margin"] for r in runs])),
    "pain": {
        "median_town_injuries": round(med([r["town"]["injuries"] for r in runs])),
        "median_pain_per_person": round(med([r["town"]["pain_per_person"] for r in runs])),
        "median_peak_burden": round(med([r["town"]["peak_burden"] for r in runs]), 1),
        "median_winner_injuries": round(med([r["winner"]["injuries"] for r in runs])),
        "median_winner_days_led": med([r["winner"]["days_led"] for r in runs]),
        "median_daredevils": round(med([r["stance_counts"]["daredevil"] for r in runs])),
        "median_policers": round(med([r["stance_counts"]["policer"] for r in runs])),
    },
}
with open("aggregate_log.json", "w") as f:
    json.dump(agg, f, indent=1)
print(json.dumps(agg, indent=1))
