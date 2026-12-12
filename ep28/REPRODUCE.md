# EP28 — Reproduce

"Every Pain in Town Is Shared by Everyone — After 30 Days, Who Ends Richest?"

## The model

`sim.py` (Python stdlib only). 100 agents, each rolled from five traits
(skill, grit/work_ethic, risk, honesty, luck — uniform 0–1, drawn in that
order per agent from `random.Random(seed)`). Strategy (gambler / schemer /
grinder / scholar / trader / worker) and stance are deterministic functions
of the traits and consume no RNG, so the renderer can replay the setup draws
exactly.

**Premise.** Any pain or injury anyone suffers is divided equally among all
100 people. Dangerous jobs pay far more, but the pain lands on the whole
town: shared pain is a burden everyone carries, and a town in pain works
slower.

**Stances** (fixed for the month, `pick_stance`):
- DAREDEVIL (risk > 0.60) — extreme jobs.
- POLICER (honesty > 0.65 and grit > 0.50) — safe job at half pay; each
  policer cuts everyone's injury probability (factor 1/(1+0.08·n_policers)).
- CALCULATOR (skill > 0.45) — moderate jobs, skill +0.006/day.
- CAUTIOUS (everyone else) — safe jobs, skill +0.004/day.

**Daily mechanics** (all parameters in `sim.py`, echoed in `sim_log.json`):
- Start $100, living cost $12/day, 30 days. No bankruptcy, no deaths.
- Wage = (20 + 55·skill) × danger multiplier × productivity ×
  (0.75 + 0.45·grit) × luck noise (0.92 + 0.16·U·(0.5+luck)).
- Multipliers: safe 1.0, moderate 1.5, extreme 2.8 competed down:
  effective extreme = 1 + 1.8/(1 + n_daredevils/18). In the featured town
  47 daredevils competed it down to 1.498 — the same as moderate work.
- Injury probability/severity per day: safe 1%/20, moderate 6%/120,
  extreme 16%/400 pain units; skill cuts probability up to 40%; policing
  multiplies everyone's probability by 1/(1+0.08·n_policers) (featured
  town: 12 policers → ×0.51). Severity is jittered ×(0.6+0.8·U).
- Shared pain: each day's total pain ÷ 100 is added to a town burden that
  decays 15% overnight. Productivity for everyone = 1/(1+burden/60).
  Featured town: 100 injuries, 359 pain units per person over the month,
  peak burden 99.7 (productivity ≈ 0.38).
- Final ranking is money at the end of day 30. Followers/reputation are
  readouts only and do not feed back into wages.

**Parameter probe disclosure.** Before the seed scan, the extreme
multiplier was probed on seeds 1000–1099: 2.6 → daredevils win 31/100,
calculators 69; 2.8 → daredevils 53, calculators 47. The shipped value is
2.8, chosen for a near-even stance contest. (Competition scale 22 at 2.6
gave 59/41; burden scale 80 changed nothing.) Parameters were not changed
after the scan.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500. A seed passes if ALL hold: winning
margin ≤ $30; winner and runner-up have different stances; winner led
≤ 27 of 30 days; day-1 leader finishes rank ≥ 4; best policer rank ≥ 15;
best cautious rank ≥ 10. Passing seeds ranked by margin; featured seed is
the top pass: **seed 463** (4/500 passed).

Disclosure: a first criteria set (winner led ≤ 24, day-1 leader rank ≥ 10)
passed 0/500 — day-1 leaders almost never fall out of the top 10 in this
model (1/500) — so those two bounds were relaxed to ≤27 / ≥4 before
selecting. Full results in `scan_results.json`.

Featured run (seed 463): Rebecca (grinder, calculator) $1,660, led 7 days
(days 24–30), skill 0.969 → 1.00, 1 injury. Charles (schemer, daredevil)
$1,657, led 20 days (days 4–23), 2 injuries, 609 pain units caused.
Margin $2.57. Robert led day 1 ($217), finished 5th. Best cautious
Victoria 51st ($485, never injured); best policer Melissa 69th ($332).
Stance counts: daredevil 47, calculator 16, cautious 25, policer 12.

Re-run: `python3 sim.py 463` reproduces `sim_log.json` byte-exactly
(md5 d7e89f830b7170f1593b107467fb5e72).

## The 100-run batch

`batch_run.py` runs seeds 1000–1099 (featured seed excluded) with identical
parameters and writes `aggregate_log.json` (md5 557104bd9c95ad81ee4c26fae2b22f65; re-running
reproduces it byte-exactly).

- Wins by stance: daredevil 53, calculator 47, cautious 0, policer 0.
- Wins by strongest START trait: skill 74, grit 18, risk 4, honesty 2, luck 2.
- Wins by strategy: grinder 42, gambler 35, schemer 23, others 0.
- Median best finisher: daredevil $1,686 (rank 1), calculator $1,658
  (rank 2), cautious $501 (rank 59.5), policer $332 (rank 72).
- Median winning margin $44. Median town: 109 injuries, 368 pain per
  person, peak burden 94. Median winner led 29 days, was injured once.
  Median town has 40 daredevils and 10 policers.

## Atypicality disclosures (read before believing the episode)

- The featured $3 margin is far tighter than the batch median ($44), and
  Rebecca led only 7 days vs the median winner's 29. She is a calculator,
  the stance that wins 47/100 towns — the win itself is not a fluke, the
  closeness is.
- The cautious and policers win 0/100 towns. In this model safety and
  enforcement are privately costly and publicly shared, so they never top
  the table; that is a property of the parameters, stated plainly.
- The mechanism is encoded, not discovered: pain division, burden and
  productivity are built in. The episode shows what this town does under
  those rules; it does not prove anything about real towns.

## Vote chain

EP28's topic was NOT voted for. Votes have stood at 0–0 every episode;
🌡️ shared pain came via the standing default chain from EP27's vote pair.
Batch-built 2026-12-12 for scheduled release 2026-12-18. The end card
offers EP29: 🧠 memories can be bought and sold vs 🏆 the winners of
thirty worlds move into one town.

## Theory

Peltzman, S. (1975). "The effects of automobile safety regulation."
*Journal of Political Economy*, 83(4), 677–725. Risk compensation: make
something safer and people spend part of the safety on more risk.
Citation verified via web search before use. Narration says "called it",
never "proves". (Not tragedy of the commons, used in EP07.)

## Files

- `sim.py` — the model. `python3 sim.py 463` → `sim_log.json`.
- `batch_run.py` — seeds 1000–1099 → `aggregate_log.json`.
- `scan_seeds.py` / `scan_results.json` — featured-seed scan (seeds 1–500).
- `segments.txt` — narration as recorded (14 segments, 377 words).
- `build_audio.py` — Helio TTS per segment, silencedetect alignment,
  loudnorm mastering to −14 LUFS.
- `render.py` — v9 safe-bleed renderer; reads `sim_log.json`,
  `aggregate_log.json`, `audio/timing.json`, `segments.txt`.
- `script.md` — narration EN+CN, fact-check table, both publish comments.
- `description.txt` — the published description.
- `ep28.mp4` — final file (md5 0c49749ce008842b244bf44eb669eb4b), 175.00 s.
