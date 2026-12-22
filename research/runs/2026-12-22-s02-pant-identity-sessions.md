# Run: do dogs keep a recognizable play pant across same-day sessions, beyond background?

- Status: **proposed** (frozen plan; nothing scored)
- Species and scope: dogs; S02 only; young dogs in play with a person in one laboratory, each dog
  recorded on a single day
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code
  (Opus 5.5) is data steward and analyst; checker pending
- Date: 2026-12-22. Runtime: Python 3.13 with numpy, scipy and soundfile
- Command (once the harness exists): `python -I -m experiments.s02_pant_identity DATA_DIR`

## Question

Take two dogs that were each recorded in two or more play sessions. Build each dog's profile from
its first session. Are the pants of its later sessions closer to its own profile than to the other
dog's, more often than chance **and** more often than background audio from the same sessions is?

A dog's sessions all share one recording date, so a positive answer covers the same day only.
This is a step toward a translator: if a dog's pant carries who is panting, a model that reads
play sounds must separate the dog from the situation. It says nothing about meaning or intent.

## What is known

- [T-9](2026-12-21-cat-identity-one-household.md) found that ten cats' meows matched across sessions
  a month apart (0.87) while clip-edge background did not (0.50). This plan reuses its pairwise logic.
- [Yin and McCowan 2004](https://doi.org/10.1016/j.anbehav.2003.07.016) report acoustic variation in
  barks by recording context and by individual.
- The [S02 data paper](https://www.nature.com/articles/s41597-026-09095-x) describes the play pants;
  [T-11](2026-12-21-play-pant-rhythm.md) found that pants are annotated as bouts, often longer than
  0.5 s. No test of individual identity on S02 pants is known to this repository. The search was not
  exhaustive.

## Claim under test and competing explanations

| Explanation | Vocal pairs | Background pairs | Vocal minus background | Vocal, same-date pairs |
| --- | --- | --- | --- | --- |
| Each dog keeps a recognizable pant | above 0.5 | near 0.5 | above 0 | above 0.5 |
| Recording day (room, microphone placement, gain) | above 0.5 | above 0.5 | near 0 | near 0.5 |
| A dog-specific recording chain (one dog used another microphone) | above 0.5 | above 0.5 | near 0 | near 0.5 |
| The play partner's voice or movements inside the pant window | above 0.5 | near 0.5 | above 0 | ? (check 3) |
| Session drift within the day | toward 0.5 | toward 0.5 | 0 | toward 0.5 |

## Source and eligibility

S02, Dog play pant by Cuaya, Pérez-Fraga, Hernández-Pérez, Pillwax, Waldecker, Reisinger, Faragó,
Winkler, Huber and Lamm, Zenodo [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945),
release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Annotation by Louisa
Pillwax, Csenge Reisinger and Liene Kruskopa, review by Paula Pérez-Fraga ([credits](../../SOURCES.md#s02-dog-play-pant)).
Files and publisher MD5, checked before reading:

| Release file | MD5 |
| --- | --- |
| 03 Play session recordings.zip | `655f4ea80ebdc1c2cd5ac0c7eee4b5d3` |
| 04 Annotations.zip | `d6905fd9a6db21afa96b91a3d58a311d` |
| 05 Metadata.csv | `21081dc58e2d158512462b768ec0b2e7` |

Local analysis with credit is permitted by the license. Nothing from the release is published:
no audio, file names, dog codes, names, dates, features, distances or per-event outputs. Only
counts, accuracies, intervals and p-values leave the private folder.

- **Event:** a `calls` / `Pant` interval of the reviewed layer (`SecondLayer`) lasting at least
  0.2 s. Shorter pants are excluded.
- **Session 1:** the dog's lowest session number. **Later sessions:** all others.
- **Eligible dog:** two or more sessions, at least 5 events in session 1 and at least 5 in its later
  sessions together, counted after background pairing (below). Metadata recount: **10 dogs**,
  45 pairs, 7 recording dates. Two dates hold more than one eligible dog (2 and 3 dogs), giving
  **4 same-date pairs**.
- If pairing leaves fewer than 3 eligible dogs, the run stops as blocked.

## Measurement

**Audio.** Decode each session from file 03, average its channels, scale to the 16-bit integer
range, resample 48 kHz to 16 kHz (`resample_poly`, factor 1/3).

**Vocal window.** From the pant onset, 0.5 s, cut at the pant's end if it is shorter (minimum 0.2 s).

**Background window (clean-window rule).** In the same session, a window of 0.5 s starting on a
10 ms grid that lies inside the recording and has no annotation of either layer (any tier, any
label, reviewed or first pass) within 0.5 s of it. Each event takes the clean window whose centre is
nearest its onset; ties go to the earlier window. If a session has no clean 0.5 s window, use 0.3 s
windows under the same rule. An event without any clean window is dropped from both arms. Neighbouring
events may share a window. Metadata recount: every session of the eligible dogs has at least two
clean stretches of 0.5 s.

**Features**, identical for both arms (the C01 cepstral summary moved to 16 kHz): subtract the
segment mean; 400-sample (25 ms) Hann frames every 160 samples; 512-point power spectrum; 20
triangular HTK-mel bands, 100–7600 Hz; natural log of (band + 1); orthonormal DCT-II, coefficients
0–12. Keep the mean over frames of coefficients 1–12 and the population SD of coefficients 0–12:
25 features. The mean of coefficient 0 is level, which depends on distance to the microphone, so it
is left out as in T-9.

**Scaling**, separately per arm: z-score each feature with the mean and SD of the session-1 events
of all eligible dogs together. Later-session events never enter the scaling.

**Profiles.** A dog's profile is the mean of its scaled session-1 events (background arm: the
windows paired with those events). Test events are all events of later sessions. Distance is
squared Euclidean.

## Primary statistic

For dogs a and b, a test event of a is correct if it is closer to a's profile than to b's; a tie
counts 0.5. **Pair accuracy** is the mean of a's share and b's share, so each dog counts equally
within its pair and a profile that attracts every event scores 0.5. **Pairwise accuracy** averages
the 45 pairs equally. Chance is 0.5.

Computed for the vocal and the background arm. **Primary quantity: Δ = vocal − background.**

**Interval.** 10,000 draws of 10 dogs with replacement, seed 20261221. Each draw averages the fixed
pair accuracies over all pairs of two different drawn dogs (scaling and profiles are not refitted).
95% percentile interval, the same draws for both arms and Δ.

**Null.** Permute which session-1 profile belongs to which dog, 10,000 random permutations (seed
20261221, drawn after the bootstrap draws), the same permutations for both arms. One-sided p =
(1 + permutations with a statistic at least the observed) / 10,001, for vocal, background and Δ.
The p for vocal is exact when no dog has a stable signature. The p for Δ is not exact if both arms
carry a signature; it is the planned decision input anyway.

## Decision rule

- **Supported within scope (same day):** Δ interval lower bound > 0, p(Δ) ≤ 0.05 **and** vocal pair
  accuracy over the same-date pairs > 0.5.
- **Recording-day confounding, not identity:** Δ interval lower bound > 0 and p(Δ) ≤ 0.05, but
  same-date vocal accuracy ≤ 0.5.
- **Contradicted (falsifier):** Δ interval upper bound ≤ 0.
- **Inconclusive:** anything else.

A positive result is limited to sessions of one day. No threshold is tuned and no Holm correction
applies: this is a single new track.

## Also reported

None of these can change the verdict.

1. **Same-date pairs** (4 pairs), vocal, background and Δ: the key check above, also as numbers.
2. **Different-date pairs** (41 pairs), same three numbers.
3. **No human overlap:** vocal arm with only test events whose vocal window overlaps no reviewed
   `Human` interval (profiles unchanged); pairwise accuracy and the count of events kept.
4. **Without the dog recorded on a different microphone** (36 pairs): one eligible dog's sessions
   used a stereo cardioid microphone; the others a mono shotgun microphone.
5. **1-of-N naming:** each test event goes to the nearest of the 10 profiles; balanced accuracy over
   dogs, chance 0.10, both arms.
6. Counts: events per session group, events dropped, background windows used, how many 0.3 s.

## Data already inspected

- Metadata: sessions per dog, one date per dog, dates per eligible dog (counts only), microphone,
  channel count, bit depth and the partner letter in file names. All sessions of a dog share one
  microphone and one letter; one eligible dog differs from the rest in both.
- Reviewed-layer label counts; pant counts per session, and how many last at least 0.2 s.
- Clean time per session under the background rule (counts of clean stretches only).
- Earlier runs in this repository read S02 audio for other questions (D01 energy boundaries, the
  B01 speech detectors and listening technical runs, T-11's breath check). None compared dogs or
  computed spectral summaries by dog. This agent has computed no acoustic feature on S02. A parallel
  agent is testing sound type against background on the same audio (idea 12); its outputs have not
  been seen. Its clean-window rule was not available, so the rule above is stated in full here.

## Stop rule and budget

Score once, from the commit that adds the harness. Two processes at most, about 15 minutes. A checksum
mismatch, a session that cannot be decoded, or fewer than 3 eligible dogs stops the run without a
score. Results go to a payload-free JSON next to this record.

## Known limits before scoring

- 10 dogs, 4 same-date pairs. The same-date check rests on two dates and is weak.
- Sessions of a dog are minutes to hours apart on one day: a positive result is not long-term identity.
- The background control is near in time but not inside the pant; a dog-specific coloring that only
  shows in loud sound (microphone distance, a collar) would pass as vocal.
- Pant windows can contain human voice or movement noise; check 3 only covers annotated voice.
- Size, age and sex differ between dogs and are part of what "recognizable" would mean here.
- Recognizable to this method does not mean recognizable to dogs or people.

## Handoffs and track record

- Track ID: [NEW], renamed to the PR number once assigned. Parent: T-9 (cat identity), method only.
- Track owner: @lazarevtill. Data steward and analyst: Claude Code (Opus 5.5), one agent in both
  roles. Checker: pending.
