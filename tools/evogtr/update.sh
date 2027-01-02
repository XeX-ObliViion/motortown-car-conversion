# replace the installed Evo GTR pak: update.sh <hash of the installed pak it replaces>
set -e
cd ~/mt-work/evogtr_0101/game; P="/d/SteamLibrary/steamapps/common/Motor Town/MotorTown/Content/Paks"
tasklist | grep -qi motortown && { echo "game is open: nothing done"; exit 1; }
[ "$(sha256sum "$P/AC_EVOGTR_P.pak" | cut -c1-8)" = "$1" ]; cp -n "$P/AC_EVOGTR_P.pak" "before/AC_EVOGTR_$1.pak"; [ "$(sha256sum before/AC_EVOGTR_$1.pak | cut -c1-8)" = "$1" ]
cp b/AC_EVOGTR_P.pak "$P/"; cmp b/AC_EVOGTR_P.pak "$P/AC_EVOGTR_P.pak"; sha256sum "$P/AC_EVOGTR_P.pak" | cut -c1-8; echo installed
