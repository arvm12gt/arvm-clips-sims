#!/usr/bin/env python3
"""EP18 aggregate batch runner.

Runs the exact model from sim.py (same parameters: 100 agents,
$100 each, 6 free hours/day, every balance public — every morning
the 5 publicly richest pay 2% of their public balance (cap $30)
into a pool split among the 5 publicly poorest; partners deal up
(sampling and follow scores scale with the speaker's perceived
public percentile); the publicly rich spot fewer lies; flaunters
pay $3/day and are perceived at 1.25x public, hiders shelter
toward 70% of their money hidden, open books do neither; 30 days;
winner is the richest agent on day 30 by TRUE money, hidden
included) with 100 different random seeds and tallies what happens
across towns. The featured story run (see REPRODUCE.md for the
chosen seed) is NOT part of this batch.

Seeds: 1000..1099.

Winner classification for the headline stat: by the winner's STRONGEST
trait (the maximum of their five START traits; ties broken in the order
skill, grit, risk, honesty, luck) — the same rule sim.strongest_trait
applies to the featured winner. Raw winner-strategy tallies and
winner posture tallies are also saved, plus a head-to-head:
in each town, the best finisher of each posture, so the postures can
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
POSTURES = ("flaunter", "hider", "open")

runs = []
trait_wins = {t: 0 for t in TRAITS}
strat_wins = {s: 0 for s in STRATS}
posture_wins = {s: 0 for s in POSTURES}
posture_top_money = {s: [] for s in POSTURES}  # best finisher's money per posture, per run
posture_best_rank = {s: [] for s in POSTURES}  # best finisher's rank per posture, per run
posture_beats = {s: 0 for s in POSTURES}       # runs where this posture's best beat every other posture's best
posture_top_rep = {s: [] for s in POSTURES}    # best finisher's rep per posture, per run
winner_learn, town_learn, winner_waste, town_waste = [], [], [], []
winner_skill_gain, winner_reps = [], []
winner_lies = []
winner_days_public_l, winner_requests_paid_l, winner_hidden_l, winner_public_l = [], [], [], []
town_requests_l, town_display_l = [], []
day1_pub_leader_ranks, day1_pub_leader_paid_l = [], []
margins, margin_pcts, lead_changes_l, money_lead_changes_l, public_lead_changes_l = [], [], [], [], []
lies_l, caught_l, flops_l, mean_reps, mean_skills = [], [], [], [], []
winner_learned_more_runs = winner_wasted_less_runs = 0
winner_final_leader_runs = 0
winner_follower_peaks = []
rep_buckets = {">=0.9": 0, "0.7-0.9": 0, "0.5-0.7": 0, "<0.5": 0}
bankrupt_l, deaths_l, out_l = [], [], []
top_flaunter_won_runs = 0
top_hider_won_runs = 0
top_open_won_runs = 0
biggest_target_won_runs = 0
day1_public_leader_won_runs = 0
winner_was_final_public_leader_runs = 0
winner_days_led_l = []

for s in SEEDS:
    log = sim.run(seed=s)
    w = log["winner"]
    trait_wins[w["strongest_trait"]] += 1
    strat_wins[w["strategy"]] += 1
    posture_wins[w["posture"]] += 1
    # head-to-head: best finisher of each posture in this town
    best_by_posture = {}
    for st in POSTURES:
        cands = [a for a in log["agents"] if a["posture"] == st]
        if cands:
            best = max(cands, key=lambda a: a["final_money"])
            best_by_posture[st] = best
            posture_top_money[st].append(best["final_money"])
            posture_best_rank[st].append(best["final_rank"])
            posture_top_rep[st].append(best["final_rep"])
    if best_by_posture:
        top_posture = max(best_by_posture, key=lambda st: best_by_posture[st]["final_money"])
        posture_beats[top_posture] += 1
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
    public_lead_changes_l.append(log["public_lead_changes"])
    lies_l.append(log["total_lies"]); caught_l.append(log["total_caught"])
    flops_l.append(log["total_flops"]); mean_reps.append(log["final_mean_rep"])
    mean_skills.append(log["final_mean_skill"])
    winner_follower_peaks.append(w["followers_peak"])
    winner_days_led_l.append(w["days_led_money"])
    bankrupt_l.append(log["total_bankrupt"])
    deaths_l.append(log["total_deaths"])
    out_l.append(log["total_out"])
    if w["name"] == log["biggest_target"]["name"]:
        biggest_target_won_runs += 1
    if log["top_flaunter"] is not None and w["name"] == log["top_flaunter"]["name"]:
        top_flaunter_won_runs += 1
    if log["top_hider"] is not None and w["name"] == log["top_hider"]["name"]:
        top_hider_won_runs += 1
    if log["top_open"] is not None and w["name"] == log["top_open"]["name"]:
        top_open_won_runs += 1
    d1 = log["day1_public_leader"]
    day1_pub_leader_ranks.append(d1["final_rank"])
    day1_pub_leader_paid_l.append(d1["requests_paid"])
    if w["name"] == d1["name"]:
        day1_public_leader_won_runs += 1
    if log["public_leader_history"][-1]["leader"] == w["name"]:
        winner_was_final_public_leader_runs += 1
    winner_days_public_l.append(w["days_public_first"])
    winner_requests_paid_l.append(w["requests_paid"])
    winner_hidden_l.append(w["final_hidden"])
    winner_public_l.append(w["final_public_money"])
    town_requests_l.append(log["total_requests_paid"])
    town_display_l.append(log["total_display_spent"])
    runs.append({
        "seed": s, "winner": w["name"], "winner_strategy": w["strategy"],
        "winner_posture": w["posture"],
        "winner_days_public_first": w["days_public_first"],
        "winner_requests_paid": w["requests_paid"],
        "winner_requests_received": w["requests_received"],
        "winner_hidden": w["final_hidden"], "winner_public_money": w["final_public_money"],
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
        "total_requests_paid": log["total_requests_paid"],
        "total_display_spent": log["total_display_spent"],
        "winning_margin": log["winning_margin"],
        "winning_margin_pct": log["winning_margin_pct"],
        "lead_changes": log["lead_changes"],
        "money_lead_changes": log["money_lead_changes"],
        "public_lead_changes": log["public_lead_changes"],
        "distinct_public_leaders": log["distinct_public_leaders"],
        "total_lies": log["total_lies"], "total_caught": log["total_caught"],
        "total_flops": log["total_flops"],
        "total_bankrupt": log["total_bankrupt"],
        "total_deaths": log["total_deaths"],
        "total_out": log["total_out"],
        "biggest_target": log["biggest_target"]["name"],
        "biggest_target_paid": log["biggest_target"]["requests_paid"],
        "biggest_target_rank": log["biggest_target"]["final_rank"],
        "day1_public_leader": d1["name"],
        "day1_public_leader_rank": d1["final_rank"],
        "day1_public_leader_paid": d1["requests_paid"],
        "posture_counts": log["posture_counts"],
        "best_by_posture": {st: {"name": b["name"], "money": b["final_money"],
                                 "rank": b["final_rank"]} for st, b in best_by_posture.items()},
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
    "wins_by_posture": posture_wins,
    "posture_head_to_head": {
        "best_finisher_won_town_runs": posture_beats,
        "median_best_finisher_money": {st: round(statistics.median(v)) if v else None
                                       for st, v in posture_top_money.items()},
        "median_best_finisher_rank": {st: statistics.median(v) if v else None
                                      for st, v in posture_best_rank.items()},
        "median_best_finisher_rep": {st: round(statistics.median(v), 3) if v else None
                                     for st, v in posture_top_rep.items()},
    },
    "visibility": {
        "biggest_target_won_runs": biggest_target_won_runs,
        "top_flaunter_won_runs": top_flaunter_won_runs,
        "top_hider_won_runs": top_hider_won_runs,
        "top_open_won_runs": top_open_won_runs,
        "day1_public_leader_won_runs": day1_public_leader_won_runs,
        "median_day1_public_leader_rank": statistics.median(day1_pub_leader_ranks),
        "median_day1_public_leader_requests_paid": round(statistics.median(day1_pub_leader_paid_l)),
        "winner_was_final_public_leader_runs": winner_was_final_public_leader_runs,
        "median_winner_days_public_first": statistics.median(winner_days_public_l),
        "median_winner_requests_paid": round(statistics.median(winner_requests_paid_l)),
        "median_winner_hidden": round(statistics.median(winner_hidden_l)),
        "median_winner_public_money": round(statistics.median(winner_public_l)),
        "median_town_requests_paid": round(statistics.median(town_requests_l)),
        "median_town_display_spent": round(statistics.median(town_display_l)),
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
    "median_public_lead_changes": statistics.median(public_lead_changes_l),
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
