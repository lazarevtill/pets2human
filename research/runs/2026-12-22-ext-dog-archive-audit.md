# Run: can sound archives and citizen-science platforms carry a waiting dog test?

- Status: **supported within scope** (the forecast "none qualifies" holds). No subset of 804 dog sound records meets every need of any test. Plan frozen at `6e565d6` before any record content was read. Counts corrected on 2026-12-22 after the independent check; the verdict is unchanged (see [Changes after independent check](#changes-after-independent-check--2026-12-22)).
- Species and scope: domestic dogs; public record metadata only. No recording is fetched, played, decoded or scored.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) as track owner, data steward, analyst and first checker
- Repository commit, runtime version, date, command: branch `ext-dog-archive-audit` from `49cad9a`; Python 3.13.13, standard library only; 2026-12-22. Commands under [Reproduction](#reproduction).
- Dataset source, pinned version and permitted use: public metadata APIs, read once on 2026-12-22 (see "Inputs"). Each record keeps its own licence.
- Creator, collection and annotation credits, source and terms links: recorders on each platform; Museum für Naturkunde Berlin (S62); GBIF; iNaturalist; Wikimedia Commons. Credited in SOURCES.md with the result.
- Exact input subset, intended actions, commercial status, consent and limits on public outputs: dog records with sound and their text, read to count recorders, licences, situations and breeds. Non-commercial. Only counts and original code are published. No record IDs, recorder names, logins, places or descriptions.

## Question

T-19 ([PR #19](https://github.com/lazarevtill/pets2human/pull/19)) searched papers, registries and Hugging Face, but not sound
archives or citizen-science platforms. **Does any archive or platform subset meet T-19's frozen needs for a waiting dog
test (S1 to S4 plus G1, G2, G3 or G4), a dog H1 floor, or T-6's size-matched breed rule, with clear per-file terms?**

**Forecast and claim under test:** none qualifies, and the Berlin archive stays undecided on terms.
**Falsifier:** one subset that meets every need of any one of G1 to G4, the H1 floor or the size-matched breed rule refutes
"none found". A subset with an unknown need does not refute it; it is listed with the exact gap. Unknown never counts as met.

## Inputs, fixed before reading any record

| Platform | Query | Planner's total on 2026-12-22 |
| --- | --- | --- |
| Berlin Animal Sound Archive via GBIF | `api.gbif.org/v1/occurrence/search?datasetKey=b7ec1bf8-819b-11e2-bad2-00145eb45e9a&taxonKey=6164210` | 688 records, 93 with sound |
| Berlin archive's own pages | `suche.tierstimmenarchiv.de` record pages or export for the same dog records; terms only | not read |
| GBIF, all datasets | `api.gbif.org/v1/occurrence/search?taxonKey=6164210&mediaType=Sound` | 259 records |
| iNaturalist | `api.inaturalist.org/v1/observations?taxon_id=47144&sounds=true&without_taxon_id=924041&created_d2=2026-12-22` | 615 observations |
| Wikimedia Commons | File search, namespace 6, each of: `filetype:audio dog`, `filetype:audio dogs`, `filetype:audio barking`, `filetype:audio bark`, `filetype:audio puppy`, `filetype:audio howling`, `filetype:audio "Canis familiaris"`, `filetype:audio "Canis lupus familiaris"`, `filetype:audio Hund`, `filetype:audio perro`, `filetype:audio chien` | not read |

Requests run at about one per second, from original code that never follows a redirect. The raw replies stay in
private scratch. Their SHA-256 and record counts go in the result.

**First look and duplicates.** Keep a record only if it has a sound file and names a domestic dog as the sound source.
On GBIF and iNaturalist the taxon decides. Dingo (iNaturalist 924041) and any GBIF name with *dingo* or *hallstromi*
are dropped, with a count. On Commons the owner reads each title and description once and keeps only files whose text
says a domestic dog makes the sound (not the London district of Barking, tree bark or hot dogs). GBIF records from
the iNaturalist research-grade dataset are merged into their iNaturalist observation by catalogue number. A Commons file
whose text names another platform as its source is listed under that source if it is in this audit.

**Subsets.** Five: the Berlin archive, other GBIF datasets, iNaturalist, Commons, and the union of all four after
duplicates are merged. Each is judged under both licence readings of
[T-19 amendment 1](../../experiments/source_audit/plan-amendment-1.md).

## Needs

T-19's needs are used as frozen in [its plan](../../experiments/source_audit/plan-dogs.md). Here they are read for one record:

| Need | Met for a record only if |
| --- | --- |
| S1 terms, strict | The sound file has its own licence that allows research analysis: CC0, public domain mark, or any CC BY licence including NC, SA and ND. ND counts for local analysis only. No licence, "all rights reserved", or two different licences stated for the same file (for example GBIF against the archive's own page) is not met or unknown |
| S1 terms, licence basis | As strict. A conflict between two statements by the same publisher stays unknown in both readings, as asked: the Berlin conflict (T-18, S62) is recorded, not resolved |
| S2 data | A public sound file URL is listed for the record |
| S3 groups | A recorder (account or named recordist) and a recording date are given. Recorder stands in for household; the dog itself is told apart only if the text names it |
| S4 welfare | The recording already exists and the text has no sign of distress (list below). Flagged records are counted and never used |

**Tests.**

| Test | A subset could carry it only if |
| --- | --- |
| G1 pant detectors | 12 or more recorders with play records, continuous session audio, and start and end of each pant bout reviewed by a second person, plus human sounds labelled. These platforms hold no time-aligned event annotations, so G1 is met only if a record's text says such annotations exist and are available |
| G2 breed or size | Not from DogSpeak or its source videos; two breeds of similar size with 10 or more dogs each. Dogs per breed are counted as distinct recorders whose eligible records name that breed and no other |
| G3 dog answers a human voice | About 48 dogs with start and end of dog and human sounds and who spoke. Met only if time-aligned annotations exist, as for G1 |
| G4 listener's next action | Caller and listener told apart, the listener's behaviour before and after the call described separately from the sound, and several different recordings per call type. Free text that a dog "answered" is not coded behaviour before and after. Records whose text mentions a reply or reaction are read in full and counted |
| H1 floor | Two or more situations, each with 10 or more distinct recorders whose eligible records state that situation. Basis: [H1](../../docs/protocol.md) needs unseen animals and households; 10 per class mirrors the G2 floor and T-18's floors. It is a floor, not a power claim |
| Size-matched breed rule (T-6) | As G2. Two breeds are size-matched if their breed-standard adult weight ranges overlap, as husky and pitbull in [PR #57](https://github.com/lazarevtill/pets2human/pull/57). Standards are looked up only for breeds that reach 10 dogs |

An **eligible record** meets S1 (in the reading being judged), S2, S3 and S4. Situation, breed and reply are read only from
the recorder's own text: title, description, tags, observation fields, remarks and behaviour fields. A situation means
what was happening, as the recorder states it. A call type alone ("howling", "barking") is a vocal event, not a
situation. Nothing is inferred from the sound, and no intent or meaning is coded.

## Codebook, applied by code to every kept record

Matching is case-insensitive, on whole words or phrases; an entry ending in `*` matches any word that starts with it. A record that matches two or more situations is "ambiguous" and counts
toward none; it is reported separately. The keyword lists below are frozen.

| Code | Keywords (English, German, Spanish, French, Portuguese, Italian, Dutch) |
| --- | --- |
| alone | alone, left home, home alone, separation, owner left, owner away, crate, crated, locked in, locked up, allein, solo en casa, solo, sola, seul, seule, sozinho, sozinha, da solo, alleen |
| kennel or shelter | kennel, shelter, pound, rescue centre, rescue center, boarding, tierheim, zwinger, perrera, refugio, chenil, refuge, canil, canile, asiel |
| sound trigger | siren, ambulance, fire truck, fire engine, police car, music, piano, singing, harmonica, bell, bells, train, horn, sirene, sirena, musik, música, musique, campana, glocke |
| stranger or passer-by | stranger, strangers, visitor, doorbell, door bell, knock, mailman, postman, delivery, passer, passing, passersby, jogger, cyclist, intruder, at me, at us, at the observer, fremde, besucher, klingel, postbote, extraño, desconocido, cartero, visiteur, inconnu, facteur, estranho, carteiro |
| other dog | another dog, other dog, other dogs, dog park, each other, anderen hund, andere hunde, otro perro, otros perros, autre chien, autres chiens, outro cão, outro cachorro, altro cane, andere hond |
| other animal | cat, cats, squirrel, squirrels, bird, birds, deer, fox, coyote, coyotes, wolf, wolves, jackal, bear, raccoon, possum, opossum, cow, cows, horse, horses, sheep, goat, monkey, monkeys, wildlife, katze, fuchs, reh, gato, zorro, ciervo, chat, renard, gatto, volpe, kat, vos |
| play | play, playing, plays, toy, ball, fetch, tug, spiel, spielen, jugando, juego, joue, jouer, brincando, gioca |
| food | food, feeding, fed, dinner, breakfast, treat, treats, eating, bone, begging, futter, fressen, comida, nourriture, ração, cibo |
| greeting | greeting, greets, welcome, came home, comes home, owner returns, owner returned, begrüß*, saludo, saluda, accueil |
| working | hunting, hunt, hound pack, herding, sled, sledge, mushing, guard dog, guarding, police dog, livestock guardian, jagd, jagdhund, caza, chasse, caça, caccia |

**Distress flag (S4 not met).** pain, injur*, hurt, wound*, bleed*, fight, fighting, attack, attacked, bite, bitten, kill,
killed, dead, dying, sick, ill, vet, veterinary, surgery, beaten, beating, abuse, abused, trap, trapped, hit by, run over,
scream, screaming, yelp, yelping, fireworks, firework, thunder, storm, fear, scared, frightened, terrified, panic,
experiment*, Schmerz*, verletz*, Kampf*, beißen, Versuch*, Tierversuch*, Feuerwerk*, Gewitter, Angst, dolor, herido, pelea,
miedo, petardos, douleur, blessé, peur, dor, ferido, medo. Records from experiments that restrained or provoked an
animal are flagged as well.

**Reply mention (G4 reading).** answer, answered, answering, reply, replied, respond, responded, responding, response,
react, reacted, reaction, antwort*, reagier*, responde, respondió, répond, réagit.

**Breeds.** A breed counts only when named in full: chihuahua, German shepherd (Schäferhund, pastor alemán, berger
allemand), husky, malamute, labrador, golden retriever, beagle, basset, bloodhound, coonhound, foxhound, pit bull,
pitbull, staffordshire, rottweiler, doberman, boxer, bulldog, French bulldog, pug, poodle, dachshund (Dackel, teckel),
Jack Russell, Yorkshire, yorkie, maltese, shih tzu, pomeranian, corgi, border collie, Australian shepherd, shiba, akita,
samoyed, Great Dane, mastiff, Saint Bernard, Bernese, Newfoundland, greyhound, galgo, whippet, basenji, schnauzer,
cocker, pointer, weimaraner, vizsla, dalmatian, chow chow, sheltie, Shetland, cattle dog, heeler, malinois, kelpie,
podenco, kangal, Anatolian, Great Pyrenees, havanese, bichon, lhasa, papillon, cavalier, Boston terrier, bull terrier,
westie, airedale, labradoodle, goldendoodle, cockapoo, laika. Generic words (hound, terrier, spaniel, retriever,
shepherd, mix, mutt) do not name a breed. A record naming two breeds counts toward none.

## Check

- **Blind re-mark.** `random.Random(20261222)` draws 20% of the kept records that carry any recorder text, at least 20,
  from a list sorted by platform and hashed record key. The owner reads the text of each drawn record, without the code's
  marks, and records situation, breed, distress and reply. Only then are the two compared. This is a self-check by a
  second method (reading against keyword rules), not an independent person. The script prints the same draw for the
  independent checker.
- **Reported agreement:** per field, the share of drawn records where rule and reading agree, and Cohen's kappa for
  situation. Each disagreement is counted by direction.
- **Decision rule, fixed now and symmetric.** A subset whose rule count reaches a floor is read in full; it is marked
  "could" only if the reading confirms the floor. If the blind sample shows the rules missing situations or breeds (recall
  below 0.9), every text-bearing eligible record of any subset whose rule count is at least half a floor is read in full,
  and that reading decides the subset. Every read count is reported beside the rule count.
- **Robustness.** Verdicts are recomputed (a) counting ambiguous records toward each situation they match, and (b) with
  distress-flagged records included. Both are reported, neither changes a verdict on its own; if either would, that is
  stated.

## Outputs and privacy

Published: counts per platform, per licence, per situation (records and recorders), per breed (recorders), the
distribution of records per recorder, distress and reply counts, agreement, response digests, and the verdict table.
Not published: record IDs or hashes, recorder names or logins, places, dates, descriptions, file names, URLs of single
records, the draw or the marks. These stay in private scratch for the checker.

## Data already inspected

- T-19 (PR #19) covered 58 other sources. T-18 (PR #18) read the Berlin archive and iNaturalist for cats only, and
  recorded that GBIF and the archive state different terms for the same cat files (S62).
- The planner saw only the totals in the table above and, on 2026-12-22, one chihuahua and one German shepherd sound
  observation on iNaturalist.
- The track owner has read no record content from any of these platforms before this commit.

## Independence

None of these platforms was covered for dogs. It merges candidate 36 (Berlin archive). No S01, S02, S03 or S30 data is
used, and no batch A or B work covers archives.

## Limits known now

Free text is short and in many languages; keyword rules miss some and misread others, which the blind check measures.
Recorder is a proxy for household and dog. Uploader text is written at upload, not coded at the time. Sound archives
not listed above (Freesound, Macaulay Library, xeno-canto, British Library, BBC sound effects) are not covered. Nobody is
contacted. "None found" is about these queries on this date.

## Result (2026-12-22)

**Claim tested: no archive or platform subset meets every need of a waiting dog test, the dog H1 floor or the
size-matched breed rule.** The claim holds. Every subset fails every test, under both licence readings, with the owner's
reading and with the keyword rules. All counts are in the [result file](2026-12-22-ext-dog-archive-audit.json).

| Subset | Dog sound records | Recorders | Eligible records (recorders) | G1 | G2 and size rule | G3 | G4 | H1 floor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Berlin archive | 93 | 8 | 27 (4) | cannot | cannot | cannot | cannot | cannot |
| Other GBIF datasets | 69 | 11 | 0 (0) | cannot | cannot | cannot | cannot | cannot |
| iNaturalist | 573 | 401 | 398 (245) | cannot | cannot | cannot | cannot | cannot |
| Wikimedia Commons | 69 | 33 | 68 (32) | cannot | cannot | cannot | cannot | cannot |
| All four, duplicates merged | 804 | 453 | 493 (281) | cannot | cannot | cannot | cannot | cannot |

"Eligible" means an open licence on the sound file, a recorder and a date, and no sign of distress. 504 records have an
open file licence; 493 of them are eligible. One Commons uploader used two artist names; they count as one recorder.

**H1 floor (two situations with 10 or more recorders each).** Only 120 of the 281 eligible recorders wrote any text at all.
After every one of their records was read, the largest situations were play and someone passing by or arriving
(4 recorders each), and kennel or shelter, another animal, and another dog (3 each). No situation reaches 10, so no subset
has two.

**Breeds (G2 and T-6's size-matched rule).** No breed reaches 10 dogs. The most were 2 recorders each for beagle, basset
and labrador. 15 breeds were named once or twice. No breed standard was looked up, because none reached the floor.

**G1 and G3.** None of the four platforms stores time-aligned event annotations, and no record says such annotations exist.

**G4.** Three records mention a response. All three describe the caller's own call in response to something: a TV
theme tune (two files of one malamute) or a disturbance by other dogs. None describes a listener's behaviour before and after
a dog's call.

## Terms

| Subset | Per-file terms read | S1 |
| --- | --- | --- |
| Berlin | GBIF lists CC BY-NC-SA for 91 sound files and CC BY-SA for 2. The archive's own export lists CC BY-SA for 52 of them, CC BY-NC-SA for 27, and does not contain 14 | 28 met (same terms in both); 51 conflict and 14 not in the export: unknown |
| Other GBIF | 66 Borror Laboratory files say "Copyright Borror Lab of Bioacoustics, Ohio State University 2018" while the record says CC0. 3 files have no licence of their own | 0 met |
| iNaturalist | Set by each recorder: CC BY-NC 352, CC BY 33, CC0 13, CC BY-SA 6, CC BY-NC-ND 2, CC BY-NC-SA 1, none (all rights reserved) 166 | 407 met |
| Commons | CC BY-SA 53, CC BY 6, public domain 6, CC0 4 | 69 met |

The forecast that the Berlin archive "stays undecided on terms" holds for 65 of its 93 files. It does not matter for any
verdict: its 93 sound files come from 8 recorders, and GBIF holds no text for any of them, so no floor of 10 recorders
can be reached whatever the terms. The two licence readings give the same marks, because the plan reads licence basis
"as strict" for a single file.

## Check

- **Blind re-mark (self-check by a second method).** The seeded draw took 66 of the 326 records with any text (20%).
  The owner marked them from the text alone and hashed the marks (`34d33af6…`) before any comparison.

  | Field | Agree | Rules coded, reading none | Reading coded, rules none | Rule recall of the reading's codes |
  | --- | --- | --- | --- | --- |
  | Situation | 55 of 66, kappa 0.22 | 4 | 7 | 0.22 (2 of 9) |
  | Breed | 62 of 66 | 3 | 1 | 0.86 |
  | Distress | 64 of 66 | 2 | 0 | 1.00 |
  | Reply | 66 of 66 | 0 | 0 | none to find |

- **Decision rule applied as frozen.** Situation and breed recall were below 0.9. The rules counted 12 recorders for
  "another animal" across all four platforms and 8 on iNaturalist, both at least half a floor. So every record with text,
  an open licence, a recorder and a date on iNaturalist and Commons was read in full: 209 records, all of them (140 and
  69). 6 of these have a distress flag from the rules and are not used, so 203 eligible records with text were read. The
  other 19 read rows are sample records that are not eligible: 12 from other GBIF datasets and 7 iNaturalist records with
  no licence. That makes 228 rows: 66 in the sample and 162 more. That reading decides those subsets.
  It confirmed 3 recorders for "another animal". Most rule hits were birders who named the birds they were recording.
- **The rules alone give the same verdicts.** Their largest counts are 12 recorders for "another animal" and 4 for play, so
  only one situation reaches 10.
- **Robustness, as planned.** (a) The reading gave each record one situation and never marked "ambiguous", and the code
  splits ambiguous records only for rule marks. Every eligible record with text was read, so for every subset check (a)
  equals the main count by construction: it could not fail. On rule marks alone, it gives 14 recorders for "another
  animal" and at most 4 for any other situation, still one situation. The independent checker's own reading of all 209
  texts, counting every situation a record mentions, gives at most about 7 recorders (passing by), still below 10.
  (b) Including distress-flagged records changes no verdict.
- **Exploratory, decided after the data were seen.** (a) Adding the archive's own descriptions to the 93 Berlin files
  gives text for 79 of them, but still only 8 recorders: no verdict changes. (b) Counting all kept records whatever
  their licence, the rules give 18 recorders for "another animal" and 5 for play. That is still one situation, and the
  reading showed the rules overcount "another animal".

## Deviations and limits

- **Totals.** iNaturalist's 615 dog observations with sound include 42 dingo observations, so 573 were kept, as planned.
  Of GBIF's 259 dog records with sound, 93 are the Berlin files, 70 copy kept iNaturalist observations and 27 copy
  iNaturalist dingo observations from Australia. GBIF files these 27 under *Canis familiaris*, so the plan's name rule missed
  them. All 27 matched iNaturalist's 42 dingo observations in one extra request, and they were dropped. Since the
  independent check, this request is part of the published `fetch` (step `dingo`), and the result file counts the match.
  One record from another GBIF dataset is filed under *Canis familiaris* but its text describes wild dingoes. The frozen
  taxon rule keeps it among the 69 records and 11 recorders. It has no licence, so it is not eligible and changes nothing.
- **Fetching.** The Commons search often answered "too busy", and once with HTTP 429. Retries with 15 s waits were added,
  and the fetch was made resumable. Field names, ID formats and licence counts of the first Berlin replies were looked
  at to write the matching code. No text field was read before the plan said so. All replies used for the first result
  come from one run on 2026-12-22: 56 replies, combined SHA-256 `7a464f5f…`. The archive export has SHA-256 `a411cd43…`.
  The corrected result file uses a second fetch from the same day (see the changes section).
- **Archive export.** The export address was found in the site's own scripts. *Canis lupus f. familiaris* worked; three other
  names returned nothing. The plan reads the archive for terms only, and GBIF has no text for the
  Berlin files, so Berlin has no situation text in the main result. The archive's descriptions were used only in
  exploratory check (a).
- **Commons first look.** The queries found 1,747 files. Before reading, a script set aside 702 with no dog word in title or
  description and 640 human pronunciation files: 557 from Lingua Libre and 83 by title pattern, all listed and glanced at.
  A second word list run over the 702 recovered 2 dog soundscapes. The other 405 were read, and 67 kept: 69 files in all.
  Dropped on reading: wolves, coyotes, jackals, African wild dogs, New Guinea singing dogs, raccoon dogs,
  prairie dogs, a coin-operated dog voice, one file with only a dog category and no text, music, audiobooks, speech and
  pronunciations.
- **Code.** A first draft used a record's licence when its file had none, under the licence-basis reading. A unit test
  showed that this did not match the plan, and it was removed before any count was seen.
- **The reader.** The owner wrote the codebook and did all of the reading. The full reading of 162 records came after the aggregate rule counts and the
  sample agreement had been seen, but no per-record rule marks were shown. Distress was read more widely than the
  keyword list: a crying puppy, a squealing dog, separation distress, barking at fireworks, fear of the microphone and
  puppies that needed comforting were flagged and not used.
- **Proxies.** A recorder stands in for household and dog. One Commons uploader has 28 files under two artist names.
  iNaturalist observations are mostly single files: 345 of 401 recorders have one.
- **Not covered.** Freesound, Macaulay Library, xeno-canto (dogs only as background), British Library and BBC sound effects.
  Freesound probably holds the most dog sounds with per-file licences and uploader descriptions. No audio was fetched,
  so whether a dog is audible in each file was not checked. Text is written at upload, not coded at the time.
  The platforms change daily; counts are for 2026-12-22.
- Nobody was contacted.

## Evidence strength

Moderate, for these four platforms on this date. The decisive counts are far below the floors: at most 4 recorders per
situation and 2 per breed, against 10. Every eligible record with text was read twice: by the owner, who also wrote the
rules, and by an independent checker agent. The checker read all 209 texts before opening the owner's marks and found
the same maxima. Against this: the checker had already seen the owner's totals, the rules agreed poorly with the
reading, and the second reading is of the same texts, not new data.

## Next discriminating test

Run the same frozen needs and codebook on Freesound's dog sounds. It is the only open platform where uploaders routinely
describe what happened, under per-file Creative Commons licences. Its API needs a key, so the maintainer decides. If two
situations there reach 10 recorders each, a dog H1 test becomes possible without new recordings.

## Reproduction

```
python -I experiments/archive_dog_audit.py fetch SCRATCH     # about 60 requests; Commons retries can take 30 minutes
# owner's first look: one 16-hex key per kept Commons file in SCRATCH/commons_keep.txt
# owner's recorder merges: one line of 16-hex recorder-name keys per person in SCRATCH/recorder_aliases.txt
python -I experiments/archive_dog_audit.py sample SCRATCH    # 66 of 326 text-bearing records with this snapshot
# owner's marks: SCRATCH/reading.csv with columns h, pass (sample or full), situation, breed, distress, reply
python -I experiments/archive_dog_audit.py summary SCRATCH > research/runs/2026-12-22-ext-dog-archive-audit.json
python -m unittest tests.test_archive_dog_audit
```

Before the replies were deleted, rerunning `summary` on them reproduced the result file byte for byte. The replies and
the reading sheets held record IDs, recorder names and descriptions, so they were deleted after the run. The owner's
keep list (SHA-256 `8262e3de…`) and marks (`483b0e95…`) remain in private scratch for the checker. They hold
truncated hashes of record keys, not names or text. A checker fetches again and runs `summary` with them. The platforms
change, so expect small differences from the snapshot digest above. The current result file comes from the new fetch
made for the [corrections](#changes-after-independent-check--2026-12-22), with the recorder list (`26995ebd…`) added.

## Changes after independent check · 2026-12-22

The [independent check](https://github.com/lazarevtill/pets2human/pull/70#issuecomment-7938691851) of head `a2d3217`
reproduced every count and agreed with the verdict. It found five problems. The plan above is unchanged, and so is the
verdict. Each fix is listed with the earlier value. The numbers in the sections above are corrected in place.

1. **One person was counted as two recorders.** On Commons, one uploader account used two artist names, for 23 and 5
   files. Both carry the same "Audio files by …" category, and the owner marked play under both. A private list in
   scratch (`recorder_aliases.txt`, one line of hashed names per person, SHA-256 `26995ebd…`) now merges them. The new
   function `merge_recorders` has a unit test. The owner then grouped every kept Commons file by uploader account and by
   author category. The only other accounts with several artist names are bots and bulk uploaders that import files
   by different people, so nothing else was merged. Berlin and other GBIF recorder names show no split.
   Changes: play 5 to 4 recorders, now tied with passing by at 4. Commons recorders 34 to 33, eligible 33 to 32. Union
   recorders 454 to 453, eligible 282 to 281, eligible with text 121 to 120. This uploader's files 23 to 28. Under the
   rules, play 5 to 4, and with any licence 6 to 5.
2. **Robustness check (a) could not fail.** The record said it "changes no verdict". In fact it equals the main count by
   construction, because the reading never marked "ambiguous". The text now says so and gives the rules-only figure and
   the checker's figure (about 7). The result file adds the rules-only counts.
3. **"228 in all" mixed eligible and ineligible rows.** 209 records with text, an open licence, a recorder and a date
   were read, all of them; 203 of them have no distress flag. 19 more read rows are ineligible sample records. The
   result file now has a coverage count per platform.
4. **LOG row.** "493 from 282 recorders are openly licensed" now reads: 504 records have an open file licence, and 493
   from 281 recorders are eligible.
5. **Steps not in the published code.** The dingo check is now the `dingo` step of `fetch`. It finds 42 iNaturalist
   dingo observations with sound, and all 27 unmatched GBIF copies are among them, as the checker also found. The record
   now notes the GBIF record whose text describes wild dingoes. The Commons pre-screen script was a throwaway and was not
   kept. The checker scanned all 1,678 files set aside and found none that states a situation.

**Rerun.** The metadata were fetched again on 2026-12-22: 58 replies with the dingo step, combined SHA-256 `708a9053…`,
and the archive export again `a411cd43…`. Without the recorder list, `summary` matched every count in the earlier result
file; only the digest and the new keys differed. With the list, only the counts in item 1 changed. This run replaced the
result file. The earlier file, with digest `7a464f5f…`, stays in the Git history at `a2d3217`. Tests:
`python -m unittest tests.test_archive_dog_audit` and the full suite pass. The new private replies were deleted after
the run.

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-19 follow-up; parent [PR #19](https://github.com/lazarevtill/pets2human/pull/19); plan commit `6e565d6`; [PR #70](https://github.com/lazarevtill/pets2human/pull/70)
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) did the owner, steward and analyst work and the first self-check. It froze the plan, wrote the code, fetched the metadata, made the Commons first look and did all of the reading. A separate checker agent then replayed the fetch and summary, read all 209 texts and reported on the PR ([check](https://github.com/lazarevtill/pets2human/pull/70#issuecomment-7938691851)). The owner made the corrections above. @lazarevtill is accountable.
- Output from each role and unresolved responsibility: the result file and this record. Nothing is open for this audit. The maintainer decides on the Freesound key
- Independent replay or self-check: a self-check comparing keyword rules with reading, then an independent replay of the same platforms on the same day and a second reading of the same texts. Not a replication on new data
- Links to contribution log, source-use row and proposed discovery impact: [log](../../LOG.md), [sources](../../SOURCES.md) (S62, S94 to S96), [discovery review](../../DISCOVERY_REVIEWS.md). Proposed discovery impact: none
