# Run: do dog play-sound types still match across dogs when the sound fills the whole 0.3 s window and durations are matched?

- Status: **supported within scope, small**. Plan frozen in `7e60c88` before any S02 audio was
  read for this question, harness committed in `69ec8e7`, then scored once with no change. On
  duration-matched triplets of sounds at least 0.3 s long, the vocal window matched the reviewer's
  type across dogs in 0.559 of triplets (0.544 to 0.580, chance 0.5), against 0.500 for the
  background just before (difference 0.059, 0.041 to 0.079). The interval excludes chance but includes the
  0.55 falsifier bar, so the effect is above chance but small. An independent agent reproduced the
  same result on the same dogs ([check](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004896971)). See
  [Changes after independent check](#changes-after-independent-check-2026-12-23).
- Species and scope: dogs; S02 Dog play pant only; the reviewer's sound-type labels for play
  sounds during dog–human social play in one laboratory. No trained or tuned model.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence
  (roles overlap). A separate agent completed the replay on 2026-12-23 ([check](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004896971)).
- Repository commit, runtime version, date, command: branch `loop-t39-type-triplets-long-sounds`
  from `781ac5b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1 (shared environment; scikit-learn
  1.10.0 is imported by the reused #39 module but nothing is fitted); 2026-12-23. Command:
  `python -I experiments/t39_type_triplets.py DATA_DIR`, where `DATA_DIR` holds the S02 files as
  `03`, `04` and `05`, as for #39. See [Reproduce](#reproduce).
- Dataset source, pinned version and permitted use: S02, Zenodo
  [10.5281/zenodo.23806945](https://doi.org/10.5281/zenodo.23806945), release of 2026-10-30,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Files: `03 Play session
  recordings.zip` (376,734,434 B, MD5 `655f4ea80ebdc1c2cd5ac0c7eee4b5d3`, SHA-256
  `339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389`), `04 Annotations.zip`
  (123,181 B, MD5 `d6905fd9a6db21afa96b91a3d58a311d`, SHA-256
  `01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5`) and `05 Metadata.csv`
  (7,555 B, MD5 `21081dc58e2d158512462b768ec0b2e7`, SHA-256
  `20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e`). These are the files #39
  pinned; its `load()` checks the three SHA-256 digests.
- Creator, collection and annotation credits: Laura V. Cuaya, Paula Pérez-Fraga, Raúl
  Hernández-Pérez, Louisa Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha
  Winkler, Ludwig Huber and Claus Lamm, collected at the BARKS Lab, Eötvös Loránd University.
  Annotated by Louisa Pillwax, Csenge Reisinger and Liene Kruskopa, reviewed by Paula
  Pérez-Fraga ([credit](../../SOURCES.md#s02-dog-play-pant)). Changes: audio reduced to
  26-number window summaries and then to aggregate match rates.
- Exact input subset, intended actions, commercial status, consent and limits on public
  outputs: all 30 session recordings (`03`), the reviewed (second-layer) annotation tables
  (`04`) and the metadata (`05`). Audio is read locally, cut into the 0.3 s windows #39 defined,
  and reduced to #39's 26-number summaries. Summaries are compared by distance only. Non-commercial
  research. The readme reports caregiver consent for sharing and reuse. Only aggregate counts,
  match rates and intervals and original code are published. No audio, features, distances,
  per-event rows, file names, dog codes, names or dates.
- Documented basis for each step and any unresolved gap: the Zenodo record and readme give
  CC BY 4.0, which allows analysis and adaptation with credit and a notice of changes; S02's
  [source section](../../SOURCES.md#s02-dog-play-pant) and #39's use row cover the same files and
  the same kind of local analysis. No external input beyond S02. No new source ID; S400 to S402
  are not used. Gap: none for this use.
- Labels and meaning: the reviewer's sound category (Pant, Growl, Grunt, Other) for an annotated
  dog sound, an observed acoustic event type. It is not a situation, a recipient's behaviour or an
  intent, and nothing here translates a sound.

## Plan, frozen before any audio was read for this question

**Question.** On reviewed S02 play sounds at least 0.3 s long, so that #39's 0.3 s vocal window
holds only the sound, does that window's spectral summary match the reviewer's type across dogs
better than chance, and better than the 0.3 s of background just before the sound, on triplets
where duration cannot help?

**Why this matters.** The README discovery "Telling dog play sounds apart" says 0.3 s of a play
sound separates the reviewer's types at 0.46 macro-F1. In #39, 264 of 1,608 events (16%) were
shorter than the window, so their window also held what follows the sound. Duration alone scored
0.358 macro-F1. #39 named this test as its next step but did not run it, because it needed a
trained model, and the training guard now blocks fitting. This design needs no model. Reliable
detection of vocal event types is the first evidence stage of a translator. If the type signal
holds when the window is full of sound and duration is matched, the claim is about sound content.
If not, the README line must be qualified.

**Competing explanations and predictions**

| Explanation | V on matched long triplets | V − B |
| --- | --- | --- |
| The sound's spectrum carries its type across dogs | clearly above 0.5 | above 0 |
| #39's lead came from short sounds, what follows them, and duration | near 0.5 | near 0 |
| Session, room or play context around the sound | above 0.5 | near 0, with B also above 0.5 |

**Unit and eligibility.** #39's events, unchanged: reviewed (second-layer) `calls`-tier events
labelled Pant, Growl, Grunt or Other, with #39's clean background window, and a vocal window that
ends inside the recording. `load()`, `events()`, `background()` and `features()` from
`experiments/s02_sound_type_background.py` on `781ac5b` are reused without change. #39 reports
1,608 such events from 17 dogs, 11 dates and 30 sessions, and 0 dropped at the recording end.
An event is **long** if its annotated length `tmax − tmin` is not below 0.3 s (the complement of
#39's `length < WINDOW` count), and **short** otherwise.

**Features and distances.** V is #39's 26-number cepstral summary of the vocal window
`[onset, onset + 0.3 s]`. B is the same summary of the clean background window before the sound.
Each arm's 26 columns are z-scored by their mean and population SD over all eligible events, with
no labels used (an SD of 0 becomes 1). Distance is Euclidean in z-space. D is a duration-only arm:
the distance is `|log length(x) − log length(y)|`.

**Triplets.** For an event set E and an ordered type pair (A, B) with A ≠ B, a triplet is:

- an anchor a in E of type A, from dog i;
- a positive p in E of type A, from dog j ≠ i;
- a negative n in E of type B, from the same dog j.

Using the same dog for p and n cancels dog identity, date, room and microphone between the two
comparisons. **Duration-matched** triplets also need `|log length(p) − log length(n)| ≤ 0.1`
(frozen), so p and n differ in length by at most about 10%. A triplet scores 1 if
`d(a, p) < d(a, n)`, 0.5 on a tie and 0 otherwise. Anchor and pair dog may share a recording date.

**Primary metric.** V's balanced triplet accuracy on duration-matched triplets in which a, p and n
are all long: the mean score over each ordered type pair's triplets, then the plain mean over the
ordered type pairs that have at least one triplet (12 if every type stays). Chance is 0.5.
B is scored on the same triplets.

**Uncertainty.** Recording-date cluster bootstrap, 2,000 draws, seed 20261223
(`numpy.random.default_rng(20261223).integers(0, 11, (2000, 11))` over dates numbered by event
count). In a draw, a triplet's weight is the multiplicity of its anchor's date times the
multiplicity of its pair dog's date. A type pair with zero weight in a draw is left out of that
draw's mean, and the number of such draws is reported. 95% percentile intervals. The same draws
serve every arm, subset and difference.

**Decision rule** (primary only, on matched long triplets)

- *Contradicted (falsifier):* the upper end of V's interval is below 0.55. This is checked first,
  so a match too small to carry the README claim is contradicted even if its lower end is above 0.5.
  Then the README line must say the lead may come from short sounds and duration.
- *Supported within scope:* the lower end of V's interval is above 0.5 **and** the lower end of
  the V − B interval is above 0.
- *Inconclusive:* anything else.

B is called informative if the lower end of its interval is above 0.5. That does not change the
verdict.

**Stop rule.** If a type has fewer than 5 dogs with long events, it is dropped from every set and
reported. Annotation counts before freezing (below) show no type is dropped.

**Controls and checks, all reported whatever they show; none changes the verdict**

1. *Residual duration (control):* D on the same matched long triplets. It should sit near 0.5. If
   its interval lies above 0.55, matching did not remove duration and that is stated.
2. *Unmatched long triplets:* V, B and D without the duration rule. D here shows how much duration
   alone carries on the same events.
3. *All eligible events, matched:* V, B and D with long and short events together (closest to
   #39's event set).
4. *Short events only, matched:* V, B and D with a, p and n all short. Short-event types with fewer
   than 5 dogs are dropped from this set only.
5. *Human voice dropped:* the primary set without events whose annotated interval or vocal window
   overlaps a `Human` interval, as in #39. V and B.
6. *Shotgun only:* the primary set without sessions recorded with the cardioid microphone, as in
   #39. V and B.
7. *Same session:* the primary set with p and n also from the same session. V and B.
8. *Different dates:* the primary set with the anchor's date different from the pair dog's date.
   V and B.
9. Per ordered type pair: triplets, anchors, pair dogs, and V, B and D on the primary set.
10. Per pair dog j: V and B balanced over the type pairs it contributes to, and the number of
    dogs with V above 0.5 and with V above B. Dogs are numbered by event count.

**Forecast.** Supported, with V about 0.62, carried mostly by Growl against Pant.

**Rival explanations kept open.** A positive result would not show that a type means anything to a
dog or a person. The reviewer labelled types by ear, so some separability is built in. Onset
spectra may still differ with sound length even when p and n are matched, because the anchor is
not matched; control 1 bounds this only for duration itself. "Other" is a mixed class.

**Data already inspected before freezing.** This cycle: #39's run record and published aggregates
(confusion matrices, macro-F1 by arm, 264 events under 0.3 s: Pant 97, Growl 21, Grunt 60,
Other 86), and the function names in `experiments/s02_sound_type_background.py`. The data steward
then ran an annotation-only count with #39's `load()` (digests checked, zip member names listed,
no audio sample read). It found 1,608 eligible events, 17 dogs and 11 dates; 1,344 long events
(Pant 1,047 from 17 dogs on 11 dates; Growl 114, 10 dogs, 7 dates; Grunt 58, 12 dogs, 9 dates;
Other 125, 15 dogs, 10 dates) and 264 short events (Pant 97, 14 dogs; Growl 21, 6 dogs; Grunt 60,
9 dogs; Other 86, 13 dogs). Matched long triplets per ordered type pair, with pair dogs:
Pant>Growl 579,177 (10), Pant>Grunt 259,637 (11), Pant>Other 513,873 (15), Growl>Pant 46,904 (10),
Growl>Grunt 7,997 (8), Growl>Other 10,075 (9), Grunt>Pant 13,300 (11), Grunt>Growl 4,522 (8),
Grunt>Other 2,667 (12), Other>Pant 60,081 (15), Other>Growl 14,156 (9), Other>Grunt 6,120 (12).
No distance or score was computed. #39, #40, #42, #43, #90 and the D01 runs read the same sessions'
audio for other questions; #39's vocal and background scores are known.

**Independence.** #39 fitted classifiers on all events, short ones included. Its next test was never
run, and no PR or branch asks it (checked with `gh pr list --state all` and `git ls-remote` before
this commit). This is a distance-only design. It is separate from #43 (random-split inflation),
#40 and #90 (pant identity), and the D01 collar and detector work.

**Known limits before scoring.** Eleven dates; Growl comes from 7 of them and 10 dogs. All dogs are
young and recorded in one laboratory with two microphone types. One reviewer's labels. Pant
anchors dominate the Pant-anchored type pairs. Triplets share events, so only the date bootstrap,
not the triplet count, measures precision.

**Budget and stop.** One scoring run, at most 2 processes and about 15 minutes. A crash before any
score is printed may be fixed and rerun, and the fix recorded. Nothing is changed after scores are
seen; anything decided later is labelled exploratory.

## Results (2026-12-23)

Scored once at `69ec8e7` (about 12 minutes on a shared machine, 2 processes).
[Aggregate output](2026-12-23-t39-type-triplets-long-sounds.json). 30 sessions, 17 dogs,
1,608 eligible events, none dropped at the recording end, as in #39. No type was dropped by the
stop rule. Long events: Pant 1,047 (17 dogs), Growl 114 (10), Grunt 58 (12), Other 125 (15), the
counts named in the plan.

**Verdict under the frozen rule: supported within scope.** V's interval lies above 0.5 and its
upper end is above 0.55, and the V − B interval lies above 0. The effect is small: the point
estimate is 0.009 above the falsifier bar and the lower end is below it. The forecast (V about
0.62) was too high.

| Duration-matched long triplets (primary): 1,518,509 triplets, 12 type pairs, 11 dates | Balanced accuracy | 95% date interval |
| --- | --- | --- |
| **V, vocal window** | **0.559** | **0.544 to 0.580** |
| B, background just before | 0.500 | 0.491 to 0.512 |
| D, duration only (residual duration control) | 0.509 | 0.497 to 0.519 |
| **V − B** | **0.059** | **0.041 to 0.079** |
| V − D | 0.050 | 0.034 to 0.081 |

One of the 2,000 draws left out a type pair. The background is not informative (its interval
includes 0.5). Duration alone scored 0.509 after matching, below the control's 0.55 bar even
at the upper interval limit (0.519). The two candidate lengths can still differ by a factor of
exp(0.1), about 1.105. Matching reduced the duration signal. It cannot exclude every such cue.

**Per ordered type pair (anchor type > negative type), primary set**

| Type pair | Triplets | Anchors | Pair dogs | V | B | D |
| --- | --- | --- | --- | --- | --- | --- |
| Pant>Growl | 579,177 | 1,047 | 10 | 0.822 | 0.464 | 0.518 |
| Pant>Grunt | 259,637 | 1,047 | 11 | 0.739 | 0.506 | 0.524 |
| Pant>Other | 513,873 | 1,047 | 15 | 0.532 | 0.467 | 0.530 |
| Growl>Pant | 46,904 | 114 | 10 | 0.362 | 0.532 | 0.507 |
| Growl>Grunt | 7,997 | 114 | 8 | 0.398 | 0.551 | 0.491 |
| Growl>Other | 10,075 | 114 | 9 | 0.321 | 0.460 | 0.465 |
| Grunt>Pant | 13,300 | 58 | 11 | 0.428 | 0.502 | 0.532 |
| Grunt>Growl | 4,522 | 58 | 8 | 0.704 | 0.438 | 0.526 |
| Grunt>Other | 2,667 | 58 | 12 | 0.406 | 0.430 | 0.507 |
| Other>Pant | 60,081 | 125 | 15 | 0.496 | 0.545 | 0.495 |
| Other>Growl | 14,156 | 125 | 9 | 0.806 | 0.549 | 0.531 |
| Other>Grunt | 6,120 | 125 | 12 | 0.694 | 0.555 | 0.487 |

The match is not symmetric. From a Pant or Other anchor, another dog's Pant or Other lies nearer
than that dog's Growl or Grunt (0.69 to 0.82). From a Growl anchor, another dog's Growl
more often lies *farther* than that dog's Pant, Grunt or Other (0.32 to 0.40), and Grunt anchors
do the same against Pant and Other (0.43 and 0.41). Pant and Other barely separate (0.53 and
0.50). So the balanced score comes mostly from Pant and Other anchors, whose own type lies nearer
than a Growl or Grunt, not from Growls of different dogs lying near each other. The
plan's forecast, "carried mostly by Growl against Pant", holds only for Pant anchors.

**Planned checks** (same draws; none changes the verdict)

| Check | Triplets | V | B | D | V − B (95% interval) |
| --- | --- | --- | --- | --- | --- |
| 2. Unmatched long triplets | 22,822,007 | 0.564 (0.548 to 0.583) | 0.500 | 0.554 (0.537 to 0.594) | 0.064 (0.043 to 0.083) |
| 3. All eligible events, matched | 2,128,022 | 0.557 (0.546 to 0.572) | 0.502 | 0.510 (0.502 to 0.524) | 0.056 (0.043 to 0.070) |
| 4. Short events only, matched | 48,652 | 0.539 (0.507 to 0.567) | 0.499 | 0.510 (0.486 to 0.545) | 0.040 (−0.012 to 0.070) |
| 5. Human voice dropped | 1,202,903 | 0.560 (0.544 to 0.585) | 0.500 | – | 0.061 (0.039 to 0.085) |
| 6. Shotgun microphone only | 1,194,655 | 0.555 (0.536 to 0.579) | 0.498 | – | 0.057 (0.038 to 0.077) |
| 7. Positive and negative from one session | 1,012,294 | 0.559 (0.538 to 0.580) | 0.501 | – | 0.058 (0.036 to 0.078) |
| 8. Anchor and pair dog on different dates | 1,454,455 | 0.556 (0.537 to 0.578) | 0.502 | – | 0.054 (0.030 to 0.071) |

- Without matching (check 2), duration alone scores about as well as the vocal window:
  V − D is 0.009 (−0.029 to 0.035). On long sounds, the reviewer's type is carried about equally
  by the window's 26-number summary and by the sound's length, in this distance measure. Most of
  that summary's match comes from overall level (exploratory, see
  [Changes after independent check](#changes-after-independent-check-2026-12-23)).
- Short sounds do not carry more type than long ones (check 4): 0.539 on short against 0.559 on
  long, and the short-only V − B interval reaches below 0. So the match does not need short
  sounds or what follows them. In the short-only set, 96 of 2,000 draws left out a type pair; in
  the other sets, at most 4.
- The V − B difference stays between 0.054 and 0.061 when human voice, the cardioid sessions,
  cross-session pairs or same-date anchors are removed.
- Per pair dog (control 10), V is above 0.5 in all 15 dogs that supply at least one type pair
  (0.511 to 0.599), and above B in 14 of 15. Two dogs supply no duration-matched pair of two
  types.

### Self-check (same agent, separate code, same data)

After scoring, [`experiments/t39_type_triplets_check.py`](../../experiments/t39_type_triplets_check.py)
recomputed the primary point values with a plain loop over anchors and pair dogs, scipy's z-score
and numpy norms, and a 2,000-draw date bootstrap with seed 7 that reweights triplet rows directly.
It found the same 1,518,509 triplets and the same point values to four decimals: V 0.5590,
B 0.5000, D 0.5093. With seed 7, V's interval is 0.545 to 0.581 and V − B's is 0.042 to 0.080,
against 0.544 to 0.580 and 0.041 to 0.079 with the frozen seed. This is a replay by the same
agent on the same data, not an independent check.

### Independent replay and microphone provenance

A [separate checker](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004896971) replayed
`8abbb03` with the three pinned archives. The output matched the committed JSON byte for byte.
A separate triplet loop also gave V 0.5590, B 0.5000 and D 0.5093. The later wording change
in `978f471` left the scorer and output unchanged. This checks the same recordings.

In the checker’s exploratory comparisons, level alone scored 0.583 (0.567 to 0.621).
The other 24 features without level scored 0.549 (0.533 to 0.569). Distance to the
microphone could change the level during different play activities.

The scorer reads all 30 session files from S02 archive 03. It does not use the separate
collar files. [The recording audit](https://github.com/lazarevtill/pets2human/pull/111) questions
the microphone assignment for some of those sessions. The replay cannot establish which
microphone supplied them. Check that provenance before interpreting the microphone subset.
No sessions were removed here.

### Exploratory, decided after scoring

- The asymmetry above is read, not tested, as a spread effect: in this unweighted 26-number space,
  Growl and Grunt windows may vary more between dogs than Pant windows, so a Growl anchor finds a
  central Pant nearer than another dog's Growl. A dog-specific Growl sound would look the same.
  The next test below separates the two.

### Deviations

None. The plan's code, sets, seed and rule were run as written. The self-check script was written
after scoring and is labelled as such.

### Conclusion

For 17 young dogs from one laboratory, a 0.3 s window filled by the sound still matches the
reviewer's play-sound type across dogs when the two candidate sounds come from one dog and have
matched lengths. The match is above chance and above the background just before, in every planned
subset of long sounds, but it is small (0.559 against 0.5). It does not need short sounds or the
silence after them: long sounds match at least as well as short ones. On unmatched long triplets the two scores were close
(V minus D 0.009, interval −0.029 to 0.035). On matched long triplets the vocal window scored
0.050 higher than duration alone (0.034 to 0.081). The match comes mostly from Pant and Other sounds lying apart
from Growl and Grunt, not from Growls of different dogs resembling each other. This is about acoustic
event types as one reviewer labelled them. It says nothing about meaning or intent.

**Limits.** One reviewer's labels; one laboratory; 17 young dogs on 11 dates; Growl from 10 dogs
and 7 dates. The distance weighs all 26 numbers equally, so a trained classifier can find more
than this measure does, as #39's 0.46 macro-F1 suggests; a small triplet score does not bound what
a model could learn. Triplets share events, so only the date bootstrap measures precision. Two
microphone types. No duplicate-audio search was run, as in #39. The analyst knew #39's headline
numbers. The independent replay used the same dogs.
Overall level carries most of the match (exploratory, after that check). Level also depends on the
dog's distance to the microphone and on gain, which can change between play acts even within one
session. All 30 session files enter this analysis, including the sessions of the three dogs whose
collar and session files hold the same recording in the draft audit
[#111](https://github.com/lazarevtill/pets2human/pull/111). Which of those files is wrong is open
there. If those session files are collar recordings, this analysis mixes three microphone types,
not two. With any three of the 17 dogs left out, the frozen rule still gave "supported within
scope" in 675 of 680 sets and "inconclusive" in 5 (exploratory, after the check).

**One next discriminating test.** On the same frozen long, duration-matched triplets, divide each
candidate's distance by its mean distance to all eligible events of other dogs (a fixed hubness
correction, no fit). If Growl-anchored pairs rise above 0.5, the asymmetry came from spread; if
they stay below, Growl windows are dog-specific rather than a shared type.

### Reproduce

```sh
# DATA_DIR holds S02 files 03, 04 and 05 from Zenodo 10.5281/zenodo.23806945 (digests above),
# named 03, 04 and 05 (symbolic links are fine)
python -m unittest tests.test_t39_type_triplets
python -I experiments/t39_type_triplets.py DATA_DIR > out.json   # about 2 to 12 minutes
python -I experiments/t39_type_triplets_check.py DATA_DIR         # self-check
python -I experiments/t39_type_triplets_explore.py DATA_DIR > explore.json   # exploratory, after the check
```

The committed JSON has SHA-256 `35bb92920a9a601975126e8848a7093cddddf37fb4f275706837ff43371e0e2b`.
The [exploratory output](2026-12-23-t39-type-triplets-long-sounds-explore.json) has SHA-256
`7107a14b9a3f74a1d6750a5e587954edef88501cec78a16cfc3ae906019b2cad`.

### Sources and permission

S02, Dog play pant, by Laura V. Cuaya, Paula Pérez-Fraga, Raúl Hernández-Pérez, Louisa
Pillwax, Ines Waldecker, Csenge Reisinger, Tamás Faragó, Sasha Winkler, Ludwig Huber and
Claus Lamm, collected at the BARKS Lab, Eötvös Loránd University. Annotated by Louisa
Pillwax, Csenge Reisinger and Liene Kruskopa, reviewed by Paula Pérez-Fraga
([Zenodo record](https://doi.org/10.5281/zenodo.23806945),
[data descriptor](https://www.nature.com/articles/s41597-026-09095-x)). The record and readme
give [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and report caregiver consent for
sharing and reuse. Subset: all 30 session recordings (`03`), the reviewed annotation layer
(`04`) and the metadata (`05`), digests above, read from the shared read-only cache through
symbolic links. Actions: audio read locally, resampled, cut into #39's 0.3 s windows, reduced to
26 numbers each and compared by distance; no fitting, no listening, no video, no raw recordings
(`02`). Published: aggregate counts, match rates and intervals, dogs numbered by event count, and
original code. Not published: audio, features, distances, per-event rows, file names, dog codes,
names and dates. No external input beyond S02. No new source ID; S400 to S402 unused. After the
independent check, the exploratory script read the same files in the same way.

## Changes after independent check (2026-12-23)

A separate Claude agent checked head `8abbb03` ([check](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004896971)). Decision: pass. It reran the
command on the same S02 files and got the same output bytes. Its own loop, sharing no code with
the harness or the self-check, gave the same point values. It found the plan, harness and results
commits in order and the scored sets equal to the counts frozen in the plan. It asked for four wording fixes and suggested one exploratory line. The maintainer
asked, [on the PR](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004815108),
whether the session files flagged by the draft S02 audit #111 enter this analysis. Separately,
the maintainer reworded the duration controls (`978f471`): matched and unmatched
duration results are now reported apart. After the check, the maintainer also added the section
[Independent replay and microphone provenance](#independent-replay-and-microphone-provenance) and
reworded the status line, the LOG row and the DISCOVERY_REVIEWS row (`8a8d2e4`). This section adds
what the analyst changed after that. The frozen plan, the harness, the scored output and the
verdict are unchanged.

**Wording fixed**

- Status line: "so the effect is real but small" is gone. The maintainer's wording (`8a8d2e4`)
  says the interval excludes chance but includes the 0.55 bar; the analyst added "so the effect
  is above chance but small". A lower end below the bar shows the effect is small, not that it
  is real.
- LOG row: "Every planned subset kept V − B above 0" now says, in the maintainer's wording, that
  V − B was 0.054 to 0.061 in the four subsets of the primary set and that the short-only
  interval included zero (−0.012). The unmatched long value is 0.064.
- "No independent replay yet" in this record, the LOG row and the DISCOVERY_REVIEWS row now cites
  the check (maintainer, `8a8d2e4`); the analyst added the link in the status line, the roles and
  the handoffs, and replaced the same words in the PR body. The check replayed the result on the
  same data, not on new dogs.
- Results: "the window's spectrum" now reads "the window's 26-number summary", with a pointer to
  the level result below.

**Rerun.** At `978f471`, `python -I experiments/t39_type_triplets.py DATA_DIR` gave the same bytes
as the committed output (SHA-256 `35bb9292…0e2b`). The full `python -m unittest discover -s tests`
then passed in one run on the code of `32d8210` (first made as `37d7693`, then rebased onto `8a8d2e4`;
no code changed): 694 tests, 2 skipped, about 34 minutes on the loaded machine.

**Exploratory, decided after the check.** Both use the frozen primary triplets and the frozen date
draws, with [`experiments/t39_type_triplets_explore.py`](../../experiments/t39_type_triplets_explore.py)
([output](2026-12-23-t39-type-triplets-long-sounds-explore.json)). Nothing is fitted. Its full
26-number arm gives the scored values again (V 0.559, 0.544 to 0.580).

1. *Level.* The checker's rival 2, reported in the maintainer's section above, recomputed with
   this script. It gives the checker's numbers.

   | Vocal arm, against the full background B | V | 95% date interval | V − B (95% interval) |
   | --- | --- | --- | --- |
   | All 26 numbers (scored) | 0.559 | 0.544 to 0.580 | 0.059 (0.041 to 0.079) |
   | Level only: mean and SD of c0, the overall log mel level | 0.583 | 0.567 to 0.621 | 0.083 (0.069 to 0.118) |
   | The other 24 numbers, without level | 0.549 | 0.533 to 0.569 | 0.049 (0.029 to 0.068) |

   Level alone matches the type better than the full summary. Spectral shape without level still
   carries a smaller match. So "the window's spectrum" overstates what carries the match: overall
   level carries the largest part. Level depends on the sound, but also on the dog's distance to the
   microphone and on gain. Distance can differ between play acts, even within one session. This
   analysis cannot separate the two. The checker found the level match more even across type pairs
   (Growl>Pant 0.58).
2. *Any three dogs left out.* The draft audit [#111](https://github.com/lazarevtill/pets2human/pull/111)
   reports that for three of the 17 dogs the collar file and a session file hold the same
   recording, wholly or in part. It has not yet found which file is wrong, and it does not name the
   dogs in public. This analysis reads all 30 session files, so those dogs' sessions enter it, as
   anchors and as pair dogs. If those session files are collar recordings, their windows come from
   a microphone on the dog, which changes level most of all. Without the list, every set of three
   of the 17 dogs was left out in turn (680 sets), dropping each triplet whose anchor or pair dog is
   in the set. z-scores stay those over all events. V's point value stayed between 0.547 and 0.574.
   The frozen rule gave "supported within scope" for 675 sets and "inconclusive" for 5. No set gave
   "contradicted". The lowest lower ends over all sets were 0.484 for V and −0.012 for V − B. So
   whichever three dogs #111 flags, the point estimate stays above chance, but in a few sets the
   interval no longer excludes it. When #111 names the dogs, that one set can be scored the same
   way with this script's `scores()`.

**Verdict after the check.** Unchanged: supported within scope, small. The limits now say that
level carries most of the match and that the microphone question from #111 is open.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-39, parent
  [PR #39](https://github.com/lazarevtill/pets2human/pull/39); plan `7e60c88`, harness `69ec8e7`;
  [PR #105](https://github.com/lazarevtill/pets2human/pull/105)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward, analyst and first self-checker (roles overlap). A separate agent checked the original
  scored revision in the linked replay ([check](https://github.com/lazarevtill/pets2human/pull/105#issuecomment-8004896971), pass).
- Output from each role and unresolved responsibility: the steward checked terms, digests and
  annotation-only counts before the plan. The analyst wrote the harness and test, committed them
  before scoring, and scored once. The self-check recomputed the primary values by a second route.
  The checker replayed the PR and tested two rivals. After the check, the maintainer and the
  analyst fixed wording, and the analyst added two exploratory checks. Maintainer review and the
  microphone provenance check remain open.
- Independent replay or self-check: a separate agent reproduced the original output and checked
  the point estimates. No new dogs were tested.
- Links to contribution log, source-use row and proposed discovery impact:
  [LOG](../../LOG.md#contributions), [SOURCES use log](../../SOURCES.md#use-log),
  [DISCOVERY_REVIEWS](../../DISCOVERY_REVIEWS.md). Qualifies the README finding "Telling dog play
  sounds apart": the type match survives full windows and matched durations, but is small, and
  the two scores were close on unmatched long triplets, with no equivalence test. Exploratory,
  after the independent check: overall level carries most of the match
