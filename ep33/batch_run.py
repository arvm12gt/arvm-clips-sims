#!/usr/bin/env python3
"""EP33 aggregate batch runner.

Runs the exact model from sim.py (100 minds shuffled into 100 bodies
every morning; money stays with the mind, skill lives in the body,
reputation lives on the face; trainers train worn bodies, face-farmers
pump worn faces, hermits never deal/follow/invest at +24% solo wage,
saboteurs overwork at +8% and burn worn bodies while lying on worn
faces; richest mind on day 30 wins) with 100 different random seeds.
The featured story run is NOT in this batch.

Seeds: 1000..1099. Winner classification: by strongest START trait
(same rule as sim.strongest_trait). Raw strategy/stance tallies and a
stance head-to-head (best finisher of each stance per town) also saved.
"""
import json, statistics, sys
sys.path.insert(0, ".")
import sim

N_RUNS = 100
SEEDS = list(range(1000, 1000 + N_RUNS))
FEATURED_SEED = None
try:
    with open("scan_results.json") as f:
        FEATURED_SEED = json.load(f)["top_candidates"][0]["seed"]
except Exception:
    pass
assert FEATURED_SEED not in SEEDS, f"featured seed {FEATURED_SEED} inside batch range"

TRAITS = ("skill", "grit", "risk", "honesty", "luck")
STRATS = ("gambler", "schemer", "grinder", "scholar", "trader", "worker")
STANCES = ("trainer", "farmer", "hermit", "saboteur")

trait_wins = {t: 0 for t in TRAITS}
strat_wins = {s: 0 for s in STRATS}
stance_wins = {s: 0 for s in STANCES}
stance_top_money = {s: [] for s in STANCES}
stance_best_rank = {s: [] for s in STANCES}
margins, margin_pcts = [], []
winner_money_l, median_money_l = [], []
body_skill_end_l, face_rep_end_l = [], []
training_l, damage_l = [], []
winner_bodies_l, winner_own_days_l = [], []
money_lead_changes_l, lies_l, caught_l = [], [], []

for s in SEEDS:
    log = sim.run(seed=s)
    w = log["winner"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    stance_wins[w["stance"]] += 1
    for st in STANCES:
        cands = [a for a in log["agents"] if a["stance"] == st]
        if cands:
            best = max(cands, key=lambda a: a["final_money"])
            stance_top_money[st].append(best["final_money"])
            stance_best_rank[st].append(best["final_rank"])
    margins.append(log["winning_margin"]); margin_pcts.append(log["winning_margin_pct"])
    winner_money_l.append(w["final_money"]); median_money_l.append(log["median_final_money"])
    body_skill_end_l.append(log["mean_body_skill_end"])
    face_rep_end_l.append(log["mean_face_rep_end"])
    training_l.append(log["total_training"]); damage_l.append(log["total_damage"])
    winner_bodies_l.append(w["bodies_worn"]); winner_own_days_l.append(w["own_body_days"])
    money_lead_changes_l.append(log["money_lead_changes"])
    lies_l.append(log["total_lies"]); caught_l.append(log["total_caught"])

def med(xs): return round(statistics.median(xs), 3) if xs else None

out = {
    "seeds": [SEEDS[0], SEEDS[-1]], "n_runs": N_RUNS,
    "featured_seed_excluded": FEATURED_SEED,
    "wins_by_strongest_trait": trait_wins,
    "wins_by_strategy_raw": strat_wins,
    "wins_by_stance": stance_wins,
    "stance_head_to_head": {
        "median_best_finisher_money": {s: int(med(stance_top_money[s])) for s in STANCES},
        "median_best_finisher_rank": {s: med(stance_best_rank[s]) for s in STANCES},
    },
    "median_winning_margin": int(med(margins)),
    "median_winning_margin_pct": med(margin_pcts),
    "median_winner_money": int(med(winner_money_l)),
    "median_final_money": int(med(median_money_l)),
    "body_swap": {
        "median_mean_body_skill_end": med(body_skill_end_l),
        "median_mean_face_rep_end": med(face_rep_end_l),
        "median_total_training": med(training_l),
        "median_total_damage": med(damage_l),
        "median_winner_bodies_worn": med(winner_bodies_l),
        "median_winner_own_body_days": med(winner_own_days_l),
        "median_money_lead_changes": med(money_lead_changes_l),
        "median_lies": med(lies_l), "median_lies_caught": med(caught_l),
    },
}
with open("aggregate_log.json", "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
