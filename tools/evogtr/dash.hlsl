float y=UV.x*15.4-7.7;
float v=3.70-UV.y*7.12;
float on=step(.5,Ignition);
float3 white=float3(.86,.93,1.05), amber=float3(1.1,.55,.05), red=float3(1.25,.06,.03), green=float3(.10,.95,.35), blue=float3(.10,.45,1.2);
float3 c=white*Art*.75;
float px=max(fwidth(y),.004);
#define BOX(p,a,b) saturate(((p)-(a))/px+.5)*saturate(((b)-(p))/px+.5)
// rev bar, 0 to 8000, 48 blocks
float t=(y+6.2)/12.4;
float i=floor(t*48), f=frac(t*48)*.2583;
float bar=BOX(v,2.18,3.25)*BOX(f,.03,.235)*step(0,t)*step(t,1);
float lit=step((i+.5)/48*8000,EngineRPM);
float3 rc=i<33?green:(i<42?amber:red);
float flash=step(7200,EngineRPM);
rc=lerp(rc,red,flash);
c=max(c,rc*bar*lerp(.05,1,lit));
// seven segment digits: speed (three) and gear
float gear=step(2.2,y);
float number=floor(clamp(MPH,0,399)+.5);
float cw=gear>.5?2.0:2.4, x0=gear>.5?4.0:-7.15;
float q=(y-x0)/cw;
int col=(int)floor(q);
float x=frac(q);
float yy=(1.28-v)/2.68;
int digits[10]={63,6,91,79,102,109,125,7,127,111};
int bits=0;
if(gear>.5){
 if(col==0){int g=(int)(Gear+.5); bits=g<=9?digits[clamp(g,0,9)]:(g==10?84:(g==11?80:64));}
}else if(col>=0&&col<=2){
 int div=col==0?100:(col==1?10:1);
 int show=(int)number>=div||col==2;
 bits=show?digits[((int)number/div)%10]:0;
}
if(yy>=0&&yy<=1){
 float X=(x-.10)/.74; X=X+(yy-.5)*.10;
 float w=.13, h=.075; float ax=px/cw/.74, ay=px/2.68;
 #define HB(a) saturate((h-abs(yy-(a)))/ay+.5)*saturate((X-.13)/ax+.5)*saturate((.87-X)/ax+.5)
 #define VB(a,b0,b1) saturate((w-abs(X-(a)))/ax+.5)*saturate((yy-(b0))/ay+.5)*saturate(((b1)-yy)/ay+.5)
 float s=0;
 s=max(s,(bits&1)?HB(.08):0);
 s=max(s,(bits&2)?VB(.87,.10,.475):0);
 s=max(s,(bits&4)?VB(.87,.525,.90):0);
 s=max(s,(bits&8)?HB(.92):0);
 s=max(s,(bits&16)?VB(.13,.525,.90):0);
 s=max(s,(bits&32)?VB(.13,.10,.475):0);
 s=max(s,(bits&64)?HB(.50):0);
 c=max(c,(gear>.5?amber:white)*s);
}
// fuel and water bars
float b=BOX(v,-3.15,-2.40);
float u1=(y+7.2)/6.8, u2=(y-.4)/6.8;
float cell1=BOX(frac(u1*16)*.425,.03,.395)*step(0,u1)*step(u1,1), cell2=BOX(frac(u2*16)*.425,.03,.395)*step(0,u2)*step(u2,1);
float l1=step((floor(u1*16)+.5)/16,Fuel), l2=step((floor(u2*16)+.5)/16,(Coolant-50)/75);
c=max(c,(Fuel<.13?red:white)*b*cell1*lerp(.05,1,l1));
c=max(c,(Coolant>108?red:(Coolant<70?blue:green))*b*cell2*lerp(.05,1,l2));
return c*on;
