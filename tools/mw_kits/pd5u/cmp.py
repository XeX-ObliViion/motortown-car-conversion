import json,numpy as np;from collections import Counter,defaultdict
def L(p):
    j=json.load(open(p));I=list(j['triangles']);T=np.array([j['triangles'][i][1] for i in I]);s=[j['materials'][j['triangles'][i][0]][0] for i in I];return j,I,T,np.array(s)
K=lambda T:[tuple(x) for x in np.round(np.sort(T.reshape(len(T),3,3),1).reshape(len(T),9)*10).astype(int)]
def C(T):return np.round(T.mean(1)*20).astype(int)
def main():
    from pathlib import Path
    for n in ['Body']+[f'Aero_{a}_KIT0{k}' for a in('FrontBumper','RearBumper','SideSkirt') for k in range(5) if k or a!='SideSkirt']+['Aero_Bonnet_KIT00','Aero_Bonnet_STYLE13']:
        j,I,T,s=L(f'raw/{n}.json');o=L(f'../c6_0101/raw/{n}.json');S=Counter(map(tuple,C(o[2])));w=np.array([tuple(c) in S for c in C(T)])
        print(n,len(T),'old C6',len(o[2]),'| same face',int(w.sum()));mp=Counter()
        if n in('Body','Aero_FrontBumper_KIT00','Aero_RearBumper_KIT00','Aero_FrontBumper_KIT01'):
            D={tuple(c):x for c,x in zip(C(o[2]),o[3])}
            for c,x,g in zip(C(T),s,w):mp[(x,D[tuple(c)] if g else '-')]+=1
            for a,b in mp.most_common(60):print('    PD5U',a[0],'<-',a[1],b)
    print('PD5U body slots');[print('   ',m) for m in json.load(open('raw/Body.json'))['materials']];print('C6 final slots');q=set()
    for p in Path('../c6_0101/in').glob('*.new.json'):
        if 'Body' not in p.name:
            j=json.load(open(p));u=Counter(j['materials'][t[0]][0] for t in j['triangles'].values());q|={tuple(m) for m in j['materials'] if m[0] in u}
    [print('   ',m) for m in sorted(q)]
    print('PD5U part slots',sorted({tuple(m) for f in Path('raw').glob('Aero*Bumper*') for m in json.load(open(f))['materials']}|{tuple(m) for f in Path('raw').glob('Aero*Skirt*') for m in json.load(open(f))['materials']}))
if __name__=='__main__':main()
