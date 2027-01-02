"""Body faces seen first below z 66 in a kit but not at the same depth on the approved C6 kit"""
import sys;a=open('rays.py').read();k=int(sys.argv[-1])
a=a.replace("return [(tag+j['materials'][t[0]][0],t[1]) for t in","return [(tag+j['materials'][t[0]][0]+'#'+i,t[1]) for i,t in").replace("j['triangles'].values() if j","j['triangles'].items() if j")
a=a.replace("a[1]=='K:Bottom'","a[1].startswith('K:Bottom#')")
a=a[:a.index('g={}')]+"\nimport collections;c=collections.Counter(b[0] for b in bad if b[0].startswith('B:') and b[2][2]<66 and 'LINING' not in b[0]);json.dump(c,open(f'r/flag{k}.json','w'));print('RAY kit',k,len(c),sum(c.values()),'missing',sum(b[0]=='-' and b[3][2]<66 for b in bad))\n"
exec(a)
