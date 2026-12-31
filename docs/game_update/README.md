# Snapshot of the scripts that worked for the 2026-12-25 game build (copied 2026-12-28). Read only.
Steps that were run, in order (paths: W = ~/mt-work, U = W/upd1228, G = game install, L = ~/mt-server/local721):
1. repak -a KEY list and unpack of G/MotorTown/Content/Paks/MotorTown-Windows.pak to U/new; `repak list` of every other pak in that folder into U/modfiles.txt, one "path<TAB>pak" per line.
2. compare.py: old unpack against new unpack, then the overlap with modfiles.txt.
3. mappatch update (client): `mappatch.exe update <new Jeju_World.umap> <new usmap> <out umap> <dealers dir> <old cells dir> <old usmap>`; repak pack --version V11.
4. mklab.py makes D:/mt-lab (big paks hard-linked), labtest.ps1 boots it and waits for "REGCHECK done".
5. Server: repak list of old and new server pak, srv/cmp.py compares the files our server paks override; mappatch update with MAPPATCH_SKIP_MID=1; repak pack --version V11 --compression Zlib.
6. srv/srvtest.ps1 and srv/spawntest.ps1 on L.
7. friends/build.py.
KEY is read from W/aes.key at run time. Never print it, never put it on screen, in a log or in a file.
