# Run: D01 · do the collar and room files of S02 hold different recordings, and does #81 stand without those that do not?

- Status: proposed. Plan frozen by this commit; the recomputation has not been read
- Species and scope: dogs; S02 only; a file check and a recomputation of two merged runs. No new claim about animals
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner. Claude Code (Opus 5.6) wrote this plan and is data
  steward and analyst. A separate Claude agent will check. The first hint came from the blind checker of
  [PR #104](https://github.com/lazarevtill/pets2human/pull/104)
- Repository: branch from `781ac5b`, 2026-12-23. Python 3.13, NumPy, SciPy, SoundFile
- Dataset source, pinned version and permitted use: S02, Cuaya et al., [Zenodo 23806945](https://doi.org/10.5281/zenodo.23806945),
  release of 2026-10-30, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local analysis with credit; only totals are published

## Question

[#41](2026-12-22-d01-collar-mic-pants.md) and [#81](2026-12-23-d01-collar-fresh-dogs.md) compared a room microphone with a
clip-on microphone on the dog's collar, on the same moments. The release calls the collar files `M1` and says that the session files come
from a shotgun or a ceiling cardioid microphone. **Are the two files really two recordings in all 30 sessions? If not, does #81's
verdict, "contradicted", hold for the dogs where they are?**

**Why it matters.** Where both files hold one recording, the difference between microphones is zero by construction. Such dogs pull
#81's average toward zero, which is the direction of its verdict.

## Data already inspected

- **The file check has been run once**, with the rule below, and its result is known: three sessions of two dogs are the same sound
  in 96% or more of their pieces, a fourth session of a third dog in 59%, from about four minutes in to the end, and a fifth
  session of that third dog in 7%. No other session had one such piece. The rule was chosen before that scan and was not changed.
- Published numbers of #41 and #81, including #81's reserved-only and all-dog versions.
- #104's checker reported, for a different detector, that its result changes when two of these dogs are left out.
- **Not seen:** #81's score for any single dog, and any recomputed #81 number. One published clue exists: #81 names one explored dog
  with a difference of −0.169.

## Rules

1. **Same recording.** Align each session to the collar file with #81's onset method. Average the session's channels, take the first
   collar channel, and high-pass both at 300 Hz. Cut the overlap into 2 s pieces. A piece is *the same recording* if the largest
   absolute correlation within ±10 ms is above 0.99. Two microphones some metres apart cannot agree that closely above 300 Hz: gain
   may differ, but echoes and distance would not match.
2. **Affected session:** at least half of its pieces are the same recording. **A dog is left out if any of its sessions is
   affected.** This gives three dogs.
3. **Recomputation.** #81's own scorer, unchanged, on the remaining dogs of each cohort. Same dates, same bootstrap (10,000 draws,
   `default_rng(20261221)`), same tables.

| #81's table on the remaining fresh dogs | Reading |
| --- | --- |
| Upper bound still below 0.10 | #81's verdict **holds** without the affected dogs |
| Upper bound at or above 0.10, or lower bound above 0 with mean ≥ 0.10 | #81's verdict **does not hold**; the corrected reading is what the table gives |
| Fewer than 6 dogs or 4 dates | not answerable |

   Also recomputed, as descriptions: the local contrast (d), the reserved-only and all-dog versions, and the primary with only the two
   fully identical dogs left out.
4. **#41.** Count how many of its three scored dogs are affected. Its verdict was already "inconclusive".
5. **Which file is wrong?** For the three dogs, fetch the raw file of the microphone that the session name states, and run rule 1 between
   it and the session, and between it and the collar file.
   - Session matches the raw room file and the collar file matches both: the release's collar file holds the room recording.
   - Session matches the collar file but not the raw room file: the session was cut from the collar recording, and "room" results for that dog
     are collar results. Other S02 runs would then need a note.
   - Anything else is reported as found.

**Forecast.** #81's average difference grows by a few thousandths and its interval widens. The reserved-only version already reached 0.112. I expect
"does not hold" to be about as likely as "holds".

## Limits known in advance

- Leaving dogs out after the fact makes the recomputed number exploratory. The rule uses only the sound files, no labels and no scores.
- A collar file can be a different recording and still be a poor collar recording. This check cannot see that.
- Rule 2 keeps a dog with a session that is 7% identical only if none of its sessions reaches half. Here that dog is out anyway.

## Seed, budget, stop rule

One recomputation, no fitting. About 160 MB of downloads. Collar and raw files stay outside Git and are deleted after the check.

## Handoffs and track record

- Track D01, parents [#41](https://github.com/lazarevtill/pets2human/pull/41) and [#81](https://github.com/lazarevtill/pets2human/pull/81). Plan
  commit: the first commit of this branch
- Log, source and discovery rows: added with the results
