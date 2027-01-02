"""After the buddy check: the seal along both side edges of the hatch glass also goes under the paint (black strip and fleck),
and every seal face gets the normal of its final position -> v4/Body.json"""
import runpy,sys;from pathlib import Path
src=open('seal.py').read();exec(src[:src.index("if __name__")])
I,T3,U,N,S=L('v3/Body.json');g=np.where(lab=='glass')[0];T4=T3.copy();memo={}
for i in g:
    for c in range(3):
        p=T3[i,c]
        if not(-163<p[0]<-127 and 40<abs(p[1])<62):continue
        q=tuple(np.round(p,3))
        if q not in memo:
            k,o,h=rel(p);memo[q]=p-(h+DEPTH)*bn[k] if h>-DEPTH else p
        T4[i,c]=memo[q]
n=fn(T4[g]);n/=np.linalg.norm(n,axis=1)[:,None];N=N.copy();N[g]=n[:,None]
ch=(np.abs(T4-T3).max((1,2))>.002).sum();print('hatch faces moved',ch,'max cm',np.abs(T4-T3).max().round(2));assert ch and np.isfinite(N).all()
build.OUT=Path('v4');build.OUT.mkdir(exist_ok=True);build.write('Body',T4,U,N,S)
