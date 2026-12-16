#!/usr/bin/env python3
"""
EP37 simulation: the town votes on its own rule every week. After
30 days, who ends richest?

Agent-based model. Fixed seed. Story comes from the output, not a script.

Premise (stated in the video): 100 people, each rolled from the same
five traits — skill, grit, risk, honesty, luck — starting with $100
each. Every Monday (days 1, 8, 15 and 22) the whole town votes on
the rule it will live under until the next vote. The ballot has five
rules; plurality wins; everyone votes:

  - TAX THE RICH. Every evening the 20 richest pay 3% of their cash
    into a pool, split equally among the 50 poorest.
  - FREE MARKET. Wages +12%, but living costs $20 a day instead
    of $15.
  - SCHOOL WEEK. Learning is 2.2x faster, wages -5% (the town
    pays for the lessons).
  - STRONG LEADERS. Leaders take an 18% share of followers' output
    (instead of 10%) and coordination pays more (follower bonus
    0.45 instead of 0.30).
  - CASINO WEEK. Every wage is multiplied by U(0.45, 1.75) instead
    of U(0.85, 1.15) — same town, wilder luck.

Everyone votes their own interest: each person scores every rule
from their traits and their current money rank (the poor love the
tax, the skilled love the market, the unskilled-but-gritty love
school, leaders love strong leaders, risk-lovers love the casino)
and votes for their best score, plus a little noise.

Three stances, fixed for the month, rolled from traits (see
pick_stance):

  - CAMPAIGNER — spends 2 free hours a day campaigning for the rule
    that pays THEM best (in the weeks before a vote; the last vote
    is day 22, so campaigning stops after day 21). Campaigning
    builds pressure that moves swing voters, and visibility that
    raises reputation (+0.015 a day). It costs all their wasted
    hours.
  - SWING — cautious (risk < 0.40). Votes their current interest,
    but is persuadable: campaign pressure for a rule adds to that
    rule's score when they vote.
  - BUILDER — apolitical. Votes the same way every week (their
    trait interest, fixed at the start), never campaigns, and
    spends the saved attention learning (+1 learn hour a day, no
    wasted hours).

Non-builder voters also tire of the current rule: the incumbent
rule's score is docked 0.18 at each vote after the first, so the
town tends to change its mind.

One sentence: the town chooses its own physics every week — the
game is who the rules end up favouring, and who bothered to
campaign. The winner is the most money at the end of day 30.
Nobody goes bankrupt in this town and there are no deaths; cash
can go negative (debt).

The rest of the economy is the same base as EP01-EP36: a 6-free-hour
day plan by strategy (learn / deals / network / help / waste), you
post DEALS, you NETWORK (leaders with followers rally them), you
HELP people (build trust) — or you WASTE the hours. Leadership is
not appointed: it emerges from who others CHOOSE to follow, and a
leader earns a share of their followers' output.

Mechanics (all parameters below, all in REPRODUCE.md):
  - 100 people start with $100. Ranking is by money. No bankruptcy,
    no deaths.
  - VOTES on the mornings of days 1, 8, 15, 22, before work. The
    winning rule governs from that day until the next vote (the
    day-22 rule governs days 22-30). Plurality of 100 votes; ties
    broken by ballot order (tax, market, school, leader, casino).
  - PREFERENCES. score(rule) from traits + money-rank fraction
    rf (0 = richest, 1 = poorest; day 1 everyone is tied, rf = 0.5):
      tax:    1.6*rf + 0.2*honesty - 0.55
      market: 1.6*skill*grit + 0.6*(1-rf) - 0.55
      school: 1.1*(1-skill) + 0.4*grit - 0.45
      leader: 0.9*rep + 0.7*(had followers yesterday) + 0.3*risk
              + 0.3*(1-honesty) + 0.35*(schemer or gambler) - 0.45
      casino: 1.5*risk + 0.5*rf - 0.75
    Vote = argmax(score + U(-0.08, 0.08) noise - 0.18 if the rule
    is the incumbent); swing voters add SWING_K * campaign
    pressure for each rule. Builders vote their fixed day-1 trait
    preference (rf = 0.5, rep = 0.5, no followers, no noise, no
    persuasion, no fatigue) every week.
  - CAMPAIGNING. Campaigners campaign 2 hours a day on days 1-21
    for their own current best rule. Pressure for that rule grows
    by 2 * (0.4 + 0.6*rep) per day; pressure resets to zero after
    each vote. Campaigning also adds +0.015 reputation a day
    (visibility). Day plan: no waste hours.
  - STANCES (rolled from risk and honesty only, never from the wage
    traits skill/grit, so behaviour decides). CAMPAIGNER
    (risk > 0.55 and honesty < 0.50). SWING (risk < 0.40).
    BUILDER (everyone else).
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
    diluted as the crowd grows; 0.45 under STRONG LEADERS), the
    follower keeps the rest, and the leader takes a 10% share of
    every follower's output (18% under STRONG LEADERS) — a share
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
    as EP01-EP36, with the week's rule applied on top (see above).
"""
import json, math, random, sys
from dataclasses import dataclass, field

SEED = 143   # featured seed, chosen by the disclosed scan of seeds 1-500 (scan_seeds.py)
DAYS = 30
N = 100
START_MONEY = 100.0
LIVING_COST = 15.0
FREE_HOURS = 6

# ---- the weekly rule vote ----
RULES = ("tax", "market", "school", "leader", "casino")  # ballot order = tie-break
RULE_NAMES = {"tax": "TAX THE RICH", "market": "FREE MARKET",
              "school": "SCHOOL WEEK", "leader": "STRONG LEADERS",
              "casino": "CASINO WEEK"}
VOTE_DAYS = (1, 8, 15, 22)          # vote mornings; winner governs until next vote
TAX_TOP_N = 20                      # richest who pay under TAX THE RICH
TAX_BOTTOM_N = 50                   # poorest who receive
TAX_RATE = 0.03                     # 3% of cash, every evening
MARKET_WAGE_MULT = 1.12             # FREE MARKET wage bonus
MARKET_LIVING_COST = 20.0           # FREE MARKET living cost
SCHOOL_LEARN_MULT = 2.2             # SCHOOL WEEK learn rate multiplier
SCHOOL_WAGE_MULT = 0.95             # SCHOOL WEEK wage multiplier
LEADER_SHARE_STRONG = 0.18          # STRONG LEADERS leader share (base 0.10)
COORD_BONUS_STRONG = 0.45           # STRONG LEADERS follower bonus (base 0.30)
CASINO_WAGE_RANGE = (0.45, 1.75)    # CASINO WEEK wage multiplier range
VOTE_NOISE = 0.08                   # preference noise U(-0.08, 0.08)
CAMPAIGN_HOURS = 2                  # campaigner hours per day (days 1-21)
CAMPAIGN_LAST_DAY = 21              # last vote is day 22; no campaigning after
CAMPAIGN_REP = 0.015                # reputation per campaigning day (visibility)
SWING_K = 0.004                     # swing persuasion per unit of campaign pressure
INCUMBENT_FATIGUE = 0.18            # non-builder voters tire of the current rule

# ---- wages (same base economy as EP01-EP36) ----
WAGE_BASE, WAGE_SKILL = 12.0, 30.0     # wage = (12 + 30*skill) * (0.5 + 0.8*grit) * U(0.85, 1.15)

# ---- learn ----
LEARN_RATE = 0.008                     # skill gain per learn hour: * (0.5 + grit), cap 1.0
SCHOLAR_DEAL_FLOOR = 0.55              # scholars post only if the idea clears this quality

# ---- deals (same machinery as EP04-EP36 pitches) ----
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
    """How an agent relates to the weekly vote — fixed for the month,
    rolled from their traits (deterministic: consumes no RNG, so the
    renderer can replay the setup draws exactly). Stances are rolled
    from risk and honesty only — never from skill or grit, the two
    wage traits — so the political behaviour, not the starting hand,
    decides which stance wins (see REPRODUCE.md tuning note).

      - CAMPAIGNER: risk > 0.55 and honesty < 0.50 — bold and loose
        with the truth; campaigns 2h a day for the rule that pays
        them best, moving swing voters.
      - SWING: risk < 0.40 — cautious and persuadable; votes
        current interest plus campaign pressure.
      - BUILDER: everyone else — apolitical; votes their fixed trait
        interest every week and learns an extra hour a day."""
    if a.risk > 0.55 and a.honesty < 0.50: return "campaigner"
    if a.risk < 0.40: return "swing"
    return "builder"

def rule_scores(a, rank_frac):
    """Self-interest score for each rule on the ballot. rank_frac is
    0 for the richest person in town, 1 for the poorest (0.5 when
    tied, as on day 1)."""
    return {
        "tax":    1.6 * rank_frac + 0.2 * a.honesty - 0.55,
        "market": 1.6 * a.skill * a.work_ethic + 0.6 * (1 - rank_frac) - 0.55,
        "school": 1.1 * (1 - a.skill) + 0.4 * a.work_ethic - 0.45,
        "leader": 0.9 * a.rep + (0.7 if a.followers_yesterday > 0 else 0.0)
                  + 0.3 * a.risk + 0.3 * (1 - a.honesty)
                  + (0.35 if a.strategy in ("schemer", "gambler") else 0.0) - 0.45,
        "casino": 1.5 * a.risk + 0.5 * rank_frac - 0.75,
    }

def fixed_vote(a):
    """A builder's vote: trait interest at the start (rank_frac 0.5,
    rep 0.5, no followers), the same every week."""
    saved_rep, saved_fol = a.rep, a.followers_yesterday
    a.rep, a.followers_yesterday = 0.5, 0
    scores = rule_scores(a, 0.5)
    a.rep, a.followers_yesterday = saved_rep, saved_fol
    return max(RULES, key=lambda r: scores[r])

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
    stance: str = ""             # campaigner / swing / builder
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
    # ---- vote bookkeeping ----
    campaign_hours: int = 0      # hours spent campaigning all month
    campaign_days: int = 0
    votes_cast: list = field(default_factory=list)  # rule voted for, per vote
    rule_wins_for_me: int = 0    # votes where the winner was this agent's pick
    tax_paid: float = 0.0        # dollars paid under TAX THE RICH
    tax_received: float = 0.0    # dollars received under TAX THE RICH
    days_led_money: int = 0      # days as the richest agent in town
    money_rank_day1: int = 0     # filled in after day 1

def trait_dict(a):
    return {"skill": round(a.skill, 2), "work_ethic": round(a.work_ethic, 2),
            "risk": round(a.risk, 2), "honesty": round(a.honesty, 2),
            "luck": round(a.luck, 2)}

def strongest_trait(a):
    # Skill GROWS through the month (learning), so the honest grouping
    # is by the traits the winner STARTED with.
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
    prev_leader = None
    total_hours = total_learn = total_waste = 0
    total_lies = total_caught = 0
    total_deals = total_flops = 0
    total_deaths = 0
    leader_history = []
    money_leader_history = []
    deaths_by_day = []
    # ---- vote state ----
    current_rule = None
    rule_by_day = []
    votes = []                       # one record per vote morning
    pressure = {r: 0.0 for r in RULES}   # campaign pressure since last vote
    total_tax_moved = 0.0
    total_campaign_hours = 0

    for day in range(1, DAYS + 1):
        active = [a for a in agents if not a.bankrupt and not a.dead]
        for a in agents:
            a.lies_today = 0
        # ---- morning: vote day? ----
        if day in VOTE_DAYS:
            ranked_now = sorted(agents, key=lambda a: -a.money)
            rank_frac = {}
            if day == 1:
                rank_frac = {a.id: 0.5 for a in agents}
            else:
                for pos, a in enumerate(ranked_now):
                    rank_frac[a.id] = pos / (N - 1)
            counts = {r: 0 for r in RULES}
            counts_by_stance = {s: {r: 0 for r in RULES}
                                for s in ("campaigner", "swing", "builder")}
            for a in agents:
                if a.stance == "builder":
                    pick = fixed_vote(a)
                else:
                    scores = rule_scores(a, rank_frac[a.id])
                    if current_rule is not None:
                        scores[current_rule] -= INCUMBENT_FATIGUE
                    for r in RULES:
                        scores[r] += rng.uniform(-VOTE_NOISE, VOTE_NOISE)
                        if a.stance == "swing":
                            scores[r] += SWING_K * pressure[r]
                    pick = max(RULES, key=lambda r: scores[r])
                a.votes_cast.append(pick)
                counts[pick] += 1
                counts_by_stance[a.stance][pick] += 1
            winner_rule = max(RULES, key=lambda r: counts[r])
            for a in agents:
                if a.votes_cast[-1] == winner_rule:
                    a.rule_wins_for_me += 1
            votes.append({"day": day, "counts": counts,
                          "counts_by_stance": counts_by_stance,
                          "winner": winner_rule,
                          "winner_votes": counts[winner_rule],
                          "pressure_before": {r: round(pressure[r], 1) for r in RULES},
                          "previous_rule": current_rule})
            events.append({"day": day, "type": "vote", "who": winner_rule,
                           "detail": f"Day {day} vote: {RULE_NAMES[winner_rule]} wins "
                                     f"{counts[winner_rule]} of 100 "
                                     f"({', '.join(f'{RULE_NAMES[r]} {counts[r]}' for r in RULES)})"})
            current_rule = winner_rule
            pressure = {r: 0.0 for r in RULES}
        rule_by_day.append(current_rule)
        living_cost = MARKET_LIVING_COST if current_rule == "market" else LIVING_COST
        learn_mult = SCHOOL_LEARN_MULT if current_rule == "school" else 1.0
        wage_mult = {"market": MARKET_WAGE_MULT, "school": SCHOOL_WAGE_MULT}.get(current_rule, 1.0)
        leader_share = LEADER_SHARE_STRONG if current_rule == "leader" else LEADER_SHARE
        coord_bonus = COORD_BONUS_STRONG if current_rule == "leader" else COORD_SKILL_BONUS

        # ---------------- day phase: learn + deals + campaign ----------------
        deals = []
        day_hours = day_learn = day_waste = 0
        # money ranks for campaigners' own best rule (this morning)
        ranked_now = sorted(agents, key=lambda a: -a.money)
        rank_frac_now = {a.id: (0.5 if day == 1 else pos / (N - 1))
                         for pos, a in enumerate(ranked_now)}
        for a in active:
            nlearn, ndeal, nnet, nhelp, nwaste = DAY_PLAN[a.strategy]
            if a.stance == "builder":
                nlearn += 1          # ignores politics, learns instead
                nwaste = 0
            ncampaign = 0
            if a.stance == "campaigner" and day <= CAMPAIGN_LAST_DAY:
                ncampaign = CAMPAIGN_HOURS
                nwaste = 0
                scores = rule_scores(a, rank_frac_now[a.id])
                my_rule = max(RULES, key=lambda r: scores[r])
                pressure[my_rule] += ncampaign * (0.4 + 0.6 * a.rep)
                a.rep = min(1.0, a.rep + CAMPAIGN_REP)
                a.campaign_hours += ncampaign
                a.campaign_days += 1
                total_campaign_hours += ncampaign
            if nlearn:
                a.skill = min(1.0, a.skill + LEARN_RATE * learn_mult * nlearn * (0.5 + a.work_ethic))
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
            spent = nlearn + made * DEAL_COST + nnet_eff + nhelp + nwaste + ncampaign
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
            if current_rule == "casino":
                wmult = rng.uniform(*CASINO_WAGE_RANGE)
            else:
                wmult = rng.uniform(0.85, 1.15)
            wage = (WAGE_BASE + WAGE_SKILL * a.skill) * (0.5 + 0.8 * a.work_ethic) \
                   * wage_mult * wmult
            a.wage_today = wage
            if a.leader_id >= 0:
                leader = agents[a.leader_id]
                if leader.bankrupt or leader.dead:
                    a.leader_id = -1
                    a.money += wage - living_cost
                    continue
                fols = followers.get(leader.id, [])
                realised = realised_q.get(leader.id, 0.5)
                flop = realised < FLOP_THRESHOLD
                n_fols = len(fols)
                crowd = 1.0 + n_fols / COORD_CROWD_DIVISOR
                out = wage * (1 + coord_bonus * leader.skill / crowd)
                out *= rally_mult.get(leader.id, 1.0)
                if flop:
                    out *= FLOP_OUTPUT
                share_rate = leader_share / (1.0 + n_fols / LEADER_SHARE_DIVISOR)
                keep = out * (1 - share_rate)
                share = out * share_rate
                a.money += keep - living_cost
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
                a.money += wage - living_cost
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

        # ---------------- evening: TAX THE RICH ----------------
        tax_moved_today = 0.0
        if current_rule == "tax":
            ranked_tax = sorted(agents, key=lambda a: -a.money)
            pool = 0.0
            for a in ranked_tax[:TAX_TOP_N]:
                pay = TAX_RATE * max(a.money, 0.0)
                a.money -= pay; a.tax_paid += pay; pool += pay
            share_each = pool / TAX_BOTTOM_N
            for a in ranked_tax[-TAX_BOTTOM_N:]:
                a.money += share_each; a.tax_received += share_each
            tax_moved_today = pool
            total_tax_moved += pool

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
            "rule": current_rule,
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
            "tax_moved_today": round(tax_moved_today),
            "pressure": {r: round(pressure[r], 1) for r in RULES},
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
    most_followed = max(agents, key=lambda a: a.followers_peak)
    biggest_waster = max(agents, key=lambda a: a.waste_hours)
    biggest_learner = max(agents, key=lambda a: a.learn_hours)
    biggest_campaigner = max(agents, key=lambda a: a.campaign_hours)
    most_taxed = max(agents, key=lambda a: a.tax_paid)
    most_subsidised = max(agents, key=lambda a: a.tax_received)
    top_learner = max(agents, key=lambda a: a.skill - a.skill_start)
    top_campaigner = max((a for a in agents if a.stance == "campaigner"),
                         key=lambda a: a.money, default=None)
    top_swing = max((a for a in agents if a.stance == "swing"),
                    key=lambda a: a.money, default=None)
    top_builder = max((a for a in agents if a.stance == "builder"),
                      key=lambda a: a.money, default=None)
    top_grinder = max((a for a in agents if a.strategy == "grinder"),
                      key=lambda a: a.money, default=None)
    top_schemer = max((a for a in agents if a.strategy == "schemer"),
                      key=lambda a: a.money, default=None)
    strat_counts = {}
    for s in ("gambler", "schemer", "grinder", "scholar", "trader", "worker"):
        strat_counts[s] = sum(1 for a in agents if a.strategy == s)
    stance_counts = {}
    for s in ("campaigner", "swing", "builder"):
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
    rule_sequence = [v["winner"] for v in votes]
    rule_changes = sum(1 for i in range(1, len(rule_sequence))
                       if rule_sequence[i] != rule_sequence[i - 1])
    distinct_rules = len(set(rule_sequence))

    def fate(a):
        return {"name": a.name, "strategy": a.strategy, "stance": a.stance,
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
                "campaign_hours": a.campaign_hours,
                "campaign_days": a.campaign_days,
                "votes_cast": list(a.votes_cast),
                "rule_wins_for_me": a.rule_wins_for_me,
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
        "premise": "100 start with $100 each; every Monday (days 1, 8, 15, 22) the town votes by plurality on one of five rules to live under until the next vote: TAX THE RICH (top 20 pay 3% of cash nightly, split among bottom 50), FREE MARKET (wages +12%, living cost $20), SCHOOL WEEK (learning 2.2x, wages -5%), STRONG LEADERS (leader share 18%, coordination bonus 0.45), CASINO WEEK (wage multiplier U(0.45,1.75)); everyone votes their trait-and-rank self-interest; campaigners campaign 2h/day before votes and move swing voters; builders vote a fixed trait preference and learn an extra hour; no bankruptcy, no deaths; winner is the most money at the end of day 30",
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
        "votes": votes,
        "rule_sequence": rule_sequence,
        "rule_changes": rule_changes,
        "distinct_rules": distinct_rules,
        "rule_by_day": rule_by_day,
        "total_tax_moved": round(total_tax_moved),
        "total_campaign_hours": total_campaign_hours,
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
        "biggest_campaigner": fate(biggest_campaigner),
        "most_taxed": fate(most_taxed),
        "most_subsidised": fate(most_subsidised),
        "top_campaigner": fate(top_campaigner) if top_campaigner is not None else None,
        "top_swing": fate(top_swing) if top_swing is not None else None,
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
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else SEED
    log = run(seed=seed)
    with open("sim_log.json", "w") as f:
        json.dump(log, f, indent=1)
    w = log["winner"]
    print("winner:", w["name"], w["strategy"], "| stance:", w["stance"],
          "| money:", w["final_money"],
          "| campaign hours:", w["campaign_hours"],
          "| votes:", w["votes_cast"], "| rule wins for me:", w["rule_wins_for_me"],
          "| days led money:", w["days_led_money"], "| first led day:", log["winner_first_led_day"])
    print("runner-up:", log["runner_up"]["name"], log["runner_up"]["strategy"],
          "| stance:", log["runner_up"]["stance"],
          "| money:", log["runner_up"]["final_money"],
          "| days led money:", log["runner_up"]["days_led_money"])
    print("margin:", log["winning_margin"], f"({log['winning_margin_pct']}%)")
    print("stance counts:", log["stance_counts"])
    for v in log["votes"]:
        print(f"vote day {v['day']}: {RULE_NAMES[v['winner']]} {v['winner_votes']}/100",
              "| counts:", {RULE_NAMES[r]: v["counts"][r] for r in RULES},
              "| pressure:", v["pressure_before"])
    print("rule sequence:", [RULE_NAMES[r] for r in log["rule_sequence"]],
          "| changes:", log["rule_changes"], "| distinct:", log["distinct_rules"])
    print("tax moved $", log["total_tax_moved"], "| campaign hours", log["total_campaign_hours"])
    print("money lead changes:", log["money_lead_changes"], "| distinct money leaders:",
          log["distinct_money_leaders"], "| follower-lead changes:", log["lead_changes"])
    for k in ("top_campaigner", "top_swing", "top_builder"):
        t = log[k]
        print(k + ":", t["name"] if t else None, "| money", t["final_money"] if t else None,
              "| rank", t["final_rank"] if t else None,
              "| campaign hours", t["campaign_hours"] if t else None,
              "| votes", t["votes_cast"] if t else None)
    print("biggest campaigner:", log["biggest_campaigner"]["name"],
          log["biggest_campaigner"]["campaign_hours"], "h | rank",
          log["biggest_campaigner"]["final_rank"], "| money", log["biggest_campaigner"]["final_money"])
    print("day-1 money leader:", log["daily"][0]["money_leader"],
          "| their final rank:", [a for a in log["agents"] if a["name"] == log["daily"][0]["money_leader"]][0]["final_rank"])
    print("lies:", log["total_lies"], "caught:", log["total_caught"],
          "flops:", log["total_flops"], "bankrupt:", log["total_bankrupt"])
    print("final mean skill:", log["final_mean_skill"], "| final mean rep:", log["final_mean_rep"],
          "| median final money:", log["median_final_money"])
    print("top 10:", [(a["name"], a["stance"], a["final_money"]) for a in log["final_top10"]])
