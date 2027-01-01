# Candidate settings for the next car

Lines refer to the 997 scripts. Distances are in cm unless noted. Keep format settings separate from per-car measurements.

File:line | Setting | Current value
---|---|---
mwgeo.py:18–25 | Geometry cache and compression | K/geo_unpacked.bin; JDLZ chunks via 0x134004; use a separate cache for each input
mwgeo.py:45,49–51 | Vertex and material formats | 9 floats; 104 bytes; fallback m0, m1, ...
mwgeo.py:54 | Geometry source suffix | CARS/997TT/GEOMETRY.BIN
mwgeo.py:57 | Standalone sample names | CTS_KIT00_BODY_A, CTS_KIT04_BODY_A (stale)
cmpkit.py:3,13 | Local reader and sample | TT_KIT0[0-5]_BODY_A; Aero_FrontBumper_KIT04; TT_KIT04_BODY_A
cmpkit.py:11 | Dump location | raw/<mesh>.json
prep.py:7,21 | Part query and template | TT_KIT0[0-5]_BODY_A; VIPER_KIT00_HOOD_A (leftover); TT_{kit}_BODY_A
prep.py:11–12 | Index fields, scale and normals | 17, 23; [100,-100,100]; [1,-1,1]; UV columns 7:9
prep.py:31,35,40 | Ignore list, match limit, probe kits | Tex_AC prefix, Window, HeadLight; 0.02; KIT00 and KIT04
common.py:4,21 | Active kits, shell template and UV probe | KIT00–04; TT_{k}_BODY_A; KIT02
build_all.py:5 | Cut and paint family | x=-10; Body, Bottom, Tex_997TT_MISC, Tex_997TT_BADGING
build_all.py:18–20,30 | On-surface and triangle tests | 0.05, normal dot >0.97; vertex distance <0.03
build_all.py:32,37–40,107–109 | Part names | Body; Aero_ + FrontBumper, RearBumper or SideSkirt + underscore and kit; no stock skirt
build_all.py:48–49 | Unmatched material | KIT04 m5 becomes Tex_997TT_BADGING
build_all.py:50–54 | Signal rule | Light slots with center x>175 and z<40; y<0 LeftSignalLight, otherwise RightSignalLight
build_all.py:59 | Shared exterior | R[:]=False
build_all.py:88–89 | Stock lining removal | Tex_AC997_BLACK; -80<x<90, abs(y)>62, z<76; distance 0.3–1.3, dot below -0.8
build_all.py:91–92 | Kit lining | Body, Bottom, Tex_997TT_MISC; -75<x<85, min absolute y bound >68, 5<z<74; outward side dot >0.5; 0.8 inward, Tex_AC997_BLACK
build_all.py:99–101 | Front arch donor | KIT02–04; KIT00 Bottom, normal x>0.4, 70<x<96, z<50; exclude matches at 0.05
build_all.py:104–105 | Lining rejection | signed distance >0.02 within 1.5, or distance <0.1
build_all.py:109 | Sill | -90<x<89, z<24; stock surface tolerance 0.05
build_all.py:110–111 | Remnants | Body within 0.1; Tex_AC997_BLACK with min abs(y)>79.5 and max z<65
build_all.py:113 | Mirror patch | Tex_AC997_BLACK, x=59.3 ±0.3, abs(y)>78, 65<z<67; set abs(y)=74.6
kits.sh:3 | Preview assembly | Aero_Bonnet_KIT00, Aero_RearWing_STOCK, KIT0 suffix plus digit; 200 s timeout
rc.py:26,35,73–77 | Preview setup | Body_0 prefix (change to include Body); zero offset (apply wing socket separately); view presets
pick.py:5; seeblack.py:5 | Ray inputs | Body, stock bonnet and wing, matching bumpers; pick also includes the nonstock skirt
pack.py:5,12,24 | Model and wheel prefixes, output | MW_997TT, MW_997TT_, MW_997TT_P.pak
pack.py:8,13,24 | Baseline count, schema, container | 248; VER_UE5_5 and MT721Dec; V11
