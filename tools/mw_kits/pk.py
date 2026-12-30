import re,sys
from pick import load,ray
rc=open('rc.py').read();N=[f'N/Aero_{n}_KIT02' for n in('FrontBumper','SideSkirt','RearBumper')]
A=load(['raw/Body','N/Aero_Bonnet_KIT00']+N);B=load(['K/BodyNoShell','K/shell_KIT02'])
for a in sys.argv[1:]:
    v,p=a.split(':');V=eval(re.search(r"'%s':(\(\(.*?\),\(.*?\),[\d.]+,)"%v,rc).group(1)+')');x,y=map(int,p.split(','))
    print(v,x,y)
    for t,S in(('new',A),('org',B)):
        for h in ray(S,*V,x,y)[:3]:print('  ',t,h[0][-14:],h[1],float(h[2]),h[3],h[4])
