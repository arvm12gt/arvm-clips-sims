# EP32 — reproduce every number

## Run it

```bash
python3 sim.py 469        # featured run -> sim_log.json
python3 batch_run.py      # 100 aggregate runs, seeds 1000-1099 -> aggregate_log.json
python3 scan_seeds.py     # featured-seed scan, seeds 1-500 -> scan_results.json
```

Stdlib only. `sim.py` is deterministic per seed; both logs reproduce
byte-identically (md5-checked before staging).

## The model

1,000 residents, $100 each, 30 days, five traits (skill, grit, risk,
honesty, luck) rolled uniform. Stances from traits only:

- **Drifter** (risk > 0.72, grit < 0.45): gambles 20% of cash daily;
  win chance 44% + 12%×luck, a win pays +110% of the stake.
- **Networker** (honesty > 0.55, risk > 0.30): followers grow toward a
  hard cap of **150** (Dunbar's number); each follower pays $0.44/day
  scaled by skill (×(0.6+0.4·skill)), upkeep $0.08/follower/day, wage ×0.8.
- **Monopolist** (risk > 0.58, honesty ≤ 0.55): claims one of 50 niches;
  each niche pays a $43/day rent pool split by skill share; wage ×0.55.
- **Grinder** (everyone else): anonymous, skill +0.02×(0.5+grit)/day (cap 1.0).

Wage = $34 × (0.35+0.65·skill) × (0.45+0.55·grit) × noise. Living costs
$14/day. Cash < $0 = bankrupt (out, frozen at $0). Winner = richest at
end of day 30. Non-networkers carry a token follower count (rep × 8).

**Grid disclosure**: the video grid is 100 streets of 10 residents; each
cell shows that street's richest resident that day, so every face stands
for 10 people. Cell colour is the final street champion's strategy.
Spotlight/duel numbers are the named residents' own town-wide money, rank
and followers from `finalists_daily`.

## Featured seed

Scan of seeds 1–500, criteria fixed before inspecting identities:
winner/runner-up different stances, margin ≤ $50, both duelists in town
top-5 on days 28–30, winner first led day ≥ 12. **58/500 passed**;
ranked by score = −margin + winner_first_led_day. Seed **469** ranked
first: Nancy Cole (networker) $1,489.39 beat Jonathan Lind (monopolist)
$1,489.21 — margin $0.18, winner first led on day 30.

Design history, disclosed: the first grid design (fixed 100-resident
sample) passed **0/500 twice** under sample-membership criteria
(winner + runner-up both in sample ≈ 0.8% of towns), so the grid was
redesigned to streets-of-ten before the final scan. No parameters changed
after the scan.

## Parameter probes (disclosed tuning)

40–60-seed probes before shipping, stance-win counts:
niche pool $900 → monopolists 40/40 (winner ~$27k, absurd);
pool $160 → 40/40; pool $55 → monopolist 37, drifter 3;
pool $40 + follower pay $0.45 → networker 32, drifter 6, monopolist 2;
pool $46 + pay $0.42 → monopolist 47/60, drifter 12, networker 1;
**shipped pool $43 + pay $0.44** → networker 28, monopolist 20,
drifter 12, grinder 0 (of 60). Grinders win 0 in probes and in the
100-run aggregate — a property of the parameters (anonymous wage work
cannot match follower/niche income at this scale), stated plainly in the
episode rather than tuned away. Aggregate seeds 1000–1099 do not overlap
probe seeds 2000+.

## Aggregate (seeds 1000–1099)

Wins by stance: networker 56, monopolist 24, drifter 20, grinder 0.
Wins by strongest start trait: skill 47, grit 22, luck 13, risk 9,
honesty 9 (grouping footnote on the card). Median margin $44 (featured
$0.18 is atypically tight — disclosed); median winner $1,468; median
best finisher: networker $1,440, monopolist $1,410, drifter $873,
grinder $747. Median bankrupt per town 141; median winner followers
peak 131.

## Honesty disclosures

- Topic NOT voted for: votes have been 0–0 every episode. EP30's
  Season-2 pair was 🔁 weekly rule change vs 🏙️ 1,000-person town;
  EP31 took 🔁 by the standing default chain, EP32 takes the
  carried-forward 🏙️.
- Batch-built 2026-12-16 for scheduled release 2026-12-22.
- George Fox's skill rolled 1.0 at start; "learned every day" is his
  stance behaviour, his skill had no headroom. His final $736 / rank
  #149 is exact.
- Theory: Dunbar, R.I.M. (1992), "Neocortex size as a constraint on
  group size in primates", *Journal of Human Evolution* 22(6):469–493.
  Predicted human group size ≈147.8, commonly rounded to 150. The
  150 follower cap is encoded in the model, so the episode *shows* the
  mechanism; it does not prove the theory. Citation verified by web
  search 2026-12-16.

## Gates (measured on final ep32.mp4)

- Runtime 168.77 s (narration 163.77 + 5.0 s silent end card) ≤ 180 ✓
- Loudness −14.19 LUFS, true peak −2.34 dBTP (final ep32.mp4)
- Caption max boundary deviation 0.092 s (silencedetect); prediction
  pause 5.072 s
- 1080×1920, 30 fps, full decode clean; v9 safe-bleed inherited from
  the EP29 renderer (centred captions reaching x≈990 is the documented
  inherited deviation)
