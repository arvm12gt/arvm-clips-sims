#!/usr/bin/env python3
"""
EP33 simulation: everyone wakes up in a different body every morning.
After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. Every morning the
100 minds are shuffled into the 100 bodies at random. The rules of
what travels and what stays:

  - MONEY stays with the MIND. Your bank account is yours, whichever
    body you wake up in. Score = cash on day 30.
  - SKILL lives in the BODY. Trained hands stay trained — but
    tomorrow a stranger wakes up in them. Your wage depends on the
    skill of the body you woke in, plus your own grit. Learning
    trains the body you are wearing, not you.
  - REPUTATION lives on the FACE. Deals, help and caught lies move
    the reputation of the face you are wearing. Tomorrow someone
    else wears your good name — or your bad one. People follow
    faces, because faces are all they can see.

Four stances, fixed for the month, rolled from risk and honesty only
(never from skill or grit, the wage traits — see pick_stance):

  - TRAINER — trains whatever body they wake in (extra learn hours).
    The skill mostly leaks to strangers; the same-day wage gain is
    all they keep.
  - FARMER (face-farmer) — helps and networks to pump the reputation
    of the face they wear today, harvesting followers today. The
    good name leaks to tomorrow's wearer.
  - HERMIT — never deals, never follows, never invests in body or
    face. Works solo extra hours (+24% wage) and free-rides on
    bodies and faces other people improved.
  - SABOTEUR — overworks the body (+8% wage today, body skill
    burned down every evening) and lies freely: the reputation hit
    lands on a face someone else wears tomorrow.

The rest of the economy is the same base as EP01-EP30: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), deals,
listening, following faces, leader share, projects can flop.
No bankruptcy, no deaths. Winner = most cash at end of day 30.
"""
import json, random
from dataclasses import dataclass

SEED = 397   # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- body-swap mechanics ----
HERMIT_WAGE_MULT = 1.24    # extra solo hours, never follows/deals
SABOTEUR_WAGE_MULT = 1.08  # overworking today's body
SABOTEUR_BURN = 0.020      # body skill burned per evening
SABOTEUR_LIE_BOOST = 0.15  # extra lie probability
BODY_SKILL_FLOOR = 0.05

# ---- wages / learn (same base economy as EP01-EP30) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0
LEARN_RATE = 0.008
SCHOLAR_DEAL_FLOOR = 0.55

# ---- deals / listening / following ----
DEAL_COST = 1
DEALS_HEARD = 6
FOLLOW_THRESHOLD = 0.30
LOYALTY_BONUS = 0.04
REP_HEAR_WEIGHT = 0.20
FOLLOW_REP_WEIGHT = 0.35
LIE_BASE, LIE_RISK = 0.15, 0.60
REP_LIE_CAUGHT = 0.05
DETECT_BASE, DETECT_SKILL = 0.08, 0.35
DETECT_ATTENTION, DETECT_LIE = 0.02, 0.25
EXPOSED_DISCOUNT = 0.80
COORD_SKILL_BONUS = 0.30
COORD_CROWD_DIVISOR = 30.0
LEADER_SHARE = 0.10
LEADER_SHARE_DIVISOR = 20.0
LEADER_CROWD_BONUS = 0.02
LEADER_CROWD_CAP = 15
RALLY_BOOST = 0.08
FLOP_NOISE = 0.12
FLOP_THRESHOLD = 0.50
SCORE_CROWD_DIVISOR = 60.0
FLOP_OUTPUT = 0.70
REP_FLOP = 0.02
REP_HONEST_DEAL = 0.01
REP_COORD_DAY = 0.01
REP_TRUST_HONEST = 0.012
REP_TRUST_CHEAP = 0.004
FLATTERY_P, REP_FLATTERY = 0.15, 0.02

FIRST = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda","David","Elizabeth",
"William","Barbara","Richard","Susan","Joseph","Jessica","Thomas","Sarah","Charles","Karen",
"Daniel","Nancy","Matthew","Lisa","Anthony","Betty","Mark","Margaret","Donald","Sandra",
"Steven","Ashley","Paul","Kimberly","Andrew","Emily","Joshua","Michelle","Kenneth","Dorothy",
"Kevin","Amanda","Brian","Melissa","George","Deborah","Timothy","Rebecca","Ronald","Stephanie",
"Edward","Catherine","Jeffrey","Christine","Ryan","Debra","Jacob","Rachel","Gary","Carolyn",
"Nicholas","Janet","Eric","Maria","Jonathan","Olivia","Stephen","Heather","Larry","Diane",
"Justin","Julie","Scott","Joyce","Brandon","Victoria","Benjamin","Kelly","Samuel","Lauren",
"Gregory","Cheryl","Alexander","Hannah","Patrick","Jacqueline","Frank","Martha","Raymond","Gloria",
"Jack","Ann","Dennis","Teresa","Jerry","Kathryn","Tyler","Janice","Aaron","Lawrence","Ethan","Diana"]

DAY_PLAN = {
    "gambler":  (0, 2, 1, 0, 2),
    "schemer":  (0, 2, 1, 0, 2),
    "grinder":  (3, 1, 0, 1, 0),
    "scholar":  (2, 1, 1, 1, 0),
    "trader":   (0, 2, 1, 1, 0),
    "worker":   (1, 1, 1, 1, 1),
}

def pick_strategy(a):
    if a.risk > 0.55 and a.honesty > 0.45: return "gambler"
    if a.risk > 0.55 and a.honesty < 0.45: return "schemer"
    if a.work_ethic > 0.60: return "grinder"
    if a.skill > 0.60: return "scholar"
    if a.honesty > 0.60 and a.work_ethic > 0.50: return "trader"
    return "worker"

def pick_stance(a):
    """Rolled from risk and honesty only (deterministic, no RNG).
      - SABOTEUR: risk > 0.55 and honesty < 0.50 — burns the body,
        lies on the face.
      - FARMER: honesty > 0.55 and risk > 0.35 — pumps today's face.
      - TRAINER: honesty >= 0.50 and risk <= 0.35 — trains the body.
      - HERMIT: everyone else — invests in nothing, free-rides."""
    if a.risk > 0.55 and a.honesty < 0.50: return "saboteur"
    if a.honesty > 0.55 and a.risk > 0.35: return "farmer"
    if a.honesty >= 0.50 and a.risk <= 0.35: return "trainer"
    return "hermit"

def day_plan(a):
    """(learn, deal, network, help, waste) hours, stance-adjusted."""
    nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
    if a.stance == "trainer":
        nlearn += 2
        nwaste = max(0, nwaste - 1); nnet = max(0, nnet - 1)
    elif a.stance == "farmer":
        nhelp += 2; nnet += 1
        nlearn = max(0, nlearn - 1); nwaste = 0
    elif a.stance == "hermit":
        ndeal = 0; nnet = 0; nhelp = 0
    elif a.stance == "saboteur":
        ndeal += 1; nwaste = max(0, nwaste - 1)
    return nlearn, ndeal, nnet, nhelp, nwaste

@dataclass
class Agent:
    id: int
    name: str
    skill: float          # skill trait = skill of the body they were born in
    work_ethic: float
    risk: float
    honesty: float
    luck: float
    strategy: str = ""
    stance: str = ""
    money: float = START_MONEY
    body: int = -1        # body worn today
    worn_skill: float = 0.0
    rep: float = 0.5      # reputation of the face worn today (snapshot)
    bankrupt: bool = False
    bankrupt_day: int = -1
    dead: bool = False
    death_day: int = -1
    death_cause: str = ""
    wage_today: float = 0.0
    lies_today: int = 0
    peak_money: float = START_MONEY
    skill_start: float = 0.0
    leader_id: int = -1
    followers_yesterday: int = 0
    network_today: int = 0
    unspent: int = 0
    hours_spent: int = 0
    learn_hours: int = 0
    waste_hours: int = 0
    deals: int = 0
    network: int = 0
    helps: int = 0
    lies_told: int = 0
    lies_caught: int = 0
    followers_peak: int = 0
    days_as_leader: int = 0
    leadership_income: float = 0.0
    follower_bonus_earned: float = 0.0
    projects_led: int = 0
    projects_flopped: int = 0
    # ---- body-swap bookkeeping ----
    own_body_days: int = 0
    bodies_worn: int = 0        # distinct bodies worn (set size at end)
    worn_skill_sum: float = 0.0
    worn_rep_sum: float = 0.0
    training_given: float = 0.0  # skill points added to bodies worn
    damage_done: float = 0.0     # skill points burned off bodies worn
    rep_given: float = 0.0       # net reputation added to faces worn
    days_led_money: int = 0
    money_rank_day1: int = 0

def trait_dict(a):
    return {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
            "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
            "luck": round(a.luck, 2)}

def strongest_trait(a):
    vals = [("skill", a.skill_start), ("grit", a.work_ethic), ("risk", a.risk),
            ("honesty", a.honesty), ("luck", a.luck)]
    return max(vals, key=lambda kv: kv[1])[0]

def run(seed=SEED):
    rng = random.Random(seed)
    agents = []
    for i in range(N):
        skill = rng.random(); grit = rng.random(); risk = rng.random()
        hon = rng.random(); luck = rng.random()
        agents.append(Agent(id=i, name=FIRST[i], skill=skill, work_ethic=grit,
                            risk=risk, honesty=hon, luck=luck))
    # bodies: body i starts with agent i's skill trait; every face rep 0.5
    body_skill = [a.skill for a in agents]
    face_rep = [0.5] * N
    body_skill_start = body_skill[:]
    worn_sets = [set() for _ in agents]
    for a in agents:
        a.strategy = pick_strategy(a)
        a.stance = pick_stance(a)
        a.skill_start = a.skill

    def add_rep(a, delta):
        """Reputation moves land on the FACE being worn."""
        old = face_rep[a.body]
        face_rep[a.body] = max(0.02, min(1.0, old + delta))
        a.rep_given += face_rep[a.body] - old
        a.rep = face_rep[a.body]

    events, daily = [], []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = total_deals = total_flops = 0
    total_training = total_damage = 0.0
    leader_history, money_leader_history = [], []

    for day in range(1, DAYS + 1):
        active = agents[:]
        for a in agents:
            a.lies_today = 0
        # ---- morning: minds shuffle into bodies ----
        perm = list(range(N)); rng.shuffle(perm)
        for a in agents:
            a.body = perm[a.id]
            worn_sets[a.id].add(a.body)
            if a.body == a.id: a.own_body_days += 1
            a.worn_skill = body_skill[a.body]
            a.rep = face_rep[a.body]
            a.worn_skill_sum += a.worn_skill
            a.worn_rep_sum += a.rep
        swapped = sum(1 for a in agents if a.body != a.id)

        # ---- day phase: learn (trains the body) + deals ----
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = day_plan(a)
            if nlearn:
                gain = LEARN_RATE * nlearn * (0.5 + a.work_ethic)
                old = body_skill[a.body]
                body_skill[a.body] = min(1.0, old + gain)
                a.training_given += body_skill[a.body] - old
                total_training += body_skill[a.body] - old
                a.worn_skill = body_skill[a.body]
                a.learn_hours += nlearn; day_learn += nlearn
            nnet_eff = nnet if a.followers_yesterday > 0 else 0
            made = 0
            for _ in range(ndeal):
                q = min(1.0, 0.20 + 0.60 * a.worn_skill + 0.20 * rng.random())
                if a.strategy == "scholar" and q < SCHOLAR_DEAL_FLOOR:
                    continue
                lie_p = (1 - a.honesty) * (0.4 + 0.6 * a.risk)
                if a.stance == "saboteur": lie_p = min(0.95, lie_p + SABOTEUR_LIE_BOOST)
                lying = rng.random() < lie_p
                if lying:
                    L = (LIE_BASE + LIE_RISK * a.risk) * rng.uniform(0.5, 1.2)
                    claim = min(1.2, q * (1 + L))
                    a.lies_told += 1; a.lies_today += 1; total_lies += 1
                else:
                    L = 0.0; claim = q
                deals.append({"speaker": a, "q": q, "claim": claim,
                              "lying": lying, "L": L, "exposed": False})
                made += 1
            spent = min(nlearn + made * DEAL_COST + nnet_eff + nhelp + nwaste, FREE_HOURS)
            a.hours_spent += spent; day_hours += spent
            a.waste_hours += nwaste; day_waste += nwaste
            a.deals += made; a.network += nnet_eff; a.helps += nhelp
            a.network_today = nnet_eff
            a.unspent = FREE_HOURS - spent
            for _ in range(nhelp):
                if a.honesty > 0.5:
                    add_rep(a, REP_TRUST_HONEST)
                else:
                    if rng.random() < FLATTERY_P:
                        add_rep(a, -REP_FLATTERY)
                    else:
                        add_rep(a, REP_TRUST_CHEAP)
        total_hours += day_hours; total_learn += day_learn
        total_waste += day_waste; total_deals += len(deals)

        # ---- listening & following (faces are what people see) ----
        made_count = {}
        for p in deals:
            made_count[p["speaker"].id] = made_count.get(p["speaker"].id, 0) + 1
        weights = [(REP_HEAR_WEIGHT + face_rep[p["speaker"].body]) * (4.0 / made_count[p["speaker"].id])
                   for p in deals]
        wsum = sum(weights)
        followers = {a.id: [] for a in active}
        for a in active:
            if a.stance == "hermit":
                a.leader_id = -1
                continue
            heard = []
            if deals and wsum > 0:
                idxs = set(); tries = 0
                while len(idxs) < min(DEALS_HEARD, len(deals)) and tries < 40:
                    tries += 1
                    x = rng.random() * wsum
                    for j, w in enumerate(weights):
                        x -= w
                        if x <= 0:
                            idxs.add(j); break
                heard = [deals[j] for j in idxs]
            if a.leader_id >= 0:
                for p in deals:
                    if p["speaker"].id == a.leader_id and p not in heard:
                        heard.append(p)
            best = None; best_score = FOLLOW_THRESHOLD
            for p in heard:
                sp = p["speaker"]
                if sp is a:
                    continue
                if p["lying"] and not p["exposed"]:
                    pd = min(0.90, max(0.02, DETECT_BASE + DETECT_SKILL * a.worn_skill
                                        + DETECT_ATTENTION * a.unspent + DETECT_LIE * p["L"]))
                    if rng.random() < pd:
                        p["exposed"] = True
                        add_rep(sp, -(REP_LIE_CAUGHT + 0.10 * p["L"]))
                        sp.lies_caught += 1; total_caught += 1
                        if p["L"] >= 0.45:
                            events.append({"day": day, "type": "exposed", "who": sp.name,
                                           "detail": f"{sp.name} caught lying in {FIRST[sp.body]}'s body"})
                perceived = p["q"] * EXPOSED_DISCOUNT if p["exposed"] else p["claim"]
                perceived = min(1.0, perceived)
                score = perceived * (FOLLOW_REP_WEIGHT + (1 - FOLLOW_REP_WEIGHT) * face_rep[sp.body])
                score /= 1.0 + sp.followers_yesterday / SCORE_CROWD_DIVISOR
                if sp.id == a.leader_id:
                    score += LOYALTY_BONUS
                if score > best_score:
                    best_score = score; best = sp
            a.leader_id = best.id if best is not None else -1
            if best is not None:
                followers[best.id].append(a)
        for p in deals:
            if not p["lying"] and p["q"] >= 0.5 and not p["exposed"]:
                add_rep(p["speaker"], REP_HONEST_DEAL)

        # ---- work phase: wages from the worn body + own grit ----
        realised_q = {}
        for a in active:
            if not followers.get(a.id):
                continue
            ldeal = next((p for p in deals if p["speaker"] is a), None)
            realised_q[a.id] = (ldeal["q"] + rng.uniform(-FLOP_NOISE, FLOP_NOISE)) if ldeal else 0.5
        rally_mult = {}
        for a in active:
            fols = followers.get(a.id, [])
            if fols and a.network_today > 0:
                rally_mult[a.id] = 1.0 + RALLY_BOOST * a.network_today * (0.5 + face_rep[a.body])
        for a in active:
            mult = 1.0
            if a.stance == "hermit": mult = HERMIT_WAGE_MULT
            elif a.stance == "saboteur": mult = SABOTEUR_WAGE_MULT
            wage = (WAGE_BASE + WAGE_SKILL * a.worn_skill) * (0.5 + 0.8 * a.work_ethic) \
                   * mult * rng.uniform(0.85, 1.15)
            a.wage_today = wage
            if a.leader_id >= 0:
                leader = agents[a.leader_id]
                fols = followers.get(leader.id, [])
                realised = realised_q.get(leader.id, 0.5)
                flop = realised < FLOP_THRESHOLD
                crowd = 1.0 + len(fols) / COORD_CROWD_DIVISOR
                out = wage * (1 + COORD_SKILL_BONUS * leader.worn_skill / crowd)
                out *= rally_mult.get(leader.id, 1.0)
                if flop: out *= FLOP_OUTPUT
                share_rate = LEADER_SHARE / (1.0 + len(fols) / LEADER_SHARE_DIVISOR)
                keep = out * (1 - share_rate); share = out * share_rate
                a.money += keep - LIVING_COST
                a.follower_bonus_earned += keep - wage
                leader.money += share; leader.leadership_income += share
                if flop and a is fols[0]:
                    leader.projects_flopped += 1; total_flops += 1
                    add_rep(leader, -REP_FLOP)
            else:
                a.money += wage - LIVING_COST
        for a in active:
            fols = followers.get(a.id, [])
            if fols:
                a.projects_led += 1
                a.followers_peak = max(a.followers_peak, len(fols))
                a.money += (WAGE_BASE + WAGE_SKILL * a.worn_skill) * 0.3 \
                           * LEADER_CROWD_BONUS * min(len(fols), LEADER_CROWD_CAP)
                if realised_q.get(a.id, 0.5) >= 0.5:
                    add_rep(a, REP_COORD_DAY * min(len(fols), 10) / 10.0)

        # ---- evening: saboteurs burn the body they wore ----
        for a in active:
            if a.stance == "saboteur":
                old = body_skill[a.body]
                body_skill[a.body] = max(BODY_SKILL_FLOOR, old - SABOTEUR_BURN)
                a.damage_done += old - body_skill[a.body]
                total_damage += old - body_skill[a.body]
            a.rep = face_rep[a.body]
            a.peak_money = max(a.peak_money, a.money)

        ranked_all = sorted(agents, key=lambda a: -a.money)
        if day == 1:
            for a in agents:
                a.money_rank_day1 = ranked_all.index(a) + 1
        money_leader = ranked_all[0]
        money_leader.days_led_money += 1
        money_leader_history.append({"day": day, "leader": money_leader.name,
                                     "money": round(money_leader.money)})
        day_leader = None; day_fols = 0
        for a in active:
            n = len(followers.get(a.id, []))
            if n > day_fols:
                day_leader = a; day_fols = n
        for a in active:
            a.followers_yesterday = len(followers.get(a.id, []))
        leader_name = day_leader.name if day_leader is not None else None
        if day_leader is not None:
            day_leader.days_as_leader += 1
        leader_history.append({"day": day, "leader": leader_name, "followers": day_fols})
        if prev_leader is not None and leader_name is not None and leader_name != prev_leader:
            events.append({"day": day, "type": "lead_change", "who": leader_name,
                           "detail": f"{leader_name} takes the follower lead with {day_fols} followers"})
        if leader_name is not None:
            prev_leader = leader_name
        daily.append({
            "day": day,
            "leader": leader_name, "leader_followers": day_fols,
            "leader_money": round(day_leader.money) if day_leader is not None else 0,
            "leader_strategy": day_leader.strategy if day_leader is not None else None,
            "money_leader": money_leader.name,
            "top5": [{"name": x.name, "money": round(x.money), "strategy": x.strategy,
                      "dead": False, "bankrupt": False} for x in ranked_all[:5]],
            "active_count": N, "bankrupt_total": 0,
            "deaths_today": 0, "deaths_total": 0,
            "swapped_today": swapped,
            "mean_body_skill": round(sum(body_skill) / N, 3),
            "mean_face_rep": round(sum(face_rep) / N, 3),
            "mean_rep": round(sum(face_rep) / N, 3),
            "mean_skill": round(sum(body_skill) / N, 3),
            "lies_today": sum(1 for p in deals if p["lying"]),
            "lies_caught_today": sum(1 for p in deals if p["exposed"]),
            "money": [round(a.money, 1) for a in agents],
            "cash": [round(a.money, 1) for a in agents],
            "rep": [round(face_rep[a.body], 3) for a in agents],
            "skill": [round(a.worn_skill, 3) for a in agents],
            "body": [a.body for a in agents],
            "followers": [len(followers.get(a.id, [])) for a in agents],
            "bankrupt": [False] * N, "dead": [False] * N,
        })

    for a in agents:
        a.bodies_worn = len(worn_sets[a.id])
    ranked_all = sorted(agents, key=lambda a: -a.money)
    winner, runner = ranked_all[0], ranked_all[1]
    def top_stance(s):
        c = [a for a in agents if a.stance == s]
        return max(c, key=lambda a: a.money) if c else None
    strat_counts = {s: sum(1 for a in agents if a.strategy == s)
                    for s in ("gambler","schemer","grinder","scholar","trader","worker")}
    stance_counts = {s: sum(1 for a in agents if a.stance == s)
                     for s in ("trainer","farmer","hermit","saboteur")}
    lead_changes = sum(1 for i in range(1, len(leader_history))
                       if leader_history[i]["leader"] != leader_history[i-1]["leader"]
                       and leader_history[i]["leader"] is not None)
    money_lead_changes = sum(1 for i in range(1, len(money_leader_history))
                             if money_leader_history[i]["leader"] != money_leader_history[i-1]["leader"])
    winner_first_led_day = next((h["day"] for h in money_leader_history
                                 if h["leader"] == winner.name), None)

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": False, "bankrupt_day": -1, "dead": False,
                "death_day": -1, "death_cause": "",
                "final_rank": ranked_all.index(a) + 1,
                "final_money": round(a.money), "final_cash": round(a.money),
                "peak_money": round(a.peak_money),
                "final_rep": round(face_rep[a.body], 3),
                "own_face_rep_end": round(face_rep[a.id], 3),
                "own_body_skill_start": round(body_skill_start[a.id], 3),
                "own_body_skill_end": round(body_skill[a.id], 3),
                "skill_start": round(a.skill_start, 3),
                "avg_worn_skill": round(a.worn_skill_sum / DAYS, 3),
                "avg_worn_rep": round(a.worn_rep_sum / DAYS, 3),
                "own_body_days": a.own_body_days, "bodies_worn": a.bodies_worn,
                "training_given": round(a.training_given, 3),
                "damage_done": round(a.damage_done, 3),
                "rep_given": round(a.rep_given, 3),
                "final_followers": len([x for x in agents if x.leader_id == a.id]),
                "followers_peak": a.followers_peak,
                "days_as_leader": a.days_as_leader,
                "days_led_money": a.days_led_money,
                "hours_spent": a.hours_spent,
                "learn_hours": a.learn_hours, "waste_hours": a.waste_hours,
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 minds shuffled into 100 bodies every morning; money stays with the mind (score = cash), skill lives in the body (wage from worn body's skill + own grit; learning trains the worn body), reputation lives on the face (deals/help/lies move the worn face's reputation; people follow faces); trainers train worn bodies, face-farmers pump worn faces, hermits never deal/follow/invest (+24% solo wage), saboteurs overwork (+8%) and burn worn bodies while lying on worn faces; no bankruptcy, no deaths; richest mind on day 30 wins",
        "strategy_counts": strat_counts, "stance_counts": stance_counts,
        "daily": daily, "leader_history": leader_history,
        "money_leader_history": money_leader_history,
        "lead_changes": lead_changes,
        "distinct_leaders": len({h["leader"] for h in leader_history if h["leader"]}),
        "money_lead_changes": money_lead_changes,
        "distinct_money_leaders": len({h["leader"] for h in money_leader_history}),
        "winner_first_led_day": winner_first_led_day,
        "events": events,
        "total_training": round(total_training, 2),
        "total_damage": round(total_damage, 2),
        "mean_body_skill_start": round(sum(body_skill_start) / N, 3),
        "mean_body_skill_end": round(sum(body_skill) / N, 3),
        "mean_face_rep_end": round(sum(face_rep) / N, 3),
        "best_body_skill_end": round(max(body_skill), 3),
        "best_face_rep_end": round(max(face_rep), 3),
        "final_top10": [dict({"rank": i + 1}, **fate(a)) for i, a in enumerate(ranked_all[:10])],
        "winner": dict(fate(winner), strongest_trait=strongest_trait(winner)),
        "winner_alive": True,
        "runner_up": fate(runner),
        "winning_margin": round(winner.money - runner.money),
        "winning_margin_pct": round(100 * (winner.money - runner.money) / winner.money, 2) if winner.money else 0.0,
        "richest_overall": fate(winner),
        "top_trainer": fate(top_stance("trainer")) if top_stance("trainer") else None,
        "top_farmer": fate(top_stance("farmer")) if top_stance("farmer") else None,
        "top_hermit": fate(top_stance("hermit")) if top_stance("hermit") else None,
        "top_saboteur": fate(top_stance("saboteur")) if top_stance("saboteur") else None,
        "biggest_trainer": fate(max(agents, key=lambda a: a.training_given)),
        "biggest_saboteur": fate(max(agents, key=lambda a: a.damage_done)),
        "biggest_liar": fate(max(agents, key=lambda a: a.lies_told)),
        "most_followed": fate(max(agents, key=lambda a: a.followers_peak)),
        "final_leader": fate(max(agents, key=lambda a: len([x for x in agents if x.leader_id == a.id]))),
        "total_screen_hours": total_hours, "total_learn_hours": total_learn,
        "total_waste_hours": total_waste, "total_deals": total_deals,
        "total_lies": total_lies, "total_caught": total_caught,
        "total_flops": total_flops, "total_bankrupt": 0, "total_deaths": 0,
        "liar_deaths": 0, "deaths_by_day": [0] * DAYS, "first_death_day": None,
        "total_out": 0,
        "final_mean_rep": daily[-1]["mean_rep"], "final_mean_skill": daily[-1]["mean_skill"],
        "median_final_money": round(sorted(a.money for a in agents)[50]),
        "agents": [dict({"id": a.id, "name": a.name}, **fate(a)) for a in agents],
    }
    return log

if __name__ == "__main__":
    import sys
    log = run(int(sys.argv[1]) if len(sys.argv) > 1 else SEED)
    with open("sim_log.json", "w") as f:
        json.dump(log, f, indent=1)
    w, ru = log["winner"], log["runner_up"]
    print("winner:", w["name"], w["strategy"], "| stance:", w["stance"],
          "| cash:", w["final_money"], "| days led:", w["days_led_money"],
          "| first led:", log["winner_first_led_day"], "| own-body days:", w["own_body_days"])
    print("runner-up:", ru["name"], ru["strategy"], "| stance:", ru["stance"], "| cash:", ru["final_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("body skill mean", log["mean_body_skill_start"], "->", log["mean_body_skill_end"],
          "| training", log["total_training"], "| damage", log["total_damage"],
          "| mean face rep end", log["mean_face_rep_end"])
    for k in ("top_trainer", "top_farmer", "top_hermit", "top_saboteur"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| cash", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None)
    print("day-1 leader:", log["daily"][0]["money_leader"],
          "| final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("money lead changes:", log["money_lead_changes"], "| distinct:", log["distinct_money_leaders"])
    print("top10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
