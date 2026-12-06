#!/usr/bin/env python3
"""
EP19 simulation: every night, all the money in town is pooled and
split equally. After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. Every night, ALL the
cash in town is pooled and split equally among the survivors, so
nobody can accumulate cash directly: whatever you hold at sundown is
everyone's by morning. What the split CANNOT touch is what you turned
the cash into during the day:

  - SKILL — learning raises your wage permanently (the base engine).
  - GOODS — in the afternoon you can buy goods at the town price.
    Goods are exempt from the pool, they pay rent (1.2% of their
    value in cash every morning), and the town price drifts every
    day (U(-2.5%, +3.0%)), so a stockpile can gain or lose value.
  - IOUs — a town loan pool. In the afternoon, lenders deposit spare
    cash; stockers borrow it to buy more goods. A loan is exempt
    while it is out: the lender holds a claim, not cash. Loans are
    settled the next afternoon at 0.7% interest; a borrower who
    cannot pay in cash is forced to sell goods to cover it, and
    only what is still unpaid after the sale is a default —
    lenders take that loss pro-rata and the defaulter's reputation
    takes a hit.

Three stances, fixed for the month, rolled from traits (see
pick_stance):

  - STOCKER — converts every spare dollar into goods each afternoon
    (keeping a $25 reserve) and borrows from the pool to buy more,
    up to the value of the goods they already hold.
  - LENDER — deposits every spare dollar into the loan pool each
    afternoon, so their wealth sits in IOUs overnight instead of
    being split. Undeployed deposits are refunded before the split.
  - COASTER — never converts, never lends. Cash is cash; whatever
    the split brings in the morning is what they live on.

One sentence: cash belongs to everyone every night — the game is
what you turn it into before sundown. The winner is the highest
NET WORTH (cash + goods at the town price + IOUs - debts) at the
end of day 30. There is no split on the last night: day 30 is
counting day.

The rest of the economy is the same base as EP01-EP13: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output. Bankruptcy
(money <= 0) is the only way out. There are no deaths in this town.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100 each. Ranking is by NET WORTH
    (cash + goods value + IOUs - debts); bankruptcy (net worth
    <= 0) removes you from the economy — your goods are sold into
    that night's pool and your claims are written off.
  - THE NIGHTLY SPLIT. On nights 1-29, after the afternoon, all
    cash held by survivors is pooled and split equally among the
    survivors. There is no split after day 30.
  - THE AFTERNOON (see afternoon). First, yesterday's loans settle:
    borrowers repay principal + 0.7% interest from their cash;
    shortfalls are defaults (reputation -0.05) and lenders are
    repaid pro-rata from whatever was actually paid. Then lenders
    deposit spare cash (above the $25 reserve) into the pool;
    stockers buy goods with their own spare cash, then borrow from
    the pool (debt capped at half the value of the goods they
    hold, and at $400) to buy more. Undeployed deposits are
    refunded to lenders.
  - GOODS. One town price, starting at $10/unit, drifting once per
    day by U(-2.5%, +3.0%). Every morning, goods pay rent of 1.2%
    of their current value in cash to their owner.
  - STANCES. STOCKER (risk > 0.50) converts and leverages. LENDER
    (honesty > 0.55 and skill > 0.45) lends spare cash out daily.
    COASTER (everyone else) rides the split.
  - DEALS. Each deal proposes a group project with true quality
    q = 0.20 + 0.60*skill + 0.20*U(0,1). A liar may inflate the claim:
    with probability (1-honesty)*(0.4+0.6*risk) they claim
    q*(1+L), L = (0.15+0.60*risk)*U(0.5,1.2). Scholars post only if
    the idea clears 0.55 — they put their name on good ideas only.
  - LISTENING. Each agent samples 6 deals a day (weighted by the
    speaker's reputation — the trusted get heard), plus their current
    leader's deal if they have one. A listener may spot a lie:
    detection probability grows with their skill, their unspent hours
    (attention) and the lie's size. The FIRST listener to spot a lie
    exposes it publicly: the speaker's reputation takes a hit and
    every later listener discounts that deal.
  - FOLLOWING. Each listener follows the best deal they heard,
    scored by perceived quality x (0.35+0.65*speaker reputation),
    with a small loyalty bonus for staying with their current leader.
    A big crowd also dilutes the score a little (divided by
    1 + followers/60). If no deal scores above the threshold they
    work solo. Following is a real economic choice: a follower's
    output is boosted by the leader's skill (1 + 0.30*leader skill,
    diluted as the crowd grows), the follower keeps 90% of it, and
    the leader takes a 10% share of every follower's output — a share
    that also thins with crowd size. A leader's own output also grows
    with their following (1 + 0.02 per follower, capped at 15).
  - NETWORKING. A leader may spend hours networking — but only if
    they actually have followers to rally (followers_yesterday > 0).
    Each network hour adds 0.08*(0.5+reputation) to every follower's
    output that day.
  - PROJECTS CAN FLOP. The followed project's realised quality is
    its deal quality plus execution noise U(-0.12, 0.12), drawn once
    per leader per day. Below 0.50 it flops: followers' output x0.7
    and the leader's reputation drops 0.02.
  - HELP. One hour of helping people raises reputation a little
    (0.012 if honesty > 0.5). From a liar it is cheap talk: +0.004,
    with a 15% chance of being read as flattery (-0.02).
  - REPUTATION (0.02..1.0, starts 0.5) is public. It steers who gets
    heard (sampling weights), who gets followed (follow score) and
    network power. A delivered honest deal (q >= 0.5, no lie) adds
    0.01; a successful coordination day adds up to 0.01. A caught lie
    costs 0.05 + 0.10*L.
  - WAGES. Solo work pays (12 + 30*skill) * (0.5 + 0.8*grit) *
    U(0.85, 1.15), minus a $15 living cost — the same base economy
    as EP01-EP12, so learning and leadership income are visible on
    top of it.
"""
import json, random
from dataclasses import dataclass, field

SEED = 36   # featured run: Martha (grinder, lender) wins by $16 on day 30; see REPRODUCE.md
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the nightly split: what survives it is goods, IOUs and skill ----
GOODS_START_PRICE = 10.0  # town price of one unit of goods on day 0
PRICE_DRIFT_LO = -0.025   # the town price drifts once a day:
PRICE_DRIFT_HI = 0.030    # x (1 + U(-2.5%, +3.0%))
GOODS_YIELD = 0.012       # goods pay rent of 1.2% of value, cash, every morning
LOAN_INTEREST = 0.007     # pool loans cost 0.7% for the day, settled next afternoon
RESERVE = 25.0            # cash reserve nobody converts or lends
BORROW_CAP = 400.0        # absolute cap on one agent's pool debt
REP_DEFAULT = 0.05        # reputation hit for defaulting on a pool loan

# ---- wages (same base economy as EP01-EP12) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0     # wage = (12 + 30*skill) * (0.5 + 0.8*grit) * U(0.85, 1.15)

# ---- learn ----
LEARN_RATE = 0.008                     # skill gain per learn hour: * (0.5 + grit), cap 1.0
SCHOLAR_DEAL_FLOOR = 0.55              # scholars post only if the idea clears this quality

# ---- deals (same machinery as EP04-EP12 pitches) ----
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
    """How an agent relates to the nightly split — fixed for the
    month, rolled from their traits (deterministic: consumes no RNG,
    so the renderer can replay the setup draws exactly).

      - STOCKER: risk > 0.50 — converts spare cash into goods every
        afternoon and borrows from the pool to buy more.
      - LENDER: honesty > 0.55 and skill > 0.45 — deposits spare
        cash into the town loan pool every afternoon.
      - COASTER: everyone else — rides the split."""
    if a.risk > 0.50: return "stocker"
    if a.honesty > 0.55 and a.skill > 0.45: return "lender"
    return "coaster"

def worth(a, price):
    """Net worth: cash + goods at the town price + IOUs - debts.
    This is the number the town is ranked by."""
    return a.money + a.goods * price + a.lent - a.debt

def settle_loans(agents, price):
    """Repay yesterday's pool loans. Each borrower owes debt x
    (1 + LOAN_INTEREST); they pay from their cash first, and if that
    is not enough they are forced to sell goods at the town price
    to cover the rest (a margin call). Only what is still unpaid
    after the sale is a default: reputation hit, debt written off,
    and yesterday's lenders are repaid pro-rata from whatever was
    actually paid in (so the interest is real only when the
    borrowers actually pay). All claims and debts settle to zero.
    Returns the total repaid."""
    owed = {a.id: a.debt * (1.0 + LOAN_INTEREST) for a in agents if a.debt > 0}
    if not owed:
        return 0.0
    total_paid = 0.0
    for a in agents:
        if a.id in owed:
            pay = 0.0
            if not a.bankrupt and not a.dead:
                pay = max(0.0, min(a.money, owed[a.id]))
                a.money -= pay
                short = owed[a.id] - pay
                if short > 1e-9 and a.goods > 0 and price > 0:
                    sell = min(a.goods, short / price)
                    a.goods -= sell; a.liquidated += sell * price
                    a.money += sell * price
                    pay2 = min(a.money, short)
                    a.money -= pay2; pay += pay2
            total_paid += pay
            if pay < owed[a.id] - 1e-9:
                a.rep = max(0.02, a.rep - REP_DEFAULT)
                a.defaults += 1
            a.debt = 0.0
    total_lent = sum(a.lent for a in agents)
    if total_lent > 0:
        for a in agents:
            if a.lent > 0:
                back = a.lent / total_lent * total_paid
                a.money += back
                a.interest_earned += back - a.lent
                a.lent = 0.0
    return total_paid

def afternoon(agents, price, day):
    """The afternoon: settle yesterday's loans, then shelter today's
    cash before the nightly split. Lenders deposit spare cash into
    the pool; stockers buy goods with their own spare cash, then
    borrow from the pool (debt capped at the value of the goods they
    hold, and at BORROW_CAP) to buy more. Undeployed deposits are
    refunded — only money actually lent out is exempt overnight.
    No new loans on day 30 (there is no day 31 to settle them)."""
    settle_loans(agents, price)
    if day >= DAYS:
        return
    pool = 0.0
    for a in agents:
        if a.bankrupt or a.dead or a.stance != "lender":
            continue
        dep = max(0.0, a.money - RESERVE)
        if dep > 0:
            a.money -= dep; a.lent += dep; pool += dep
    for a in agents:
        if a.bankrupt or a.dead or a.stance != "stocker":
            continue
        own = max(0.0, a.money - RESERVE)
        if own > 0:
            a.money -= own; a.goods += own / price; a.bought += own
        if pool > 0:
            want = min(0.5 * a.goods * price - a.debt, BORROW_CAP - a.debt, pool)
            if want > 0:
                a.debt += want; pool -= want
                a.goods += want / price; a.bought += want
    if pool > 0:
        total_lent = sum(a.lent for a in agents)
        if total_lent > 0:
            for a in agents:
                if a.lent > 0:
                    back = a.lent / total_lent * pool
                    a.money += back; a.lent -= back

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
    stance: str = ""             # stocker / lender / coaster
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
    network_today: int = 0        # effective network hours spent today
    unspent: int = 0              # free hours left over today (= offline attention, for lie detection)
    hours_spent: int = 0
    learn_hours: int = 0          # base-day learn hours only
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
    # ---- split-shelter bookkeeping ----
    goods: float = 0.0           # units of goods held (exempt from the pool)
    debt: float = 0.0            # pool debt owed (settled every afternoon)
    lent: float = 0.0            # claim on the loan pool (exempt overnight)
    bought: float = 0.0          # total dollars spent on goods
    rent_earned: float = 0.0     # total goods rent collected
    interest_earned: float = 0.0 # total net interest earned as a lender
    liquidated: float = 0.0      # value of goods force-sold to settle loans
    defaults: int = 0            # times this agent defaulted on a pool loan
    days_led_money: int = 0      # days as the richest agent in town
    money_rank_day1: int = 0     # filled in after day 1

def trait_dict(a):
    return {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
            "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
            "luck": round(a.luck, 2)}

def strongest_trait(a):
    # Skill GROWS through the month (learning), so the honest grouping
    # is by the traits the winner STARTED with — end-state skill is
    # ~1.0 for every learner and the grouping would read skill ~100/100.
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
        a.peak_money = a.money

    events = []
    daily = []
    price = GOODS_START_PRICE   # the town goods price; drifts once a day
    price_history = []
    pool_share_history = []     # cash each survivor woke to, per day (None after day 30)
    total_rent = 0.0
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    leader_history = []   # (day, most-followed leader name, followers)
    money_leader_history = []  # (day, richest agent name, money)
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        # ---- morning: the town goods price drifts, then goods pay rent ----
        price *= 1.0 + rng.uniform(PRICE_DRIFT_LO, PRICE_DRIFT_HI)
        price_history.append(round(price, 3))
        for a in active:
            if a.goods > 0:
                rent = GOODS_YIELD * a.goods * price
                a.money += rent; a.rent_earned += rent; total_rent += rent

        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            # learn: skill grows, capped at 1.0 (skill is exempt from
            # the nightly split — it is one of the three things that
            # survive the pool)
            if nlearn:
                a.skill = min(1.0, a.skill + LEARN_RATE * nlearn * (0.5 + a.work_ethic))
                a.learn_hours += nlearn; day_learn += nlearn
            # networking only counts if there is someone to rally
            nnet_eff = nnet if a.followers_yesterday > 0 else 0
            # deals: scholars post only when the idea is worth posting
            made = 0
            for _ in range(ndeal):
                q = min(1.0, 0.20 + 0.60 * a.skill + 0.20 * rng.random())
                if a.strategy == "scholar" and q < SCHOLAR_DEAL_FLOOR:
                    continue   # saves the hour: it becomes offline attention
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
            a.unspent = FREE_HOURS - spent   # offline attention, for detection
            # help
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
        followers = {a.id: [] for a in active}   # leader id -> follower agents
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


        # ---------------- afternoon: settle, shelter, split ----------------
        afternoon(agents, price, day)
        deaths_today = 0
        seized = 0.0
        for a in agents:
            if a.bankrupt or a.dead:
                continue
            if worth(a, price) <= 0:
                # bankrupt: goods are sold into tonight's pool, cash is
                # swept in, pool claims are written off (debt stays on
                # the books — tomorrow's settlement haircuts it)
                seized += a.goods * price + a.money
                a.goods = 0.0; a.lent = 0.0; a.money = 0.0
                a.bankrupt = True; a.bankrupt_day = day
                a.death_cause = "bankrupt"
                events.append({"day": day, "type": "bankrupt", "who": a.name,
                               "detail": f"{a.name} ({a.strategy}) went broke on day {day}"})
            if not a.bankrupt and not a.dead:
                a.peak_money = max(a.peak_money, worth(a, price))
        deaths_by_day.append(deaths_today)
        # ---------------- the nightly split (nights 1-29) ----------------
        pool_share_today = None
        if day < DAYS:
            survivors = [a for a in agents if not a.bankrupt and not a.dead]
            if survivors:
                pool_total = sum(a.money for a in survivors) + seized
                pool_share_today = pool_total / len(survivors)
                for a in survivors:
                    a.money = pool_share_today
        pool_share_history.append(round(pool_share_today, 1) if pool_share_today is not None else None)
        # ranking is by NET WORTH among the living; the winner is the
        # highest net worth still in the game on day 30.
        alive = [a for a in agents if not a.bankrupt and not a.dead]
        ranked = sorted(alive, key=lambda a: -worth(a, price))
        ranked_all = sorted(agents, key=lambda a: -worth(a, price))
        if day == 1:
            for a in agents:
                a.money_rank_day1 = ranked_all.index(a) + 1
        money_leader = ranked[0] if ranked else None
        if money_leader is not None:
            money_leader.days_led_money += 1
        money_leader_history.append({"day": day,
                                     "leader": money_leader.name if money_leader else None,
                                     "money": round(worth(money_leader, price)) if money_leader else 0})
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
            "leader_money": round(worth(day_leader, price)) if day_leader is not None else 0,
            "leader_strategy": day_leader.strategy if day_leader is not None else None,
            "money_leader": money_leader.name if money_leader is not None else None,
            "top5": [{"name": x.name, "money": round(worth(x, price)), "strategy": x.strategy,
                      "dead": x.dead, "bankrupt": x.bankrupt}
                     for x in ranked_all[:5]],
            "price": round(price, 3),
            "pool_share": round(pool_share_today, 1) if pool_share_today is not None else None,
            "active_count": len(alive),
            "bankrupt_total": sum(1 for a in agents if a.bankrupt),
            "deaths_today": deaths_today,
            "deaths_total": total_deaths,
            "mean_rep": round(sum(a.rep for a in alive) / len(alive), 3) if alive else 0.0,
            "mean_skill": round(sum(a.skill for a in alive) / len(alive), 3) if alive else 0.0,
            "lies_today": sum(1 for p in deals if p["lying"]),
            "lies_caught_today": sum(1 for p in deals if p["exposed"]),
            "money": [round(worth(a, price), 1) for a in agents],
            "cash": [round(a.money, 1) for a in agents],
            "goods_value": [round(a.goods * price, 1) for a in agents],
            "rep": [round(a.rep, 3) for a in agents],
            "skill": [round(a.skill, 3) for a in agents],
            "followers": [len(followers.get(a.id, [])) for a in agents],
            "bankrupt": [a.bankrupt for a in agents],
            "dead": [a.dead for a in agents],
        })

    alive = [a for a in agents if not a.bankrupt and not a.dead]
    ranked = sorted(alive, key=lambda a: -worth(a, price)) if alive else []
    ranked_all = sorted(agents, key=lambda a: -worth(a, price))
    winner = ranked[0] if ranked else ranked_all[0]
    richest_overall = ranked_all[0]
    most_skilled = max(agents, key=lambda a: a.skill)
    hardest = max(agents, key=lambda a: a.work_ethic)
    biggest_liar = max(agents, key=lambda a: a.lies_told)
    most_followed = max(agents, key=lambda a: a.followers_peak)
    biggest_waster = max(agents, key=lambda a: a.waste_hours)
    biggest_learner = max(agents, key=lambda a: a.learn_hours)
    biggest_lender = max(agents, key=lambda a: a.interest_earned)  # most interest earned lending
    biggest_borrower = max(agents, key=lambda a: a.bought)         # most dollars converted to goods
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    top_stocker = max((a for a in agents if a.stance == "stocker"),
                      key=lambda a: worth(a, price), default=None)
    top_lender = max((a for a in agents if a.stance == "lender"),
                     key=lambda a: worth(a, price), default=None)
    top_coaster = max((a for a in agents if a.stance == "coaster"),
                      key=lambda a: worth(a, price), default=None)
    most_honest = min(agents, key=lambda a: (a.lies_told, -a.money))
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: a.money, default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: a.money, default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("stocker", "lender", "coaster"):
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
    total_interest = round(sum(a.interest_earned for a in agents))
    total_bought = round(sum(a.bought for a in agents))
    total_defaults = sum(a.defaults for a in agents)
    total_goods_value = round(sum(a.goods * price for a in agents))
    winner_worth = worth(winner, price)
    runner_worth = worth(ranked[1], price) if len(ranked) > 1 else 0.0

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(worth(a, price)),
                "final_cash": round(a.money),
                "goods_units": round(a.goods, 1),
                "goods_value": round(a.goods * price),
                "debt_end": round(a.debt), "lent_end": round(a.lent),
                "bought": round(a.bought), "rent_earned": round(a.rent_earned),
                "interest_earned": round(a.interest_earned), "defaults": a.defaults,
                "liquidated": round(a.liquidated),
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
        "premise": "100 start with $100 each; every night (1-29) all cash is pooled and split equally among survivors; what survives the split is skill, goods (bought in the afternoon at a drifting town price, rent 1.2%/day) and IOUs (lenders deposit spare cash in a town loan pool, stockers borrow at 0.7%/day to buy more goods, settled next afternoon, defaults haircut lenders); stances: stocker converts+leverages, lender lends, coaster rides the split; winner is the highest net worth (cash + goods + IOUs - debt) at the end of day 30",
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
        "final_price": round(price, 3),
        "price_history": price_history,
        "pool_share_history": pool_share_history,
        "pool_share_day1": pool_share_history[0] if pool_share_history else None,
        "pool_share_day29": pool_share_history[28] if len(pool_share_history) > 28 else None,
        "total_rent_paid": round(total_rent),
        "total_interest_earned": total_interest,
        "total_bought": total_bought,
        "total_defaults": total_defaults,
        "total_goods_value": total_goods_value,
        "final_top10": [dict({"rank": i + 1}, **fate(a)) for i, a in enumerate(ranked_all[:10])],
        "winner": dict(fate(winner), strongest_trait=strongest_trait(winner)),
        "winner_alive": (not winner.dead and not winner.bankrupt),
        "runner_up": fate(ranked[1]) if len(ranked) > 1 else fate(ranked_all[1]),
        "winning_margin": round(winner_worth - runner_worth),
        "winning_margin_pct": round(100 * (winner_worth - runner_worth) / winner_worth, 2) if winner_worth else 0.0,
        "richest_overall": fate(richest_overall),
        "top_grinder": fate(top_grinder) if top_grinder is not None else None,
        "top_schemer": fate(top_schemer) if top_schemer is not None else None,
        "final_leader": fate(max(agents, key=lambda a: len([x for x in agents if x.leader_id == a.id and not x.bankrupt and not x.dead]))),
        "most_skilled": fate(most_skilled),
        "hardest_worker": fate(hardest),
        "biggest_liar": fate(biggest_liar),
        "biggest_lender": fate(biggest_lender),
        "biggest_borrower": fate(biggest_borrower),
        "top_stocker": fate(top_stocker) if top_stocker is not None else None,
        "top_lender": fate(top_lender) if top_lender is not None else None,
        "top_coaster": fate(top_coaster) if top_coaster is not None else None,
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
        "median_final_money": round(sorted(worth(a, price) for a in agents)[50]),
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
          "| worth:", w["final_money"], "| cash:", w["final_cash"],
          "| goods:", w["goods_value"], "| goods units:", w["goods_units"],
          "| days led worth:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| worth:", log["runner_up"]["final_money"],
          "| days led worth:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("goods price: start $10 -> final $", log["final_price"],
          "| total bought $", log["total_bought"], "| goods value at end $", log["total_goods_value"],
          "| rent paid $", log["total_rent_paid"], "| interest earned $", log["total_interest_earned"],
          "| defaults:", log["total_defaults"])
    print("pool share: day 1 $", log["pool_share_day1"], "-> day 29 $", log["pool_share_day29"])
    print("worth lead changes:", log["money_lead_changes"], "| distinct worth leaders:",
          log["distinct_money_leaders"], "| follower-lead changes:", log["lead_changes"])
    print("biggest lender:", log["biggest_lender"]["name"], "earned $",
          log["biggest_lender"]["interest_earned"], "| rank", log["biggest_lender"]["final_rank"],
          "| worth", log["biggest_lender"]["final_money"])
    print("top stocker:", log["top_stocker"]["name"], "| worth", log["top_stocker"]["final_money"],
          "| rank", log["top_stocker"]["final_rank"], "| goods", log["top_stocker"]["goods_value"])
    print("top lender:", log["top_lender"]["name"], "| worth", log["top_lender"]["final_money"],
          "| rank", log["top_lender"]["final_rank"])
    print("top coaster:", log["top_coaster"]["name"], "| worth", log["top_coaster"]["final_money"],
          "| rank", log["top_coaster"]["final_rank"], "| cash", log["top_coaster"]["final_cash"])
    print("day-1 worth leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final worth:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
