# EP24 — Skills You Don't Use Fade Away — reproduce

Simulation code, featured log and 100-run aggregate for arvm clips EP24
("Skills You Don't Use Fade Away — After 30 Days, Who Ends Richest?").

## Topic disclosure (read first)

EP24's topic was **not voted for**. Comment votes on the channel have
stood at 0–0 for 15 straight episodes (counted through EP15's build on
2026-12-05). Per the standing default rule, EP24 took 📉 "any skill you
stop using slowly fades away", the carried-forward candidate from
EP23's vote pair (EP23 itself took 📈 by the same default chain). The
episode was **batch-built on 2026-12-10 for scheduled release
2026-12-14**. No "voted for" claim is made for EP24's own topic; the
end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser
formula for the next episode's vote.

## Run it

```bash
python3 sim.py         # featured run, seed 22 -> sim_log.json
python3 batch_run.py   # 100 towns, seeds 1000-1099 -> aggregate_log.json
python3 scan_seeds.py  # featured-seed scan, seeds 1-500 -> scan_results.json
```

Stdlib only. `sim.run(seed)` is deterministic: re-running seed 22
reproduces `sim_log.json` byte-exactly, and `batch_run.py` reproduces
`aggregate_log.json` byte-exactly (both verified at build time; md5s in
script.md production record / build report).

## The model (exact rules)

100 people, $100 each, five traits (skill, grit, risk, honesty, luck,
uniform draws in that order per agent). Everyone knows five crafts —
building, trading, fixing, cooking, teaching. Starting craft levels:
(0.40 + 0.45 × skill trait) × U(0.8, 1.05), with the primary craft
(drawn at random, after all trait draws) getting +0.12.

- **Hot craft**: each morning one craft is drawn at random as in
  demand; working it pays 1.8× wages.
- **The fade**: overnight, every craft not worked that day is
  multiplied by 0.97 (floor 0.05). The worked craft grows
  0.025 × (0.5 + grit), cap 1.0. Practice (learn) hours add
  0.008 × (0.5 + grit) per hour to the worked craft, 2.5× for
  learners.
- **Wage**: (12 + 30 × worked-craft level) × (0.5 + 0.8 × grit) ×
  U(0.85, 1.15), ×1.8 if the worked craft is hot, minus $15 living
  cost. Deal quality and the leader skill bonus use the worked
  craft's level.
- **Stances** (deterministic from traits, no RNG): learner if
  risk > 0.65 — starts a new craft on days 1/6/11/16/21/26, cycling
  through the crafts after their primary, refreshing it to at least
  0.50 + 0.35 × skill trait; else specialist if honesty > 0.45 —
  works their primary craft every day; else generalist — works the
  hot craft every day.
- Rest of the economy is the EP01–EP22 base: 6-free-hour day plans by
  strategy (learn/deals/network/help/waste), deal posting with lies
  and detection, following, leadership share of follower output,
  reputation, bankruptcy at money ≤ 0 (final money $0), no deaths.
  Winner = richest agent on day 30. Aggregate winners are grouped by
  **start-state strongest trait** (max of the five start traits; ties
  in order skill, grit, risk, honesty, luck) — the aggregate card
  footnote states this.

## Featured run (seed 22)

Picked by a disclosed scan of seeds 1–500 (`scan_seeds.py`,
`scan_results.json`): day-1 leader fades outside top 5; ≥4 money lead
changes and ≥3 distinct money leaders; margin <5% and ≥$1; winner not
the day-1 leader and first led on day ≥5; winner specialist or
generalist with the best generalist in the top 3; top learner outside
the top 5; ≤40 bankrupt. 51 of 500 seeds passed all criteria; ranking
was smallest margin → most lead changes → fewest days led → most
distinct leaders. Seed 22 ranked first.

- **Patricia** (grinder, specialist) won with **$2,468**; trading
  0.821 → 1.00, other crafts ended 0.269–0.326, led 19 days, first
  led day 8, 0 switches, 7 hot days.
- **Rebecca** (grinder, generalist) finished 2nd with **$2,467**
  (margin $1, 0.06% — far tighter than the batch median $106);
  22 switches, 30 hot days, never led, mean craft level
  0.745 → 0.664. Day 30 (teaching hot) she gained $77 to Patricia's
  $33, closing a $45 gap to $1.
- **Hannah** (generalist) led day 1 ($201), finished 6th ($2,256).
- **Steven** (schemer, learner) was the best learner: 6 crafts
  started, finished 30th ($1,582).

## Aggregate (seeds 1000–1099)

- Stance wins: **specialist 86 · generalist 12 · learner 2**.
- Strongest-trait wins: grit 57 · honesty 30 · skill 9 · luck 4 ·
  risk 0. Strategy wins: grinder 95 · gambler 5 · others 0.
- Median best finisher: specialist $2,590 (rank 1) · generalist
  $2,370 (rank 3) · learner $1,754 (rank 20).
- Median winning margin $106 (4.0%); median winner 0 switches,
  8 hot days, led 17 days.

## Tuning disclosure

The first parameter set (decay 0.94, hot ×1.5, specialist = grit
> 0.55) made specialists win 30/30 probe towns with the best
generalist around rank 38 — the stance rule confounded grit into both
wages and strategy. Probes over decay 0.94/0.97/0.98, hot multiplier
1.5–2.2, use-gain 0.012/0.025 and two stance rules (20–30 seeds each)
led to the shipped set (decay 0.97, hot ×1.8, use-gain 0.025,
learner risk > 0.65, specialist honesty > 0.45), the first set where
generalists win sometimes (12/100) and learners occasionally (2/100)
without hiding specialist dominance. Parameters were not tuned after
the seed scan.

Two honest caveats: (1) the learners' 2.5× practice rate almost never
fires, because risk > 0.65 agents mostly roll gambler/schemer day
plans with 0 learn hours — it is in the code and stated here, but it
is not what keeps learners alive; the fresh-craft refresh is.
(2) The 3%/night fade is a stylised rule, not Ebbinghaus's measured
curve; the episode cites the forgetting curve as the named theory the
town illustrates, and the narration says "shows", never "proves".

## Theory citation

Ebbinghaus, H. (1885). *Über das Gedächtnis: Untersuchungen zur
experimentellen Psychologie*. Leipzig: Duncker & Humblot. English
translation: *Memory: A Contribution to Experimental Psychology*
(1913). Verified via web search at build time (2026-12-10).
