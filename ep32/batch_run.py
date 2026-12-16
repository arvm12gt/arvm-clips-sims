#!/usr/bin/env python3
"""EP32 aggregate: same 1,000-person town, 100 runs, seeds 1000-1099
(featured seed excluded — it is in 1-500). Winners grouped by strongest
START trait for the aggregate card footnote."""
import collections, json, statistics, sim

FEATURED_SEED = 469

def strongest_trait(a):
    t = a["traits"]
    order = [("skill", t["skill"]), ("grit", t["work_ethic"]), ("risk", t["risk"]),
             ("honesty", t["honesty"]), ("luck", t["luck"])]
    return max(order, key=lambda kv: kv[1])[0]

runs = []
wins_trait = collections.Counter()
wins_stance = collections.Counter()
wins_strategy = collections.Counter()
best_finisher = {s: [] for s in ("networker", "grinder", "monopolist", "drifter")}
for seed in range(1000, 1100):
    log = sim.run(seed)
    w = log["winner"]
    # strongest START trait: traits in log are final; skill may have grown.
    # Use start_skill for the skill slot.
    wa = dict(w); wa["traits"] = dict(w["traits"]); wa["traits"]["skill"] = w["start_skill"]
    st = strongest_trait(wa)
    wins_trait[st] += 1
    wins_stance[w["stance"]] += 1
    wins_strategy[w["strategy"]] += 1
    for s in best_finisher:
        best_finisher[s].append(log[f"top_{s}"]["money"])
    runs.append({"seed": seed, "winner": w["name"], "winner_stance": w["stance"],
                 "winner_strategy": w["strategy"], "winner_money": w["money"],
                 "winner_strongest_trait": st, "margin": log["winning_margin"],
                 "winner_followers_peak": w["followers_peak"],
                 "bankrupt": log["total_bankrupt"],
                 "median_money": log["median_final_money"],
                 "money_lead_changes": log["money_lead_changes"]})

agg = {
    "n_runs": 100, "seeds": [1000, 1099],
    "model": "sim.py run(seed), identical parameters to featured run; featured seed in 1-500, not included",
    "grouping_method": "winner classified by strongest START trait (max of five; skill at start value; ties in order skill, grit, risk, honesty, luck)",
    "wins_by_strongest_trait": {k: wins_trait.get(k, 0) for k in ("skill", "grit", "risk", "honesty", "luck")},
    "wins_by_strategy_raw": {k: wins_strategy.get(k, 0) for k in ("gambler", "schemer", "grinder", "scholar", "trader", "worker")},
    "wins_by_stance": {k: wins_stance.get(k, 0) for k in ("networker", "grinder", "monopolist", "drifter")},
    "stance_head_to_head": {
        "median_best_finisher_money": {k: int(statistics.median(v)) for k, v in best_finisher.items()}},
    "median_winning_margin": int(statistics.median(r["margin"] for r in runs)),
    "median_winner_money": int(statistics.median(r["winner_money"] for r in runs)),
    "median_winner_followers_peak": int(statistics.median(r["winner_followers_peak"] for r in runs)),
    "median_bankrupt_per_town": int(statistics.median(r["bankrupt"] for r in runs)),
    "median_town_median_money": int(statistics.median(r["median_money"] for r in runs)),
    "median_money_lead_changes": statistics.median(r["money_lead_changes"] for r in runs),
    "runs": runs,
}
with open("aggregate_log.json", "w") as f:
    json.dump(agg, f, indent=1)
print("wins_by_stance", agg["wins_by_stance"])
print("wins_by_trait", agg["wins_by_strongest_trait"])
print("median margin", agg["median_winning_margin"], "median winner $", agg["median_winner_money"])
print("median best finisher", agg["stance_head_to_head"]["median_best_finisher_money"])
