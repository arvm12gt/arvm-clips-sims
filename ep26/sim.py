#!/usr/bin/env python3
"""
EP26 simulation: everyone in this town can see the exact day they
will die. After 30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck — and each carrying a
death date, visible to everyone, hanging over their head like the
reputation number in EP21. The dates are drawn from an exponential
distribution with a mean of 120 days: about 22 of the 100 die inside
the 30 days, about 17 more die in the month after counting day, and
the rest have years. Nobody can change their date. What the date
changes is what money is FOR:

  - BUILDER (dies after day 60) — time is long, so they invest in it:
    the base economy, learning included. Skill pays off over years.
  - SPRINTER (dies days 31-60) — just enough time to finish rich,
    not enough for learning to pay. No learning, no wasted hours:
    overtime wages (x1.50) and save everything.
  - GIVER (dies within 30 days, honesty > 0.55) — cannot take it
    with them, so they give it away while alive: every evening 25%
    of their cash above a $15 reserve is split among their followers
    (or to their leader if they have none). Extra hours helping.
  - SPENDER (dies within 30 days, risk > 0.5) — checked out:
    shorter days (wages x0.75), hours wasted, and every evening all
    cash above $15 is consumed. Enjoy it while it is theirs.
  - DENIER (dies within 30 days, everyone else) — behaves exactly
    as if immortal: base day plan, learning included, saves as
    usual, and dies with the money unspent.

THE ESTATE RULE (stated plainly in the video): when you die at the
end of your death day, whatever money is left goes to the person you
follow — your leader — if they are still alive; if you followed
nobody (or they are dead too), it is split equally among the living.
Debts die with you: a negative balance is simply gone. The dead
leave the game: no wages, no deals, no following.

The winner is the RICHEST PERSON STILL ALIVE at the end of day 30.
Dying rich does not count — that is the whole point of the town.

The rest of the economy is the same base as EP01-EP25: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output. Nobody goes
bankrupt; a negative balance just keeps working.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100 cash each. Ranking is by money among
    the living. No bankruptcy.
  - DEATH DATES. After the 5 trait draws, each agent draws one more
    uniform u; death_day = 1 + floor(-ln(1-u) * 120). Mean 120 days,
    median about day 84. P(die within 30 days) = 22%, P(days 31-60)
    = 17%, P(after day 60) = 61%. Dates are public and exact: an
    agent with death_day = d works normally through day d and dies
    at the end of that day, after the evening phase.
  - STANCES are fixed by death date and traits (see pick_stance):
    BUILDER death_day > 60; SPRINTER 31-60; within 30 days, GIVER
    if honesty > 0.55, else SPENDER if risk > 0.5, else DENIER.
  - DAY PLANS. Builders and deniers use the base strategy plan.
    Sprinters: (learn 0, deals 2, network 1, help 0, waste 0) and
    wages x1.50 overtime. Spenders: (0, 1, 0, 0, 4), wages x0.75.
    Givers: (0, 1, 1, 3, 0), wages x1.00.
  - THE EVENING (see evening_actions). Spenders consume all cash
    above $15 (it leaves the economy). Givers gift 25% of cash above
    $15, split among their living followers, else to their living
    leader, else split among the living. Everyone else does nothing.
  - DEATHS (see process_deaths). End of day: agents whose death_day
    is today die. Estate = max(money, 0) passes to their leader if
    alive and not themselves, else split equally among the living.
    The dead agent's recorded money freezes at its death-day value
    for the log; they take no further part.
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
    as EP01-EP25, times the stance wage multiplier (sprinter 1.50,
    spender 0.75, everyone else 1.00).
"""
import json, math, random
from dataclasses import dataclass, field

SEED = 199
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- death dates (everyone can see the exact day they will die) ----
RESERVE = 15.0         # spenders/givers keep $15 cash back (one day's living cost)
DEATH_MEAN = 120.0     # death_day = 1 + floor(-ln(1-u) * DEATH_MEAN); P(<=30d)=22%
SPRINTER_WAGE_MULT = 1.50   # overtime: no learning, no wasted hours
SPENDER_WAGE_MULT = 0.75    # checked out: shorter days
GIFT_RATE = 0.25            # givers gift this share of cash above reserve, nightly
STANCE_PLAN = {             # (learn, deal, network, help, waste) overrides
    "sprinter": (0, 2, 1, 0, 0),
    "spender":  (0, 1, 0, 0, 4),
    "giver":    (0, 1, 1, 3, 0),
}
STANCE_WAGE_MULT = {"sprinter": SPRINTER_WAGE_MULT, "spender": SPENDER_WAGE_MULT}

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
    """How an agent relates to their death date — fixed for the
    month, determined by the date and their traits (deterministic:
    consumes no RNG).

      - BUILDER: death_day > 60 — time is long; base economy,
        learning included.
      - SPRINTER: death_day 31-60 — just enough time; overtime
        wages, no learning, save everything.
      - GIVER: death_day <= 30 and honesty > 0.55 — gives money
        away nightly while alive.
      - SPENDER: death_day <= 30 and risk > 0.5 — consumes cash
        nightly, checked out of work.
      - DENIER: death_day <= 30, everyone else — behaves as if
        immortal and dies with the money unspent."""
    if a.death_day > 60: return "builder"
    if a.death_day > 30: return "sprinter"
    if a.honesty > 0.55: return "giver"
    if a.risk > 0.5: return "spender"
    return "denier"

def net_worth(a):
    return a.money

def evening_actions(agents, followers):
    """The evening phase (after wages, before deaths). Spenders
    consume all cash above the reserve. Givers gift GIFT_RATE of
    cash above the reserve, split among their living followers,
    else to their living leader, else split among the living.
    Returns (gifted_dollars, consumed_dollars)."""
    gifted = consumed = 0.0
    living = [a for a in agents if not a.dead]
    for a in living:
        if a.stance == "spender":
            amt = max(a.money - RESERVE, 0.0)
            if amt > 0:
                a.money -= amt
                a.consumed_total += amt; consumed += amt
        elif a.stance == "giver":
            amt = GIFT_RATE * max(a.money - RESERVE, 0.0)
            if amt <= 0:
                continue
            a.money -= amt
            a.gifted_total += amt; gifted += amt
            fols = [x for x in followers.get(a.id, []) if not x.dead and x is not a]
            if fols:
                share = amt / len(fols)
                for x in fols:
                    x.money += share; x.gifts_received += share
            elif a.leader_id >= 0 and not agents[a.leader_id].dead \
                    and agents[a.leader_id] is not a:
                heir = agents[a.leader_id]
                heir.money += amt; heir.gifts_received += amt
            else:
                others = [x for x in living if x is not a]
                if others:
                    share = amt / len(others)
                    for x in others:
                        x.money += share; x.gifts_received += share
    return gifted, consumed

def process_deaths(agents, day, events):
    """End of day: agents whose death_day is today die. Estate =
    max(money, 0) passes to their leader if alive and not
    themselves, else split equally among the living. Debts die
    with them. The dead agent's money freezes at its death-day
    value for the log. Returns (deaths_today, estate_dollars)."""
    dying = [a for a in agents if not a.dead and a.death_day == day]
    estate_total = 0.0
    for a in dying:
        a.dead = True
        a.death_cause = "date"
        estate = max(a.money, 0.0)
        a.estate_left = estate
        estate_total += estate
        if estate > 0:
            living = [x for x in agents if not x.dead]
            if a.leader_id >= 0 and not agents[a.leader_id].dead \
                    and agents[a.leader_id] is not a:
                heir = agents[a.leader_id]
                heir.money += estate; heir.estate_received += estate
            elif living:
                share = estate / len(living)
                for x in living:
                    x.money += share; x.estate_received += share
        if estate >= 500 or a.days_led_money > 0:
            events.append({"day": day, "type": "death", "who": a.name,
                           "detail": f"{a.name} ({a.stance}) died on day {day} "
                                     f"with ${estate:,.0f} left behind"})
    return len(dying), estate_total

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
    stance: str = ""             # builder / sprinter / giver / spender / denier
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
    # ---- death-date bookkeeping ----
    consumed_total: float = 0.0   # cash consumed all month (spenders)
    gifted_total: float = 0.0     # cash gifted away while alive (givers)
    gifts_received: float = 0.0   # gifts received from givers
    estate_received: float = 0.0  # inheritance received from the dead
    estate_left: float = 0.0      # money left behind at death (0 if alive)
    days_led_money: int = 0      # days as the richest agent in town (net worth)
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
    # --- death dates: one extra draw per agent, AFTER all trait draws
    # (renderer replays the 5 trait draws per agent exactly) ---
    for a in agents:
        u = rng.random()
        a.death_day = 1 + int(-math.log(1.0 - u) * DEATH_MEAN)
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
    total_gifted = 0.0
    total_consumed = 0.0
    total_estates = 0.0
    leader_history = []   # (day, most-followed leader name, followers)
    money_leader_history = []  # (day, richest agent name, money)
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = STANCE_PLAN.get(a.stance, DAY_PLAN[a.strategy])
            # learn: skill grows, capped at 1.0 (skill is the town's only
            # durable asset — it is NOT life: learning never buys days)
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
                   * rng.uniform(0.85, 1.15) * STANCE_WAGE_MULT.get(a.stance, 1.0)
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


        # ---------------- evening: spend / give ----------------
        # Wages are settled; spenders consume and givers give before
        # the day ends (see evening_actions). Nobody goes bankrupt
        # in this town — a negative balance keeps working.
        day_gifted, day_consumed = evening_actions(agents, followers)
        total_gifted += day_gifted
        total_consumed += day_consumed

        # ---------------- deaths: the date arrives ----------------
        deaths_today, day_estates = process_deaths(agents, day, events)
        total_deaths += deaths_today
        total_estates += day_estates
        for a in agents:
            a.peak_money = max(a.peak_money, net_worth(a))
        deaths_by_day.append(deaths_today)
        # ranking is by money among the living; the winner is the richest
        # agent still in the game on day 30.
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
                     for x in ranked[:5]],
            "active_count": len(alive),
            "bankrupt_total": sum(1 for a in agents if a.bankrupt),
            "deaths_today": deaths_today,
            "deaths_total": total_deaths,
            "mean_rep": round(sum(a.rep for a in alive) / len(alive), 3) if alive else 0.0,
            "mean_skill": round(sum(a.skill for a in alive) / len(alive), 3) if alive else 0.0,
            "lies_today": sum(1 for p in deals if p["lying"]),
            "lies_caught_today": sum(1 for p in deals if p["exposed"]),
            "gifted_today": round(day_gifted),
            "consumed_today": round(day_consumed),
            "estates_today": round(day_estates),
            "mean_balance": round(sum(a.money for a in agents) / N, 1),
            "negative_balances": sum(1 for a in agents if a.money < 0),
            "money": [round(net_worth(a), 1) for a in agents],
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
    biggest_giver = max(agents, key=lambda a: a.gifted_total)      # most gifted while alive
    biggest_spender = max(agents, key=lambda a: a.consumed_total)   # most cash consumed
    dead_agents = [a for a in agents if a.dead]
    richest_dead = max(dead_agents, key=lambda a: a.money, default=None)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    def top_stance(s):
        return max((a for a in agents if a.stance == s and not a.dead),
                   key=lambda a: net_worth(a), default=None)
    top_builder = top_stance("builder")
    top_sprinter = top_stance("sprinter")
    top_giver = top_stance("giver")
    top_spender = top_stance("spender")
    top_denier = top_stance("denier")
    most_honest = min(agents, key=lambda a: (a.lies_told, -a.money))
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: net_worth(a), default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: net_worth(a), default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("builder", "sprinter", "giver", "spender", "denier"):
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
    liar_deaths = sum(1 for a in agents if a.dead and a.lies_told > 0)
    first_death_day = min((a.death_day for a in dead_agents), default=None)
    total_cash = round(sum(a.money for a in agents if not a.dead))

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(net_worth(a)),
                "alive_rank": (ranked.index(a) + 1) if a in ranked else None,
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
                "stance": a.stance,
                "consumed_total": round(a.consumed_total),
                "gifted_total": round(a.gifted_total),
                "gifts_received": round(a.gifts_received),
                "estate_received": round(a.estate_received),
                "estate_left": round(a.estate_left),
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 start with $100 cash each; everyone can see the exact day they will die (death_day drawn exponential, mean 120 days: ~22 die within 30 days, ~17 on days 31-60, ~61 after day 60); builders (death after day 60) run the base economy, sprinters (31-60) work overtime at x1.50 wages with no learning, givers (die within 30 days, honesty>0.55) gift 25% of cash above $15 nightly to followers, spenders (die within 30 days, risk>0.5) consume cash above $15 nightly at x0.75 wages, deniers (die within 30 days, rest) behave as if immortal; at death the estate passes to the person they follow if alive, else split among the living, debts die with them; no bankruptcy; winner is the richest person still alive at the end of day 30",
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
        "total_gifted": round(total_gifted),
        "total_consumed": round(total_consumed),
        "total_estates": round(total_estates),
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
        "biggest_giver": fate(biggest_giver),
        "biggest_spender": fate(biggest_spender),
        "richest_dead": fate(richest_dead) if richest_dead is not None else None,
        "top_builder": fate(top_builder) if top_builder is not None else None,
        "top_sprinter": fate(top_sprinter) if top_sprinter is not None else None,
        "top_giver": fate(top_giver) if top_giver is not None else None,
        "top_spender": fate(top_spender) if top_spender is not None else None,
        "top_denier": fate(top_denier) if top_denier is not None else None,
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
          "| money:", w["final_money"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| money:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("gifted $", log["total_gifted"], "| consumed $", log["total_consumed"],
          "| estates $", log["total_estates"], "| deaths", log["total_deaths"],
          "| cash alive $", log["total_cash"])
    print("winner death_day:", w["death_day"], "| runner-up death_day:",
          log["runner_up"]["death_day"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"], "| follower-lead changes:", log["lead_changes"])
    print("biggest giver:", log["biggest_giver"]["name"], "gifted $",
          log["biggest_giver"]["gifted_total"], "| death_day", log["biggest_giver"]["death_day"],
          "| rank", log["biggest_giver"]["final_rank"],
          "| money", log["biggest_giver"]["final_money"])
    if log["richest_dead"]:
        rd = log["richest_dead"]
        print("richest dead:", rd["name"], rd["stance"], "| died day", rd["death_day"],
              "| money at death", rd["final_money"], "| estate left", rd["estate_left"],
              "| days led money", rd["days_led_money"])
    print("biggest spender:", log["biggest_spender"]["name"], "consumed $",
          log["biggest_spender"]["consumed_total"], "| rank", log["biggest_spender"]["final_rank"],
          "| net worth", log["biggest_spender"]["final_money"])
    for k in ("top_builder", "top_sprinter", "top_giver", "top_spender", "top_denier"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| money", t["final_money"] if t else None,
              "| alive rank", t["alive_rank"] if t else None,
              "| death_day", t["death_day"] if t else None)
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
