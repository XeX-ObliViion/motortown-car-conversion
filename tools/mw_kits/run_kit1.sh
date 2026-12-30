#!/bin/bash
# bash run.sh TAG : build + post + renders + comparison sheets mine/TAG_a.png mine/TAG_b.png
export PYTHONIOENCODING=utf8 METAL=1 RAW=1; T=$1; [ -n "$SKIP" ] || { python variants.py; timeout 200 python bD.py KIT01 v$T >rb/$T.log 2>&1 || { tail -n 3 rb/$T.log; exit 1; }; }
timeout 100 python post.py v${SRC:-$T} p$T || exit 1
F="raw/Body N/Aero_Bonnet_KIT00 p$T/Aero_FrontBumper_KIT01 p$T/Aero_SideSkirt_KIT01 p$T/Aero_RearBumper_KIT01"
bash shot.sh p$T Y,Z,8 $F & bash shot.sh p$T h,i,2 $F & wait
python cmp3.py mine/${T}_a.png o1,p$T Y,Z,8; python cmp3.py mine/${T}_b.png o1,p$T h,i,2
