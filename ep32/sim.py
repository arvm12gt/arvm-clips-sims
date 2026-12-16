#!/usr/bin/env python3
"""EP32 sim: 1,000 people, one town, 30 days.

Premise: the town grows tenfold. 1,000 residents start with $100 each,
rolled from five traits (skill, grit, risk, honesty, luck). Four ways to
play a big town:
  - NETWORKER: spends time building a follower web. Followers grow toward
    a hard cap of 150 (Dunbar's number) and each follower pays a little
    every day; upkeep eats some of it. Wage work suffers (x0.8).
  - GRINDER (anonymous): nobody knows them; they just learn. Skill rises
    daily, wages compound. Almost no followers.
  - MONOPOLIST: claims one of 50 trade niches. Each niche pays a fixed
    daily rent pool split among its occupants by skill — in a town of
    1,000 every niche is crowded, so the rent is thin and rivals matter.
  - DRIFTER: gambles a fifth of their cash every day.
Everyone pays $14/day living costs. Cash below $0 = bankrupt (out).
Winner = richest resident at the end of day 30.

The video grid shows 100 streets of 10 residents each; every cell is that
street's richest resident that day, so each face stands for 10 people and
the town winner's street always carries the crown. Daily snapshots carry
the street champions' money/rep/followers arrays, the town-wide top 5, and
per-day series for the finalists. Stances are rolled from traits only.
"""
import json, math, random, statistics, sys
from dataclasses import dataclass, field

N_AGENTS = 1000
SAMPLE = 100
DAYS = 30
START_CASH = 100.0
LIVING_COST = 14.0
FOLLOWER_CAP = 150          # Dunbar's number, hard cap in the model
FOLLOWER_PAY = 0.44         # $ per follower per day at skill 1.0-ish
FOLLOWER_UPKEEP = 0.08      # $ per follower per day
NICHES = 50
NICHE_POOL = 43.0          # $ per niche per day, split by skill share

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
LAST = ["Reed","Fox","Hale","Ward","Cole","Barnes","Ross","Kerr","Lind","Marsh"]

def pick_strategy(a):
    """Series-standard archetype label from traits (colour coding only)."""
    if a.risk > 0.68 and a.honesty < 0.45: return "schemer"
    if a.risk > 0.68: return "gambler"
    if a.skill > 0.68 and a.work_ethic > 0.55: return "scholar"
    if a.work_ethic > 0.62: return "grinder"
    if a.skill > 0.55: return "trader"
    return "worker"

def pick_stance(a):
    """Stance from traits only. Order matters; counts probed in REPRODUCE.md."""
    if a.risk > 0.72 and a.work_ethic < 0.45: return "drifter"
    if a.honesty > 0.55 and a.risk > 0.30: return "networker"
    if a.risk > 0.58 and a.honesty <= 0.55: return "monopolist"
    return "grinder"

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
    cash: float = START_CASH
    rep: float = 0.5
    followers: float = 0.0
    followers_peak: int = 0
    niche: int = -1
    bankrupt: bool = False
    death_day: object = None
    start_skill: float = 0.0
    niche_rent_total: float = 0.0
    follower_income_total: float = 0.0
    gamble_net: float = 0.0
    days_led: int = 0

    @property
    def money(self):
        return self.cash

def agent_dict(a, rank=None):
    d = {"id": a.id, "name": a.name, "strategy": a.strategy, "stance": a.stance,
         "traits": {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
                    "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
                    "luck": round(a.luck, 2)},
         "start_skill": round(a.start_skill, 2),
         "bankrupt": a.bankrupt, "death_day": a.death_day,
         "money": round(a.cash), "money_exact": round(a.cash, 2), "followers": int(a.followers),
         "followers_peak": a.followers_peak, "rep": round(a.rep, 3),
         "niche": a.niche, "niche_rent_total": round(a.niche_rent_total),
         "follower_income_total": round(a.follower_income_total),
         "gamble_net": round(a.gamble_net), "days_led": a.days_led}
    if rank is not None: d["rank"] = rank
    return d

def run(seed, days=DAYS):
    rng = random.Random(seed)
    agents = []
    for i in range(N_AGENTS):
        a = Agent(id=i, name=f"{NAMES[i % 100]} {LAST[i // 100]}",
                  skill=rng.random(), work_ethic=rng.random(), risk=rng.random(),
                  honesty=rng.random(), luck=rng.random())
        a.strategy = pick_strategy(a)
        a.stance = pick_stance(a)
        a.start_skill = a.skill
        a.rep = 0.3 + 0.4 * a.honesty
        if a.stance == "monopolist":
            a.niche = rng.randrange(NICHES)
        agents.append(a)

    daily = []
    money_leader_history = []
    leader_history = []
    hist_money = {a.id: [START_CASH] for a in agents}
    hist_fol = {a.id: [0] for a in agents}
    hist_rank = {a.id: [0] for a in agents}
    for day in range(1, days + 1):
        # niche rent shares (skill-weighted) among solvent monopolists
        niche_skill = [0.0] * NICHES
        for a in agents:
            if a.stance == "monopolist" and not a.bankrupt:
                niche_skill[a.niche] += 0.2 + a.skill
        for a in agents:
            if a.bankrupt:
                continue
            noise = 0.85 + 0.3 * rng.random() * (0.5 + a.luck)
            wage = 34.0 * (0.35 + 0.65 * a.skill) * (0.45 + 0.55 * a.work_ethic) * noise
            income = wage
            if a.stance == "networker":
                income = wage * 0.8
                growth = (FOLLOWER_CAP - a.followers) * 0.055 * (0.4 + a.honesty) * (0.6 + 0.4 * a.skill)
                a.followers = min(FOLLOWER_CAP, a.followers + growth)
                pay = a.followers * FOLLOWER_PAY * (0.6 + 0.4 * a.skill)
                a.follower_income_total += pay
                income += pay - a.followers * FOLLOWER_UPKEEP
            elif a.stance == "grinder":
                a.skill = min(1.0, a.skill + 0.02 * (0.5 + a.work_ethic))
            elif a.stance == "monopolist":
                share = (0.2 + a.skill) / niche_skill[a.niche] if niche_skill[a.niche] else 0.0
                rent = NICHE_POOL * share
                a.niche_rent_total += rent
                income = wage * 0.55 + rent
            elif a.stance == "drifter":
                income = wage * 0.6
                stake = max(0.0, a.cash) * 0.2
                if stake > 1:
                    if rng.random() < 0.44 + 0.12 * a.luck:
                        win = stake * 1.1
                        a.cash += win; a.gamble_net += win
                    else:
                        a.cash -= stake; a.gamble_net -= stake
            a.cash += income - LIVING_COST
            # reputation drifts toward honesty; small follower counts for others
            a.rep += (a.honesty - a.rep) * 0.05
            if a.stance != "networker":
                a.followers = a.rep * 8.0
            a.followers_peak = max(a.followers_peak, int(a.followers))
            if a.cash < 0:
                a.bankrupt = True
                a.cash = 0.0
        ranked = sorted(agents, key=lambda x: -x.cash)
        for pos, x in enumerate(ranked):
            hist_money[x.id].append(round(x.cash))
            hist_fol[x.id].append(int(x.followers))
            hist_rank[x.id].append(pos + 1)
        leader = ranked[0]
        leader.days_led += 1
        fol_leader = max(agents, key=lambda x: x.followers)
        money_leader_history.append({"day": day, "leader": leader.name,
                                     "leader_id": leader.id, "money": round(leader.cash)})
        leader_history.append({"day": day, "leader": fol_leader.name,
                               "followers": int(fol_leader.followers)})
        sample = [max(agents[k * 10:(k + 1) * 10], key=lambda x: x.cash)
                  for k in range(SAMPLE)]
        daily.append({
            "day": day,
            "leader": fol_leader.name, "leader_followers": int(fol_leader.followers),
            "leader_money": round(fol_leader.cash),
            "money_leader": leader.name, "money_leader_id": leader.id,
            "top5": [{"name": x.name, "id": x.id, "money": round(x.cash),
                      "stance": x.stance} for x in ranked[:5]],
            "money": [round(x.cash) for x in sample],
            "rep": [round(x.rep, 3) for x in sample],
            "followers": [int(x.followers) for x in sample],
            "bankrupt": [x.bankrupt for x in sample],
            "dead": [False] * SAMPLE,
            "median_money": round(statistics.median(x.cash for x in agents)),
            "bankrupt_count": sum(1 for x in agents if x.bankrupt),
            "max_followers": int(max(x.followers for x in agents)),
        })

    ranked = sorted(agents, key=lambda x: -x.cash)
    winner, runner = ranked[0], ranked[1]
    rank_of = {a.id: i + 1 for i, a in enumerate(ranked)}
    def top_of(stance):
        cands = [a for a in agents if a.stance == stance]
        return agent_dict(max(cands, key=lambda x: x.cash), rank_of[max(cands, key=lambda x: x.cash).id]) if cands else None
    ml = [h["leader_id"] for h in money_leader_history]
    log = {
        "seed": seed, "days": days, "n_agents": N_AGENTS, "sample_size": SAMPLE,
        "premise": ("1,000 residents start with $100 each in one town for 30 days. "
                    "Networkers build followers (hard cap 150, Dunbar's number) who pay "
                    "daily; grinders stay anonymous and learn; monopolists split fixed "
                    "niche rent pools (50 niches) by skill; drifters gamble 20% of cash "
                    "daily. Living costs $14/day; cash below $0 is bankrupt. Winner = "
                    "richest at end of day 30. The video grid shows 100 streets of 10 "
                    "residents; each cell is that street's richest resident."),
        "strategy_counts": {s: sum(1 for a in agents if a.strategy == s)
                            for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker")},
        "stance_counts": {s: sum(1 for a in agents if a.stance == s)
                          for s in ("networker", "grinder", "monopolist", "drifter")},
        "daily": daily,
        "leader_history": leader_history,
        "money_leader_history": money_leader_history,
        "money_lead_changes": sum(1 for i in range(1, len(ml)) if ml[i] != ml[i - 1]),
        "distinct_money_leaders": len(set(ml)),
        "winner_first_led_day": next((h["day"] for h in money_leader_history
                                      if h["leader_id"] == winner.id), None),
        "final_top10": [agent_dict(a, i + 1) for i, a in enumerate(ranked[:10])],
        "winner": agent_dict(winner, 1),
        "runner_up": agent_dict(runner, 2),
        "winning_margin": round(winner.cash - runner.cash),
        "winning_margin_pct": round(100.0 * (winner.cash - runner.cash) / max(1.0, winner.cash), 2),
        "top_networker": top_of("networker"), "top_grinder": top_of("grinder"),
        "top_monopolist": top_of("monopolist"), "top_drifter": top_of("drifter"),
        "most_followed": agent_dict(max(agents, key=lambda x: x.followers_peak)),
        "total_bankrupt": sum(1 for a in agents if a.bankrupt),
        "median_final_money": round(statistics.median(a.cash for a in agents)),
        "final_mean_skill": round(statistics.mean(a.skill for a in agents), 3),
        "agents": [agent_dict(max(agents[k * 10:(k + 1) * 10], key=lambda x: x.cash),
                              rank_of[max(agents[k * 10:(k + 1) * 10], key=lambda x: x.cash).id])
                   for k in range(SAMPLE)],
        "finalists_daily": {},
    }
    finalist_ids = {a.id for a in ranked[:10]}
    for st in ("networker", "grinder", "monopolist", "drifter"):
        cands = [a for a in agents if a.stance == st]
        if cands: finalist_ids.add(max(cands, key=lambda x: x.cash).id)
    finalist_ids.add(money_leader_history[0]["leader_id"])
    for a in agents:
        if a.id in finalist_ids:
            log["finalists_daily"][a.name] = {
                "id": a.id, "stance": a.stance, "strategy": a.strategy,
                "money": hist_money[a.id], "followers": hist_fol[a.id],
                "rank": hist_rank[a.id]}
    return log

if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    log = run(seed)
    with open("sim_log.json", "w") as f:
        json.dump(log, f, indent=1)
    w, r = log["winner"], log["runner_up"]
    print(f"seed {seed}: winner {w['name']} ({w['stance']}) ${w['money']} "
          f"runner {r['name']} ({r['stance']}) ${r['money']} margin ${log['winning_margin']} "
          f"stances {log['stance_counts']} bankrupt {log['total_bankrupt']} "
          f"median ${log['median_final_money']}")
