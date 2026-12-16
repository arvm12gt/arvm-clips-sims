# EP35 — Nobody Ages and Nobody Dies — reproduce it

Every number in the video comes from `sim.py` (featured run) and
`batch_run.py` (100-run aggregate). No number is scripted.

## Run it

```bash
python3 sim.py        # featured run, seed 169 -> sim_log.json
python3 batch_run.py  # seeds 1000-1099 -> aggregate_log.json
```

Python 3 standard library only. Both are deterministic: re-running
reproduces `sim_log.json` and `aggregate_log.json` byte for byte
(md5-verified at build time).

## The town (exact rules)

- 100 people, each rolled from five traits — skill, grit
  (work_ethic), risk, honesty, luck, each U(0,1) — plus $100 cash.
  Nobody ages, nobody dies, nobody goes bankrupt. Day-0 net worth
  is a flat $100 for everyone.
- There is **no deadline**. The three urgencies removed:
  - **Loans are never due.** Procrastinators borrow $10 every
    evening (debt cap $300) and consume the loan plus any cash
    above $30 the same night. Nobody ever collects — but debt
    still counts against the final score (see Scoring), so
    borrowing is free only if you never look at the scoreboard.
  - **Learning can always wait.** Eternal students study 4 hours
    a day at double learn rate, work part-time (wages ×0.90),
    and never invest. Procrastinators learn 0 hours and waste 3
    (wages ×0.75) until they start.
  - **Saving can always wait.** Drifters keep idle cash and never
    invest. Compounders invest every dollar of cash above a $30
    reserve, every evening from day one, into a town fund that
    compounds at **0.5% overnight, every night** — the growth
    only accrues from the day you start.
- **Finally starting**: every morning, each unstarted
  procrastinator has a 4% chance to finally start. From then on
  they stop borrowing and consuming, keep their normal day plan,
  and invest like a compounder. (Over 30 days that is a ~71%
  chance of starting at some point — the question is when.)
- **Stances** (fixed for the month, rolled from risk and luck
  only — see tuning note):
  - **Compounder** (luck ≥ 0.55, risk < 0.55): invests cash above
    $30 nightly from day one.
  - **Student** (luck ≥ 0.55, risk ≥ 0.55): 4 learn hours at
    double rate, 1 deal, 1 help, part-time wages ×0.90, never
    invests.
  - **Procrastinator** (luck < 0.45, risk ≥ 0.45): borrows and
    consumes nightly, wastes 3 hours, learns 0, wages ×0.75,
    until they finally start (4%/day).
  - **Drifter** (everyone else): normal day plan, idle cash,
    never invests or borrows.
- **Scoring**: net worth at the end of day 30 = cash + fund −
  debt. Highest net worth wins.
- The rest is the channel's base economy (same as EP01–EP34):
  6 free hours a day by strategy (learn / deals / network / help /
  waste), deals with lies and detection, emergent leadership
  (followers boost output, leaders take a crowd-thinned 10%
  share), reputation, wages
  `(12 + 30×skill) × (0.5 + 0.8×grit) × mood × U(0.85, 1.15)`
  minus $15 living cost. Strategies (gambler / schemer / grinder /
  scholar / trader / worker) are rolled from traits as in the
  base model; stance and strategy are independent dimensions.

## Tuning note (disclosed)

Parameters were tuned on 40-seed probes (seeds 2000–2039) before
the featured-seed scan, never after:

1. First probe: stances rolled from honesty + risk, fund 1%/day,
   student wages ×0.60, compounders learned an extra hour →
   **compounders won 40/40**. Honesty itself pays in the base
   economy (reputation, help, deal credibility, leadership), so
   rolling compounders from high honesty handed them the starting
   hand as well as the behaviour.
2. Fund cut to 0.5%/day, student wages ×0.75, then ×0.85 and the
   compounder's extra learn hour removed → still 39/40.
3. Stance roll moved to **luck + risk** (luck is otherwise unused
   economically) → compounder 26 / drifter 14 / student 0 /
   procrastinator 0.
4. Student wages ×0.90 and double learn rate → **compounder 26 /
   drifter 11 / student 3 / procrastinator 0**, median margin
   10.2%. Shipped as-is: starting now usually wins, drifting
   sometimes does, studying forever rarely does, borrowing
   against forever essentially never does.

## Featured seed (disclosed scan)

Seed **169** was picked by a story-quality scan of seeds **1–500**
(criteria fixed before looking at any seed's identity; 16 of 500
passed all seven; ranked by cross-stance finale → smallest margin
% → most lead changes → winner led fewest days → most distinct
leaders; seed 169 ranked first):

- (a) day-1 net-worth leader finishes outside the top 5
  (239/500 passed);
- (b) ≥3 money-lead changes and ≥3 distinct money leaders
  (211/500);
- (c) winning margin <5% and ≥$1 (174/500);
- (d) winner is not the day-1 leader and first led on day ≥5
  (308/500);
- (e) winner's stance is compounder or drifter (462/500);
- (f) biggest borrower finishes in the bottom half and the top
  student finishes outside the top 5 (238/500);
- (g) ≤40 agents out (500/500 — nobody goes bankrupt here).

Featured run: Rachel (drifter) $2,072 beats Jack (compounder)
$2,060 by $12 (0.58%), with the lead flipping on each of the last
four days. Note the featured winner is the aggregate's minority
outcome — drifters won 28 of the 100 aggregate towns — and the
narration says so plainly ("Starting now usually wins. Rachel was
the exception.").

## Aggregate

`batch_run.py` runs seeds 1000–1099 (featured seed excluded).
Winners grouped by **strongest start trait** on the aggregate
card (skill 23 / grit 39 / risk 0 / honesty 31 / luck 7); stance
wins compounder 64 / drifter 28 / student 7 / procrastinator 1;
strategy wins grinder 91 / gambler 8 / scholar 1; median winning
margin $120 (6.01%); median best finisher by stance: compounder
$2,003, drifter $1,899, student $1,692, procrastinator $1,051.

## Topic disclosure

EP35's topic was **not voted for**. Comment votes have been 0–0
every episode, and 🧊 nobody ages and nobody dies came via the
standing default chain from EP34's vote pair. This episode was
batch-built on 2026-12-16 for scheduled release on 2026-12-25.
The end card's "THE WORLD YOU VOTED FOR" is the series' standing
teaser formula for the NEXT episode's vote (EP36: 📢 everyone's
thoughts are broadcast aloud vs 🗳️ the town votes on its own rule
every week).
