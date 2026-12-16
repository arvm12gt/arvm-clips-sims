#!/usr/bin/env python3
"""
EP34 simulation: everyone has an evil twin in town. After 30 days,
who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 50 people move into a town — and each
of them has an evil twin. 100 townsfolk total. Twins share the same
skill, grit, risk and luck; only honesty is flipped (twin honesty =
1 - your honesty), so exactly one twin in every pair is the evil one
(honesty below 0.5). Nobody in town can tell the twins apart:

  - SHARED REPUTATION. The town judges a face, not a person: who
    gets heard and who gets followed runs on the PAIR's average
    reputation. Your twin's good name lifts you; your twin's sins
    drag you down — until an impersonator is caught and exposed,
    after which the town can tell that pair apart and each twin
    stands on their own reputation.
  - IMPERSONATION. Bold evil twins sometimes spend the evening
    being their twin: they scam the town in their twin's name and
    lift cash from their twin's account. The blame lands on the
    twin's reputation. If a hunter catches them, they pay a fine,
    the twin gets restitution and their good name back, the hunter
    collects a bounty — and the pair is exposed for good.
  - HUNTING. Sharp honest twins give up an hour a day to
    investigate. Each evening they pick one of that day's
    impersonations and try to prove it.
  - BUILDING. The other honest twins just build: an extra hour of
    helping people, repairing the name their twin keeps spending.
  - LURKING. Cautious evil twins never impersonate. They quietly
    free-ride on their twin's good name all month.

Four stances, fixed for the month, rolled from traits (see
pick_stance): IMPERSONATOR (evil, risk > 0.55), LURKER (evil,
cautious), HUNTER (honest, risk > 0.55), BUILDER (honest, the
rest). One sentence: you share a face with someone who does not
share your conscience — the game is what that costs you, and what
you do about it. The winner is the most MONEY at the end of day
30. Nobody goes bankrupt in this town and there are no deaths.

The rest of the economy is the same base as EP01-EP29: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 50 pairs; per pair five trait draws (skill, grit, risk,
    honesty, luck). The twin copies skill/grit/risk/luck and flips
    honesty. Everyone starts with $100. Ranking is by money.
    No bankruptcy, no deaths.
  - PAIR REPUTATION. Hearing weights, follow scores and rally
    power use the pair-average reputation while the pair is
    unexposed; after exposure each twin uses their own.
  - IMPERSONATION (evening). Each impersonator attempts with
    probability 0.50: scam gain (7 + 16*risk) * U(0.6, 1.4) from
    the town plus a flat $6 lifted from the twin's account; the
    twin's reputation takes -0.015 of blame.
  - CATCHING. Each hunter finds a case to work on 60% of
    evenings and investigates one of the day's impersonations
    (random pick), catching it with probability 0.08 + 0.22*skill;
    the town itself notices 5% of cases. A catch: impersonator
    pays a $30 fine, twin receives $20 restitution and +0.04
    reputation back, the hunter (if any) collects a $10 bounty,
    impersonator reputation -0.10, and the pair is exposed (no
    more shared reputation).
  - HUNTER HOUR. Hunters trade one free hour (waste first, then
    network, then help, then learn) for investigating.
  - BUILDER HOUR. Builders convert one waste or network hour
    into helping people, when their day plan has one to spare.
  - DEALS. Each deal proposes a group project with true quality
    q = 0.20 + 0.60*skill + 0.20*U(0,1). A liar may inflate the claim:
    with probability (1-honesty)*(0.4+0.6*risk) they claim
    q*(1+L), L = (0.15+0.60*risk)*U(0.5,1.2). Scholars post only if
    the idea clears 0.55 — they put their name on good ideas only.
  - LISTENING. Each agent samples 6 deals a day (weighted by the
    speaker's pair reputation — the trusted get heard), plus their
    current leader's deal if they have one. A listener may spot a
    lie: detection probability grows with their skill, their
    unspent hours (attention) and the lie's size. The FIRST
    listener to spot a lie exposes it publicly: the speaker's own
    reputation takes a hit and every later listener discounts
    that deal.
  - FOLLOWING. Each listener follows the best deal they heard,
    scored by perceived quality x (0.35+0.65*pair reputation),
    with a small loyalty bonus for staying with their current
    leader. A big crowd also dilutes the score a little (divided
    by 1 + followers/60). If no deal scores above the threshold
    they work solo. Following is a real economic choice: a
    follower's output is boosted by the leader's skill
    (1 + 0.30*leader skill, diluted as the crowd grows), the
    follower keeps 90% of it, and the leader takes a 10% share of
    every follower's output — a share that also thins with crowd
    size. A leader's own output also grows with their following
    (1 + 0.02 per follower, capped at 15).
  - NETWORKING. A leader may spend hours networking — but only if
    they actually have followers to rally (followers_yesterday > 0).
    Each network hour adds 0.08*(0.5+pair reputation) to every
    follower's output that day.
  - PROJECTS CAN FLOP. The followed project's realised quality is
    its deal quality plus execution noise U(-0.12, 0.12), drawn
    once per leader per day. Below 0.50 it flops: followers'
    output x0.7 and the leader's reputation drops 0.02.
  - HELP. One hour of helping people raises reputation a little
    (0.012 if honesty > 0.5). From a liar it is cheap talk:
    +0.004, with a 15% chance of being read as flattery (-0.02).
  - REPUTATION (0.02..1.0, starts 0.5) is public — but shared
    with your twin until exposure. A delivered honest deal
    (q >= 0.5, no lie) adds 0.01; a successful coordination day
    adds up to 0.01. A caught lie costs 0.05 + 0.10*L.
  - WAGES. Solo work pays (12 + 30*skill) * (0.5 + 0.8*grit) *
    U(0.85, 1.15), minus a $15 living cost — the same base
    economy as EP01-EP29, so learning, leadership income and
    impersonation are visible on top of it.
"""
import json, random
from dataclasses import dataclass

SEED = 183  # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
PAIRS = 50
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the evil-twin mechanic ----
IMP_PROB = 0.50            # impersonator attempts on a given evening
IMP_GAIN_BASE, IMP_GAIN_RISK = 7.0, 16.0   # scam gain = (7 + 16*risk) * U(0.6, 1.4)
IMP_STEAL = 6.0            # flat cash lifted from the twin's account per attempt
IMP_BLAME = 0.015          # twin reputation hit per impersonation (the town blames the face)
CATCH_BASE = 0.05          # the town itself notices this share of cases
HUNTER_CATCH_BASE, HUNTER_CATCH_SKILL = 0.08, 0.22  # per investigation: 0.08 + 0.22*skill
HUNTER_INVESTIGATE_P = 0.6  # a hunter finds a case to work on this share of evenings
FINE = 30.0                # impersonator pays on a catch
RESTITUTION = 20.0         # twin receives on a catch
BOUNTY = 10.0              # hunter collects on a catch (town pays)
REP_CAUGHT_IMP = 0.10      # impersonator reputation hit on a catch
REP_CLEARED = 0.04         # twin reputation restored on a catch

# ---- wages (same base economy as EP01-EP29) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0     # wage = (12 + 30*skill) * (0.5 + 0.8*grit) * U(0.85, 1.15)

# ---- learn ----
LEARN_RATE = 0.008                     # skill gain per learn hour: * (0.5 + grit), cap 1.0
SCHOLAR_DEAL_FLOOR = 0.55              # scholars post only if the idea clears this quality

# ---- deals (same machinery as EP04-EP29 pitches) ----
DEAL_COST = 1                          # 1 free hour per deal
DEALS_HEARD = 6                        # deals a listener samples per day (+ current leader's)
FOLLOW_THRESHOLD = 0.30                # min follow score, else work solo
LOYALTY_BONUS = 0.04                   # score bonus for staying with current leader
REP_HEAR_WEIGHT = 0.20                 # sampling weight = (0.20 + pair rep) x (4 / deals made today)
FOLLOW_REP_WEIGHT = 0.35               # follow score = perceived q * (0.35 + 0.65*pair rep)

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
RALLY_BOOST = 0.08                     # per network hour: +0.08*(0.5+pair rep) follower output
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
    """How an agent lives with their twin — fixed for the month,
    rolled from traits (deterministic: consumes no RNG, so the
    renderer can replay the setup draws exactly).

      - IMPERSONATOR: evil twin (honesty < 0.5) and bold
        (risk > 0.55) — spends evenings being their twin.
      - LURKER: evil twin, cautious — never impersonates, quietly
        free-rides on the shared good name.
      - HUNTER: honest twin, bold (risk > 0.55) — gives up an
        hour a day to investigate impersonations. (Rolled from
        risk, not skill: skill is a wage trait, and rolling the
        stance from it made the starting hand decide — see the
        tuning note in REPRODUCE.md.)
      - BUILDER: honest twin, the rest — an extra hour of helping
        people, repairing the shared name."""
    if a.honesty < 0.5:
        return "impersonator" if a.risk > 0.55 else "lurker"
    return "hunter" if a.risk > 0.55 else "builder"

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
    stance: str = ""             # impersonator / lurker / hunter / builder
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
    # ---- evil-twin bookkeeping ----
    twin_id: int = -1
    is_evil: bool = False        # honesty < 0.5 (exactly one per pair)
    exposed: bool = False        # pair exposed: town can tell the twins apart
    exposed_day: int = -1
    impersonations: int = 0      # evenings spent being the twin
    imp_gain: float = 0.0        # scam income + cash lifted from twin
    imp_steal: float = 0.0       # of which: lifted from the twin's account
    times_caught: int = 0
    fines_paid: float = 0.0
    twin_rep_damage: float = 0.0 # reputation blame dumped on the twin
    catches_made: int = 0        # hunters: impersonations proven
    bounty_earned: float = 0.0
    restitution_received: float = 0.0
    rep_damage_taken: float = 0.0  # blame absorbed from the twin's impersonations
    days_led_money: int = 0      # days as the richest agent in town
    money_rank_day1: int = 0     # filled in after day 1

def trait_dict(a):
    return {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
            "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
            "luck": round(a.luck, 2)}

def strongest_trait(a):
    # Skill GROWS through the month (learning), so the honest
    # grouping is by the traits the winner STARTED with.
    vals = [("skill", a.skill_start), ("grit", a.work_ethic), ("risk", a.risk),
            ("honesty", a.honesty), ("luck", a.luck)]
    return max(vals, key=lambda kv: kv[1])[0]

def run(seed=SEED):
    rng = random.Random(seed)
    # --- setup: 5 trait draws per PAIR, fixed order (renderer replays this).
    # Twin copies skill/grit/risk/luck and flips honesty. ---
    agents = []
    for p in range(PAIRS):
        skill = rng.random(); grit = rng.random(); risk = rng.random()
        hon = rng.random(); luck = rng.random()
        agents.append(Agent(id=2 * p, name=FIRST[2 * p], skill=skill, work_ethic=grit,
                            risk=risk, honesty=hon, luck=luck, twin_id=2 * p + 1))
        agents.append(Agent(id=2 * p + 1, name=FIRST[2 * p + 1], skill=skill, work_ethic=grit,
                            risk=risk, honesty=1.0 - hon, luck=luck, twin_id=2 * p))
    for a in agents:
        a.strategy = pick_strategy(a)
        a.stance = pick_stance(a)
        a.skill_start = a.skill
        a.is_evil = a.honesty < 0.5

    def pair_rep(a):
        """The reputation the town actually judges: the pair average
        while nobody can tell the twins apart; your own once exposed."""
        if a.exposed:
            return a.rep
        return 0.5 * (a.rep + agents[a.twin_id].rep)

    events = []
    daily = []
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    total_imp = 0
    total_imp_caught = 0
    total_imp_gain = 0.0
    total_bounty = 0.0
    leader_history = []
    money_leader_history = []
    deaths_by_day = []

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0

        # ---------------- day phase: learn + deals ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if a.stance == "hunter":
                # one hour traded for investigating (waste, then
                # network, then help, then learn)
                if nwaste > 0: nwaste -= 1
                elif nnet > 0: nnet -= 1
                elif nhelp > 0: nhelp -= 1
                elif nlearn > 0: nlearn -= 1
            elif a.stance == "builder":
                # one spare hour converted into helping people
                if nwaste > 0: nwaste -= 1; nhelp += 1
                elif nnet > 0: nnet -= 1; nhelp += 1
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
            if a.stance == "hunter":
                spent += 1  # the investigating hour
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
        weights = [(REP_HEAR_WEIGHT + pair_rep(p["speaker"])) * (4.0 / made_count[p["speaker"].id])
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
                        if p["L"] >= 0.45:
                            events.append({"day": day, "type": "exposed", "who": sp.name,
                                           "detail": f"{sp.name} caught lying: claimed a project worth "
                                                     f"{p['claim']:.2f} that was really {p['q']:.2f}"})
                if p["exposed"]:
                    perceived = p["q"] * EXPOSED_DISCOUNT
                else:
                    perceived = p["claim"]
                perceived = min(1.0, perceived)
                score = perceived * (FOLLOW_REP_WEIGHT + (1 - FOLLOW_REP_WEIGHT) * pair_rep(sp))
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
                rally_mult[a.id] = 1.0 + RALLY_BOOST * a.network_today * (0.5 + pair_rep(a))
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

        # ---------------- evening: impersonation & hunting ----------------
        cases = []  # today's impersonations: {"who": agent, "gain": float, "caught": bool}
        for a in active:
            if a.stance != "impersonator":
                continue
            if rng.random() >= IMP_PROB:
                continue
            twin = agents[a.twin_id]
            gain = (IMP_GAIN_BASE + IMP_GAIN_RISK * a.risk) * rng.uniform(0.6, 1.4)
            a.money += gain + IMP_STEAL
            twin.money -= IMP_STEAL
            twin.rep = max(0.02, twin.rep - IMP_BLAME)
            a.impersonations += 1
            a.imp_gain += gain + IMP_STEAL
            a.imp_steal += IMP_STEAL
            a.twin_rep_damage += IMP_BLAME
            twin.rep_damage_taken += IMP_BLAME
            total_imp += 1
            total_imp_gain += gain + IMP_STEAL
            cases.append({"who": a, "gain": gain + IMP_STEAL, "caught": False})
        day_caught = 0
        hunters = [a for a in active if a.stance == "hunter"]
        for h in hunters:
            open_cases = [c for c in cases if not c["caught"]]
            if not open_cases:
                break
            if rng.random() >= HUNTER_INVESTIGATE_P:
                continue
            case = open_cases[rng.randrange(len(open_cases))]
            if rng.random() < HUNTER_CATCH_BASE + HUNTER_CATCH_SKILL * h.skill:
                case["caught"] = True
                case["hunter"] = h
        for case in cases:
            if not case["caught"] and rng.random() < CATCH_BASE:
                case["caught"] = True
                case["hunter"] = None
        for case in cases:
            if not case["caught"]:
                continue
            imp = case["who"]; twin = agents[imp.twin_id]; h = case.get("hunter")
            imp.money -= FINE
            imp.fines_paid += FINE
            imp.times_caught += 1
            imp.rep = max(0.02, imp.rep - REP_CAUGHT_IMP)
            twin.money += RESTITUTION
            twin.restitution_received += RESTITUTION
            twin.rep = min(1.0, twin.rep + REP_CLEARED)
            if not imp.exposed:
                imp.exposed = True; imp.exposed_day = day
                twin.exposed = True; twin.exposed_day = day
            if h is not None:
                h.money += BOUNTY
                h.bounty_earned += BOUNTY
                h.catches_made += 1
                total_bounty += BOUNTY
            total_imp_caught += 1
            day_caught += 1
            events.append({"day": day, "type": "impersonator_caught", "who": imp.name,
                           "detail": f"{imp.name} caught impersonating twin {twin.name}"
                                     + (f" by hunter {h.name}" if h is not None else " by the town")
                                     + f"; fine ${FINE:.0f}, pair exposed"})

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
            "imp_today": len(cases),
            "imp_caught_today": day_caught,
            "pairs_exposed": sum(1 for a in agents if a.exposed) // 2,
            "money": [round(a.money, 1) for a in agents],
            "rep": [round(a.rep, 3) for a in agents],
            "pair_rep": [round(pair_rep(a), 3) for a in agents],
            "skill": [round(a.skill, 3) for a in agents],
            "followers": [len(followers.get(a.id, [])) for a in agents],
            "bankrupt": [a.bankrupt for a in agents],
            "dead": [a.dead for a in agents],
            "exposed": [a.exposed for a in agents],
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
    biggest_impersonator = max(agents, key=lambda a: a.imp_gain)
    most_caught = max(agents, key=lambda a: a.times_caught)
    best_hunter = max(agents, key=lambda a: a.catches_made)
    most_blamed = max(agents, key=lambda a: a.rep_damage_taken)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    def top_of(stance):
        return max((a for a in agents if a.stance == stance),
                   key=lambda a: a.money, default=None)
    top_impersonator = top_of("impersonator")
    top_lurker = top_of("lurker")
    top_hunter = top_of("hunter")
    top_builder = top_of("builder")
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: a.money, default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: a.money, default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("impersonator", "lurker", "hunter", "builder"):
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
    pairs_exposed = sum(1 for a in agents if a.exposed) // 2
    evil_won = winner.is_evil

    def fate(a):
        twin = agents[a.twin_id]
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
                "traits": trait_dict(a),
                "bankrupt": a.bankrupt,
                "bankrupt_day": a.bankrupt_day,
                "dead": a.dead,
                "death_day": a.death_day,
                "death_cause": a.death_cause,
                "final_rank": ranked_all.index(a) + 1, "final_money": round(a.money),
                "peak_money": round(a.peak_money), "final_rep": round(a.rep, 3),
                "final_pair_rep": round(pair_rep(a), 3),
                "skill_start": round(a.skill_start, 3),
                "skill_end": round(a.skill, 3),
                "skill_gain": round(a.skill - a.skill_start, 3),
                "twin_name": twin.name,
                "twin_stance": twin.stance,
                "twin_strategy": twin.strategy,
                "twin_final_rank": ranked_all.index(twin) + 1,
                "twin_final_money": round(twin.money),
                "twin_final_rep": round(twin.rep, 3),
                "is_evil": a.is_evil,
                "exposed": a.exposed,
                "exposed_day": a.exposed_day,
                "impersonations": a.impersonations,
                "imp_gain": round(a.imp_gain),
                "imp_steal": round(a.imp_steal),
                "times_caught": a.times_caught,
                "fines_paid": round(a.fines_paid),
                "twin_rep_damage": round(a.twin_rep_damage, 3),
                "catches_made": a.catches_made,
                "bounty_earned": round(a.bounty_earned),
                "restitution_received": round(a.restitution_received),
                "rep_damage_taken": round(a.rep_damage_taken, 3),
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
        "premise": "50 people each have an evil twin (100 townsfolk): twins share skill/grit/risk/luck, honesty is flipped so exactly one per pair is evil (honesty < 0.5); nobody can tell twins apart, so hearing/following runs on the pair-average reputation until an impersonator is caught and the pair is exposed; impersonators (evil, risk > 0.55) attempt with p=0.50 each evening: scam gain (7+16*risk)*U(0.6,1.4) plus $6 lifted from the twin's account, twin reputation -0.015 blame; hunters (honest, risk > 0.55) trade an hour a day to investigate (find a case 60% of evenings, catch p = 0.08+0.22*skill; town notices 5%); a catch costs the impersonator a $30 fine and -0.10 reputation, pays the twin $20 restitution and +0.04 reputation, pays the hunter a $10 bounty, and exposes the pair; builders (honest, the rest) convert a spare hour into helping; lurkers (evil, cautious) never impersonate and free-ride on the shared name; everyone starts with $100; no bankruptcy, no deaths; winner is the most money at the end of day 30",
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
        "total_impersonations": total_imp,
        "total_imp_caught": total_imp_caught,
        "total_imp_gain": round(total_imp_gain),
        "total_bounty": round(total_bounty),
        "pairs_exposed": pairs_exposed,
        "evil_won": evil_won,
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
        "biggest_impersonator": fate(biggest_impersonator),
        "most_caught": fate(most_caught),
        "best_hunter": fate(best_hunter),
        "most_blamed": fate(most_blamed),
        "top_impersonator": fate(top_impersonator) if top_impersonator is not None else None,
        "top_lurker": fate(top_lurker) if top_lurker is not None else None,
        "top_hunter": fate(top_hunter) if top_hunter is not None else None,
        "top_builder": fate(top_builder) if top_builder is not None else None,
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
    print("winner:", w["name"], w["strategy"], "| stance:", w["stance"],
          "| evil:", w["is_evil"], "| money:", w["final_money"],
          "| twin:", w["twin_name"], w["twin_stance"], "rank", w["twin_final_rank"],
          "$", w["twin_final_money"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| money:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    print("impersonations:", log["total_impersonations"], "| caught:", log["total_imp_caught"],
          "| imp gain $", log["total_imp_gain"], "| bounty $", log["total_bounty"],
          "| pairs exposed:", log["pairs_exposed"], "/ 50")
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"], "| follower-lead changes:", log["lead_changes"])
    print("biggest impersonator:", log["biggest_impersonator"]["name"], "gained $",
          log["biggest_impersonator"]["imp_gain"], "| caught", log["biggest_impersonator"]["times_caught"],
          "| rank", log["biggest_impersonator"]["final_rank"],
          "| money", log["biggest_impersonator"]["final_money"])
    print("best hunter:", log["best_hunter"]["name"], "catches", log["best_hunter"]["catches_made"],
          "| bounty $", log["best_hunter"]["bounty_earned"],
          "| rank", log["best_hunter"]["final_rank"])
    for k in ("top_impersonator", "top_lurker", "top_hunter", "top_builder"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| money", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None,
              "| twin", t["twin_name"] if t else None,
              "twin rank", t["twin_final_rank"] if t else None)
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
