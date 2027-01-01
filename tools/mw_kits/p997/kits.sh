# kits.sh DIR TAG VIEWS kit... : render whole car per kit from DIR (raw, v1...)
D=$1;G=$2;VV=$3;shift 3
for k in "$@"; do S=(); [ $k != 0 ] && S=($D/Aero_SideSkirt_KIT0$k); timeout 200 bash shot.sh $G$k $VV $D/Body $D/Aero_Bonnet_KIT00 $D/Aero_RearWing_STOCK $D/Aero_FrontBumper_KIT0$k $D/Aero_RearBumper_KIT0$k "${S[@]}" </dev/null & done; wait
