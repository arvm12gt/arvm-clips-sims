#!/usr/bin/env python3
"""
EP30 aggregate: run the same champions' town 100 times (seeds
1000-1099; the featured seed is outside this range) and summarise
who wins — by playbook (stance), by start-state strongest trait,
and how often a returning named champion wins again.
"""
import json
import statistics
import sim

STANCES = ("stockpiler", "lender", "giver", "guardian", "hider", "specialist", "builder")
TRAITS = ("skill", "grit", "risk", "honesty", "luck")

def main():
    stance_wins = {s: 0 for s in STANCES}
    trait_wins = {t: 0 for t in TRAITS}
    returning_wins = 0
    returning_ranks_all = []
    returning_top10 = []
    best_returning_ranks = []
    winner_money = []
    margins = []
    winners = []
    for seed in range(1000, 1100):
        log = sim.run(seed)
        w = log["winner"]
        stance_wins[w["stance"]] += 1
        trait_wins[w["strongest_trait"]] += 1
        if w["returning"]:
            returning_wins += 1
        returning_ranks_all.extend(log["returning_ranks"].values())
        returning_top10.append(log["returning_in_top10"])
        best_returning_ranks.append(log["best_returning"]["final_rank"])
        winner_money.append(w["final_money"])
        margins.append(log["winning_margin"])
        winners.append({"seed": seed, "name": w["name"], "stance": w["stance"],
                        "returning": w["returning"], "money": w["final_money"],
                        "strongest_trait": w["strongest_trait"]})
        print(seed, w["name"], w["stance"], "returning" if w["returning"] else "",
              w["final_money"], flush=True)
    agg = {
        "runs": 100,
        "seed_range": "1000-1099",
        "stance_wins": stance_wins,
        "trait_wins_by_strongest_start_trait": trait_wins,
        "returning_champion_wins": returning_wins,
        "returning_share_of_town_pct": 21,
        "mean_returning_rank": round(statistics.mean(returning_ranks_all), 1),
        "median_returning_rank": statistics.median(returning_ranks_all),
        "mean_returning_in_top10": round(statistics.mean(returning_top10), 2),
        "median_best_returning_rank": statistics.median(best_returning_ranks),
        "winner_money_median": statistics.median(winner_money),
        "winner_money_min": min(winner_money),
        "winner_money_max": max(winner_money),
        "margin_median": statistics.median(margins),
        "winners": winners,
    }
    with open("aggregate_log.json", "w") as f:
        json.dump(agg, f, indent=1)
    print(json.dumps({k: v for k, v in agg.items() if k != "winners"}, indent=1))

if __name__ == "__main__":
    main()
