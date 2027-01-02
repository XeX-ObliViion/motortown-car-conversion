import json
a=json.load(open('stage/work/bp.json',encoding='utf-8-sig'));b=json.load(open('../evo8_bp.json',encoding='utf-8-sig'))
def num(v):
    try:return float(v)
    except Exception:return v
def fl(o):
    r={}
    def w(ps,pre):
        for p in ps:
            v=p.get('Value');k=pre+str(p['Name'])
            if isinstance(v,list) and v and isinstance(v[0],dict) and 'Name' in v[0]:w(v,k+'.')
            elif isinstance(v,dict):r[k]=tuple(num(v[c]) for c in('X','Y','Z','Pitch','Yaw','Roll') if c in v)
            elif 'ObjectPropertyData' in p.get('$type','') and isinstance(v,int):r[k]='@'+(o['Imports'][-v-1]['ObjectName'] if v<0 else 'e' if v else '0')
            elif not isinstance(v,list):r[k]=num(v)
    for e in o['Exports']:
        if e.get('Data'):w(e['Data'],e['ObjectName']+'|')
    return {k.replace('AC_EVOGTR','X').replace('AC_EVO8','X'):(v.replace('AC_EVOGTR','X').replace('AC_EVO8','X') if isinstance(v,str) else v) for k,v in r.items()}
x,y=fl(a),fl(b);print(len(a['Exports']),len(b['Exports']))
for k in sorted(set(x)|set(y)):
    u,v=x.get(k),y.get(k)
    if isinstance(u,tuple) and isinstance(v,tuple) and len(u)==len(v) and all(abs(p-q)<.01 for p,q in zip(u,v)):continue
    if u!=v and not(isinstance(u,float) and isinstance(v,float) and abs(u-v)<1e-2):print(k[:95],u,'| evo8',v)
