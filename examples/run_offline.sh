#!/bin/sh
set -eu
folder=${1:?usage: sh examples/run_offline.sh NEW_WORK_DIRECTORY}
python3 -m pets2human generate "$folder"
python3 -m pets2human benchmark "$folder/manifest.csv" --data-kind synthetic
