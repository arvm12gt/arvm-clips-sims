#!/usr/bin/env python3
"""EP11 aggregate batch runner.

Runs the exact model from sim.py (same parameters: 100 agents,
$100 each, one shared wallet of $12,000, 6 free hours/day each,
30 days; anyone can take from the wallet, anyone can give back;
taking above the $5/day fair share costs reputation; when the
wallet is down to its last $200 it is functionally dry) with 100
different random seeds and tallies what happens across towns. The
featured story run (see REPRODUCE.md for the chosen seed) is NOT
part of this batch.

Seeds: 1000..1099.

Winner classification for the headline stat: by the winner's STRONGEST
trait (the maximum of their five START traits; ties broken in the order
skill, grit, risk, honesty, luck) — the same rule sim.strongest_trait
applies to the featured winner. Raw winner-strategy tallies are also
saved, so nothing is hidden by the grouping.

Headline question of this episode — who ends richest when everyone
shares one wallet? The batch counts how often the wallet runs dry,
how often the biggest taker wins, how often the winner gave back,
and whether taking hard early pays or the town's trust does.
"""
import json, statistics, sys
sys.path.insert(0, ".")
import sim

N_RUNS = 100
SEEDS = list(range(1000, 1000 + N_RUNS))
FEATURED_SEED = None  # set from scan_results.json at run time; must not be in SEEDS
try:
    with open("scan_results.json") as f:
        FEATURED_SEED = json.load(f)["top_candidates"][0]["seed"]
except Exception:
    pass
assert FEATURED_SEED not in SEEDS, f"featured seed {FEATURED_SEED} inside batch range"

TRAITS = ("skill", "grit", "risk", "honesty", "luck")
STRATS = ("gambler", "schemer", "grinder", "scholar", "trader", "worker")

runs = []
trait_wins = {t: 0 for t in TRAITS}
strat_wins = {s: 0 for s in STRATS}
winner_learn, town_learn, winner_waste, town_waste = [], [], [], []
winner_skill_gain, winner_reps = [], []
winner_lies = []
margins, margin_pcts, lead_changes_l = [], [], []
lies_l, caught_l, flops_l, mean_reps, mean_skills = [], [], [], [], []
winner_learned_more_runs = winner_wasted_less_runs = 0
winner_final_leader_runs = 0
winner_follower_peaks = []
rep_buckets = {">=0.9": 0, "0.7-0.9": 0, "0.5-0.7": 0, "<0.5": 0}
bankrupt_l, deaths_l, out_l = [], [], []
first_death_l = []
pot_dry_runs = 0
pot_dry_days = []
biggest_taker_won_runs = 0
biggest_taker_took_l = []
winner_took_l = []
winner_gave_l = []
winner_gave_runs = 0      # winner gave back > $0
winner_took_less_than_taker_runs = 0
winner_took_less_than_median_runs = 0
schemer_won_runs = 0
contributor_won_runs = 0  # winner is the top contributor
winner_dead_runs = 0       # should be 0 by construction (winner is richest alive)

for s in SEEDS:
    log = sim.run(seed=s)
    w = log["winner"]
    bl = log["biggest_liar"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    winner_learn.append(w["learn_per_day"])
    town_learn.append(log["town_avg_learn_per_day"])
    winner_waste.append(w["waste_per_day"])
    town_waste.append(log["town_avg_waste_per_day"])
    winner_skill_gain.append(w["skill_gain"])
    winner_reps.append(w["final_rep"])
    winner_lies.append(w["lies_told"])
    if w["learn_per_day"] > log["town_avg_learn_per_day"]:
        winner_learned_more_runs += 1
    if w["waste_per_day"] < log["town_avg_waste_per_day"]:
        winner_wasted_less_runs += 1
    if w["final_rep"] >= 0.9: rep_buckets[">=0.9"] += 1
    elif w["final_rep"] >= 0.7: rep_buckets["0.7-0.9"] += 1
    elif w["final_rep"] >= 0.5: rep_buckets["0.5-0.7"] += 1
    else: rep_buckets["<0.5"] += 1
    if log["final_leader"]["name"] == w["name"]:
        winner_final_leader_runs += 1
    margins.append(log["winning_margin"]); margin_pcts.append(log["winning_margin_pct"])
    lead_changes_l.append(log["lead_changes"])
    lies_l.append(log["total_lies"]); caught_l.append(log["total_caught"])
    flops_l.append(log["total_flops"]); mean_reps.append(log["final_mean_rep"])
    mean_skills.append(log["final_mean_skill"])
    winner_follower_peaks.append(w["followers_peak"])
    bankrupt_l.append(log["total_bankrupt"])
    deaths_l.append(log["total_deaths"])
    out_l.append(log["total_out"])
    if log["first_death_day"] is not None:
        first_death_l.append(log["first_death_day"])
    if log["pot_dry_day"] is not None:
        pot_dry_runs += 1
        pot_dry_days.append(log["pot_dry_day"])
    bt = log["biggest_taker"]
    biggest_taker_took_l.append(bt["taken_total"])
    winner_took_l.append(w["taken_total"])
    winner_gave_l.append(w["given_total"])
    if w["name"] == bt["name"]:
        biggest_taker_won_runs += 1
    if w["given_total"] > 0:
        winner_gave_runs += 1
    if w["taken_total"] < bt["taken_total"]:
        winner_took_less_than_taker_runs += 1
    if w["taken_total"] <= log["median_taken_total"]:
        winner_took_less_than_median_runs += 1
    if w["name"] == log["top_contributor"]["name"]:
        contributor_won_runs += 1
    if w["strategy"] == "schemer":
        schemer_won_runs += 1
    if w["dead"] or w["bankrupt"]:
        winner_dead_runs += 1
    runs.append({
        "seed": s, "winner": w["name"], "winner_strategy": w["strategy"],
        "winner_strongest_trait": w["strongest_trait"],
        "winner_money": w["final_money"], "winner_rep": w["final_rep"],
        "winner_lies_told": w["lies_told"],
        "winner_learn_per_day": w["learn_per_day"],
        "town_avg_learn_per_day": log["town_avg_learn_per_day"],
        "winner_waste_per_day": w["waste_per_day"],
        "town_avg_waste_per_day": log["town_avg_waste_per_day"],
        "winner_skill_gain": w["skill_gain"],
        "winner_followers_peak": w["followers_peak"],
        "winning_margin": log["winning_margin"],
        "winning_margin_pct": log["winning_margin_pct"],
        "lead_changes": log["lead_changes"],
        "distinct_leaders": log["distinct_leaders"],
        "total_lies": log["total_lies"], "total_caught": log["total_caught"],
        "total_flops": log["total_flops"],
        "total_bankrupt": log["total_bankrupt"],
        "total_deaths": log["total_deaths"],
        "total_out": log["total_out"],
        "first_death_day": log["first_death_day"],
        "winner_taken_total": w["taken_total"],
        "winner_given_total": w["given_total"],
        "pot_dry_day": log["pot_dry_day"],
        "total_taken": log["total_taken"],
        "total_given": log["total_given"],
        "biggest_taker": bt["name"],
        "biggest_taker_taken": bt["taken_total"],
        "biggest_taker_rank": bt["final_rank"],
        "biggest_taker_money": bt["final_money"],
        "top_contributor": log["top_contributor"]["name"],
        "top_contributor_given": log["top_contributor"]["given_total"],
        "biggest_liar": bl["name"],
        "biggest_liar_lies": bl["lies_told"],
        "biggest_liar_rank": bl["final_rank"],
        "biggest_liar_dead": bl["dead"],
        "biggest_liar_death_day": bl["death_day"],
        "biggest_liar_money": bl["final_money"],
        "top_schemer": log["top_schemer"]["name"] if log["top_schemer"] else None,
        "top_schemer_lies": log["top_schemer"]["lies_told"] if log["top_schemer"] else None,
        "top_schemer_dead": log["top_schemer"]["dead"] if log["top_schemer"] else None,
        "top_schemer_death_day": log["top_schemer"]["death_day"] if log["top_schemer"] else None,
    })
    if s % 25 == 0: print(f"...{s} runs done", flush=True)

out = {
    "n_runs": N_RUNS,
    "seeds": [SEEDS[0], SEEDS[-1]],
    "model": "sim.py run(seed), identical parameters to featured run; featured seed "
             f"{FEATURED_SEED} not included",
    "grouping_method": "winner classified by strongest START trait (max of the five; ties in order skill, grit, risk, honesty, luck)",
    "wins_by_strongest_trait": trait_wins,
    "wins_by_strategy_raw": strat_wins,
    "wallet": {
        "pot_dry_runs": pot_dry_runs,
        "median_pot_dry_day": statistics.median(pot_dry_days) if pot_dry_days else None,
        "median_deaths_per_town": statistics.median(deaths_l),
        "median_first_death_day": statistics.median(first_death_l) if first_death_l else None,
        "median_out_per_town": statistics.median(out_l),
        "biggest_taker_won_runs": biggest_taker_won_runs,
        "winner_took_less_than_taker_runs": winner_took_less_than_taker_runs,
        "winner_took_less_than_median_runs": winner_took_less_than_median_runs,
        "winner_gave_runs": winner_gave_runs,
        "contributor_won_runs": contributor_won_runs,
        "schemer_won_runs": schemer_won_runs,
        "median_biggest_taker_took": statistics.median(biggest_taker_took_l),
        "median_winner_took": statistics.median(winner_took_l),
        "median_winner_gave": statistics.median(winner_gave_l),
        "median_winner_lies_told": statistics.median(winner_lies),
        "winner_dead_or_bankrupt_runs": winner_dead_runs,
    },
    "winner_learn": {
        "median_winner_learn_per_day": round(statistics.median(winner_learn), 2),
        "median_town_avg_learn_per_day": round(statistics.median(town_learn), 2),
        "winner_learned_more_than_town_avg_runs": winner_learned_more_runs,
    },
    "winner_waste": {
        "median_winner_waste_per_day": round(statistics.median(winner_waste), 2),
        "median_town_avg_waste_per_day": round(statistics.median(town_waste), 2),
        "winner_wasted_less_than_town_avg_runs": winner_wasted_less_runs,
    },
    "winner_skill_gain": {
        "median_winner_skill_gain": round(statistics.median(winner_skill_gain), 3),
    },
    "winner_reputation": {
        "median_winner_rep": round(statistics.median(winner_reps), 3),
        "distribution_buckets": rep_buckets,
    },
    "median_winning_margin": round(statistics.median(margins)),
    "median_winning_margin_pct": round(statistics.median(margin_pcts), 2),
    "winner_is_final_leader_runs": winner_final_leader_runs,
    "median_lead_changes": statistics.median(lead_changes_l),
    "median_winner_followers_peak": statistics.median(winner_follower_peaks),
    "median_bankrupt_per_town": statistics.median(bankrupt_l),
    "mean_lies_per_town": round(statistics.mean(lies_l)),
    "mean_caught_per_town": round(statistics.mean(caught_l)),
    "mean_flops_per_town": round(statistics.mean(flops_l), 1),
    "mean_final_mean_rep": round(statistics.mean(mean_reps), 3),
    "mean_final_mean_skill": round(statistics.mean(mean_skills), 3),
    "runs": runs,
}
with open("aggregate_log.json", "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))
