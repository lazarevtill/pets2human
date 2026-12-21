# Plan: can any public cat recordings, other than CatMeows, carry one of the waiting cat tests?

Frozen before any search. This is a source audit: no recording is played, decoded or scored.

## Question and falsifier

Four cat tests are waiting for new recordings. **Claim under test: no public recording set outside
S03 (CatMeows) meets every minimum need of any of them.** One set that meets all needs of one test
refutes the claim. A set with an unknown need does not refute it; it is listed with the exact gap.

## Needs shared by all four tests

| Need | Met only if the public record shows |
| --- | --- |
| S1 terms | A license or written terms from the rights holder that allow analysis for research, without an unresolved conflict about who could grant them |
| S2 sound | Cat vocalization audio that can be obtained now, or by a documented request procedure (then marked "on request") |
| S3 groups | Cat and home (or owner) can be told apart for each recording |
| S4 welfare | Recordings already exist; nothing new is induced for this project |

## Needs of each test

| Test | Extra needs |
| --- | --- |
| K1: per-cat calibration on new homes (PETS2HU-5) | At least 11 homes, each with two or more recorded situations in the same room; session dates or a documented session order, with one earlier and one later session per cat; 0.4 s of non-vocal audio beside the calls |
| K2: when a context model should abstain (PETS2HU-7) | At least 16 homes (11 for the test, 5 for training and threshold choice); three or more recorded situations, so one can be kept back as unsupported |
| K3: time or number of calls (T-8 follow-up) | At least 10 homes; sessions with several calls and a clock time or uncut audio for each call |
| K4: recognizable meow on new cats (T-9 repeat) | At least 10 cats, each with two dated sessions and two calls per session; 0.4 s of non-vocal audio beside the calls |

Why these numbers: C01 with 11 homes, T-8 with 10 homes and T-9 with 10 cats already gave wide
intervals, so a smaller set could not settle the same question. They are floors, not power claims.
"Situation" means what was happening, recorded at the time. A guessed emotion, a translated phrase
or a label made by listening to the clip does not count.

## Search, fixed in advance

Keenable web search, first 20 results of each query, no date limit:

1. cat vocalization dataset audio recordings download
2. cat meow dataset owner recorded context labels Zenodo
3. cat meow audio dataset Hugging Face
4. cat sound dataset Kaggle license
5. feline vocalization recordings supplementary data figshare OR Dryad OR OSF
6. cat purr recordings dataset individual cats
7. kitten isolation calls audio data available repository
8. cat meow home recordings collar microphone dataset
9. domestic cat vocal communication corpus Meowsic data availability
10. cat vocalization emotion recognition dataset households
11. citizen science cat meow recordings owners dataset
12. cat trill chirp yowl growl hiss annotated audio dataset

Then, for papers and datasets that pass the first look: the data-availability statement and the
data set's own page. References are followed one step only. Search stops there.

**First look:** keep anything offering, or claiming to offer, recordings of domestic cats. Drop, with a
count, pages about other species, products, news and code without data. Repackaged copies of S03,
AudioSet, ESC-50, UrbanSound or Freesound are listed under their origin, once.

## Decision record

One row per kept set: name, link, version, terms as quoted, each need marked met / not met /
unknown with the place it was read, the tests it could carry, and the missing items. Counts come
from published tables or metadata files, and say which. "Unknown" never counts as met.

## Check

A second agent receives this plan and the list of kept names and links, not the decisions. It
re-marks every set that met S1 to S3 or missed a test by one need, plus four others picked by
`random.Random(20261221)`. Disagreements are reported and settled from the source text.

## Limits known now

Web search changes over time and covers English best. Private and paid collections are not covered. "None
found" is about this search, not proof that no such recordings exist. Nobody is contacted.
