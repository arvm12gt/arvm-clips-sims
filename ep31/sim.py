#!/usr/bin/env python3
"""
EP31 simulation (Season 2 opener): the same 100 people, but the
rule changes every week. After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. Thirty days, but the
town changes its rule every week:

  - WEEK 1 (days 1-7) HONESTY PAYS: a delivered honest deal earns a
    $5 bonus; a caught lie costs a $20 fine.
  - WEEK 2 (days 8-14) DEBTS WIPED: anyone may borrow from the town
    bank (debt cap by stance, 3% nightly interest); on the last
    night of the week every debt is wiped clean. Borrowed cash can
    be turned into goods (2% fee), which the wipe cannot touch.
  - WEEK 3 (days 15-21) MONEY EXPIRES: every night, cash above $50
    decays 5%. Goods never expire and pay 0.3% rent a day.
  - WEEK 4 (days 22-30) GIFTS DOUBLE: give up to $12 a night and
    the town pays you back double the next morning.

Four stances, fixed for the month, rolled from traits (pick_stance):
ADAPTER re-optimises for every week's rule (but pays a retooling
cost: half learning and -15% wages on the first two days of each
week); SPECIALIST plays one game all month — learn, work, save cash,
ignore every rule (extra learn hour a day, +35% craft-mastery
wage premium); GAMER pushes every rule to its loophole and
consumes 25% of borrowed cash;
STEADY uses each rule at half strength.

Winner = highest net worth (cash + goods - debt) at end of day 30.
No bankruptcy, no deaths. Base economy (deals, following, wages)
is the same as EP01-EP30; see REPRODUCE.md for all parameters.
"""
import json, math, random
from dataclasses import dataclass, field

SEED = 348   # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the weekly rules ----
GOODS_RENT = 0.003          # goods pay 0.3% rent every evening
CONVERT_FEE = 0.02          # turning cash into goods costs 2%
HONEST_BONUS = 5.0          # week 1: delivered honest deal bonus
LIE_FINE = 20.0             # week 1: caught-lie fine
DEBT_CAP = {"adapter": 120.0, "gamer": 220.0, "steady": 60.0, "specialist": 0.0}
DEBT_INTEREST = 0.03        # nightly, until the wipe
GAMER_SPEND_FRAC = 0.25     # gamer consumes 40% of borrowed cash
EXPIRY_RATE = 0.05          # week 3: nightly cash decay above the floor
EXPIRY_FLOOR = 50.0
GIFT_CAP = 12.0             # week 4: give up to $20, town pays back double
RESERVE = 15.0

def week_of(day):
    return 1 if day <= 7 else 2 if day <= 14 else 3 if day <= 21 else 4
RULE_NAMES = {1: "honesty", 2: "debt", 3: "expiry", 4: "gifts"}

# ---- wages (same base economy as EP01-EP25) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0     # wage = (12 + 30*skill) * (0.5 + 0.8*grit) * mood * U(0.85, 1.15)

# ---- learn ----
LEARN_RATE = 0.008                     # skill gain per learn hour: * (0.5 + grit), cap 1.0
SCHOLAR_DEAL_FLOOR = 0.55              # scholars post only if the idea clears this quality

# ---- deals (same machinery as EP04-EP25 pitches) ----
DEAL_COST = 1                          # 1 free hour per deal
DEALS_HEARD = 6                        # deals a listener samples per day (+ current leader's)
FOLLOW_THRESHOLD = 0.30                # min follow score, else work solo
LOYALTY_BONUS = 0.04                   # score bonus for staying with current leader
REP_HEAR_WEIGHT = 0.20                 # sampling weight = (0.20 + rep) x (4 / deals made today)
FOLLOW_REP_WEIGHT = 0.35               # follow score = perceived q * (0.35 + 0.65*rep)

# ---- lies & detection ----
LIE_BASE, LIE_RISK = 0.15, 0.60        # L = (0.15 + 0.60*risk) * U(0.5, 1.2)
REP_LIE_CAUGHT = 0.05                  # rep hit: + 0.10 * L on top
DETECT_BASE, DETECT_SKILL = 0.08, 0.35 # p_detect = 0.08 + 0.35*skill + 0.02*unspent + 0.25*L
DETECT_ATTENTION, DETECT_LIE = 0.02, 0.25
EXPOSED_DISCOUNT = 0.80                # exposed deal perceived at 80% of true quality

# ---- coordination ----
COORD_SKILL_BONUS = 0.30               # follower output x (1 + 0.30*leader skill), crowd-diluted
COORD_CROWD_DIVISOR = 30.0             # skill bonus divided by (1 + followers/30)
LEADER_SHARE = 0.10                    # leader takes 10% of each follower's output, crowd-thinned
LEADER_SHARE_DIVISOR = 20.0            # share rate divided by (1 + followers/20)
LEADER_CROWD_BONUS = 0.02              # leader's own output +2% per follower, cap 15
LEADER_CROWD_CAP = 15
RALLY_BOOST = 0.08                     # per network hour: +0.08*(0.5+rep) follower output
FLOP_NOISE = 0.12                      # realised quality = deal q + U(-0.12, 0.12), once per leader/day
FLOP_THRESHOLD = 0.50                  # realised quality below this = flop
SCORE_CROWD_DIVISOR = 60.0             # follow score divided by (1 + followers/60)
FLOP_OUTPUT = 0.70                     # flop: followers' output x0.7
REP_FLOP = 0.02
REP_HONEST_DEAL = 0.01                 # delivered honest deal with q >= 0.5
REP_COORD_DAY = 0.01                   # successful coordination day (scaled by followers/10)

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

# day plan (learn, deal, network, help, waste) in hours per day, by strategy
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
    """Rolled from risk/honesty only (never skill/grit, the wage
    traits), deterministic, consumes no RNG.
      - GAMER: risk > 0.62 — pushes every rule to its loophole.
      - ADAPTER: luck > 0.55 (and not gamer) — re-optimises weekly,
        pays retooling. Rolled from luck so honesty (which the base
        economy already rewards through reputation) does not stack.
      - STEADY: honesty > 0.50 (and not above) — half-strength rules.
      - SPECIALIST: everyone else — one game all month, ignores rules."""
    if a.risk > 0.62: return "gamer"
    if a.luck > 0.55: return "adapter"
    if a.honesty > 0.50: return "steady"
    return "specialist"

def net_worth(a):
    return a.money + a.goods - a.debt

def convert(a, amount):
    """Cash -> goods at a 2% fee. Returns dollars converted."""
    amount = max(0.0, min(amount, a.money - RESERVE))
    if amount <= 0: return 0.0
    a.money -= amount
    a.goods += amount * (1 - CONVERT_FEE)
    a.converted_total += amount
    return amount

def evening_actions(agents, day):
    """Goods rent, then the week's rule. Returns town totals dict."""
    wk = week_of(day)
    tot = {"borrowed": 0.0, "wiped": 0.0, "expired": 0.0, "given": 0.0, "gift_bonus": 0.0}
    for a in agents:
        a.goods *= (1 + GOODS_RENT)
        if wk == 2:
            cap = DEBT_CAP[a.stance]
            if cap > 0 and a.debt < cap:
                amt = cap - a.debt
                a.debt += amt; a.money += amt
                a.borrowed_total += amt; tot["borrowed"] += amt
                if a.stance == "gamer":
                    spend = amt * GAMER_SPEND_FRAC
                    a.money -= spend; a.consumed_total += spend
                convert(a, a.money - RESERVE)
            a.debt *= (1 + DEBT_INTEREST)
            if day == 14 and a.debt > 0:
                a.wiped_total += a.debt; tot["wiped"] += a.debt; a.debt = 0.0
        elif wk == 3:
            if a.stance == "adapter":
                convert(a, a.money - RESERVE)
            elif a.stance in ("steady", "gamer"):
                convert(a, (a.money - EXPIRY_FLOOR) * 0.5)
            # specialist: keeps the cash, rides the decay
            if a.money > EXPIRY_FLOOR:
                lost = (a.money - EXPIRY_FLOOR) * EXPIRY_RATE
                a.money -= lost; a.expired_total += lost; tot["expired"] += lost
        elif wk == 4:
            if a.stance in ("adapter", "gamer", "steady"):
                cap = GIFT_CAP if a.stance != "steady" else GIFT_CAP / 2
                give = min(cap, max(0.0, a.money - RESERVE))
                if give > 0:
                    a.money -= give
                    a.given_total += give; tot["given"] += give
                    a.pending_gift = give * 2  # town pays back double next morning
    return tot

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
    stance: str = ""             # adapter / specialist / gamer / steady
    money: float = START_MONEY
    rep: float = 0.5
    bankrupt: bool = False
    bankrupt_day: int = -1
    dead: bool = False           # no deaths in this town (kept for log shape)
    death_day: int = -1
    death_cause: str = ""
    wage_today: float = 0.0      # wage earned today (before living cost)
    lies_today: int = 0          # lies told today (reset each morning)
    peak_money: float = START_MONEY
    skill_start: float = 0.0
    leader_id: int = -1          # who this agent follows (-1 = solo)
    followers_yesterday: int = 0  # followers at end of yesterday (network only if > 0)
    network_today: int = 0       # effective network hours spent today
    unspent: int = 0             # free hours left over today (= offline attention, for lie detection)
    hours_spent: int = 0
    learn_hours: int = 0         # base-day learn hours only
    waste_hours: int = 0
    deals: int = 0
    network: int = 0
    helps: int = 0
    lies_told: int = 0
    lies_caught: int = 0
    followers_peak: int = 0
    days_as_leader: int = 0      # days as the town's most-followed leader
    leadership_income: float = 0.0  # share collected from followers
    follower_bonus_earned: float = 0.0  # extra output earned by following vs solo
    projects_led: int = 0        # days leading >=1 follower
    projects_flopped: int = 0
    # ---- weekly-rule bookkeeping ----
    goods: float = 0.0
    debt: float = 0.0
    pending_gift: float = 0.0
    borrowed_total: float = 0.0
    wiped_total: float = 0.0
    expired_total: float = 0.0
    given_total: float = 0.0
    gift_bonus_total: float = 0.0
    honesty_bonus_total: float = 0.0
    fines_total: float = 0.0
    converted_total: float = 0.0
    consumed_total: float = 0.0
    days_led_money: int = 0      # days as the richest agent in town (net worth)
    money_rank_day1: int = 0     # filled in after day 1

def trait_dict(a):
    return {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
            "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
            "luck": round(a.luck, 2)}

def strongest_trait(a):
    # Skill GROWS and SHRINKS through the month (learning + trading), so
    # the honest grouping is by the traits the winner STARTED with.
    vals = [("skill", a.skill_start), ("grit", a.work_ethic), ("risk", a.risk),
            ("honesty", a.honesty), ("luck", a.luck)]
    return max(vals, key=lambda kv: kv[1])[0]

def run(seed=SEED):
    rng = random.Random(seed)
    # --- setup: 5 trait draws per agent, fixed order (renderer replays this) ---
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
        a.peak_money = net_worth(a)


    events = []
    daily = []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    rule_totals = {"borrowed": 0.0, "wiped": 0.0, "expired": 0.0, "given": 0.0}
    leader_history = []
    money_leader_history = []
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        wk = week_of(day)
        # ---- morning: gift double-back lands ----
        for a in agents:
            if a.pending_gift > 0:
                a.money += a.pending_gift
                a.gift_bonus_total += a.pending_gift - a.pending_gift / 2
                a.pending_gift = 0.0

        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if a.stance == "specialist":
                nlearn += 1  # one game all month: an extra hour of craft
            if a.stance == "adapter" and day in (1, 2, 8, 9, 15, 16, 22, 23):
                nlearn = nlearn // 2  # retooling for the new rule
            if nlearn:
                a.skill = min(1.0, a.skill + LEARN_RATE * nlearn * (0.5 + a.work_ethic))
                a.learn_hours += nlearn; day_learn += nlearn
            nnet_eff = nnet if a.followers_yesterday > 0 else 0
            made = 0
            for _ in range(ndeal):
                q = min(1.0, 0.20 + 0.60 * a.skill + 0.20 * rng.random())
                if a.strategy == "scholar" and q < SCHOLAR_DEAL_FLOOR:
                    continue
                if wk == 1 and a.stance in ("adapter", "steady"):
                    lying = False  # honesty pays: they play it straight
                elif wk == 1 and a.stance == "gamer":
                    lying = rng.random() < min(0.9, (1 - a.honesty) * (0.4 + 0.6 * a.risk) * 1.8)
                else:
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
            for _ in range(nhelp):
                if a.honesty > 0.5:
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

        # ---------------- listening & following ----------------
        made_count = {}
        for p in deals:
            made_count[p["speaker"].id] = made_count.get(p["speaker"].id, 0) + 1
        weights = [(REP_HEAR_WEIGHT + p["speaker"].rep) * (4.0 / made_count[p["speaker"].id])
                   for p in deals]
        wsum = sum(weights)
        followers = {a.id: [] for a in active}
        for a in active:
            heard = []
            if deals and wsum > 0:
                idxs = set()
                tries = 0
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
                if sp is a or sp.bankrupt or sp.dead:
                    continue
                if p["lying"] and not p["exposed"]:
                    pd = min(0.90, max(0.02, DETECT_BASE + DETECT_SKILL * a.skill
                                        + DETECT_ATTENTION * a.unspent + DETECT_LIE * p["L"]))
                    if rng.random() < pd:
                        p["exposed"] = True
                        sp.rep = max(0.02, sp.rep - (REP_LIE_CAUGHT + 0.10 * p["L"]))
                        sp.lies_caught += 1; total_caught += 1
                        if wk == 1:
                            sp.money -= LIE_FINE; sp.fines_total += LIE_FINE
                        if p["L"] >= 0.45:
                            events.append({"day": day, "type": "exposed", "who": sp.name,
                                           "detail": f"{sp.name} caught lying: claimed a project worth "
                                                     f"{p['claim']:.2f} that was really {p['q']:.2f}"})
                if p["exposed"]:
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
                if wk == 1:
                    p["speaker"].money += HONEST_BONUS
                    p["speaker"].honesty_bonus_total += HONEST_BONUS

        # ---------------- work phase: wages ----------------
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
            if a.stance == "adapter" and day in (1, 2, 8, 9, 15, 16, 22, 23):
                wage *= 0.85  # retooling cost
            if a.stance == "specialist":
                wage *= 1.35  # craft mastery premium: one game, played deep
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

        # ---------------- evening: the week's rule ----------------
        day_tot = evening_actions(agents, day)
        for k in rule_totals: rule_totals[k] += day_tot[k]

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
            "rule": RULE_NAMES[wk],
            "borrowed_today": round(day_tot["borrowed"]),
            "wiped_today": round(day_tot["wiped"]),
            "expired_today": round(day_tot["expired"]),
            "given_today": round(day_tot["given"]),
            "money": [round(net_worth(a), 1) for a in agents],
            "cash": [round(a.money, 1) for a in agents],
            "goods": [round(a.goods, 1) for a in agents],
            "debt": [round(a.debt, 1) for a in agents],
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
    biggest_borrower = max(agents, key=lambda a: a.borrowed_total)
    biggest_giver = max(agents, key=lambda a: a.given_total)
    most_expired = max(agents, key=lambda a: a.expired_total)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    top_adapter = max((a for a in agents if a.stance == "adapter"),
                     key=lambda a: net_worth(a), default=None)
    top_gamer = max((a for a in agents if a.stance == "gamer"),
                    key=lambda a: net_worth(a), default=None)
    top_steady = max((a for a in agents if a.stance == "steady"),
                        key=lambda a: net_worth(a), default=None)
    top_specialist = max((a for a in agents if a.stance == "specialist"),
                     key=lambda a: net_worth(a), default=None)
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: net_worth(a), default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: net_worth(a), default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("adapter", "specialist", "gamer", "steady"):
        stance_counts[s] = sum(1 for a in agents if a.stance == s)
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
    liar_deaths = 0
    first_death_day = None
    total_goods = round(sum(a.goods for a in agents))
    total_cash = round(sum(a.money for a in agents))

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(net_worth(a)),
                "final_cash": round(a.money),
                "final_goods": round(a.goods),
                "final_debt": round(a.debt),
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
                "borrowed_total": round(a.borrowed_total),
                "wiped_total": round(a.wiped_total),
                "expired_total": round(a.expired_total),
                "given_total": round(a.given_total),
                "gift_bonus_total": round(a.gift_bonus_total),
                "honesty_bonus_total": round(a.honesty_bonus_total),
                "fines_total": round(a.fines_total),
                "converted_total": round(a.converted_total),
                "consumed_total": round(a.consumed_total),
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 start with $100 cash; the rule changes every week: week 1 honesty pays ($5 honest-deal bonus, $20 caught-lie fine), week 2 debts wiped (borrow to a stance cap at 3% nightly interest, all debt forgiven night of day 14; borrowed cash can become goods at a 2% fee), week 3 money expires (cash above $50 decays 5% nightly; goods pay 0.3% rent and never expire), week 4 gifts double (give up to $12 nightly, town pays back double next morning); adapters re-optimise weekly at a retooling cost, specialists ignore every rule and learn an extra hour, gamers push loopholes and consume 25% of borrowed cash, steady use rules at half strength; no bankruptcy, no deaths; winner is highest net worth (cash + goods - debt) at end of day 30",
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
        "rule_totals": {k: round(v) for k, v in rule_totals.items()},
        "total_goods": total_goods,
        "total_cash": total_cash,
        "final_top10": [dict({"rank": i + 1}, **fate(a)) for i, a in enumerate(ranked_all[:10])],
        "winner": dict(fate(winner), strongest_trait=strongest_trait(winner)),
        "winner_alive": (not winner.dead and not winner.bankrupt),
        "runner_up": fate(ranked[1]) if len(ranked) > 1 else fate(ranked_all[1]),
        "winning_margin": round(net_worth(winner) - (net_worth(ranked[1]) if len(ranked) > 1 else 0)),
        "winning_margin_pct": round(100 * (net_worth(winner) - (net_worth(ranked[1]) if len(ranked) > 1 else 0)) / net_worth(winner), 2) if net_worth(winner) else 0.0,
        "richest_overall": fate(richest_overall),
        "top_grinder": fate(top_grinder) if top_grinder is not None else None,
        "top_schemer": fate(top_schemer) if top_schemer is not None else None,
        "final_leader": fate(max(agents, key=lambda a: len([x for x in agents if x.leader_id == a.id and not x.bankrupt and not x.dead]))),
        "most_skilled": fate(most_skilled),
        "hardest_worker": fate(hardest),
        "biggest_liar": fate(biggest_liar),
        "biggest_borrower": fate(biggest_borrower),
        "biggest_giver": fate(biggest_giver),
        "most_expired": fate(most_expired),
        "top_adapter": fate(top_adapter) if top_adapter is not None else None,
        "top_gamer": fate(top_gamer) if top_gamer is not None else None,
        "top_steady": fate(top_steady) if top_steady is not None else None,
        "top_specialist": fate(top_specialist) if top_specialist is not None else None,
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
        "liar_deaths": liar_deaths,
        "deaths_by_day": deaths_by_day,
        "first_death_day": first_death_day,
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
          "| net worth:", w["final_money"], "| cash:", w["final_cash"],
          "| goods:", w["final_goods"], "| days led:", w["days_led_money"],
          "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| net worth:", log["runner_up"]["final_money"],
          "| days led:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"], "| rule totals:", log["rule_totals"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"])
    for k in ("top_adapter", "top_gamer", "top_steady", "top_specialist",
              "biggest_borrower", "biggest_giver", "most_expired"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| net worth", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None)
    print("day-1 leader:", log["daily"][0]["money_leader"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"], "flops:", log["total_flops"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
