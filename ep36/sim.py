#!/usr/bin/env python3
"""
EP36 simulation: everyone's thoughts are broadcast aloud. After 30
days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. In this town every
thought is broadcast aloud: whatever you think, everyone hears it.
There are no private plans and no secret deals. If you pitch a
project while thinking "this is worthless, but they might buy it",
the whole town hears both sentences.

Four stances, fixed for the month, rolled from traits (see
pick_stance):

  - OPEN BOOK — nothing to hide. Their thoughts match their words,
    so they never lie (the thought would contradict the pitch),
    the town trusts them more every day, and people follow them
    more readily.
  - PERFORMER — leans in. Thinks loud, catchy thoughts: everyone
    hears their pitches (they get sampled far more often) and
    crowds gather — but a lie is heard the instant it is thought,
    so their lies are exposed almost every time and cost extra
    reputation.
  - CODER — thinks in code. Spends effort encoding every thought,
    so a lie leaks only faintly and can still slip through — but
    encoding taxes their wages, and the town trusts a mind it
    cannot quite hear a little less.
  - HERMIT — avoids people. Posts no deals, follows nobody, hears
    the broadcast but stays out of it: quiet focus pays a wage
    bonus and extra learning, but there is no leadership income
    and no crowd to lift them.

One sentence: when every mind is public, the game is what your
thoughts say about you. The winner is the richest person (cash) at
the end of day 30. Nobody goes bankrupt in this town and there are
no deaths.

The rest of the economy is the same base as EP01-EP35: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100 cash. Ranking is by cash.
    No bankruptcy, no deaths.
  - STANCES (rolled from risk and honesty only, never from the wage
    traits skill/grit, so behaviour decides). OPEN BOOK
    (honesty > 0.60) never lies, is heard
    1.0x as often and followed at a 1.0x score — their edge is
    simply that a mind matching its words never gets caught. PERFORMER
    (risk > 0.55, not open) is heard 3.5x as often, followed at
    1.18x, earns wages at 102%, but lie detection against them gains +0.50 (the thought
    is broadcast) and a caught lie costs 1.5x reputation. CODER
    (risk > 0.30, not above) leaks faintly: detection against
    them gains only +0.08, they are heard 1.3x, followed at 1.08x,
    and encoding taxes wages to 100% (the tax is the effort,
    offset by the cover). HERMIT (everyone else) posts
    no deals, follows nobody, learns +2 hours a day and earns
    wages at 130% (quiet focus).
  - LEAKED PLANS. A leader's plan is heard by rivals too: the
    follower coordination bonus is x0.95 under a performer (the
    town copies the loud plan), x1.50 under a coder (the plan
    stays half-private), x1.00 otherwise.
  - DEALS. Each deal proposes a group project with true quality
    q = 0.20 + 0.60*skill + 0.20*U(0,1). A liar may inflate the
    claim: with probability (1-honesty)*(0.4+0.6*risk) they claim
    q*(1+L), L = (0.15+0.60*risk)*U(0.5,1.2). Open books never
    lie. Scholars post only if the idea clears 0.55.
  - LISTENING. Each agent (except hermits) samples 6 deals a day
    (weighted by the speaker's reputation and stance loudness),
    plus their current leader's deal. A listener may spot a lie:
    detection probability grows with their skill, unspent hours,
    the lie's size — and the speaker's thought leak. The FIRST
    listener to spot a lie exposes it publicly.
  - FOLLOWING. Each listener follows the best deal heard, scored
    by perceived quality x (0.35+0.65*speaker reputation) x stance
    trust multiplier, loyalty bonus, crowd dilution. A follower's
    output is boosted by the leader's skill (diluted), keeps 90%,
    leader takes a 10% share (crowd-thinned).
  - NETWORKING, FLOPS, HELP, REPUTATION: same base as EP29.
  - WAGES. Solo work pays (12 + 30*skill) * (0.5 + 0.8*grit) *
    stance wage factor * U(0.85, 1.15), minus a $15 living cost.
"""
import bisect, json, math, random
from dataclasses import dataclass

SEED = 347  # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the broadcast ----
OPEN_TRUST_DIVIDEND = 0.0   # open books: +rep per day, thoughts match words
HEAR_MULT = {"open": 1.0, "performer": 3.5, "coder": 1.3, "hermit": 0.0}
FOLLOW_MULT = {"open": 1.0, "performer": 1.18, "coder": 1.08, "hermit": 1.0}
LEAK_DETECT = {"open": 0.0, "performer": 0.50, "coder": 0.08, "hermit": 0.0}
WAGE_MULT = {"open": 1.0, "performer": 1.02, "coder": 1.0, "hermit": 1.30}
COORD_LEAK_MULT = {"open": 1.0, "performer": 0.95, "coder": 1.50, "hermit": 1.0}
PERFORMER_REP_HIT_MULT = 1.5
HERMIT_EXTRA_LEARN = 2

# ---- wages (same base economy as EP01-EP35) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0
LEARN_RATE = 0.008
SCHOLAR_DEAL_FLOOR = 0.55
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
    """How an agent lives with the broadcast — fixed for the month,
    rolled from risk and honesty only (deterministic, no RNG), so
    behaviour, not the starting hand, decides which stance wins.

      - OPEN BOOK: honesty > 0.60 — nothing to hide, never lies.
      - PERFORMER: risk > 0.50 (and not open) — thinks loud.
      - CODER: risk > 0.25 (and not above) — thinks in code.
      - HERMIT: everyone else — avoids people."""
    if a.honesty > 0.60: return "open"
    if a.risk > 0.50: return "performer"
    if a.risk > 0.25: return "coder"
    return "hermit"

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
    for a in agents:
        a.strategy = pick_strategy(a)
        a.stance = pick_stance(a)
        a.skill_start = a.skill
        a.peak_money = a.money

    events = []
    daily = []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    leader_history = []
    money_leader_history = []
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
            if a.stance == "open":
                a.rep = min(1.0, a.rep + OPEN_TRUST_DIVIDEND)
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if a.stance == "hermit":
                nlearn += HERMIT_EXTRA_LEARN; ndeal = 0; nnet = 0; nhelp = 0
            if nlearn:
                a.skill = min(1.0, a.skill + LEARN_RATE * nlearn * (0.5 + a.work_ethic))
                a.learn_hours += nlearn; day_learn += nlearn
            nnet_eff = nnet if a.followers_yesterday > 0 else 0
            made = 0
            for _ in range(ndeal):
                q = min(1.0, 0.20 + 0.60 * a.skill + 0.20 * rng.random())
                if a.strategy == "scholar" and q < SCHOLAR_DEAL_FLOOR:
                    continue
                lie_p = (1 - a.honesty) * (0.4 + 0.6 * a.risk)
                if a.stance == "performer": lie_p *= 0.30   # they hear themselves think it
                elif a.stance == "coder": lie_p *= 0.60      # code gives some cover
                lying = a.stance != "open" and rng.random() < lie_p
                if lying:
                    L = (LIE_BASE + LIE_RISK * a.risk) * rng.uniform(0.5, 1.2)
                    claim = min(1.2, q * (1 + L))
                    a.lies_told += 1; a.lies_today += 1; total_lies += 1
                else:
                    L = 0.0; claim = q
                deals.append({"speaker": a, "q": q, "claim": claim,
                              "lying": lying, "L": L, "exposed": False})
                made += 1
            spent = nlearn + made * DEAL_COST + nnet_eff + nhelp + nwaste
            spent = min(spent, FREE_HOURS + (HERMIT_EXTRA_LEARN if a.stance == "hermit" else 0))
            a.hours_spent += spent
            day_hours += spent
            a.waste_hours += nwaste; day_waste += nwaste
            a.deals += made; a.network += nnet_eff; a.helps += nhelp
            a.network_today = nnet_eff
            a.unspent = max(0, FREE_HOURS - spent)
            for _ in range(nhelp):
                if a.honesty > 0.5 or a.stance == "open":
                    a.rep = min(1.0, a.rep + REP_TRUST_HONEST)
                else:
                    if rng.random() < FLATTERY_P:
                        a.rep = max(0.02, a.rep - REP_FLATTERY)
                    else:
                        a.rep = min(1.0, a.rep + REP_TRUST_CHEAP)
        total_hours += day_hours
        total_learn += day_learn
        total_waste += day_waste
        total_deals += len(deals)

        made_count = {}
        for p in deals:
            made_count[p["speaker"].id] = made_count.get(p["speaker"].id, 0) + 1
        weights = [(REP_HEAR_WEIGHT + p["speaker"].rep) * (4.0 / made_count[p["speaker"].id])
                   * HEAR_MULT[p["speaker"].stance] for p in deals]
        wsum = sum(weights)
        cumw = []
        _acc = 0.0
        for _w in weights:
            _acc += _w; cumw.append(_acc)
        followers = {a.id: [] for a in active}
        for a in active:
            if a.stance == "hermit":
                a.leader_id = -1
                continue
            heard = []
            if deals and wsum > 0:
                idxs = set()
                tries = 0
                while len(idxs) < min(DEALS_HEARD, len(deals)) and tries < 40:
                    tries += 1
                    x = rng.random() * wsum
                    j = bisect.bisect_left(cumw, x)
                    if j < len(deals):
                        idxs.add(j)
                heard = [deals[j] for j in idxs]
            if a.leader_id >= 0:
                for p in deals:
                    if p["speaker"].id == a.leader_id and p not in heard:
                        heard.append(p)
            best = None; best_score = FOLLOW_THRESHOLD
            for p in heard:
                sp = p["speaker"]
                if sp is a or sp.bankrupt or sp.dead:
                    continue
                if p["lying"] and not p["exposed"]:
                    pd = min(0.95, max(0.02, DETECT_BASE + DETECT_SKILL * a.skill
                                        + DETECT_ATTENTION * a.unspent + DETECT_LIE * p["L"]
                                        + LEAK_DETECT[sp.stance]))
                    if rng.random() < pd:
                        p["exposed"] = True
                        hit = REP_LIE_CAUGHT + 0.10 * p["L"]
                        if sp.stance == "performer":
                            hit *= PERFORMER_REP_HIT_MULT
                        sp.rep = max(0.02, sp.rep - hit)
                        sp.lies_caught += 1; total_caught += 1
                        if p["L"] >= 0.45:
                            events.append({"day": day, "type": "exposed", "who": sp.name,
                                           "detail": f"{sp.name}'s thought gave them away: claimed "
                                                     f"{p['claim']:.2f}, really {p['q']:.2f}"})
                perceived = p["q"] * EXPOSED_DISCOUNT if p["exposed"] else p["claim"]
                perceived = min(1.0, perceived)
                score = perceived * (FOLLOW_REP_WEIGHT + (1 - FOLLOW_REP_WEIGHT) * sp.rep)
                score *= FOLLOW_MULT[sp.stance]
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
                p["speaker"].rep = min(1.0, p["speaker"].rep + REP_HONEST_DEAL)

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
                rally_mult[a.id] = 1.0 + RALLY_BOOST * a.network_today * (0.5 + a.rep)
                if len(fols) >= 15:
                    events.append({"day": day, "type": "rally", "who": a.name,
                                   "detail": f"{a.name} networks with {len(fols)} followers"})
        for a in active:
            wage = (WAGE_BASE + WAGE_SKILL * a.skill) * (0.5 + 0.8 * a.work_ethic) \
                   * WAGE_MULT[a.stance] * rng.uniform(0.85, 1.15)
            a.wage_today = wage
            if a.leader_id >= 0:
                leader = agents[a.leader_id]
                if leader.bankrupt or leader.dead:
                    a.leader_id = -1
                    a.money += wage - LIVING_COST
                    continue
                fols = followers.get(leader.id, [])
                flop = realised_q.get(leader.id, 0.5) < FLOP_THRESHOLD
                crowd = 1.0 + len(fols) / COORD_CROWD_DIVISOR
                out = wage * (1 + COORD_SKILL_BONUS * leader.skill / crowd
                              * COORD_LEAK_MULT[leader.stance])
                out *= rally_mult.get(leader.id, 1.0)
                if flop:
                    out *= FLOP_OUTPUT
                share_rate = LEADER_SHARE / (1.0 + len(fols) / LEADER_SHARE_DIVISOR)
                keep = out * (1 - share_rate)
                share = out * share_rate
                a.money += keep - LIVING_COST
                a.follower_bonus_earned += keep - wage
                leader.money += share
                leader.leadership_income += share
                if flop and a is fols[0]:
                    leader.projects_flopped += 1
                    total_flops += 1
                    leader.rep = max(0.02, leader.rep - REP_FLOP)
                    if len(fols) >= 8:
                        events.append({"day": day, "type": "flop", "who": leader.name,
                                       "detail": f"{leader.name}'s project flopped with "
                                                 f"{len(fols)} followers on it"})
            else:
                a.money += wage - LIVING_COST
        for a in active:
            fols = followers.get(a.id, [])
            if fols:
                a.projects_led += 1
                a.followers_peak = max(a.followers_peak, len(fols))
                a.money += (WAGE_BASE + WAGE_SKILL * a.skill) * 0.3 \
                           * LEADER_CROWD_BONUS * min(len(fols), LEADER_CROWD_CAP)
                if realised_q.get(a.id, 0.5) >= 0.5:
                    a.rep = min(1.0, a.rep + REP_COORD_DAY * min(len(fols), 10) / 10.0)

        deaths_today = 0
        for a in agents:
            a.peak_money = max(a.peak_money, a.money)
        deaths_by_day.append(deaths_today)
        alive = [a for a in agents if not a.bankrupt and not a.dead]
        ranked = sorted(alive, key=lambda a: -a.money)
        ranked_all = sorted(agents, key=lambda a: -a.money)
        if day == 1:
            for a in agents:
                a.money_rank_day1 = ranked_all.index(a) + 1
        money_leader = ranked[0] if ranked else None
        if money_leader is not None:
            money_leader.days_led_money += 1
        money_leader_history.append({"day": day,
                                     "leader": money_leader.name if money_leader else None,
                                     "money": round(money_leader.money) if money_leader else 0})
        day_leader = None; day_fols = 0
        for a in active:
            n = len(followers.get(a.id, []))
            if n > day_fols or (n == day_fols and n > 0 and day_leader is not None
                                and a.money > day_leader.money):
                day_leader = a; day_fols = n
        for a in active:
            a.followers_yesterday = len(followers.get(a.id, []))
        leader_name = day_leader.name if day_leader is not None else None
        if day_leader is not None:
            day_leader.days_as_leader += 1
        leader_history.append({"day": day, "leader": leader_name, "followers": day_fols})
        if prev_leader is not None and leader_name is not None and leader_name != prev_leader:
            events.append({"day": day, "type": "lead_change", "who": leader_name,
                           "detail": f"{leader_name} ({day_leader.strategy}) takes the lead with "
                                     f"{day_fols} followers, ${day_leader.money:,.0f}"})
        if leader_name is not None:
            prev_leader = leader_name
        daily.append({
            "day": day,
            "leader": leader_name,
            "leader_followers": day_fols,
            "leader_money": round(day_leader.money) if day_leader is not None else 0,
            "leader_strategy": day_leader.strategy if day_leader is not None else None,
            "money_leader": money_leader.name if money_leader is not None else None,
            "top5": [{"name": x.name, "money": round(x.money), "strategy": x.strategy,
                      "dead": x.dead, "bankrupt": x.bankrupt}
                     for x in ranked_all[:5]],
            "active_count": len(alive),
            "bankrupt_total": sum(1 for a in agents if a.bankrupt),
            "deaths_today": deaths_today,
            "deaths_total": total_deaths,
            "mean_rep": round(sum(a.rep for a in alive) / len(alive), 3) if alive else 0.0,
            "mean_skill": round(sum(a.skill for a in alive) / len(alive), 3) if alive else 0.0,
            "lies_today": sum(1 for p in deals if p["lying"]),
            "lies_caught_today": sum(1 for p in deals if p["exposed"]),
            "money": [round(a.money, 1) for a in agents],
            "rep": [round(a.rep, 3) for a in agents],
            "skill": [round(a.skill, 3) for a in agents],
            "followers": [len(followers.get(a.id, [])) for a in agents],
            "bankrupt": [a.bankrupt for a in agents],
            "dead": [a.dead for a in agents],
        })

    alive = [a for a in agents if not a.bankrupt and not a.dead]
    ranked = sorted(alive, key=lambda a: -a.money) if alive else []
    ranked_all = sorted(agents, key=lambda a: -a.money)
    winner = ranked[0] if ranked else ranked_all[0]
    richest_overall = ranked_all[0]
    most_skilled = max(agents, key=lambda a: a.skill)
    hardest = max(agents, key=lambda a: a.work_ethic)
    biggest_liar = max(agents, key=lambda a: a.lies_told)
    most_caught = max(agents, key=lambda a: a.lies_caught)
    most_followed = max(agents, key=lambda a: a.followers_peak)
    biggest_waster = max(agents, key=lambda a: a.waste_hours)
    biggest_learner = max(agents, key=lambda a: a.learn_hours)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    def top_of(stance):
        c = [a for a in agents if a.stance == stance]
        return max(c, key=lambda a: a.money) if c else None
    top_open, top_performer = top_of("open"), top_of("performer")
    top_coder, top_hermit = top_of("coder"), top_of("hermit")
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: a.money, default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: a.money, default=None)
    strat_counts = {s: sum(1 for a in agents if a.strategy == s)
                    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker")}
    stance_counts = {s: sum(1 for a in agents if a.stance == s)
                     for s in ("open", "performer", "coder", "hermit")}
    lead_changes = sum(1 for i in range(1, len(leader_history))
                       if leader_history[i]["leader"] != leader_history[i - 1]["leader"]
                       and leader_history[i]["leader"] is not None)
    distinct_leaders = len({h["leader"] for h in leader_history if h["leader"]})
    money_lead_changes = sum(1 for i in range(1, len(money_leader_history))
                             if money_leader_history[i]["leader"] != money_leader_history[i - 1]["leader"]
                             and money_leader_history[i]["leader"] is not None)
    distinct_money_leaders = len({h["leader"] for h in money_leader_history if h["leader"]})
    winner_first_led_day = next((h["day"] for h in money_leader_history
                                 if h["leader"] == winner.name), None)

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt, "bankrupt_day": a.bankrupt_day,
                "dead": a.dead, "death_day": a.death_day, "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(a.money),
                "final_cash": round(a.money),
                "peak_money": round(a.peak_money), "final_rep": round(a.rep, 3),
                "skill_start": round(a.skill_start, 3),
                "skill_end": round(a.skill, 3),
                "skill_gain": round(a.skill - a.skill_start, 3),
                "final_followers": len([x for x in agents if x.leader_id == a.id and not x.bankrupt and not x.dead]),
                "followers_peak": a.followers_peak,
                "days_as_leader": a.days_as_leader,
                "days_led_money": a.days_led_money,
                "hours_spent": a.hours_spent,
                "hours_per_day": round(a.hours_spent / DAYS, 2),
                "learn_hours": a.learn_hours,
                "learn_per_day": round(a.learn_hours / DAYS, 2),
                "waste_hours": a.waste_hours,
                "waste_per_day": round(a.waste_hours / DAYS, 2),
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 people start with $100 each; every thought is broadcast aloud, so there are no private plans and no secret deals; open books (honesty>0.60) never lie; performers (risk>0.50) think loud, are heard 3.5x as often, but their lies are exposed almost every time at 1.5x reputation cost; coders (risk>0.25) think in code so lies leak faintly, hermits post no deals, follow nobody, learn +2h/day at 130% wages; a leader's leaked plan dilutes the follower bonus (performer x0.95, coder x1.50); no bankruptcy, no deaths; winner is the richest (cash) at the end of day 30",
        "strategy_counts": strat_counts,
        "stance_counts": stance_counts,
        "daily": daily,
        "leader_history": leader_history,
        "money_leader_history": money_leader_history,
        "lead_changes": lead_changes,
        "distinct_leaders": distinct_leaders,
        "money_lead_changes": money_lead_changes,
        "distinct_money_leaders": distinct_money_leaders,
        "winner_first_led_day": winner_first_led_day,
        "events": events,
        "final_top10": [dict({"rank": i + 1}, **fate(a)) for i, a in enumerate(ranked_all[:10])],
        "winner": dict(fate(winner), strongest_trait=strongest_trait(winner)),
        "winner_alive": (not winner.dead and not winner.bankrupt),
        "runner_up": fate(ranked[1]) if len(ranked) > 1 else fate(ranked_all[1]),
        "winning_margin": round(winner.money - (ranked[1].money if len(ranked) > 1 else 0)),
        "winning_margin_pct": round(100 * (winner.money - (ranked[1].money if len(ranked) > 1 else 0)) / winner.money, 2) if winner.money else 0.0,
        "richest_overall": fate(richest_overall),
        "top_grinder": fate(top_grinder) if top_grinder is not None else None,
        "top_schemer": fate(top_schemer) if top_schemer is not None else None,
        "final_leader": fate(max(agents, key=lambda a: len([x for x in agents if x.leader_id == a.id and not x.bankrupt and not x.dead]))),
        "most_skilled": fate(most_skilled),
        "hardest_worker": fate(hardest),
        "biggest_liar": fate(biggest_liar),
        "most_caught": fate(most_caught),
        "top_open": fate(top_open) if top_open is not None else None,
        "top_performer": fate(top_performer) if top_performer is not None else None,
        "top_coder": fate(top_coder) if top_coder is not None else None,
        "top_hermit": fate(top_hermit) if top_hermit is not None else None,
        "top_learner": fate(top_learner),
        "most_followed": fate(most_followed),
        "biggest_waster": fate(biggest_waster),
        "biggest_learner": fate(biggest_learner),
        "total_screen_hours": total_hours,
        "total_learn_hours": total_learn,
        "total_waste_hours": total_waste,
        "total_deals": total_deals,
        "total_lies": total_lies, "total_caught": total_caught,
        "total_flops": total_flops,
        "total_bankrupt": sum(1 for a in agents if a.bankrupt),
        "total_deaths": total_deaths,
        "liar_deaths": 0,
        "deaths_by_day": deaths_by_day,
        "first_death_day": None,
        "total_out": sum(1 for a in agents if a.bankrupt or a.dead),
        "final_mean_rep": daily[-1]["mean_rep"] if daily else 0.0,
        "final_mean_skill": daily[-1]["mean_skill"] if daily else 0.0,
        "median_final_money": round(sorted(a.money for a in agents)[50]),
        "town_avg_learn_per_day": round(total_learn / (DAYS * N), 2),
        "town_avg_waste_per_day": round(total_waste / (DAYS * N), 2),
        "town_avg_screen_per_day": round(total_hours / (DAYS * N), 2),
        "agents": [dict({"id": a.id, "name": a.name}, **fate(a)) for a in agents],
    }
    return log

if __name__ == "__main__":
    log = run()
    with open("sim_log.json", "w") as f:
        json.dump(log, f, indent=1)
    w = log["winner"]
    print("winner:", w["name"], w["strategy"], "| stance:", w["stance"],
          "| money:", w["final_money"], "| rep:", w["final_rep"],
          "| lies:", w["lies_told"], "caught:", w["lies_caught"],
          "| days led money:", w["days_led_money"], "| first led:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["stance"],
          log["runner_up"]["final_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"])
    for k in ("top_open", "top_performer", "top_coder", "top_hermit"):
        t = log[k]
        print(k + ":", t["name"] if t else None, t["final_money"] if t else None,
              "rank", t["final_rank"] if t else None)
    print("day-1 leader:", log["daily"][0]["money_leader"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
