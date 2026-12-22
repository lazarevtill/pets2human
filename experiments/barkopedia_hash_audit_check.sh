#!/bin/sh
# Self-check of the Barkopedia hash audit: recounts the decisive numbers with awk from the saved
# listings, importing nothing from the harness. Usage: sh experiments/barkopedia_hash_audit_check.sh DIR
# DIR is the folder filled by `python -m experiments.barkopedia_hash_audit fetch DIR`.
set -eu
for set in breed age individual; do
  awk -F, -v set="$set" '
  FILENAME ~ /metadata\.csv$/ { if (FNR > 1) { dog[$1] = $4; breed[$4] = $2 }; next }
  FILENAME ~ /s01\/files\.csv$/ {
    if (length($2) == 64 && !(($2, dog[$1]) in seen)) { seen[$2, dog[$1]] = 1; n[$2]++; who[$2] = dog[$1] }
    next }
  $1 ~ /\.wav$/ && length($2) == 64 && $3 >= 6444 {
    split($1, p, "/"); eligible++
    if (!($2 in n)) next
    matched++
    if (n[$2] != 1) next
    k = who[$2]
    if (p[1] != "test") { labelled++; if (p[2] == breed[k]) same++ }
    if (p[1] == "train") train[k]++; else { held[k]++; clips++; of[clips] = k }
  }
  END {
    for (k in train) dogs_train++
    for (k in held) { dogs_held++; if (k in train) shared++ }
    for (i = 1; i <= clips; i++) if (of[i] in train) leaked++
    printf "%s eligible=%d matched=%d share=%.4f train_dogs=%d held_out_dogs=%d shared_dogs=%d", \
      set, eligible, matched, matched / eligible, dogs_train, dogs_held, shared
    printf " held_out_mapped=%d of_shared_dogs=%d", clips, leaked
    if (set == "breed") printf " same_breed=%d/%d", same, labelled
    print ""
  }' "$1/s01/metadata.csv" "$1/s01/files.csv" "$1/$set/files.csv"
done
