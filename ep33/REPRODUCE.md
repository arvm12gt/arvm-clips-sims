# EP33 — reproduce every number

Episode: "Everyone Wakes Up in a Different Body Every Morning — After 30 Days, Who Ends Richest?"
Featured seed **397**. Aggregate seeds **1000–1099** (featured excluded).

## Run it

```bash
python3 sim.py            # featured run -> sim_log.json (seed 397)
python3 sim.py 397        # same, explicit
python3 batch_run.py      # 100 aggregate towns -> aggregate_log.json
python3 scan_seeds.py 1 100   # featured-seed scan, in 100-seed chunks
python3 scan_seeds.py merge   # -> scan_results.json
```

Stdlib only. `sim.py` and `batch_run.py` re-run byte-identical
(verified by md5 before staging).

## The model, exactly

100 minds, 100 bodies, $100 cash each. Traits per mind: skill
(= born body's starting skill), grit, risk, honesty, luck — five
uniform draws in that order. Strategy from traits (gambler /
schemer / grinder / scholar / trader / worker, same rules as
EP01–EP30); stance from risk and honesty only (below).

Every morning the minds are permuted into the bodies at random
(`rng.shuffle`, day 1 included).

- **Money stays with the mind.** Score = cash at end of day 30.
- **Skill lives in the body.** Body i starts at mind i's skill
  trait. Wage = (12 + 30 × worn body skill) × (0.5 + 0.8 × grit)
  × stance multiplier × U(0.85, 1.15) − $15 living cost. Learning
  adds 0.008 × hours × (0.5 + grit) to the **worn body** (cap 1.0).
- **Reputation lives on the face.** Every face starts 0.50. Help
  (+0.012 honest / +0.004 or −0.02 cheap talk), honest delivered
  deals (+0.01), coordination days (up to +0.01) raise the worn
  face; caught lies (−0.05 − 0.10×lie size) and flops (−0.02) cut
  it. Clamped [0.02, 1.0]. Deal sampling weights and follow scores
  read the worn face's reputation.
- **Stances** (risk/honesty only, so behaviour not the starting
  hand decides): SABOTEUR (risk > 0.55, honesty < 0.50) — +1 deal
  hour, lie probability +0.15, wage ×1.08, burns 0.020 worn-body
  skill every evening (floor 0.05). FARMER (honesty > 0.55,
  risk > 0.35) — +2 help, +1 network, −1 learn. TRAINER
  (honesty ≥ 0.50, risk ≤ 0.35) — +2 learn. HERMIT (everyone
  else) — no deals, never follows, no help/network, wage ×1.24.
- Deals (quality 0.20 + 0.60 × worn skill + 0.20×U), lie
  inflation, detection, following (threshold 0.30, loyalty +0.04),
  follower boost (1 + 0.30 × leader worn skill, crowd-diluted),
  leader share 10% crowd-thinned, rally, flops (realised quality
  < 0.50 → followers ×0.7): same base economy as EP01–EP30, all
  constants at the top of `sim.py`. No bankruptcy, no deaths.

## Featured-seed scan (disclosed)

Seeds 1–500, criteria fixed before inspecting identities
(`scan_seeds.py`): (a) day-1 leader finishes outside top 5
(325/500 passed); (b) ≥3 money-lead changes and ≥3 distinct
leaders (458); (c) margin <5% and ≥$1 (353); (d) winner not the
day-1 leader, first led day ≥5 (342); (e) biggest saboteur in
bottom half or top trainer in top 10 (470); (f) winner wore ≥20
bodies (500). **155/500 passed all.** Ranking: cross-stance
finale → smallest margin % → most lead changes → fewest days led
→ most distinct leaders. Winner: **seed 397** — William (trainer)
$1,215 vs Kimberly (farmer) $1,214, margin $1 (0.04%).

## Parameter tuning (disclosed)

Probes on seeds 2000–2039 (40 towns), before the scan:
- First draft (hermit ×1.18, saboteur ×1.15, burn 0.012, lie
  boost 0.25): saboteur won 34/40, hermit 0 — burning borrowed
  bodies was simply correct.
- Hermit ×1.30, saboteur ×1.05, burn 0.020, lie boost 0.15:
  hermit 26/40 — free-riding became simply correct.
- Shipped (hermit ×1.24, saboteur ×1.08, burn 0.020, lie boost
  0.15): saboteur 14, trainer 10, farmer 8, hermit 8 — all four
  stances live. No parameter changes after the scan.

## Atypicality (featured vs aggregate)

- Featured margin $1 vs median $44 — an unusually tight finish,
  selected for by the scan ranking and disclosed here.
- Featured winner is a trainer; saboteurs win more towns (35 vs
  30). The narration states both numbers.
- Featured mean face reputation ends 0.072 vs median town 0.103;
  body skill 0.506 → 0.680 vs median end 0.693. Directionally
  typical, slightly more ruined faces.

## Honesty disclosures

- Topic NOT voted for (votes 0–0 every episode; 🌍 via the
  standing default chain from EP32's vote pair).
- Batch-built 2026-12-16 for scheduled release 2026-12-23.
- Theory: Cooley's looking-glass self (1902). The narration says
  the town "shows" it, not "proves" — parameters encode the
  mechanism (reputation attached to faces), so the collapse of
  trust is a demonstration, not evidence.

## Production gates (measured on final ep33.mp4)

Measured on the final ep33.mp4 (2026-12-16): runtime 164.28 s
(≤180), loudness −14.28 LUFS, true peak −1.20 dBTP, caption max
deviation 0.080 s (silencedetect vs caption starts), prediction
pause 5.039 s silent, end card 5.0 s silent with EP34 vote
(🪞 evil twin vs 🧊 nobody ages/dies) and the three pointer
lines. Narration 365 words, Helio avocado_v2:MAI_03, per-segment,
never sped up. v9 safe-bleed inherited from the EP29 renderer
(text x≤880, bottom ≤1450, caption bottom ~1450, HUD bar
y≈1494–1506, cards full-bleed); known inherited deviation:
centred caption lines can reach ~x=990.
