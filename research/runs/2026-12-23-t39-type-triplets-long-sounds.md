# Run: do dog play-sound types still match across dogs when the sound fills the whole 0.3 s window and durations are matched?

- Status: **proposed**. Plan frozen in this commit, before any S02 audio was read for this
  question. Score once.
- Species and scope: dogs; S02 Dog play pant only; the reviewer's sound-type labels for play
  sounds during dog–human social play in one laboratory. No trained or tuned model.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code
  (Opus 5.5) acts as track owner, data steward, analyst and first self-checker, in sequence
  (roles overlap). An independent checker agent replays the PR afterwards.
- Repository commit, runtime version, date, command: branch `loop-t39-type-triplets-long-sounds`
  from `781ac5b`; Python 3.13.13, numpy 2.4.6, scipy 1.17.1 (shared environment; scikit-learn
  1.10.0 is imported by the reused #39 module but nothing is fitted); 2026-12-23. Command:
  `python -I experiments/t39_type_triplets.py DATA_DIR`, where `DATA_DIR` holds the S02 files as
  `03`, `04` and `05`, as for #39.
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-39, parent
  [PR #39](https://github.com/lazarevtill/pets2human/pull/39); plan commit is this commit
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for @lazarevtill as
  owner, data steward, analyst and first self-checker (roles overlap). Independent checker: a
  separate agent, after the PR is complete
- Output from each role and unresolved responsibility: steward checked terms, digests and
  annotation counts before this plan. Analysis, self-check and records follow
- Independent replay or self-check: pending
- Links to contribution log, source-use row and proposed discovery impact: added with the results
