#!/usr/bin/env python3
"""
EP28 simulation: every pain in town is shared by everyone.
After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. Any pain or injury
anyone suffers is divided equally among all 100. A broken leg hurts
everyone exactly one hundredth as much. So dangerous work — which
pays far more — costs the worker almost nothing personally. The cost
lands on the whole town: shared pain is a burden everyone carries,
and a town in pain works slower.

Four stances, fixed for the month, rolled from traits (pick_stance):
  - DAREDEVIL — takes the extreme jobs: highest pay, frequent severe
    injuries whose pain is socialised across the town.
  - CALCULATOR — takes moderate-risk jobs and keeps learning; skill
    (and therefore pay) grows all month.
  - CAUTIOUS — safe jobs only, low pay, keeps learning slowly.
  - POLICER — spends half the day enforcing safety rules, which cuts
    everyone's injury rate, and earns half pay for it. The benefit is
    shared by all; the cost is theirs alone.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100. Living cost $12/day. No bankruptcy,
    no deaths; balances can finish negative. Final ranking is money
    at the end of day 30.
  - JOBS. Daily wage = (20 + 55*skill) * danger multiplier *
    productivity. Multipliers: safe 1.0, moderate 1.5, extreme 2.8,
    but the extreme premium is competed down as more daredevils chase
    the same contracts: effective extreme multiplier =
    1 + 1.8 / (1 + n_daredevils/18).
  - INJURIES. Daily injury probability / severity (pain units):
    safe 1% / 20, moderate 6% / 120, extreme 16% / 400. Skill cuts
    the probability by up to 40%. Policing cuts everyone's
    probability by a factor 1/(1 + 0.08 * n_policers).
  - SHARED PAIN. Each day's total pain is divided by 100 and added
    to a town burden that decays 15% overnight. Productivity for
    everyone = 1 / (1 + burden/60). The daredevil feels 1/100 of
    their own broken leg — and 1/100 of everyone else's.
  - LEARNING. Calculators and the cautious gain skill daily
    (+0.006 / +0.004, cap 1.0). Daredevils and policers do not.
  - FOLLOWERS / REPUTATION are readouts only: reputation drifts
    toward honesty; followers follow the money table. Neither feeds
    back into wages in this town.

One sentence: when pain is shared, danger is nearly free for the
person taking it — the town pays. The winner is the highest money
at the end of day 30.
"""
import json, math, random, statistics, sys
from dataclasses import dataclass, field

NAMES = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda","David","Elizabeth",
"William","Barbara","Richard","Susan","Joseph","Jessica","Thomas","Sarah","Charles","Karen",
"Daniel","Nancy","Matthew","Lisa","Anthony","Betty","Mark","Margaret","Donald","Sandra",
"Steven","Ashley","Paul","Kimberly","Andrew","Emily","Joshua","Michelle","Kenneth","Dorothy",
"Kevin","Amanda","Brian","Melissa","George","Deborah","Timothy","Rebecca","Ronald","Stephanie",
"Edward","Catherine","Jeffrey","Christine","Ryan","Debra","Jacob","Rachel","Gary","Carolyn",
"Nicholas","Janet","Eric","Maria","Jonathan","Olivia","Stephen","Heather","Larry","Diane",
"Justin","Julie","Scott","Joyce","Brandon","Victoria","Benjamin","Kelly","Samuel","Lauren",
"Gregory","Cheryl","Alexander","Hannah","Patrick","Jacqueline","Frank","Martha","Raymond","Gloria",
"Jack","Ann","Dennis","Teresa","Jerry","Kathryn","Tyler","Janice","Aaron","Lawrence","Ethan","Diana"]

# --- parameters (all disclosed in REPRODUCE.md) ---
START_MONEY = 100.0
LIVING_COST = 12.0
BASE_WAGE = 20.0
SKILL_WAGE = 55.0
MULT = {"safe": 1.0, "moderate": 1.5, "extreme": 2.8}
EXTREME_COMPETITION = 18.0     # premium divisor scale
INJURY = {"safe": (0.01, 20.0), "moderate": (0.06, 120.0), "extreme": (0.16, 400.0)}
POLICE_EFFECT = 0.08           # per policer
BURDEN_DECAY = 0.85
BURDEN_SCALE = 60.0
LEARN = {"calculator": 0.006, "cautious": 0.004}
JOB_OF_STANCE = {"daredevil": "extreme", "calculator": "moderate",
                 "cautious": "safe", "policer": "safe"}
DAYS = 30

def pick_strategy(a):
    if a.risk > 0.55 and a.honesty > 0.45: return "gambler"
    if a.risk > 0.55 and a.honesty < 0.45: return "schemer"
    if a.work_ethic > 0.60: return "grinder"
    if a.skill > 0.60: return "scholar"
    if a.honesty > 0.60 and a.work_ethic > 0.50: return "trader"
    return "worker"

def pick_stance(a):
    """How an agent relates to shared pain — fixed for the month,
    rolled from traits (deterministic: consumes no RNG, so the
    renderer can replay the setup draws exactly).

      - DAREDEVIL: risk > 0.60 — extreme jobs, socialised pain.
      - POLICER: honesty > 0.65 and grit > 0.50 — half pay, cuts
        everyone's injury rate.
      - CALCULATOR: skill > 0.45 — moderate jobs, keeps learning.
      - CAUTIOUS: everyone else — safe jobs."""
    if a.risk > 0.60: return "daredevil"
    if a.honesty > 0.65 and a.work_ethic > 0.50: return "policer"
    if a.skill > 0.45: return "calculator"
    return "cautious"

@dataclass
class Agent:
    id: int
    name: str
    skill: float
    work_ethic: float
    risk: float
    honesty: float
    luck: float
    strategy: str = ""
    stance: str = ""
    money: float = START_MONEY
    rep: float = 0.5
    skill_start: float = 0.0
    injuries: int = 0
    pain_caused: float = 0.0
    wages_earned: float = 0.0
    days_led: int = 0
    followers_peak: int = 0
    death_day: object = None

def strongest_trait(a):
    vals = [("skill", a.skill), ("grit", a.work_ethic), ("risk", a.risk),
            ("honesty", a.honesty), ("luck", a.luck)]
    return max(vals, key=lambda kv: kv[1])[0]

def run(seed):
    rng = random.Random(seed)
    agents = []
    for i in range(100):
        a = Agent(id=i, name=NAMES[i], skill=rng.random(), work_ethic=rng.random(),
                  risk=rng.random(), honesty=rng.random(), luck=rng.random())
        a.strategy = pick_strategy(a)
        a.stance = pick_stance(a)
        a.skill_start = a.skill
        agents.append(a)
    n_dare = sum(1 for a in agents if a.stance == "daredevil")
    n_police = sum(1 for a in agents if a.stance == "policer")
    extreme_mult = 1.0 + (MULT["extreme"] - 1.0) / (1.0 + n_dare / EXTREME_COMPETITION)
    mult = dict(MULT, extreme=extreme_mult)
    police_factor = 1.0 / (1.0 + POLICE_EFFECT * n_police)

    burden = 0.0
    daily = []
    town_pain_total = 0.0
    town_injuries = 0
    peak_burden = 0.0
    leader_name = None
    for day in range(1, DAYS + 1):
        productivity = 1.0 / (1.0 + burden / BURDEN_SCALE)
        day_pain = 0.0
        for a in agents:
            job = JOB_OF_STANCE[a.stance]
            wage = (BASE_WAGE + SKILL_WAGE * a.skill) * mult[job] * productivity
            if a.stance == "policer":
                wage *= 0.5
            # grit: hours actually worked; luck: small daily noise
            wage *= (0.75 + 0.45 * a.work_ethic)
            wage *= (0.92 + 0.16 * rng.random() * (0.5 + a.luck))
            a.money += wage - LIVING_COST
            a.wages_earned += wage
            p_inj, sev = INJURY[job]
            p_inj *= (1.0 - 0.4 * a.skill) * police_factor
            if rng.random() < p_inj:
                s = sev * (0.6 + 0.8 * rng.random())
                day_pain += s
                a.injuries += 1
                a.pain_caused += s
            if a.stance in LEARN:
                a.skill = min(1.0, a.skill + LEARN[a.stance])
            a.rep += 0.05 * (a.honesty - a.rep)
        town_pain_total += day_pain
        burden = burden * BURDEN_DECAY + day_pain / 100.0
        peak_burden = max(peak_burden, burden)
        ranked = sorted(agents, key=lambda x: -x.money)
        ranked[0].days_led += 1
        leader_name = ranked[0].name
        med = statistics.median([a.money for a in agents])
        top = ranked[0].money
        followers = []
        for a in agents:
            f = int(round(28 * max(0.0, a.money - med) / max(1.0, top - med))) if top > med else 0
            followers.append(f)
            a.followers_peak = max(a.followers_peak, f)
        daily.append({
            "day": day,
            "money": [round(a.money, 2) for a in agents],
            "rep": [round(a.rep, 4) for a in agents],
            "bankrupt": [False] * 100,
            "dead": [False] * 100,
            "followers": followers,
            "burden": round(burden, 2),
            "productivity": round(productivity, 4),
            "day_pain": round(day_pain, 1),
            "leader": leader_name,
            "top5": [{"name": x.name, "money": round(x.money), "strategy": x.strategy,
                      "stance": x.stance} for x in ranked[:5]],
        })
    town_injuries = sum(a.injuries for a in agents)
    ranked = sorted(agents, key=lambda x: -x.money)
    for r, a in enumerate(ranked, 1):
        a.rank = r
    w, ru = ranked[0], ranked[1]

    def agent_row(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "strongest_trait": strongest_trait(a),
                "skill_start": round(a.skill_start, 3), "skill_end": round(a.skill, 3),
                "grit": round(a.work_ethic, 3), "risk": round(a.risk, 3),
                "honesty": round(a.honesty, 3), "luck": round(a.luck, 3),
                "money": round(a.money, 2), "rank": a.rank,
                "injuries": a.injuries, "pain_caused": round(a.pain_caused, 1),
                "wages_earned": round(a.wages_earned, 1),
                "days_led": a.days_led, "followers_peak": a.followers_peak,
                "death_day": None}

    stance_counts = {s: sum(1 for a in agents if a.stance == s)
                     for s in ("daredevil", "calculator", "cautious", "policer")}
    best_by_stance = {}
    for s in stance_counts:
        cands = [a for a in agents if a.stance == s]
        if cands:
            b = max(cands, key=lambda x: x.money)
            best_by_stance[s] = {"name": b.name, "money": round(b.money), "rank": b.rank}
    log = {
        "seed": seed,
        "model": "EP28 shared pain: injury pain divided by 100 into a decaying town burden; productivity = 1/(1+burden/60)",
        "params": {"start_money": START_MONEY, "living_cost": LIVING_COST,
                   "mult": {k: round(v, 3) for k, v in mult.items()},
                   "injury": {k: list(v) for k, v in INJURY.items()},
                   "police_factor": round(police_factor, 4),
                   "burden_decay": BURDEN_DECAY, "burden_scale": BURDEN_SCALE},
        "stance_counts": stance_counts,
        "winner": agent_row(w),
        "runner_up": agent_row(ru),
        "winning_margin": round(w.money - ru.money, 2),
        "best_by_stance": best_by_stance,
        "town": {"total_pain": round(town_pain_total, 1),
                 "pain_per_person": round(town_pain_total / 100.0, 1),
                 "injuries": town_injuries,
                 "peak_burden": round(peak_burden, 2),
                 "final_burden": round(burden, 2),
                 "median_money": round(statistics.median([a.money for a in agents]), 2)},
        "agents": [agent_row(a) for a in agents],
        "daily": daily,
    }
    return log

if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    log = run(seed)
    with open("sim_log.json", "w") as f:
        json.dump(log, f, indent=1)
    w, ru = log["winner"], log["runner_up"]
    print("winner:", w["name"], w["strategy"], w["stance"], "$" + str(round(w["money"])))
    print("runner-up:", ru["name"], ru["strategy"], ru["stance"], "$" + str(round(ru["money"])),
          "| margin", log["winning_margin"])
    print("stances:", log["stance_counts"], "| town:", log["town"])
    print("best by stance:", log["best_by_stance"])
