#!/usr/bin/env python3
"""
EP18 simulation: everyone's money is public — the whole town can see
exactly how much money everyone else has. After 30 days, who ends
richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck. Every balance in town
is posted publicly every morning: everyone can see exactly what
everyone else has, and behaviour bends around that fact. The visibly
rich are a target — the town brings them its deals, its scams and its
requests, and every morning the five publicly richest pay out to the
five publicly poorest. Partners prefer to deal UP: a visibly richer
speaker is heard more and followed more (envy and aspiration point
the same way). And people manage the number itself: FLAUNTERS spend
$3 a day on display so they LOOK richer than they are (perceived
balance x1.25 when partners choose), while HIDERS quietly shelter
most of their money out of sight — invisible to targeting, to envy
and to requests, but still theirs on day 30.

Three postures toward the public number, fixed for the month, rolled
from traits (see pick_posture):

  - FLAUNTER — risk > 0.60: spends $3 every morning on display.
    Their perceived balance (what partners react to) is 1.25x their
    public balance, so they draw the crowd — and the target.
  - HIDER — grit > 0.60 and risk < 0.50: shelters money every
    morning toward 70% of their total hidden. Hidden money is
    invisible: it does not count for the public ranking, the
    requests, the envy bonus or scam targeting — but it counts in
    full in the final money.
  - OPEN BOOK — everyone else: the number is the number.

One sentence: when every balance is public, being seen rich is a
cost and being seen poor is a subsidy — flaunters buy the spotlight,
hiders buy invisibility, and everyone else just lives in the open.

The rest of the economy is the same base as EP01-EP15: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output. Bankruptcy
(money <= 0) is the only way out. There are no deaths in this town.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100 each. Ranking (for the winner) is by
    TRUE money on day 30, hidden money included; bankruptcy removes
    you from the economy, final money $0.
  - THE PUBLIC BOARD. Every morning each agent's PUBLIC balance
    (true money minus hidden) is posted. Public rank steers the day:
    deal sampling (the visibly rich get heard more), follow scores
    (partners deal up), lie detection (the publicly rich are pitched
    more scams and spot fewer of them) and the requests.
  - THE REQUESTS. Every morning the 5 publicly richest active agents
    each pay out 2% of their public balance (capped at $30, never
    taking them below $1); the pool is split equally among the 5
    publicly poorest active agents. Being visibly rich bleeds a
    little every day; being visibly poor is quietly subsidised.
  - POSTURES. FLAUNTER pays $3 each morning (only while money > $25)
    and is perceived at 1.25x public balance for sampling/following.
    HIDER shelters toward 70% of total money hidden (moving up to
    25% of total per morning). OPEN BOOK does neither.
  - DEALS. Each deal proposes a group project with true quality
    q = 0.20 + 0.60*skill + 0.20*U(0,1). A liar may inflate the claim:
    with probability (1-honesty)*(0.4+0.6*risk) they claim
    q*(1+L), L = (0.15+0.60*risk)*U(0.5,1.2). Scholars post only if
    the idea clears 0.55 — they put their name on good ideas only.
  - LISTENING. Each agent samples 6 deals a day (weighted by the
    speaker's reputation AND their perceived public wealth — the
    trusted and the visibly rich get heard), plus their current
    leader's deal if they have one. A listener may spot a lie:
    detection probability grows with their skill, their unspent hours
    (attention) and the lie's size — but a listener in the top public
    quartile spots 0.06 less: the rich are pitched the polished scams.
    The FIRST listener to spot a lie exposes it publicly: the
    speaker's reputation takes a hit and every later listener
    discounts that deal.
  - FOLLOWING. Each listener follows the best deal they heard,
    scored by perceived quality x (0.35+0.65*speaker reputation)
    x (1 + 0.20 * speaker's perceived public percentile) — partners
    deal up — with a small loyalty bonus for staying with their
    current leader. A big crowd also dilutes the score a little
    (divided by 1 + followers/60). If no deal scores above the
    threshold they work solo. Following is a real economic choice:
    a follower's output is boosted by the leader's skill
    (1 + 0.30*leader skill, diluted as the crowd grows), the follower
    keeps 90% of it, and the leader takes a 10% share of every
    follower's output — a share that also thins with crowd size. A
    leader's own output also grows with their following
    (1 + 0.02 per follower, capped at 15).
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
    as EP01-EP15, so learning and leadership income are visible on
    top of it.
"""
import json, random
from dataclasses import dataclass, field

SEED = 251   # featured run: Jeffrey (grinder, hider) wins by $1 while never once public #1; see REPRODUCE.md
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- public money (everyone's balance is visible to everyone) ----
DISPLAY_COST = 3.0     # flaunters pay $3 every morning for display (only while money > $25)
DISPLAY_PERCEIVED = 1.25  # flaunters are perceived at 1.25x their public balance
HIDE_TARGET = 0.70     # hiders shelter toward 70% of total money hidden
HIDE_STEP = 0.25       # ...moving at most 25% of total money per morning
REQUEST_RATE = 0.02    # each of the 5 publicly richest pays 2% of public balance each morning
REQUEST_CAP = 30.0     # ...capped at $30, and never taking them below $1
REQUEST_TOP = 5        # how many publicly richest pay / publicly poorest receive
HEAR_WEALTH = 0.6      # deal sampling weight x (1 + 0.6 * speaker perceived percentile)
UPWARD_BONUS = 0.20    # follow score x (1 + 0.20 * speaker perceived percentile): partners deal up
RICH_DETECT_PENALTY = 0.06  # listeners in the top public quartile spot 0.06 fewer lies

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

def pick_posture(a):
    """How an agent lives with a public balance — fixed for the month,
    rolled from their traits (deterministic: consumes no RNG, so the
    renderer can replay the setup draws exactly).

      - FLAUNTER: risk > 0.60 — spends $3/day on display and is
        perceived at 1.25x their public balance when partners choose.
      - HIDER: grit > 0.60 and risk < 0.50 — shelters money out of
        sight toward 70% of their total hidden; invisible money is
        not targeted, not envied and not asked for requests.
      - OPEN BOOK: everyone else — the number is the number."""
    if a.risk > 0.60: return "flaunter"
    if a.work_ethic > 0.60 and a.risk < 0.50: return "hider"
    return "open"

def public_money(a):
    """What the town sees: true money minus what a hider has sheltered."""
    return a.money - a.hidden

def perceived_money(a):
    """What partners react to when choosing: flaunters look 25% richer."""
    pub = public_money(a)
    return pub * DISPLAY_PERCEIVED if a.posture == "flaunter" else pub

def morning_visibility(active):
    """The morning public board. Deterministic (consumes no RNG):
    hiders shelter, flaunters pay for display, the requests move money
    from the 5 publicly richest to the 5 publicly poorest, and every
    agent's perceived public percentile / rich-listener flag is set for
    the day's sampling, detection and following."""
    for a in active:
        if a.posture == "hider":
            gap = HIDE_TARGET * a.money - a.hidden
            if gap > 0:
                a.hidden += min(gap, HIDE_STEP * a.money)
        elif a.posture == "flaunter" and a.money > 25.0:
            a.money -= DISPLAY_COST
            a.display_spent += DISPLAY_COST
    ranked_pub = sorted(active, key=lambda a: -public_money(a))
    if len(ranked_pub) >= 2 * REQUEST_TOP:
        pool = 0.0
        for a in ranked_pub[:REQUEST_TOP]:
            tax = min(REQUEST_RATE * public_money(a), REQUEST_CAP, max(0.0, a.money - 1.0))
            a.money -= tax; a.requests_paid += tax; pool += tax
        share = pool / REQUEST_TOP
        for a in ranked_pub[-REQUEST_TOP:]:
            a.money += share; a.requests_received += share
    # perceived percentile (0..1) among the active town, for dealing up
    perc = sorted(active, key=lambda a: perceived_money(a))
    n = len(perc)
    for k, a in enumerate(perc):
        a.pub_pct = k / (n - 1) if n > 1 else 0.5
    quartile = sorted(active, key=lambda a: -public_money(a))[:max(1, n // 4)]
    rich_ids = {a.id for a in quartile}
    for a in active:
        a.rich_listener = a.id in rich_ids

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
    posture: str = ""            # flaunter / hider / open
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
    # ---- public-money bookkeeping ----
    hidden: float = 0.0          # money sheltered out of sight (hiders)
    display_spent: float = 0.0   # dollars spent on display (flaunters)
    requests_paid: float = 0.0   # dollars paid out via the morning requests
    requests_received: float = 0.0  # dollars received via the morning requests
    pub_pct: float = 0.5         # today's perceived public percentile (set each morning)
    rich_listener: bool = False  # today: in the top public quartile (scam target)
    days_public_first: int = 0   # days as the town's publicly richest agent
    public_rank_day1: int = 0    # public rank after day 1
    days_led_money: int = 0      # days as the richest agent in town (true money)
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
        a.posture = pick_posture(a)
        a.skill_start = a.skill
        a.peak_money = a.money

    events = []
    daily = []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    leader_history = []   # (day, most-followed leader name, followers)
    money_leader_history = []  # (day, richest agent name, money) — TRUE money
    public_leader_history = []  # (day, publicly richest agent name, public money)
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        # ---- the morning public board: balances are posted, postures
        # act (shelter / display), and the requests move money from the
        # five publicly richest to the five publicly poorest ----
        morning_visibility(active)

        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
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
                   * (1.0 + HEAR_WEALTH * p["speaker"].pub_pct)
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
                    if a.rich_listener:
                        # the publicly rich are pitched the polished scams
                        pd = max(0.02, pd - RICH_DETECT_PENALTY)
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
                score *= 1.0 + UPWARD_BONUS * sp.pub_pct  # partners deal up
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


        deaths_today = 0
        for a in agents:
            if a.bankrupt or a.dead:
                continue
            if a.money <= 0:
                a.money = 0.0; a.bankrupt = True; a.bankrupt_day = day
                a.death_cause = "bankrupt"
                events.append({"day": day, "type": "bankrupt", "who": a.name,
                               "detail": f"{a.name} ({a.strategy}) went broke on day {day}"})
            if not a.bankrupt and not a.dead:
                a.peak_money = max(a.peak_money, a.money)
        deaths_by_day.append(deaths_today)
        # ranking is by money among the living; the winner is the richest
        # agent still in the game on day 30.
        alive = [a for a in agents if not a.bankrupt and not a.dead]
        ranked = sorted(alive, key=lambda a: -a.money)
        ranked_all = sorted(agents, key=lambda a: -a.money)
        ranked_pub = sorted(alive, key=lambda a: -public_money(a))
        ranked_pub_all = sorted(agents, key=lambda a: -public_money(a))
        if day == 1:
            for a in agents:
                a.money_rank_day1 = ranked_all.index(a) + 1
                a.public_rank_day1 = ranked_pub_all.index(a) + 1
        money_leader = ranked[0] if ranked else None
        if money_leader is not None:
            money_leader.days_led_money += 1
        money_leader_history.append({"day": day,
                                     "leader": money_leader.name if money_leader else None,
                                     "money": round(money_leader.money) if money_leader else 0})
        public_leader = ranked_pub[0] if ranked_pub else None
        if public_leader is not None:
            public_leader.days_public_first += 1
        public_leader_history.append({"day": day,
                                      "leader": public_leader.name if public_leader else None,
                                      "public_money": round(public_money(public_leader)) if public_leader else 0,
                                      "true_money": round(public_leader.money) if public_leader else 0})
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
            "leader_money": round(day_leader.money) if day_leader is not None else 0,
            "leader_strategy": day_leader.strategy if day_leader is not None else None,
            "money_leader": money_leader.name if money_leader is not None else None,
            "public_leader": public_leader.name if public_leader is not None else None,
            "public_top5": [{"name": x.name, "money": round(public_money(x)), "strategy": x.strategy,
                             "dead": x.dead, "bankrupt": x.bankrupt}
                            for x in ranked_pub_all[:5]],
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
            "public_money": [round(public_money(a), 1) for a in agents],
            "hidden": [round(a.hidden, 1) for a in agents],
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
    most_followed = max(agents, key=lambda a: a.followers_peak)
    biggest_waster = max(agents, key=lambda a: a.waste_hours)
    biggest_learner = max(agents, key=lambda a: a.learn_hours)
    biggest_target = max(agents, key=lambda a: a.requests_paid)   # paid the most via the requests
    most_helped = max(agents, key=lambda a: a.requests_received)  # received the most via the requests
    biggest_flaunter = max(agents, key=lambda a: a.display_spent)  # spent the most on display
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    top_flaunter = max((a for a in agents if a.posture == "flaunter"),
                       key=lambda a: a.money, default=None)
    top_hider = max((a for a in agents if a.posture == "hider"),
                    key=lambda a: a.money, default=None)
    top_open = max((a for a in agents if a.posture == "open"),
                   key=lambda a: a.money, default=None)
    day1_public_leader = next((a for a in agents if a.public_rank_day1 == 1), None)
    most_honest = min(agents, key=lambda a: (a.lies_told, -a.money))
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: a.money, default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: a.money, default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    posture_counts = {}
    for s in ("flaunter", "hider", "open"):
        posture_counts[s] = sum(1 for a in agents if a.posture == s)
    lead_changes = sum(1 for i in range(1, len(leader_history))
                       if leader_history[i]["leader"] != leader_history[i - 1]["leader"]
                       and leader_history[i]["leader"] is not None)
    distinct_leaders = len({h["leader"] for h in leader_history if h["leader"]})
    money_lead_changes = sum(1 for i in range(1, len(money_leader_history))
                             if money_leader_history[i]["leader"] != money_leader_history[i - 1]["leader"]
                             and money_leader_history[i]["leader"] is not None)
    distinct_money_leaders = len({h["leader"] for h in money_leader_history if h["leader"]})
    public_lead_changes = sum(1 for i in range(1, len(public_leader_history))
                              if public_leader_history[i]["leader"] != public_leader_history[i - 1]["leader"]
                              and public_leader_history[i]["leader"] is not None)
    distinct_public_leaders = len({h["leader"] for h in public_leader_history if h["leader"]})
    winner_first_led_day = next((h["day"] for h in money_leader_history
                                 if h["leader"] == winner.name), None)
    winner_first_public_day = next((h["day"] for h in public_leader_history
                                    if h["leader"] == winner.name), None)
    liar_deaths = 0
    first_death_day = None
    total_requests_paid = round(sum(a.requests_paid for a in agents))
    total_requests_received = round(sum(a.requests_received for a in agents))
    total_display_spent = round(sum(a.display_spent for a in agents))
    total_hidden_end = round(sum(a.hidden for a in agents))

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "posture": a.posture,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(a.money),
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
                "posture": a.posture,
                "final_public_money": round(public_money(a)),
                "final_hidden": round(a.hidden),
                "display_spent": round(a.display_spent),
                "requests_paid": round(a.requests_paid),
                "requests_received": round(a.requests_received),
                "days_public_first": a.days_public_first,
                "public_rank_day1": a.public_rank_day1,
                "deals": a.deals, "network": a.network, "helps": a.helps,
                "lies_told": a.lies_told, "lies_caught": a.lies_caught,
                "leadership_income": round(a.leadership_income),
                "follower_bonus_earned": round(a.follower_bonus_earned),
                "projects_led": a.projects_led, "projects_flopped": a.projects_flopped,
                "money_rank_day1": a.money_rank_day1}
    log = {
        "seed": seed, "days": DAYS,
        "premise": "100 start with $100 each; every balance is public — every morning the board posts everyone's public money (true money minus hidden); the 5 publicly richest pay 2% of their public balance (cap $30) into a pool split among the 5 publicly poorest; partners deal up (sampling and follow scores scale with the speaker's perceived public percentile); the publicly rich spot fewer lies (-0.06 detection); flaunters pay $3/day and are perceived at 1.25x public, hiders shelter toward 70% of their money hidden, open books do neither; winner is the richest agent on day 30 by TRUE money, hidden included",
        "strategy_counts": strat_counts,
        "posture_counts": posture_counts,
        "daily": daily,
        "leader_history": leader_history,
        "money_leader_history": money_leader_history,
        "public_leader_history": public_leader_history,
        "lead_changes": lead_changes,
        "distinct_leaders": distinct_leaders,
        "money_lead_changes": money_lead_changes,
        "distinct_money_leaders": distinct_money_leaders,
        "public_lead_changes": public_lead_changes,
        "distinct_public_leaders": distinct_public_leaders,
        "winner_first_led_day": winner_first_led_day,
        "winner_first_public_day": winner_first_public_day,
        "events": events,
        "total_requests_paid": total_requests_paid,
        "total_requests_received": total_requests_received,
        "total_display_spent": total_display_spent,
        "total_hidden_end": total_hidden_end,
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
        "biggest_target": fate(biggest_target),
        "most_helped": fate(most_helped),
        "biggest_flaunter": fate(biggest_flaunter),
        "top_flaunter": fate(top_flaunter) if top_flaunter is not None else None,
        "top_hider": fate(top_hider) if top_hider is not None else None,
        "top_open": fate(top_open) if top_open is not None else None,
        "day1_public_leader": fate(day1_public_leader) if day1_public_leader is not None else None,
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
    print("winner:", w["name"], w["strategy"], "| posture:", w["posture"],
          "| money:", w["final_money"], "| public:", w["final_public_money"],
          "| hidden:", w["final_hidden"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"],
          "| days public #1:", w["days_public_first"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| posture:", log["runner_up"]["posture"],
          "| money:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("posture counts:", log["posture_counts"])
    print("requests: paid $", log["total_requests_paid"], "received $", log["total_requests_received"],
          "| display spent $", log["total_display_spent"], "| hidden at end $", log["total_hidden_end"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"], "| public lead changes:", log["public_lead_changes"],
          "| distinct public leaders:", log["distinct_public_leaders"])
    print("day-1 public leader:", log["day1_public_leader"]["name"],
          "| public day 1:", log["daily"][0]["public_top5"][0]["money"],
          "| their final rank:", log["day1_public_leader"]["final_rank"],
          "| final money:", log["day1_public_leader"]["final_money"],
          "| requests paid:", log["day1_public_leader"]["requests_paid"])
    print("biggest target:", log["biggest_target"]["name"], "paid $",
          log["biggest_target"]["requests_paid"], "| rank", log["biggest_target"]["final_rank"])
    print("most helped:", log["most_helped"]["name"], "received $",
          log["most_helped"]["requests_received"], "| rank", log["most_helped"]["final_rank"])
    print("top flaunter:", log["top_flaunter"]["name"], "| money", log["top_flaunter"]["final_money"],
          "| rank", log["top_flaunter"]["final_rank"], "| display $", log["top_flaunter"]["display_spent"])
    print("top hider:", log["top_hider"]["name"], "| money", log["top_hider"]["final_money"],
          "| rank", log["top_hider"]["final_rank"], "| hidden", log["top_hider"]["final_hidden"],
          "| public", log["top_hider"]["final_public_money"])
    print("top open:", log["top_open"]["name"], "| money", log["top_open"]["final_money"],
          "| rank", log["top_open"]["final_rank"])
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["posture"], a["final_money"]) for a in log["final_top10"]])
