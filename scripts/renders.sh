#!/bin/bash
# alle vaste beelden naar renders/: camera, zon (richting,hoogte), belichting, formaat
cd "$(dirname "$0")"; printf '%s\n' "geheel 70,32 .05 1400x1050" "foto1996 60,35 .05 1600x1409" "straat 50,30 .05 1400x1050" "wassenaarstraat 85,34 .05 1400x1050" "toren 70,32 .05 1400x1050" "spits 70,32 .05 1400x1050" "mozaiek 70,32 .05 1400x1050" "koppen 60,32 .05 1400x1050" "voordeur 80,32 .05 1400x1050" "gevelsteen 40,32 .05 1400x1050" "topgevel 50,28 .05 1400x1050" "pui 45,30 .05 1400x1050" "lucht 70,36 .05 1400x1050" "lucht_dak 140,45 .05 1400x1050" |
xargs -P 2 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-72} >/dev/null 2>&1 </dev/null && echo $0'
