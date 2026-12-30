#!/bin/bash
# stage in/*.new.json -> cook -> pack MW_CLIO_P.pak.  Run from this folder.
set -e
W=$(cygpath -w $PWD); export MSYS_NO_PATHCONV=1 CLIO_WORK="$(cygpath -m $PWD)" DIABLO_KIT_WORK="$(cygpath -m $PWD)"
E=/c/UE/UE_5.5/Engine/Binaries/Win64/UnrealEditor-Cmd.exe; C="-unattended -nop4 -nosplash -nullrhi"; rm -f stage.log cook.log
"$E" "$W\\ue\\MotorTown.uproject" -run=pythonscript "-script=$W\\stage.py" $C "-abslog=$W\\stage.log" >/dev/null 2>&1 || true
grep -o "STAGED .*" stage.log | sort -u | cut -c1-200; grep -q "STAGE DONE" stage.log || { echo STAGE FAILED; grep -E "Error: |Traceback" stage.log | tail; exit 1; }
"$E" "$W\\ue\\MotorTown.uproject" -run=cook -targetplatform=Windows -unversioned -cookall $C "-abslog=$W\\cook.log" >/dev/null 2>&1 || true
grep -E "Success - |Failure - " cook.log | tail -2
/c/Users/noust/AppData/Local/Programs/Python/Python313/python.exe pack.py
