# Run: can sound archives and citizen-science platforms carry a waiting dog test?

- Status: **proposed**. Plan frozen before any record content was read.
- Species and scope: domestic dogs; public record metadata only. No recording is fetched, played, decoded or scored.
- Contributor GitHub handle and agent's role: @lazarevtill, accountable owner; Claude Code (Opus 5.5) as track owner, data steward, analyst and first checker
- Repository commit, runtime version, date, command: branch `ext-dog-archive-audit` from `49cad9a`; Python 3.13; 2026-12-22. Command fixed after the code exists.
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

## Handoffs and track record

- Track ID, parent contribution, exact plan commit, and verified PR: T-19 follow-up; parent [PR #19](https://github.com/lazarevtill/pets2human/pull/19); plan commit and PR added after push
- Track owner / data steward / analyst / checker: Claude Code (Opus 5.5) for owner, steward, analyst and the first self-check; an independent checker agent reviews afterwards
- Links to contribution log, source-use row and proposed discovery impact: added with the result
