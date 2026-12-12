#!/usr/bin/env python3
"""
EP30 simulation (SEASON FINALE): the winners of thirty worlds move
into one town. After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 champions move into one plain
town. Every one of them is playing a playbook that already won a
world this season — stockpilers turn cash into goods, lenders lend
it out, givers give it away, guardians read every deal, hiders keep
it quiet, specialists master one craft, builders just build.
Twenty-one of them are returning champions by name (the actual
winners of EP01-EP25, duplicates merged), playing the playbook that
won their world. The other seventy-nine are champions too. Everyone
is rolled champion-grade: each of the five traits (skill, grit,
risk, honesty, luck) is the better of two rolls. Same names, same
playbooks, fresh luck. No weird rule this time — the experiment is
what happens when every proven winning strategy plays at once.

The plain town's rules (all stated in script.md):
  - 100 people start with $100 cash each. Ranking is NET WORTH
    (cash + goods + money out on loan). No bankruptcy, no deaths.
  - GOODS pay rent: 0.3% of goods value every morning, in cash.
  - LOANS: money lent in the evening comes back next morning with
    2% interest — unless the borrower defaults (5% chance), in
    which case only 70% comes back.
  - REQUESTS: every morning the five publicly richest (hiders
    exempt) each pay $6 to the five poorest — the EP18 rule, kept
    mild.
  - Seven playbooks (stances), fixed for the month:
      STOCKPILER — every evening turns cash above $15 into goods
        (Gloria's EP23 game; Donald's EP25 conversion).
      LENDER — every evening lends cash above $15 to the town
        (Martha's EP19 game).
      GIVER — every evening gives $12 away, $3 each to four random
        neighbours; giving builds reputation (Ashley's EP22 game,
        without the magic doubling — here it only buys trust).
      GUARDIAN — reads every deal perfectly: never fooled by a lie,
        follows only true quality (Frank's EP17 game).
      HIDER — exempt from the requests tax, but less likely to
        be heard and slower to build reputation (Jeffrey's EP18
        game).
      SPECIALIST — learns 2.2x faster, earns a 25% mastery
        premium on wages, posts no deals, leads nobody
        (Patricia's EP24 game).
      BUILDER — the modal winner's game: learn, help, deal, save
        the cash (Ann, Kevin, Amanda, Gary...).
  - Returning champions keep their winning playbook; the other 79
    roll theirs from traits (see pick_stance).

The rest of the economy is the same base as EP01-EP25: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output.

Mechanics (all parameters below, all in REPRODUCE.md):
  - DEALS. Each deal proposes a group project with true quality
    q = 0.20 + 0.60*skill + 0.20*U(0,1). A liar may inflate the claim:
    with probability (1-honesty)*(0.4+0.6*risk) they claim
    q*(1+L), L = (0.15+0.60*risk)*U(0.5,1.2). Scholars post only if
    the idea clears 0.55. Specialists post no deals at all.
  - LISTENING. Each agent samples 6 deals a day (weighted by the
    speaker's reputation — the trusted get heard; hiders half
    weight), plus their current leader's deal if they have one. A
    listener may spot a lie: detection probability grows with
    their skill, unspent hours and the lie's size. GUARDIANS spot
    every lie. The FIRST listener to spot a lie exposes it
    publicly: the speaker's reputation takes a hit and every later
    listener discounts that deal.
  - FOLLOWING. Each listener follows the best deal they heard,
    scored by perceived quality x (0.35+0.65*speaker reputation),
    with a small loyalty bonus for staying with their current
    leader. A big crowd also dilutes the score a little (divided by
    1 + followers/60). If no deal scores above the threshold they
    work solo. Following is a real economic choice: a follower's
    output is boosted by the leader's skill (1 + 0.30*leader skill,
    diluted as the crowd grows), the follower keeps 90% of it, and
    the leader takes a 10% share of every follower's output — a
    share that also thins with crowd size. A leader's own output
    also grows with their following (1 + 0.02 per follower, capped
    at 15).
  - NETWORKING. A leader may spend hours networking — but only if
    they actually have followers to rally (followers_yesterday > 0).
    Each network hour adds 0.08*(0.5+reputation) to every follower's
    output that day.
  - PROJECTS CAN FLOP. The followed project's realised quality is
    its deal quality plus execution noise U(-0.12, 0.12), drawn once
    per leader per day. Below 0.50 it flops: followers' output x0.7
    and the leader's reputation drops 0.02.
  - HELP. One hour of helping people raises reputation a little
    (0.012 if honesty > 0.5; builders x1.5, hiders x0.5). From a
    liar it is cheap talk: +0.004, with a 15% chance of being read
    as flattery (-0.02).
  - REPUTATION (0.02..1.0, starts 0.5) is public. It steers who gets
    heard (sampling weights), who gets followed (follow score) and
    network power. A delivered honest deal (q >= 0.5, no lie) adds
    0.01; a successful coordination day adds up to 0.01. A caught lie
    costs 0.05 + 0.10*L. Givers also gain +0.010/day for giving.
  - WAGES. Solo work pays (12 + 30*skill) * (0.5 + 0.8*grit) *
    U(0.85, 1.15), minus a $15 living cost — the same base economy
    as EP01-EP25.
"""
import bisect, json, random
from dataclasses import dataclass, field

SEED = 29   # featured seed: disclosed scan of seeds 1-200 (see scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- champion playbooks ----
RESERVE = 15.0          # stockpilers/lenders keep $15 cash back
GOODS_RENT = 0.003      # goods pay 0.3% of value every morning
LOAN_INTEREST = 0.02    # loans return +3% next morning...
LOAN_DEFAULT_P = 0.05   # ...unless the borrower defaults (5%)...
LOAN_DEFAULT_KEEP = 0.70  # ...in which case only 60% comes back
GIVE_TOTAL = 12.0       # givers give $12 a day, $3 to four neighbours
GIVE_MIN_CASH = 50.0    # ...only while cash is above $50
GIVE_REP = 0.010        # daily reputation gain for giving
REQUESTS_TAX = 6.0      # five richest non-hiders pay $4 to five poorest, daily
SPECIALIST_LEARN_MULT = 2.2
SPECIALIST_WAGE_MULT = 1.25  # mastery premium: specialists earn 25% more per hour
BUILDER_HELP_MULT = 1.5
HIDER_HELP_MULT = 0.5
HIDER_HEAR_MULT = 0.75

# ---- wages (same base economy as EP01-EP25) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0

# ---- learn ----
LEARN_RATE = 0.008
SCHOLAR_DEAL_FLOOR = 0.55

# ---- deals ----
DEAL_COST = 1
DEALS_HEARD = 6
FOLLOW_THRESHOLD = 0.30
LOYALTY_BONUS = 0.04
REP_HEAR_WEIGHT = 0.20
FOLLOW_REP_WEIGHT = 0.35

# ---- lies & detection ----
LIE_BASE, LIE_RISK = 0.15, 0.60
REP_LIE_CAUGHT = 0.05
DETECT_BASE, DETECT_SKILL = 0.08, 0.35
DETECT_ATTENTION, DETECT_LIE = 0.02, 0.25
EXPOSED_DISCOUNT = 0.80

# ---- coordination ----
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

# ---- help ----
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

# Returning champions: the actual winners of EP01-EP25 (duplicate
# names merged — Eric won EP06+EP10, Gloria EP12+EP23, Ashley
# EP13+EP22, Donald EP16+EP25), each keeping the playbook that won
# their world. (name, origin episode, stance)
RETURNING = [
    ("Ann", 1, "builder"),
    ("Dorothy", 2, "builder"),
    ("Robert", 3, "guardian"),
    ("Michael", 4, "guardian"),
    ("William", 5, "specialist"),
    ("Eric", 6, "specialist"),
    ("Rebecca", 7, "stockpiler"),
    ("John", 8, "specialist"),
    ("Kevin", 9, "builder"),
    ("Gregory", 11, "builder"),
    ("Gloria", 23, "stockpiler"),
    ("Ashley", 22, "giver"),
    ("Amanda", 14, "builder"),
    ("Joshua", 15, "builder"),
    ("Donald", 25, "stockpiler"),
    ("Frank", 17, "guardian"),
    ("Jeffrey", 18, "hider"),
    ("Martha", 19, "lender"),
    ("Kathryn", 20, "specialist"),
    ("Gary", 21, "builder"),
    ("Patricia", 24, "specialist"),
]
RETURNING_NAMES = {n for n, _, _ in RETURNING}
NAMES30 = [n for n, _, _ in RETURNING] + [n for n in FIRST if n not in RETURNING_NAMES][:79]
assert len(NAMES30) == 100, len(NAMES30)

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
    """Playbook for the 79 non-returning champions, rolled from
    traits (deterministic: consumes no RNG). Returning champions
    keep the playbook that won their world (see RETURNING)."""
    if a.honesty > 0.85: return "giver"
    if a.skill > 0.72 and a.honesty > 0.55: return "guardian"
    if a.skill > 0.68: return "specialist"
    if a.skill > 0.58 and a.honesty > 0.52: return "lender"
    if a.honesty < 0.42 and a.work_ethic > 0.55: return "hider"
    if a.work_ethic > 0.58 and a.honesty > 0.42: return "stockpiler"
    return "builder"

def net_worth(a):
    return a.money + a.goods + a.loan_out

def morning_actions(agents, rng):
    """Rent on goods, loan returns (with defaults), requests tax.
    Returns (rent_paid, interest_earned, default_losses, tax_moved)."""
    rent = interest = losses = 0.0
    for a in agents:
        if a.goods > 0:
            r = a.goods * GOODS_RENT
            a.money += r; a.rent_total += r; rent += r
        if a.loan_out > 0:
            if rng.random() < LOAN_DEFAULT_P:
                back = a.loan_out * LOAN_DEFAULT_KEEP
                loss = a.loan_out - back
                a.default_losses += loss; losses += loss
                a.defaults_hit += 1
            else:
                back = a.loan_out * (1 + LOAN_INTEREST)
                gain = back - a.loan_out
                a.interest_total += gain; interest += gain
            a.money += back
            a.loan_out = 0.0
    ranked = sorted(agents, key=lambda a: -net_worth(a))
    payers = [a for a in ranked if a.stance != "hider"][:5]
    receivers = ranked[-5:]
    tax = 0.0
    for p, r in zip(payers, receivers):
        if p is r: continue
        p.money -= REQUESTS_TAX; r.money += REQUESTS_TAX
        p.tax_paid += REQUESTS_TAX; r.tax_received += REQUESTS_TAX
        tax += REQUESTS_TAX
    return rent, interest, losses, tax

def evening_actions(agents, rng):
    """Playbook moves after wages. Stockpilers convert, lenders lend,
    givers give. Returns (converted, lent, given)."""
    converted = lent = given = 0.0
    for a in agents:
        if a.stance == "stockpiler":
            amt = max(a.money - RESERVE, 0.0)
            if amt > 0:
                a.money -= amt; a.goods += amt
                a.converted_total += amt; converted += amt
        elif a.stance == "lender":
            amt = max(a.money - RESERVE, 0.0)
            if amt > 0:
                a.money -= amt; a.loan_out += amt
                a.lent_total += amt; lent += amt
        elif a.stance == "giver":
            if a.money > GIVE_MIN_CASH:
                each = GIVE_TOTAL / 4.0
                for _ in range(4):
                    other = agents[rng.randrange(N)]
                    if other is a: continue
                    a.money -= each; other.money += each
                    given += each
                a.given_total += GIVE_TOTAL
                a.rep = min(1.0, a.rep + GIVE_REP)
    return converted, lent, given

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
    returning: bool = False
    origin_ep: int = 0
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
    goods: float = 0.0
    loan_out: float = 0.0
    converted_total: float = 0.0
    rent_total: float = 0.0
    lent_total: float = 0.0
    interest_total: float = 0.0
    default_losses: float = 0.0
    defaults_hit: int = 0
    given_total: float = 0.0
    tax_paid: float = 0.0
    tax_received: float = 0.0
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
    ret = {n: (ep, st) for n, ep, st in RETURNING}
    for i in range(N):
        skill = max(rng.random(), rng.random())
        grit = max(rng.random(), rng.random())
        risk = max(rng.random(), rng.random())
        hon = max(rng.random(), rng.random())
        luck = max(rng.random(), rng.random())
        agents.append(Agent(id=i, name=NAMES30[i], skill=skill, work_ethic=grit,
                            risk=risk, honesty=hon, luck=luck))
    for a in agents:
        a.strategy = pick_strategy(a)
        if a.name in ret:
            a.origin_ep, a.stance = ret[a.name]
            a.returning = True
        else:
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
    total_converted = total_lent = total_given = 0.0
    total_rent = total_interest = total_default_losses = total_tax = 0.0
    leader_history = []
    money_leader_history = []
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        if day > 1:
            rent, interest, losses, tax = morning_actions(agents, rng)
            total_rent += rent; total_interest += interest
            total_default_losses += losses; total_tax += tax
        else:
            rent = interest = losses = tax = 0.0

        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if a.stance == "specialist":
                nlearn += ndeal; ndeal = 0
            if nlearn:
                mult = SPECIALIST_LEARN_MULT if a.stance == "specialist" else 1.0
                a.skill = min(1.0, a.skill + LEARN_RATE * mult * nlearn * (0.5 + a.work_ethic))
                a.learn_hours += nlearn; day_learn += nlearn
            nnet_eff = nnet if a.followers_yesterday > 0 else 0
            made = 0
            for _ in range(ndeal):
                q = min(1.0, 0.20 + 0.60 * a.skill + 0.20 * rng.random())
                if a.strategy == "scholar" and q < SCHOLAR_DEAL_FLOOR:
                    continue
                lying = rng.random() < (1 - a.honesty) * (0.4 + 0.6 * a.risk)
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
            spent = min(spent, FREE_HOURS)
            a.hours_spent += spent
            day_hours += spent
            a.waste_hours += nwaste; day_waste += nwaste
            a.deals += made; a.network += nnet_eff; a.helps += nhelp
            a.network_today = nnet_eff
            a.unspent = FREE_HOURS - spent
            help_mult = (BUILDER_HELP_MULT if a.stance == "builder"
                         else HIDER_HELP_MULT if a.stance == "hider" else 1.0)
            for _ in range(nhelp):
                if a.honesty > 0.5:
                    a.rep = min(1.0, a.rep + REP_TRUST_HONEST * help_mult)
                else:
                    if rng.random() < FLATTERY_P:
                        a.rep = max(0.02, a.rep - REP_FLATTERY)
                    else:
                        a.rep = min(1.0, a.rep + REP_TRUST_CHEAP * help_mult)
        total_hours += day_hours
        total_learn += day_learn
        total_waste += day_waste
        total_deals += len(deals)

        made_count = {}
        for p in deals:
            made_count[p["speaker"].id] = made_count.get(p["speaker"].id, 0) + 1
        weights = [(REP_HEAR_WEIGHT + p["speaker"].rep) * (4.0 / made_count[p["speaker"].id])
                   * (HIDER_HEAR_MULT if p["speaker"].stance == "hider" else 1.0)
                   for p in deals]
        wsum = sum(weights)
        cum = []
        _acc = 0.0
        for _w in weights:
            _acc += _w; cum.append(_acc)
        followers = {a.id: [] for a in active}
        for a in active:
            heard = []
            if deals and wsum > 0:
                idxs = set()
                tries = 0
                while len(idxs) < min(DEALS_HEARD, len(deals)) and tries < 40:
                    tries += 1
                    x = rng.random() * wsum
                    j = bisect.bisect_left(cum, x)
                    if j >= len(deals): j = len(deals) - 1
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
                    if a.stance == "guardian":
                        pd = 1.0
                    else:
                        pd = min(0.90, max(0.02, DETECT_BASE + DETECT_SKILL * a.skill
                                            + DETECT_ATTENTION * a.unspent + DETECT_LIE * p["L"]))
                    if rng.random() < pd:
                        p["exposed"] = True
                        sp.rep = max(0.02, sp.rep - (REP_LIE_CAUGHT + 0.10 * p["L"]))
                        sp.lies_caught += 1; total_caught += 1
                        if p["L"] >= 0.45:
                            events.append({"day": day, "type": "exposed", "who": sp.name,
                                           "detail": f"{sp.name} caught lying: claimed a project worth "
                                                     f"{p['claim']:.2f} that was really {p['q']:.2f}"})
                if a.stance == "guardian":
                    perceived = p["q"]
                elif p["exposed"]:
                    perceived = p["q"] * EXPOSED_DISCOUNT
                else:
                    perceived = p["claim"]
                perceived = min(1.0, perceived)
                score = perceived * (FOLLOW_REP_WEIGHT + (1 - FOLLOW_REP_WEIGHT) * sp.rep)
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
            fols = followers.get(a.id, [])
            if not fols:
                continue
            ldeal = None
            for p in deals:
                if p["speaker"] is a:
                    ldeal = p; break
            realised_q[a.id] = (ldeal["q"] + rng.uniform(-FLOP_NOISE, FLOP_NOISE)) if ldeal else 0.5
        rally_mult = {}
        for a in active:
            fols = followers.get(a.id, [])
            if fols and a.network_today > 0:
                rally_mult[a.id] = 1.0 + RALLY_BOOST * a.network_today * (0.5 + a.rep)
                if len(fols) >= 15:
                    events.append({"day": day, "type": "rally", "who": a.name,
                                   "detail": f"{a.name} networks with {len(fols)} followers "
                                             f"({a.network_today} hour{'s' if a.network_today > 1 else ''})"})
        for a in active:
            wage = (WAGE_BASE + WAGE_SKILL * a.skill) * (0.5 + 0.8 * a.work_ethic) \
                   * rng.uniform(0.85, 1.15)
            if a.stance == "specialist":
                wage *= SPECIALIST_WAGE_MULT
            a.wage_today = wage
            if a.leader_id >= 0:
                leader = agents[a.leader_id]
                if leader.bankrupt or leader.dead:
                    a.leader_id = -1
                    a.money += wage - LIVING_COST
                    continue
                fols = followers.get(leader.id, [])
                realised = realised_q.get(leader.id, 0.5)
                flop = realised < FLOP_THRESHOLD
                n_fols = len(fols)
                crowd = 1.0 + n_fols / COORD_CROWD_DIVISOR
                out = wage * (1 + COORD_SKILL_BONUS * leader.skill / crowd)
                out *= rally_mult.get(leader.id, 1.0)
                if flop:
                    out *= FLOP_OUTPUT
                share_rate = LEADER_SHARE / (1.0 + n_fols / LEADER_SHARE_DIVISOR)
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
                realised = realised_q.get(a.id, 0.5)
                if realised >= 0.5:
                    a.rep = min(1.0, a.rep + REP_COORD_DAY * min(len(fols), 10) / 10.0)

        day_converted, day_lent, day_given = evening_actions(agents, rng)
        total_converted += day_converted
        total_lent += day_lent
        total_given += day_given

        deaths_today = 0
        for a in agents:
            a.peak_money = max(a.peak_money, net_worth(a))
        deaths_by_day.append(deaths_today)
        alive = [a for a in agents if not a.bankrupt and not a.dead]
        ranked = sorted(alive, key=lambda a: -net_worth(a))
        ranked_all = sorted(agents, key=lambda a: -net_worth(a))
        if day == 1:
            for a in agents:
                a.money_rank_day1 = ranked_all.index(a) + 1
        money_leader = ranked[0] if ranked else None
        if money_leader is not None:
            money_leader.days_led_money += 1
        money_leader_history.append({"day": day,
                                     "leader": money_leader.name if money_leader else None,
                                     "money": round(net_worth(money_leader)) if money_leader else 0})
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
            newl = day_leader
            events.append({"day": day, "type": "lead_change", "who": leader_name,
                           "detail": f"{leader_name} ({newl.strategy}) takes the lead with "
                                     f"{day_fols} followers, ${newl.money:,.0f}"})
        if leader_name is not None:
            prev_leader = leader_name
        daily.append({
            "day": day,
            "leader": leader_name,
            "leader_followers": day_fols,
            "leader_money": round(net_worth(day_leader)) if day_leader is not None else 0,
            "leader_strategy": day_leader.strategy if day_leader is not None else None,
            "money_leader": money_leader.name if money_leader is not None else None,
            "top5": [{"name": x.name, "money": round(net_worth(x)), "strategy": x.strategy,
                      "stance": x.stance, "returning": x.returning,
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
            "converted_today": round(day_converted),
            "lent_today": round(day_lent),
            "given_today": round(day_given),
            "rent_today": round(rent),
            "interest_today": round(interest),
            "tax_today": round(tax),
            "money": [round(net_worth(a), 1) for a in agents],
            "cash": [round(a.money, 1) for a in agents],
            "goods": [round(a.goods, 1) for a in agents],
            "rep": [round(a.rep, 3) for a in agents],
            "skill": [round(a.skill, 3) for a in agents],
            "followers": [len(followers.get(a.id, [])) for a in agents],
            "bankrupt": [a.bankrupt for a in agents],
            "dead": [a.dead for a in agents],
        })

    alive = [a for a in agents if not a.bankrupt and not a.dead]
    ranked = sorted(alive, key=lambda a: -net_worth(a)) if alive else []
    ranked_all = sorted(agents, key=lambda a: -net_worth(a))
    winner = ranked[0] if ranked else ranked_all[0]
    richest_overall = ranked_all[0]
    most_skilled = max(agents, key=lambda a: a.skill)
    hardest = max(agents, key=lambda a: a.work_ethic)
    biggest_liar = max(agents, key=lambda a: a.lies_told)
    most_followed = max(agents, key=lambda a: a.followers_peak)
    biggest_waster = max(agents, key=lambda a: a.waste_hours)
    biggest_learner = max(agents, key=lambda a: a.learn_hours)
    biggest_giver = max(agents, key=lambda a: a.given_total)
    biggest_lender = max(agents, key=lambda a: a.lent_total)
    biggest_converter = max(agents, key=lambda a: a.converted_total)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    STANCES = ("stockpiler", "lender", "giver", "guardian", "hider", "specialist", "builder")
    top_by_stance = {}
    for st in STANCES:
        cands = [a for a in agents if a.stance == st]
        top_by_stance[st] = max(cands, key=lambda a: net_worth(a)) if cands else None
    returning = [a for a in agents if a.returning]
    best_returning = max(returning, key=lambda a: net_worth(a))
    returning_in_top10 = sum(1 for a in ranked_all[:10] if a.returning)
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: net_worth(a), default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: net_worth(a), default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {s: sum(1 for a in agents if a.stance == s) for s in STANCES}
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
                "returning": a.returning, "origin_ep": a.origin_ep,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(net_worth(a)),
                "final_cash": round(a.money), "final_goods": round(a.goods),
                "final_loan_out": round(a.loan_out),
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
                "converted_total": round(a.converted_total),
                "rent_total": round(a.rent_total),
                "lent_total": round(a.lent_total),
                "interest_total": round(a.interest_total),
                "default_losses": round(a.default_losses),
                "defaults_hit": a.defaults_hit,
                "given_total": round(a.given_total),
                "tax_paid": round(a.tax_paid),
                "tax_received": round(a.tax_received),
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 champions, each trait the better of two rolls; 21 returning named winners of EP01-EP25 keep the playbook that won their world, 79 other champions roll theirs from traits; plain town: goods pay 0.3%/day rent, loans return +2% next morning with 5% default (70% back), five richest non-hiders pay $6/day to five poorest; stockpilers convert cash above $15 to goods nightly, lenders lend it, givers give $12/day for reputation, guardians read every deal perfectly, hiders dodge the tax but are heard less, specialists learn 2.2x faster, earn 25% more and post no deals, builders learn/help/deal and save; no bankruptcy; winner is highest net worth (cash + goods + loans out) at end of day 30",
        "strategy_counts": strat_counts,
        "stance_counts": stance_counts,
        "returning_count": len(returning),
        "daily": daily,
        "leader_history": leader_history,
        "money_leader_history": money_leader_history,
        "lead_changes": lead_changes,
        "distinct_leaders": distinct_leaders,
        "money_lead_changes": money_lead_changes,
        "distinct_money_leaders": distinct_money_leaders,
        "winner_first_led_day": winner_first_led_day,
        "events": events,
        "total_converted": round(total_converted),
        "total_lent": round(total_lent),
        "total_given": round(total_given),
        "total_rent": round(total_rent),
        "total_interest": round(total_interest),
        "total_default_losses": round(total_default_losses),
        "total_tax": round(total_tax),
        "final_top10": [dict({"rank": i + 1}, **fate(a)) for i, a in enumerate(ranked_all[:10])],
        "winner": dict(fate(winner), strongest_trait=strongest_trait(winner)),
        "winner_alive": (not winner.dead and not winner.bankrupt),
        "runner_up": fate(ranked[1]) if len(ranked) > 1 else fate(ranked_all[1]),
        "winning_margin": round(net_worth(winner) - (net_worth(ranked[1]) if len(ranked) > 1 else 0)),
        "winning_margin_pct": round(100 * (net_worth(winner) - (net_worth(ranked[1]) if len(ranked) > 1 else 0)) / net_worth(winner), 2) if net_worth(winner) else 0.0,
        "richest_overall": fate(richest_overall),
        "best_returning": fate(best_returning),
        "returning_in_top10": returning_in_top10,
        "returning_ranks": {a.name: ranked_all.index(a) + 1 for a in returning},
        "top_grinder": fate(top_grinder) if top_grinder is not None else None,
        "top_schemer": fate(top_schemer) if top_schemer is not None else None,
        "final_leader": fate(max(agents, key=lambda a: len([x for x in agents if x.leader_id == a.id and not x.bankrupt and not x.dead]))),
        "most_skilled": fate(most_skilled),
        "hardest_worker": fate(hardest),
        "biggest_liar": fate(biggest_liar),
        "biggest_giver": fate(biggest_giver),
        "biggest_lender": fate(biggest_lender),
        "biggest_converter": fate(biggest_converter),
        "top_by_stance": {st: (fate(a) if a is not None else None)
                          for st, a in top_by_stance.items()},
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
        "deaths_by_day": deaths_by_day,
        "total_out": sum(1 for a in agents if a.bankrupt or a.dead),
        "final_mean_rep": daily[-1]["mean_rep"] if daily else 0.0,
        "final_mean_skill": daily[-1]["mean_skill"] if daily else 0.0,
        "median_final_money": round(sorted(net_worth(a) for a in agents)[50]),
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
          "| returning:", w["returning"], "| money:", w["final_money"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| returning:", log["runner_up"]["returning"],
          "| money:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("best returning:", log["best_returning"]["name"], "rank", log["best_returning"]["final_rank"],
          "| returning in top10:", log["returning_in_top10"])
    print("returning ranks:", log["returning_ranks"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"])
    for st, t in log["top_by_stance"].items():
        print("top_" + st + ":", t["name"] if t else None, "| money", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None, "| returning", t["returning"] if t else None)
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"], a["returning"]) for a in log["final_top10"]])
