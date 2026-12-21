# Amendment 1 to both source-audit plans

Written after the web searches had started and before any search result or decision was seen by the
track owner. The two frozen plans are unchanged.

1. **Terms are marked twice.** *Strict* is need S1 as frozen: no unresolved gap about who could grant
   the terms. *Licence basis* follows the project owner's rule recorded in PR #17 for DogSpeak: the
   license published by the dataset's authors is the basis for local, non-commercial analysis, with
   credit, changes stated, and only aggregate results published. Any gap in the original sources'
   permission is still written down. A verdict that depends on which reading is used is reported as such.
   A missing license, or one that forbids the use, fails both readings.
2. **A registry search is added.** DataCite (dataset, collection, audiovisual and sound records) and
   Hugging Face are searched with the fixed queries in `experiments/source_search.py`. Every returned
   title is screened with the same first look and the same needs. DataCite metadata is CC0. Sets found
   only this way are marked, so the web-only result stays visible.
