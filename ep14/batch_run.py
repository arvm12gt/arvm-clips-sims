#!/usr/bin/env python3
"""EP14 aggregate batch runner.

Runs the exact model from sim.py (same parameters: 100 agents,
$100 each, 6 free hours/day, nobody sleeps so every night brings
8 extra waking hours, spent one fixed way per agent — work / learn /
rest / play — 30 days; alertness falls with night work/learn,
recovers with rest, and low alertness cuts wages and causes costly
mistakes; winner is the richest agent on day 30) with 100 different
random seeds and tallies what happens across towns. The featured
story run (see REPRODUCE.md for the chosen seed) is NOT part of
this batch.

Seeds: 1000..1099.

Winner classification for the headline stat: by the winner's STRONGEST
trait (the maximum of their five START traits; ties broken in the order
skill, grit, risk, honesty, luck) — the same rule sim.strongest_trait
applies to the featured winner. Raw winner-strategy tallies and
winner night-behaviour tallies are also saved, plus a head-to-head:
in each town, the best finisher of each night behaviour, so the
behaviours can be compared directly.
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
BEHAVIORS = ("work", "learn", "rest", "play")

runs = []
trait_wins = {t: 0 for t in TRAITS}
strat_wins = {s: 0 for s in STRATS}
behavior_wins = {s: 0 for s in BEHAVIORS}
behavior_top_money = {s: [] for s in BEHAVIORS}  # best finisher's money per behaviour, per run
behavior_best_rank = {s: [] for s in BEHAVIORS}  # best finisher's rank per behaviour, per run
behavior_beats = {s: 0 for s in BEHAVIORS}       # runs where this behaviour's best beat every other behaviour's best
behavior_top_alertness = {s: [] for s in BEHAVIORS}  # best finisher's alertness per behaviour, per run
winner_learn, town_learn, winner_waste, town_waste = [], [], [], []
winner_skill_gain, winner_reps = [], []
winner_lies = []
winner_alertness_l, winner_mistakes_l, winner_night_income_l = [], [], []
winner_night_behavior_alertness = []
town_mistakes_l, town_mistake_cost_l, town_night_income_l = [], [], []
margins, margin_pcts, lead_changes_l, money_lead_changes_l = [], [], [], []
lies_l, caught_l, flops_l, mean_reps, mean_skills = [], [], [], [], []
winner_learned_more_runs = winner_wasted_less_runs = 0
winner_final_leader_runs = 0
winner_follower_peaks = []
rep_buckets = {">=0.9": 0, "0.7-0.9": 0, "0.5-0.7": 0, "<0.5": 0}
bankrupt_l, deaths_l, out_l = [], [], []
top_grinder_won_runs = 0
top_learner_won_runs = 0
most_mistakes_won_runs = 0
winner_days_led_l = []

for s in SEEDS:
    log = sim.run(seed=s)
    w = log["winner"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    behavior_wins[w["night_behavior"]] += 1
    # head-to-head: best finisher of each night behaviour in this town
    best_by_behavior = {}
    for st in BEHAVIORS:
        cands = [a for a in log["agents"] if a["night_behavior"] == st]
        if cands:
            best = max(cands, key=lambda a: a["final_money"])
            best_by_behavior[st] = best
            behavior_top_money[st].append(best["final_money"])
            behavior_best_rank[st].append(best["final_rank"])
            behavior_top_alertness[st].append(best["alertness"])
    if best_by_behavior:
        top_behavior = max(best_by_behavior, key=lambda st: best_by_behavior[st]["final_money"])
        behavior_beats[top_behavior] += 1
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
    money_lead_changes_l.append(log["money_lead_changes"])
    lies_l.append(log["total_lies"]); caught_l.append(log["total_caught"])
    flops_l.append(log["total_flops"]); mean_reps.append(log["final_mean_rep"])
    mean_skills.append(log["final_mean_skill"])
    winner_follower_peaks.append(w["followers_peak"])
    winner_days_led_l.append(w["days_led_money"])
    bankrupt_l.append(log["total_bankrupt"])
    deaths_l.append(log["total_deaths"])
    out_l.append(log["total_out"])
    if w["name"] == log["biggest_grinder"]["name"]:
        top_grinder_won_runs += 1
    if w["name"] == log["top_learner"]["name"]:
        top_learner_won_runs += 1
    if w["name"] == log["most_mistakes"]["name"]:
        most_mistakes_won_runs += 1
    winner_alertness_l.append(w["alertness"])
    winner_mistakes_l.append(w["mistakes"])
    winner_night_income_l.append(w["night_income"])
    town_mistakes_l.append(log["total_mistakes"])
    town_mistake_cost_l.append(log["total_mistake_cost"])
    town_night_income_l.append(log["total_night_income"])
    runs.append({
        "seed": s, "winner": w["name"], "winner_strategy": w["strategy"],
        "winner_night_behavior": w["night_behavior"],
        "winner_alertness": w["alertness"],
        "winner_mistakes": w["mistakes"],
        "winner_night_income": w["night_income"],
        "winner_strongest_trait": w["strongest_trait"],
        "winner_money": w["final_money"], "winner_rep": w["final_rep"],
        "winner_lies_told": w["lies_told"],
        "winner_learn_per_day": w["learn_per_day"],
        "town_avg_learn_per_day": log["town_avg_learn_per_day"],
        "winner_waste_per_day": w["waste_per_day"],
        "town_avg_waste_per_day": log["town_avg_waste_per_day"],
        "winner_skill_gain": w["skill_gain"],
        "winner_skill_start": w["skill_start"], "winner_skill_end": w["skill_end"],
        "winner_followers_peak": w["followers_peak"],
        "winner_days_led_money": w["days_led_money"],
        "total_mistakes": log["total_mistakes"],
        "total_mistake_cost": log["total_mistake_cost"],
        "total_night_income": log["total_night_income"],
        "winning_margin": log["winning_margin"],
        "winning_margin_pct": log["winning_margin_pct"],
        "lead_changes": log["lead_changes"],
        "money_lead_changes": log["money_lead_changes"],
        "distinct_money_leaders": log["distinct_money_leaders"],
        "total_lies": log["total_lies"], "total_caught": log["total_caught"],
        "total_flops": log["total_flops"],
        "total_bankrupt": log["total_bankrupt"],
        "total_deaths": log["total_deaths"],
        "total_out": log["total_out"],
        "biggest_grinder": log["biggest_grinder"]["name"],
        "biggest_grinder_night_income": log["biggest_grinder"]["night_income"],
        "biggest_grinder_rank": log["biggest_grinder"]["final_rank"],
        "most_mistakes": log["most_mistakes"]["name"],
        "most_mistakes_count": log["most_mistakes"]["mistakes"],
        "most_mistakes_rank": log["most_mistakes"]["final_rank"],
        "behavior_counts": log["behavior_counts"],
        "best_by_behavior": {st: {"name": b["name"], "money": b["final_money"],
                                   "rank": b["final_rank"]} for st, b in best_by_behavior.items()},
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
    "wins_by_night_behavior": behavior_wins,
    "night_behavior_head_to_head": {
        "best_finisher_won_town_runs": behavior_beats,
        "median_best_finisher_money": {st: round(statistics.median(v)) if v else None
                                       for st, v in behavior_top_money.items()},
        "median_best_finisher_rank": {st: statistics.median(v) if v else None
                                      for st, v in behavior_best_rank.items()},
        "median_best_finisher_alertness": {st: round(statistics.median(v), 3) if v else None
                                           for st, v in behavior_top_alertness.items()},
    },
    "night": {
        "top_grinder_won_runs": top_grinder_won_runs,
        "top_learner_won_runs": top_learner_won_runs,
        "most_mistakes_won_runs": most_mistakes_won_runs,
        "median_winner_alertness": round(statistics.median(winner_alertness_l), 3),
        "median_winner_mistakes": statistics.median(winner_mistakes_l),
        "median_winner_night_income": round(statistics.median(winner_night_income_l)),
        "median_mistakes_per_town": statistics.median(town_mistakes_l),
        "median_mistake_cost_per_town": round(statistics.median(town_mistake_cost_l)),
        "median_night_income_per_town": round(statistics.median(town_night_income_l)),
        "median_winner_days_led_money": statistics.median(winner_days_led_l),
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
    "median_money_lead_changes": statistics.median(money_lead_changes_l),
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
