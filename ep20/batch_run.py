#!/usr/bin/env python3
"""EP20 aggregate batch runner.

Runs the exact model from sim.py (same parameters: 100 agents,
$100 cash each, 6 free hours/day, unspent cash vanishes at midnight;
learners pour 35% of leftover cash into paid lessons and 65% into
goods at 88%, lenders lend 55% (5-day loans, +10% interest, 12%
default per due slice) and put 45% into goods at 88%, hoarders
convert 100% into goods at full value, spenders convert 25% into
goods at 88% and consume the rest; living cost $15/day; score =
assets + loans owed at the end of day 30) with 100 different random
seeds and tallies what happens across towns. The featured story run
(see REPRODUCE.md for the chosen seed) is NOT part of this batch.

Seeds: 1000..1099.

Winner classification for the headline stat: by the winner's STRONGEST
trait (the maximum of their five START traits; ties broken in the order
skill, grit, risk, honesty, luck) — the same rule sim.strongest_trait
applies to the featured winner. Raw winner-strategy tallies and
winner stance tallies are also saved, plus a head-to-head:
in each town, the best finisher of each stance, so the stances can
be compared directly.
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
STANCES = ("learner", "lender", "hoarder", "spender")

runs = []
trait_wins = {t: 0 for t in TRAITS}
strat_wins = {s: 0 for s in STRATS}
stance_wins = {s: 0 for s in STANCES}
stance_top_money = {s: [] for s in STANCES}  # best finisher's score per stance, per run
stance_best_rank = {s: [] for s in STANCES}  # best finisher's rank per stance, per run
stance_beats = {s: 0 for s in STANCES}       # runs where this stance's best beat every other stance's best
stance_top_rep = {s: [] for s in STANCES}    # best finisher's rep per stance, per run
winner_learn, town_learn, winner_waste, town_waste = [], [], [], []
winner_skill_gain, winner_reps = [], []
winner_lies = []
winner_assets_l, winner_loans_l = [], []
town_consumed_l, town_interest_l, town_defaults_l, town_lessons_l = [], [], [], []
margins, margin_pcts, lead_changes_l, money_lead_changes_l = [], [], [], []
lies_l, caught_l, flops_l, mean_reps, mean_skills = [], [], [], [], []
winner_learned_more_runs = winner_wasted_less_runs = 0
winner_final_leader_runs = 0
winner_follower_peaks = []
rep_buckets = {">=0.9": 0, "0.7-0.9": 0, "0.5-0.7": 0, "<0.5": 0}
bankrupt_l, deaths_l, out_l = [], [], []
best_stance_won = {s: 0 for s in STANCES}    # runs where the town's best <stance> was the winner
biggest_spender_won_runs = 0
winner_days_led_l = []

for s in SEEDS:
    log = sim.run(seed=s)
    w = log["winner"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    stance_wins[w["stance"]] += 1
    # head-to-head: best finisher of each stance in this town
    best_by_stance = {}
    for st in STANCES:
        b = log[f"best_{st}"]
        if b is not None:
            best_by_stance[st] = b
            stance_top_money[st].append(b["final_money"])
            stance_best_rank[st].append(b["final_rank"])
            stance_top_rep[st].append(b["final_rep"])
            if b["name"] == w["name"]:
                best_stance_won[st] += 1
    if best_by_stance:
        top_stance = max(best_by_stance, key=lambda st: best_by_stance[st]["final_money"])
        stance_beats[top_stance] += 1
    winner_learn.append(w["learn_per_day"])
    town_learn.append(log["town_avg_learn_per_day"])
    winner_waste.append(w["waste_per_day"])
    town_waste.append(log["town_avg_waste_per_day"])
    winner_skill_gain.append(w["skill_gain"])
    winner_reps.append(w["final_rep"])
    winner_lies.append(w["lies_told"])
    winner_assets_l.append(w["assets_end"])
    winner_loans_l.append(w["loans_end"])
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
    town_consumed_l.append(log["total_consumed"])
    town_interest_l.append(log["total_interest_earned"])
    town_defaults_l.append(log["total_defaults_lost"])
    town_lessons_l.append(log["total_lessons_spent"])
    if w["name"] == log["biggest_spender"]["name"]:
        biggest_spender_won_runs += 1
    runs.append({
        "seed": s, "winner": w["name"], "winner_strategy": w["strategy"],
        "winner_stance": w["stance"],
        "winner_assets": w["assets_end"], "winner_loans": w["loans_end"],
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
        "total_consumed": log["total_consumed"],
        "total_interest_earned": log["total_interest_earned"],
        "total_defaults_lost": log["total_defaults_lost"],
        "total_lessons_spent": log["total_lessons_spent"],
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
        "biggest_spender": log["biggest_spender"]["name"],
        "biggest_spender_consumed": log["biggest_spender"]["consumed"],
        "biggest_spender_rank": log["biggest_spender"]["final_rank"],
        "stance_counts": log["stance_counts"],
        "best_by_stance": {st: {"name": b["name"], "money": b["final_money"],
                                 "rank": b["final_rank"]} for st, b in best_by_stance.items()},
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
    "wins_by_stance": stance_wins,
    "stance_head_to_head": {
        "best_finisher_won_town_runs": stance_beats,
        "median_best_finisher_money": {st: round(statistics.median(v)) if v else None
                                       for st, v in stance_top_money.items()},
        "median_best_finisher_rank": {st: statistics.median(v) if v else None
                                      for st, v in stance_best_rank.items()},
        "median_best_finisher_rep": {st: round(statistics.median(v), 3) if v else None
                                     for st, v in stance_top_rep.items()},
    },
    "conversion": {
        "best_stance_agent_won_runs": best_stance_won,
        "biggest_spender_won_runs": biggest_spender_won_runs,
        "median_winner_assets": round(statistics.median(winner_assets_l)),
        "median_winner_loans": round(statistics.median(winner_loans_l)),
        "median_town_consumed": round(statistics.median(town_consumed_l)),
        "median_town_interest_earned": round(statistics.median(town_interest_l)),
        "median_town_defaults_lost": round(statistics.median(town_defaults_l)),
        "median_town_lessons_spent": round(statistics.median(town_lessons_l)),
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
