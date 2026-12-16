# EP34 — Everyone Has an Evil Twin in Town — reproduce it

Every number in the video comes from `sim.py` (featured run) and
`batch_run.py` (100-run aggregate). No number is scripted.

## Run it

```bash
python3 sim.py        # featured run, seed 183 -> sim_log.json
python3 batch_run.py  # seeds 1000-1099 -> aggregate_log.json
```

Python 3 standard library only. Both are deterministic: re-running
reproduces `sim_log.json` and `aggregate_log.json` byte for byte
(md5-verified at build time).

## The town (exact rules)

- **50 pairs of twins, 100 townsfolk.** Per pair, five traits are
  drawn — skill, grit (work_ethic), risk, honesty, luck, each
  U(0,1). The twin copies skill, grit, risk and luck exactly and
  flips honesty (`1 − honesty`), so exactly one twin in every pair
  is the evil one (honesty below 0.5). Everyone starts with $100.
  Ranking is by money at the end of day 30. No bankruptcy, no
  deaths.
- **Shared reputation.** The town judges a face, not a person:
  who gets heard, who gets followed and rally power all run on the
  pair's *average* reputation while the pair is unexposed. Your
  twin's good name lifts you; your twin's sins drag you down.
  Once an impersonator is caught, that pair is **exposed** for
  good and each twin stands on their own reputation.
- **Stances** (fixed for the month, rolled from honesty and risk
  only — see tuning note):
  - **Impersonator** (evil twin, risk > 0.55): spends evenings
    being their twin.
  - **Lurker** (evil twin, risk ≤ 0.55): never impersonates;
    quietly free-rides on the shared name.
  - **Hunter** (honest twin, risk > 0.55): trades one free hour a
    day (waste first, then network, help, learn) for investigating.
  - **Builder** (honest twin, risk ≤ 0.55): converts one waste or
    network hour into helping people, repairing the shared name.
- **Impersonation** (evening): each impersonator attempts with
  probability 0.50. Scam gain `(7 + 16×risk) × U(0.6, 1.4)` from
  the town, plus a flat $6 lifted from the twin's account. The
  twin's reputation takes −0.015 of blame — the town blames the
  face.
- **Catching**: each hunter finds a case to work on 60% of
  evenings and investigates one of that day's impersonations
  (random pick), catching it with probability `0.08 + 0.22×skill`;
  the town itself notices 5% of cases. A catch: the impersonator
  pays a $30 fine, the twin receives $20 restitution and +0.04
  reputation back, the hunter (if any) collects a $10 bounty, the
  impersonator's reputation drops 0.10, and the pair is exposed.
- The rest is the channel's base economy (same as EP01–EP29):
  6 free hours a day by strategy (learn / deals / network / help /
  waste), deals with lies and detection, emergent leadership
  (followers boost output, leaders take a crowd-thinned 10%
  share), reputation (0.02–1.0, starts 0.5), wages
  `(12 + 30×skill) × (0.5 + 0.8×grit) × U(0.85, 1.15)` minus a
  $15 living cost.

## Featured run (seed 183)

Kimberly (hunter, honesty 1.00) won with **$1,715**, leading for
exactly one day — day 30. Jacob (builder) led 18 days and finished
2nd with $1,711, a $4 margin. Jacob's evil twin Rachel (lurker)
never impersonated anyone and finished 3rd with $1,608 on his
shared name (her own reputation ended at 0.05). Kimberly caught 6
impersonators for $60 in bounties; her twin Paul (honesty 0.00)
was exposed on day 6. Jacqueline impersonated 19 times for $494 —
the most in town — was caught 3 times and finished 51st. Town
totals: 345 impersonations, 86 caught, 23 of 50 pairs exposed.

## Aggregate (100 towns, seeds 1000–1099)

- Wins by stance: **builder 53, hunter 27, impersonator 12,
  lurker 8**. An evil twin won 20 of 100 towns.
- Winners grouped by strongest *start* trait (the aggregate card's
  grouping, footnote on the card): skill 35, grit 33, honesty 27,
  luck 4, risk 1.
- Median town: 326.5 impersonations, 84 caught, 21 of 50 pairs
  exposed. Median best finisher: builder $1,828 (rank 1), lurker
  $1,754 (rank 3), impersonator $1,596 (rank 7), hunter $1,557
  (rank 6). Median winner $1,874; median winning margin $70.

## Featured-seed scan (disclosed)

Seeds 1–500 were scanned against criteria fixed before the scan:
(a) day-1 leader finishes outside the top 5; (b) ≥3 money-lead
changes and ≥3 distinct leaders; (c) winning margin <5% and ≥$1;
(d) winner is not the day-1 leader and first leads on day ≥5;
(e) winner's twin finishes outside the top 10; (f) biggest
impersonator not in the top 3 unless they won; (g) town alive
(no mass exit). **12 of 500 seeds passed** (pass counts: a 324,
b 341, c 279, d 378, e 78, f 488, g 500). Candidates were ranked
by cross-stance finale, then smallest margin %, most lead
changes, fewest days led by the winner, most distinct leaders.
Seed 183 ranked first. The aggregate uses seeds 1000–1099, which
do not include the featured seed.

## Tuning note (disclosed)

Parameters were probed on seeds 2000–2039 before the featured
scan. v1 made hunters the honest-and-skilled (skill > 0.62) and a
hunter won 40/40 probe towns — skill is a wage trait, so the
stance was confounded. v2 rolled hunter/builder from risk instead
(builder 22, hunter 11, lurker 7, impersonator 0; evil won 7/40).
v3 (shipped) raised the impersonation rate and payoff slightly
(attempt p 0.50, gain `7 + 16×risk`, blame 0.015, fine $30):
builder 22, lurker 8, hunter 8, impersonator 2; evil won 10/40;
median 344 impersonations, 95 caught, 23 pairs exposed. No
parameter was changed after the featured scan.

## Theory citation

The moral cites the minimal group paradigm: Tajfel, H. (1970).
"Experiments in Intergroup Discrimination." *Scientific
American*, 223(5), 96–103. The video says the town *shows* the
pattern, not that it proves the theory; the simulation is an
illustration, not evidence.

## Honesty disclosures

- This topic was **not voted for**: episode votes have been 0–0
  every episode so far. EP34's 🪞 evil-twin world came via the
  standing default chain from EP33's vote pair, not from viewer
  votes. The end-card vote (EP35: 🧊 nobody ages and nobody dies
  vs 📢 everyone's thoughts are broadcast aloud) is real and
  open; if it also ends 0–0, the default chain picks again.
- This episode was **batch-built on 2026-12-16** for scheduled
  release on **2026-12-24**, while the channel owner is away.
