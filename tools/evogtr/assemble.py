"""Evo GTR: accepted body + cabin + wheels -> build/AC_EVOGTR (json + obj + car.json) and cars/ac_evogtr.json."""
import json,math,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path.home();R=H/'mt-work/evogtr_0101';B=H/'mt-work/build/AC_EVOGTR';CAR='AC_EVOGTR';K=.6466
TX=H/'nfs-work/ac/evo8/textures';P2=H/'OneDrive/Documents/claude/ps2motortown/cars'
z=np.load(R/'v2/meshes.npz');c=np.load(R/'lead3c/cabin.npz')
S=json.load(open(R/'lead2l/sockets.json'));CS=json.load(open(R/'lead3c/cabin_sockets.json'))
def get(d,n,off=(0,0,0)):
    sl=np.array([str(x) for x in d['slots']]);p=d[n+'_pos'].astype(float)+np.array(off,float)
    s=sl[d[n+'_slot'].reshape(len(p),-1)[:,0].astype(int)].astype(object)
    t=d[n+'_uv'].astype(float)
    if d is c:t[...,1]=1-t[...,1]      # the cabin atlas was baked with v = 0 at the image top
    return p,d[n+'_normal'].astype(float),t,s
def cat(*a):return tuple(np.concatenate([x[i] for x in a]) for i in range(4))
def sub(m,k):return tuple(x[k] for x in m)
hub={k:np.array(v,float) for k,v in S['wheel_centres'].items()}
body=cat(get(z,'Body'),*[get(z,n) for n in('FrontBumper','SideSkirts','Bonnet','RearBumper','Badge')],get(c,'Cabin'),*[get(z,'Caliper_'+k,hub[k]) for k in hub])
mir={}
for k in 'LR':
    m=get(z,'Mirror_'+k);g=m[3]=='Mirror';mir['SideMirror_'+k]=sub(m,g);body=cat(body,sub(m,~g))
# lamps: left/right signals are separate slots; 'Bottom' turns beige in cabins -> plain black
p,n,u,s=body;cy=p.mean(1)[:,1]
for a,t in(('SigEvoF','F'),('SigEvoR','R')):
    k=s==a;s[k&(cy<0)]='Signal_L_'+t;s[k&(cy>=0)]='Signal_R_'+t
s[s=='Bottom']='MatteBlack';body=(p,n,u,s)
M={'Body':body,**mir,'SteeringWheel':get(c,'SteeringWheel'),'Aero_Wing':get(z,'Wing'),'Aero_Chute':get(z,'Parachute')}
for n_ in('Aero_Wing','Aero_Chute'):M[n_][3][M[n_][3]=='Bottom']='MatteBlack'
WS=[-200,0,99.4]      # top of the boot lid, like the Evo VIII
# the game hangs RearWing parts on the body's RearWing socket: meshes are relative to it
for x in S['Body']:
    if x['name']=='RearWing':x['loc']=WS
for n_ in('Aero_Wing','Aero_Chute'):M[n_]=(M[n_][0]-np.array(WS),)+M[n_][1:]
# wheels: slot 0 = one fixed slot (all fixed parts, colour chart), slot 1 = the paintable rim
FIX=['Tyre','MatteBlack','BrakeDisc','Polished','CentreCap','CaliperSilver']
for a,b_,ax in(('Wheel_L','FL','F'),('Wheel_R','FR','F'),('Wheel_RL','RL','R'),('Wheel_RR','RR','R')):
    w=cat(get(z,'Wheel_'+b_),get(z,'Disc_'+ax));p,n,u,s=w
    fx=s!='WheelBlack';assert set(s[fx])<=set(FIX),set(s)
    u=u.copy();u[fx]=[[[(FIX.index(q)+.5)/8,.5]]*3 for q in s[fx]]
    M[a]=(p/K,n,u,np.where(fx,'o0_WheelFixed','o1_WheelPaint').astype(object))
# dash: one display over the whole screen face, uv in panel space (u to the driver's right, v up)
q=json.load(open(R/'lead3c/screens.json'))['speed_mph'];nn,up=np.array(q['normal']),np.array(q['up']);c0=np.array([q['centre'][0],35.5,q['centre'][2]])+nn*.05
w_,lo,hi=7.7,-3.42,3.70
P=lambda a,b:c0+np.array([0,1,0])*a*w_+up*b
quad=np.array([[P(-1,lo),P(1,lo),P(-1,hi)],[P(1,lo),P(1,hi),P(-1,hi)]])
M['Dashboard']=(quad,np.tile(nn,(2,3,1)),np.array([[[0,0],[1,0],[0,1]],[[1,0],[1,1],[0,1]]],float),np.array(['EvoDash']*2,object))
g=-np.cross(quad[:,1]-quad[:,0],quad[:,2]-quad[:,0]);assert (g@nn>0).all(),'screen must face the driver'
names={'Wheel_L':CAR+'_L','Wheel_R':CAR+'_R','Wheel_RL':CAR+'_REAR_L','Wheel_RR':CAR+'_REAR_R','SteeringWheel':CAR}
# mirror aim (ps_to_mt.place_mirror_sockets rule): eye ray reflects straight back, slightly outward
eye=np.array(CS['cockpit_camera'],float);socks={'Body':[CS['Body'][0]]+[dict(x,rot=x.get('rot',[0,0,0])) for x in S['Body'] if x['name']!='SteeringWheel']}
for k,m in mir.items():
    ce=m[0].reshape(-1,3).mean(0);d=(ce-eye)/np.linalg.norm(ce-eye);r=np.array([-1,.15*np.sign(ce[1]),0]);r/=np.linalg.norm(r);x=-(r-d)/np.linalg.norm(r-d)
    socks[k]=[{'name':k,'loc':ce.round(2).tolist(),'rot':[round(math.degrees(math.asin(x[2])),2),round(math.degrees(math.atan2(x[1],x[0])),2),0]}];print(k,socks[k])
boxes=[{'center':[5,0,40],'size':[445,186,50]},{'center':[-25,0,105],'size':[250,145,60]}]
meshes=[]
for name,(p,n,u,s) in M.items():
    bad=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)<1e-7
    if bad.any():p,n,u,s=(x[~bad] for x in(p,n,u,s))
    assert np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(u).all()
    order=sorted(set(s));L=[];vi=1;js=[]
    for sl in order:
        k=s==sl;a,b_,t=(x[k].reshape(-1,3 if i<2 else 2) for i,x in enumerate((p,n,u)))
        L.append('g %s\nusemtl %s'%(sl,sl));o=a*[1,-1,1];no=b_*[1,-1,1]
        L+=['v %.4f %.4f %.4f\nvn %.5f %.5f %.5f\nvt %.5f %.5f'%(*x,*y,*w) for x,y,w in zip(o,no,t)]
        L+=['f %d/%d/%d %d/%d/%d %d/%d/%d'%(i,i,i,i+1,i+1,i+1,i+2,i+2,i+2) for i in range(vi,vi+len(a),3)];vi+=len(a)
        js.append({'slot':sl,'positions':a.round(3).tolist(),'normals':b_.round(4).tolist(),'uvs':t.round(5).tolist()})
    f=B/'meshes'/(name+'.obj');f.write_text('\n'.join(L)+'\n');json.dump({'name':name,'slots':js},open(f.with_suffix('.json'),'w'))
    e={'name':names.get(name,name),'obj':f.as_posix()}
    if name.startswith('Wheel'):e['dest']='/Game/Cars/Parts/Wheels'
    if name=='SteeringWheel':e['dest']='/Game/Cars/Parts/SteeringWheels'
    if name=='Body':e['collision_boxes']=boxes
    if name in socks:e['sockets']=socks[name]
    meshes.append(e);print('%-14s %6d tris %2d slots %s %s'%(name,len(p),len(order),p.reshape(-1,3).min(0).round(1),p.reshape(-1,3).max(0).round(1)))
# textures
T=B/'textures';tex={}
def put(k,src,mode='RGB'):Image.open(src).convert(mode).save(T/(k+'.png'));tex[k]=(T/(k+'.png')).as_posix()
E8='Tex_AC_EVO8_'
for k,f,m in(('LIGHTSLOD0','lights_lod0.dds','RGB'),('NODAMAGELOD0','nodamage_lod0.dds','RGBA'),('SPCOMMONUNDERCARRIAGE','sp_common_undercarriage.dds','RGB'),('LIGHTPLASTIC','light_plastic.dds','RGB')):put(E8+k,TX/f,m)
for k in('CarbonBlack','Badge','MeshBlack'):
    f=R/'lead2l/textures'/(k+'.png');print(k,Image.open(f).size,Image.open(f).mode);put('EV_'+k,f,'RGBA')
put('EV_CabinAtlas',R/'lead3c/textures/CabinAtlas.png')
# linear colour, metallic, roughness of the fixed wheel parts
LK={'Tyre':(.014,0,.85),'MatteBlack':(.014,0,.7),'BrakeDisc':(.55,1,.3),'Polished':(.8,1,.12),'CentreCap':((.5,.05,.04),.3,.3),'CaliperSilver':(.62,.7,.33)}
srgb=lambda v:int(round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)))
a=Image.new('RGB',(512,64));r_=Image.new('RGB',(512,64))
for i,k in enumerate(FIX):
    v,me,ro=LK[k];v=v if isinstance(v,tuple) else (v,)*3
    a.paste(tuple(srgb(x) for x in v),(i*64,0,i*64+64,64));r_.paste((0,int(ro*255),int(me*255)),(i*64,0,i*64+64,64))
a.save(T/'EV_WheelFixed.png');r_.save(T/'EV_WheelRM.png');Image.new('RGB',(16,16),(255,255,255)).save(T/'EV_White.png')
for k in('EV_WheelFixed','EV_WheelRM','EV_White'):tex[k]=(T/(k+'.png')).as_posix()
# printed part of the display (labels, scale); everything live is drawn by the material. 15.4 x 7.12 cm
W=2048;Hh=round(W*(hi-lo)/(2*w_));im=Image.new('L',(W,Hh));dr=ImageDraw.Draw(im);X=lambda y:(y+w_)/(2*w_)*W;Y=lambda v:(hi-v)/(hi-lo)*Hh
ft=lambda cm:ImageFont.truetype('arialbd.ttf',int(cm/(2*w_)*W))
def tx(y,v,t,cm,an='mm'):dr.text((X(y),Y(v)),t,255,ft(cm),an)
for i in range(9):
    y=-6.2+12.4*i/8;tx(y,1.78,str(i),.42);dr.line([X(y),Y(2.13),X(y),Y(2.02)],255,5)
tx(6.95,1.78,'x1000',.24);tx(.55,-1.35,'MPH',.55,'lm');tx(5.0,-1.62,'GEAR',.36);tx(-7.2,-2.03,'FUEL',.36,'lm');tx(.4,-2.03,'WATER',.36,'lm')
im.save(T/'EV_DashArt.png');tex['EV_DashArt']=(T/'EV_DashArt.png').as_posix()
fin={'Paint':'Body_01','Glass':'Window','HeadEvo':'HeadLight','TailEvo':'TailLight','RevEvo':'ReverseLight','Signal_L_F':'LeftSignalLight','Signal_R_F':'RightSignalLight','Signal_L_R':'LeftSignalLight','Signal_R_R':'RightSignalLight','WheelPaint':'Wheel_01'}
car={'car':CAR,'meshes':meshes,'textures':{k:v for k,v in tex.items() if k.startswith('Tex_')},'own_textures':{k:v for k,v in tex.items() if k.startswith('EV_')},'final_slot_names':fin,'lamp_slots':S['lamp_slots'],
 'masked_texture_slots':[E8+'NODAMAGELOD0'],'rim_rgb':{CAR+x:[24,24,25] for x in('_L','_R','_REAR_L','_REAR_R')}}
json.dump(car,open(B/'car.json','w'),indent=1)
# spec
e8=json.load(open(P2/'ac_evo8.json'));en=json.load(open(P2/'ac_evogtr_engine.json'))
def lamp(sl,side,dx):
    p,n,u,s=body;k=(s==sl);ce=p[k].mean(1);ce=ce[np.sign(ce[:,1])==side].mean(0);return [round(ce[0]+dx,1),round(ce[1],1),round(ce[2],1)]
comp={'CabinDomeLightSlot_GEN_VARIABLE':[-50,0,128],'FrontDomeLightSlot_GEN_VARIABLE':[15,0,126],
 'HeadLight_Left_GEN_VARIABLE':lamp('HeadEvo',-1,8),'HeadLight_Right_GEN_VARIABLE':lamp('HeadEvo',1,8),'BlinkerLight_01_GEN_VARIABLE':lamp('Signal_R_F',1,5),'BlinkerLight_02_GEN_VARIABLE':lamp('Signal_L_F',-1,5),
 'TaliLight_01_GEN_VARIABLE':lamp('TailEvo',-1,-4),'TaliLight_02_GEN_VARIABLE':lamp('TailEvo',1,-4),'ReverseLight_01_GEN_VARIABLE':lamp('RevEvo',-1,-4),'ReverseLight_02_GEN_VARIABLE':lamp('RevEvo',1,-4)}
print(comp)
spec={'car':CAR,'display_name':'Mitsubishi Lancer Evolution GTR','prefix':CAR,'base_vehicle':'Neo','base_wheel':'Vista','base_wheel_mesh':'Micky','out_dir':(B/'meshes').as_posix(),
 'built_by':'mt-work/evogtr_0101/game/b (own shape, not ps_to_mt): assemble.py, ue_evo.py, register.py','cost':260000,'wheel_part':True,'rear_wheel_meshes':True,'rear_wheel_part':True,'wheel_display_name':'Prodrive 18x9.5 (Evo GTR)',
 'mesh_names':names,'final_slot_names':fin,'lamp_slots':S['lamp_slots'],'mirror_sockets':S['mirror_sockets'],
 'wheels':{'front_x':131.5,'rear_x':-131.0,'half_track':80.35,'rear_half_track':79.55,'z':30.7,'rear_z':26.9,'radius':33,'auto_arches':False,'note':'rest hub = mount - SpringLength + sag (checked on the 997); target 29.3 front and rear'},
 'collision_boxes':boxes,'sockets':socks,'extract':{'SteeringWheel':{}},
 'meshes':{'Body':{},'SideMirror_L':{'parts':[{'slot':'Mirror'}]},'SideMirror_R':{'parts':[{'slot':'Mirror'}]}},
 'blueprint':{'seats':{**CS['seats'],'PassengerSeat2_GEN_VARIABLE':[-37.9,-37.2,37.6],'PassengerSeat3_GEN_VARIABLE':[-37.9,-37.2,37.6]},'cockpit_camera':CS['cockpit_camera'],'components':comp,'hide_meshes':[],'keep_body_materials':1,'body_mass':860},
 'dashboard':{'sockets':[{'name':'Display','loc':c0.round(2).tolist(),'rot':[0,0,0]}],'note':'own live display (slot EvoDash, material M_EVOGTR_Dash, UE4SS mod EvoGTRDash)'},
 'drivetrain_note':'Neo is AWD from the factory','engine_tunes':False,'custom_parts':en['custom_parts'],'turbo_row':en['turbo_row'],
 'part_overrides':{**e8['part_overrides'],'Engine':'AC_EVOGTR_VR38','Transmission':'AC_EVOGTR_6SEQ','FinalDriveRatio':'AC_EVOGTR_FD','Turbocharger':'EVOGTRTwins','Wheel0':CAR,'Wheel1':CAR,'Wheel2':CAR+'_REAR','Wheel3':CAR+'_REAR','RearWing':CAR+'_Wing'},
 'aero_parts':[{'row':CAR+'_Wing','mesh':'Aero_Wing','part_type':'RearWing','display_name':'Carbon Chassis Wing (Evo GTR)','cost':8000},{'row':CAR+'_Chute','mesh':'Aero_Chute','part_type':'RearWing','display_name':'Drag Parachute (Evo GTR)','cost':3000}]}
json.dump(spec,open(P2/'ac_evogtr.json','w'),indent=1)
