# EP26 — Reproduce

"Everyone Can See the Exact Day They Will Die — After 30 Days, Who Ends Richest?"

**Honesty disclosures:** This topic was NOT voted for. Votes have been 0–0
every episode; ⏳ came via the standing default chain from EP25's vote pair.
The episode was batch-built on 2026-12-12 for scheduled release 2026-12-16.

## Run it

```
python3 sim.py        # featured run, seed 199 -> sim_log.json
python3 batch_run.py  # 100 aggregate runs, seeds 1000-1099 -> aggregate_log.json
```

Both are deterministic; rerunning reproduces the JSON logs byte-exactly
(verified for the featured run and the batch).

## Model

100 agents, $100 cash each, five traits (skill, grit/work_ethic, risk,
honesty, luck) drawn uniform in that order per agent, then one extra
uniform draw per agent for the death date:
`death_day = 1 + floor(-ln(1-u) * 120)` (exponential, mean 120 days;
P(die ≤30d)=22%, P(31–60d)=17%, P(>60d)=61%). Dates are public and exact;
an agent works through their death day and dies at the end of it, after
the evening phase. **Winner = richest person still alive at the end of
day 30.** No bankruptcy.

Stances (fixed by death date and traits):
- **Builder** death_day > 60: base economy incl. learning.
- **Sprinter** 31–60: plan (learn 0, deals 2, network 1, help 0, waste 0),
  wage multiplier 1.50, saves everything.
- **Giver** ≤30 and honesty > 0.55: plan (0,1,1,3,0); each evening gifts
  25% of cash above $15, split among living followers, else to living
  leader, else split among the living.
- **Spender** ≤30 and risk > 0.5: plan (0,1,0,0,4), wage multiplier 0.75;
  each evening consumes all cash above $15.
- **Denier** ≤30 otherwise: base day plan, behaves as if immortal.

Estate: at death, `estate = max(money, 0)` passes to the leader the
deceased followed if alive and not themselves, else split equally among
the living. Debts die with the agent. Dead agents take no further part;
their recorded money freezes at the death-day value. Daily top-five and
the winner use living agents only; `final_rank` is by final/frozen money
among all 100, `alive_rank` is separate (null for the dead).

Base economy is inherited unchanged from EP01–EP25: six free hours/day
strategy plans, deal posting with lies/detection/exposure, emergent
leadership (10% share, follower boost), networking, project flops, help,
reputation, wages (12+30·skill)(0.5+0.8·grit)U(0.85,1.15) − $15 living
cost, times stance wage multiplier. All constants are at the top of
sim.py; the module docstring states every mechanic.

## Parameter probes / tuning (disclosed)

Before the seed scan, 40-seed probes (seeds 1–40) at three sprinter wage
multipliers: ×1.30 → builder 34 wins, sprinter 6; ×1.40 → 32/8;
×1.55 → 31/9 with cross-stance top-two in 16/40. Shipped ×1.50
("time and a half") so builder-vs-sprinter is a live contest while the
long-horizon headline stands. No parameters changed after the scan.

## Featured-seed scan (disclosed)

Seeds 1–500, criteria fixed before inspecting identities, all required:
(a) day-1 leader finishes outside top 5 — passed 318/500;
(b) ≥3 money-lead changes and ≥3 distinct leaders — 389/500;
(c) margin <5% and ≥$1 — 107/500;
(d) winner not day-1 leader, first led ≥ day 5 — 397/500;
(e) winner builder or sprinter — 500/500;
(f) biggest spender bottom-half and richest dead ≥$500 — 438/500;
(g) deaths 10–35 — 499/500.
Shortlist: 47. Ranking: cross-stance finale → smallest margin % → most
lead changes → winner led fewest days → most distinct leaders.
**Seed 199 ranked first**: Brandon (builder/grinder, dies day 135) $2,634
beat Heather (sprinter/scholar, dies day 47) $2,626 by $9 (0.32%);
3 lead changes, 4 distinct leaders, winner first led day 17, led 14 days;
day-1 leader Edward finished 6th; biggest spender Richard rank 92
(consumed $113 — a weak spender subplot, so the episode features the
giver and denier instead); biggest giver Jeffrey gifted $939, died day 27;
richest dead Jack (denier) died day 17 with $895, estate to Brandon;
19 deaths. Stance counts 58/23/10/4/5.

## Aggregate batch

Seeds 1000–1099 (featured seed excluded), same model. Winners grouped by
**start-state strongest trait** (max of five; ties skill, grit, risk,
honesty, luck) — the grouping footnote is on the aggregate card.
Results: stance wins builder 79, sprinter 21, giver/spender/denier 0
(dead before counting day by construction); trait wins honesty 41,
grit 27, skill 26, luck 6, risk 0; strategy wins grinder 63, scholar 20,
gambler 16, schemer 1; median margin $359 (11.02%); median deaths 23;
median winner death day 110.5 (79 winners die after day 60, 21 on
days 31–60); median winner estate received $1,008; median town gifted
$3,762, estates $3,693, consumed $1,230; median richest-dead $894;
richest dead had led the town in 7/100 towns; best-finisher medians
builder $2,964 (rank 1), sprinter $2,272 (rank 3).

## Atypicality disclosures

Featured margin $9 vs median $359 (scan selected a close finish);
19 deaths vs median 23; sprinters took 5 of the featured top 10 though
they win 21/100 towns; Brandon's reputation 0.887 vs median winner 1.0.
Typical: Brandon's $895 inheritance vs median winner estate $1,008;
winner led 14 days = median.

## Theory

Socioemotional selectivity theory: Laura L. Carstensen, "Motivation for
social contact across the life span: A theory of socioemotional
selectivity," *Nebraska Symposium on Motivation* 40 (1992): 209–254
(volume also cited as 1993). Perceived future time shapes goals; when
time feels limited, emotionally meaningful goals take priority. The
narration says the simulation "shows" the pattern, not "proves" it.

## Files

- `sim.py` — featured simulation (seed 199)
- `batch_run.py` — 100-run aggregate (seeds 1000–1099)
- `sim_log.json` — featured run log
- `aggregate_log.json` — aggregate results
- `REPRODUCE.md` — this file
