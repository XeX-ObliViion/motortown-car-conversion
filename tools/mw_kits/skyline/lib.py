import json,numpy as np
from collections import Counter,defaultdict
def raw(n,d='raw/'):
    j=json.load(open(d+n+'.json'));K=list(j['triangles']);g=lambda i:np.array([j['triangles'][k][i] for k in K],float)
    return np.array([j['materials'][j['triangles'][k][0]][0] for k in K]),g(1),g(2),np.array([j['normals'][k] for k in K]),{m[0]:m[1] for m in j['materials']}
