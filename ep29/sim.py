#!/usr/bin/env python3
"""
EP29 simulation: memories can be bought and sold. After 30 days,
who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. In this town there is
a memory market, open every evening:

  - SKILL MEMORIES. Your skill is made of memories of learning it.
    Sell a chunk (0.05 of skill) and you forget how — your skill
    really drops. Buy a chunk and you wake up knowing — your skill
    really rises. Base price $40 a chunk.
  - HAPPY MEMORIES. Everyone starts with a handful (2-8). Each one
    you still hold makes you work a little faster (+2% output).
    Base price $20 each. Sell them and the joy is gone — and so is
    the speed.
  - PAINFUL MEMORIES. Everyone starts with a handful (2-8). Each one
    drags your output down (-2.5%). The market will buy them off
    you — base price $10 each — and you feel lighter and work
    faster. But life keeps dealing new ones: a flopped project or
    a caught lie adds a painful memory.

Market prices drift every day (a random walk around the base price),
so the same memory is worth more some evenings than others.

Four stances, fixed for the month, rolled from traits (see
pick_stance):

  - SELLER — cashes in the past: every evening sells skill chunks
    (down to a floor — you cannot sell your whole self), happy
    memories and painful memories.
  - BUYER — buys a past: every evening spends cash above a reserve
    on skill chunks, and on happy memories when cash is plentiful.
  - FORGETTER — sells only the painful memories, keeps the craft
    and the joy.
  - KEEPER — never trades. Keeps every memory, good and bad.

One sentence: your past has a price — the game is what you sell,
what you buy, and what you refuse to part with. The winner is the
highest NET WORTH at the end of day 30: cash + skill valued at
$800 a unit + happy memories at $20 each (painful memories count
for nothing in the score — they only drag your wages). Nobody goes
bankrupt in this town and there are no deaths.

The rest of the economy is the same base as EP01-EP25: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100 cash, skill/happy/pain as rolled.
    Ranking is by NET WORTH (cash + 800*skill + 20*happy).
    No bankruptcy, no deaths.
  - THE MEMORY MARKET. Every evening after wages, prices for the
    day are posted (random walk: skill chunk base $40, happy $20,
    pain $10; daily step sigma 6-8%, factor clamped) and stances
    trade (see market_actions). Sellers sell up to 2 skill chunks a
    night down to skill 0.25, plus all happy and pain memories.
    Buyers buy up to 2 skill chunks a night with cash above a $15
    reserve (skill cap 1.0), plus a happy memory when cash after
    skill buying still exceeds $80. Forgetters sell all pain
    memories. Keepers do nothing.
  - MOOD. Wages are multiplied by (1 + 0.02*happy - 0.025*pain),
    clamped to [0.70, 1.30].
  - NEW MEMORIES. A flopped project gives its leader +1 painful
    memory; a caught lie gives the liar +1 painful memory (cap 15).
    Happy memories are never created in this town — the stock you
    start with is all there is, which is why selling them hurts.
  - STANCES (rolled from risk and honesty only, never from the wage
    traits skill/grit, so behaviour decides). SELLER (risk > 0.55 and
    honesty < 0.50) cashes in. BUYER (risk > 0.40 and honesty >= 0.50)
    buys. FORGETTER (honesty > 0.55, cautious) sells pain only.
    KEEPER (everyone else) holds.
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
    mood * U(0.85, 1.15), minus a $15 living cost — the same base
    economy as EP01-EP25, so learning, leadership income and mood
    are visible on top of it.
"""
import json, math, random
from dataclasses import dataclass, field

SEED = 446   # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the memory market ----
RESERVE = 15.0            # buyers keep $15 cash back (one day's living cost)
SKILL_CHUNK = 0.05        # one skill memory = 0.05 of skill
SKILL_PRICE_BASE = 40.0   # base market price per skill chunk
SKILL_VALUE = 800.0       # score value of 1.0 skill ($40 per chunk at base)
HAPPY_PRICE_BASE = 20.0   # base market price per happy memory
HAPPY_VALUE = 20.0        # score value per happy memory held
PAIN_PRICE_BASE = 10.0    # base market price the market pays per painful memory
PRICE_SIGMA = {"skill": 0.06, "happy": 0.08, "pain": 0.08}   # daily log-price step
PRICE_CLAMP = (0.55, 1.85)                                    # factor vs base
SELLER_SKILL_FLOOR = 0.25  # you cannot sell your whole self
MAX_CHUNKS_PER_NIGHT = 2   # skill chunks traded per agent per evening
BUYER_HAPPY_CASH = 80.0    # buyers add a happy memory if cash still above this
MOOD_HAPPY = 0.02          # +2% output per happy memory held
MOOD_PAIN = 0.025          # -2.5% output per painful memory held
PAIN_CAP = 15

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
    """How an agent relates to the memory market — fixed for the
    month, rolled from their traits (deterministic: consumes no RNG,
    so the renderer can replay the setup draws exactly). Stances are
    rolled from risk and honesty only — never from skill or grit,
    the two wage traits — so the market behaviour, not the starting
    hand, decides which stance wins (see REPRODUCE.md tuning note).

      - SELLER: risk > 0.55 and honesty < 0.50 — reckless and loose
        with the truth; cashes in the past: sells skill chunks,
        happy memories and painful memories.
      - BUYER: risk > 0.40 and honesty >= 0.50 — bold but honest;
        buys skill chunks (and happy memories when cash is plentiful).
      - FORGETTER: honesty > 0.55 (and not above) — cautious and
        honest; sells only painful memories.
      - KEEPER: everyone else — never trades."""
    if a.risk > 0.55 and a.honesty < 0.50: return "seller"
    if a.risk > 0.40 and a.honesty >= 0.50: return "buyer"
    if a.honesty > 0.55: return "forgetter"
    return "keeper"

def net_worth(a):
    return a.money + SKILL_VALUE * a.skill + HAPPY_VALUE * a.happy

def mood(a):
    return max(0.70, min(1.30, 1.0 + MOOD_HAPPY * a.happy - MOOD_PAIN * a.pain))

def market_actions(agents, prices):
    """The evening memory market (after wages). Prices are today's
    posted prices. Sellers cash in, buyers buy, forgetters offload
    pain, keepers hold. Returns (sold_dollars, bought_dollars,
    pain_sold_count) for the town that evening."""
    sold = bought = 0.0
    pain_sold = 0
    for a in agents:
        if a.stance == "seller":
            for _ in range(MAX_CHUNKS_PER_NIGHT):
                if a.skill - SKILL_CHUNK >= SELLER_SKILL_FLOOR - 1e-9:
                    a.skill -= SKILL_CHUNK
                    a.money += prices["skill"]
                    a.sold_total += prices["skill"]; sold += prices["skill"]
                    a.skill_sold += SKILL_CHUNK; a.trades += 1
            if a.happy > 0:
                amt = a.happy * prices["happy"]
                a.happy_sold += a.happy; a.trades += a.happy
                a.happy = 0
                a.money += amt; a.sold_total += amt; sold += amt
            if a.pain > 0:
                amt = a.pain * prices["pain"]
                a.pain_sold += a.pain; pain_sold += a.pain; a.trades += a.pain
                a.pain = 0
                a.money += amt; a.sold_total += amt; sold += amt
        elif a.stance == "buyer":
            for _ in range(MAX_CHUNKS_PER_NIGHT):
                if a.skill + SKILL_CHUNK <= 1.0 + 1e-9 and a.money - prices["skill"] >= RESERVE:
                    a.skill = min(1.0, a.skill + SKILL_CHUNK)
                    a.money -= prices["skill"]
                    a.bought_total += prices["skill"]; bought += prices["skill"]
                    a.skill_bought += SKILL_CHUNK; a.trades += 1
            if a.money - prices["happy"] >= BUYER_HAPPY_CASH:
                a.happy += 1
                a.money -= prices["happy"]
                a.bought_total += prices["happy"]; bought += prices["happy"]
                a.happy_bought += 1; a.trades += 1
        elif a.stance == "forgetter":
            if a.pain > 0:
                amt = a.pain * prices["pain"]
                a.pain_sold += a.pain; pain_sold += a.pain; a.trades += a.pain
                a.pain = 0
                a.money += amt; a.sold_total += amt; sold += amt
        # keeper: never trades — every memory stays
    return sold, bought, pain_sold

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
    stance: str = ""             # seller / buyer / forgetter / keeper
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
    # ---- memory-market bookkeeping ----
    happy: int = 0               # happy memories currently held
    pain: int = 0                # painful memories currently held
    happy_start: int = 0
    pain_start: int = 0
    sold_total: float = 0.0      # dollars received from selling memories
    bought_total: float = 0.0    # dollars spent buying memories
    skill_sold: float = 0.0      # skill units sold all month
    skill_bought: float = 0.0    # skill units bought all month
    happy_sold: int = 0
    happy_bought: int = 0
    pain_sold: int = 0           # painful memories sold all month
    trades: int = 0              # individual memory trades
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
        # memory stocks drawn AFTER all trait draws (renderer trait replay safe)
        a.happy = a.happy_start = 2 + int(rng.random() * 7)   # 2..8
        a.pain = a.pain_start = 2 + int(rng.random() * 7)     # 2..8
        a.peak_money = net_worth(a)

    # market price factors (random walk around base, updated each morning)
    price_factor = {"skill": 1.0, "happy": 1.0, "pain": 1.0}
    price_base = {"skill": SKILL_PRICE_BASE, "happy": HAPPY_PRICE_BASE,
                  "pain": PAIN_PRICE_BASE}

    events = []
    daily = []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    total_sold = 0.0
    total_bought = 0.0
    total_pain_sold = 0
    leader_history = []
    money_leader_history = []
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        # ---- morning: market prices drift ----
        if day > 1:
            for k in price_factor:
                step = math.exp(rng.gauss(0.0, PRICE_SIGMA[k]))
                price_factor[k] = max(PRICE_CLAMP[0],
                                      min(PRICE_CLAMP[1], price_factor[k] * step))
        prices = {k: price_base[k] * price_factor[k] for k in price_base}

        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if nlearn:
                a.skill = min(1.0, a.skill + LEARN_RATE * nlearn * (0.5 + a.work_ethic))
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
                        sp.pain = min(PAIN_CAP, sp.pain + 1)  # a caught lie is a painful memory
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
                   * mood(a) * rng.uniform(0.85, 1.15)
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
                    leader.pain = min(PAIN_CAP, leader.pain + 1)  # a flop is a painful memory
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

        # ---------------- evening: the memory market ----------------
        day_sold, day_bought, day_pain_sold = market_actions(agents, prices)
        total_sold += day_sold
        total_bought += day_bought
        total_pain_sold += day_pain_sold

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
            "sold_today": round(day_sold),
            "bought_today": round(day_bought),
            "pain_sold_today": day_pain_sold,
            "prices": {k: round(v, 2) for k, v in prices.items()},
            "mean_happy": round(sum(a.happy for a in agents) / N, 2),
            "mean_pain": round(sum(a.pain for a in agents) / N, 2),
            "money": [round(net_worth(a), 1) for a in agents],
            "cash": [round(a.money, 1) for a in agents],
            "memory_value": [round(SKILL_VALUE * a.skill + HAPPY_VALUE * a.happy, 1) for a in agents],
            "rep": [round(a.rep, 3) for a in agents],
            "skill": [round(a.skill, 3) for a in agents],
            "happy": [a.happy for a in agents],
            "pain": [a.pain for a in agents],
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
    biggest_seller = max(agents, key=lambda a: a.sold_total)
    biggest_buyer = max(agents, key=lambda a: a.bought_total)
    most_pain_sold = max(agents, key=lambda a: a.pain_sold)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    top_seller = max((a for a in agents if a.stance == "seller"),
                     key=lambda a: net_worth(a), default=None)
    top_buyer = max((a for a in agents if a.stance == "buyer"),
                    key=lambda a: net_worth(a), default=None)
    top_forgetter = max((a for a in agents if a.stance == "forgetter"),
                        key=lambda a: net_worth(a), default=None)
    top_keeper = max((a for a in agents if a.stance == "keeper"),
                     key=lambda a: net_worth(a), default=None)
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: net_worth(a), default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: net_worth(a), default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("seller", "buyer", "forgetter", "keeper"):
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
    total_memory_value = round(sum(SKILL_VALUE * a.skill + HAPPY_VALUE * a.happy for a in agents))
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
                "final_memory_value": round(SKILL_VALUE * a.skill + HAPPY_VALUE * a.happy),
                "final_skill_value": round(SKILL_VALUE * a.skill),
                "peak_money": round(a.peak_money), "final_rep": round(a.rep, 3),
                "skill_start": round(a.skill_start, 3),
                "skill_end": round(a.skill, 3),
                "skill_gain": round(a.skill - a.skill_start, 3),
                "happy_start": a.happy_start, "happy_end": a.happy,
                "pain_start": a.pain_start, "pain_end": a.pain,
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
                "sold_total": round(a.sold_total),
                "bought_total": round(a.bought_total),
                "skill_sold": round(a.skill_sold, 2),
                "skill_bought": round(a.skill_bought, 2),
                "happy_sold": a.happy_sold,
                "happy_bought": a.happy_bought,
                "pain_sold": a.pain_sold,
                "trades": a.trades,
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 start with $100 cash, 2-8 happy memories and 2-8 painful memories each; every evening a memory market opens: skill memories trade in 0.05 chunks (base $40, selling really lowers skill, buying really raises it), happy memories base $20 (each held +2% output), painful memories base $10 (each held -2.5% output; flops and caught lies add new ones); prices drift daily; sellers sell skill (floor 0.25) + happy + pain nightly, buyers buy skill (and happy when cash is plentiful) nightly, forgetters sell pain only, keepers never trade; no bankruptcy, no deaths; winner is the highest net worth (cash + 800*skill + 20*happy) at the end of day 30",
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
        "total_sold": round(total_sold),
        "total_bought": round(total_bought),
        "total_pain_sold": total_pain_sold,
        "total_memory_value": total_memory_value,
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
        "biggest_seller": fate(biggest_seller),
        "biggest_buyer": fate(biggest_buyer),
        "most_pain_sold": fate(most_pain_sold),
        "top_seller": fate(top_seller) if top_seller is not None else None,
        "top_buyer": fate(top_buyer) if top_buyer is not None else None,
        "top_forgetter": fate(top_forgetter) if top_forgetter is not None else None,
        "top_keeper": fate(top_keeper) if top_keeper is not None else None,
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
          "| memory value:", w["final_memory_value"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| net worth:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("sold $", log["total_sold"], "| bought $", log["total_bought"],
          "| pain memories sold", log["total_pain_sold"],
          "| memory value $", log["total_memory_value"], "| cash $", log["total_cash"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"], "| follower-lead changes:", log["lead_changes"])
    print("biggest seller:", log["biggest_seller"]["name"], "sold $",
          log["biggest_seller"]["sold_total"], "| rank", log["biggest_seller"]["final_rank"],
          "| net worth", log["biggest_seller"]["final_money"])
    print("biggest buyer:", log["biggest_buyer"]["name"], "bought $",
          log["biggest_buyer"]["bought_total"], "| rank", log["biggest_buyer"]["final_rank"],
          "| net worth", log["biggest_buyer"]["final_money"])
    for k in ("top_seller", "top_buyer", "top_forgetter", "top_keeper"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| net worth", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None,
              "| cash", t["final_cash"] if t else None,
              "| memory value", t["final_memory_value"] if t else None)
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
