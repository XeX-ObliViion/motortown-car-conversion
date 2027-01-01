"""which file did the shipped stock panels come from: share of shipped vertices that are vertices of each candidate"""
import mwgeo,numpy as np,glob,os,re,struct
from cmpkit_raw import raw
ml,m,Q,U,N=raw('Aero_FrontBumper_KIT00');A=Q.reshape(-1,3)[::23]
ml,m,Q,U,N=raw('Aero_FrontBumper_KIT04');B=Q.reshape(-1,3)[::23]
pj=mwgeo.unpacked
for f in glob.glob('<games folder>/*/CARS/CORVETTE*/GEOMETRY.BIN')+glob.glob(os.path.expanduser('~/nfs-work/**/*CORVETTE*/**/GEOMETRY.BIN'),recursive=True):
    b=open(f,'rb').read();pk=b.count(b'JDLZ')
    if not pk:mwgeo.unpacked=lambda p:open(p,'rb').read()
    else:mwgeo.unpacked=pj
    try:P=mwgeo.load(f,'KIT0[04]_BODY_A')
    except Exception as e:print(f,pk,'ERR',repr(e)[:80]);continue
    for n,(L,i,v) in P.items():
        X=v[:,:3]*[100,-100,100];print(f.split('GANG')[-1],pk,n,len(i)//3,X.min(0).round(1),X.max(0).round(1),'KIT00 match %.2f KIT04 match %.2f'%tuple(np.mean([np.linalg.norm(X-q,axis=1).min()<.05 for q in S]) for S in(A,B)))
