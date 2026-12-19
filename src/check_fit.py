"""Approximate 2D package envelopes, mm. Run after editing placement."""
from board import parts,pads,holes,W,H
from itertools import combinations
from shapely.geometry import box,Point

bodies={}
for ref,d in parts.items():
 x,y,k=d['x'],d['y'],d['pkg']
 w,h=dict(XT=(15.6,17.3),PM=(11.6,6.7),NM=(11.5,6.7),EL=(10,10),SW=(13,6.8),Z=(4,1.8),TVS=(5.6,3.6),XH=(17.6,6.8),PH=(6,6),PTC=(3.2,1.6),RS=(6.4,3.2),C=(1.6,.8),R=(1.6,.8),U2=(1.6,.8),U1=(2,1.25),U10=(3.2,1.6),U22=(2,1.25),TA=(3.5,2.8),H2=(5.08,2.54),H3=(7.62,2.54),H4F=(10.16,2.54),H4I=(10.16,2.54),H4=(10.16,2.54),H5=(12.7,2.54),MCU=(16,16),DRV=(4,4),IMU=(3,2.5),BUCK=(3,3),BUF=(5,6.4),KEY=(5,3),XTAL=(3.2,2.5),LDO=(7.2,6.5),L=(7.5,7.5))[k]
 if d['a']%180:w,h=h,w
 if k=='XT':x-=3.85
 if k=='XH':y+=.5
 if k=='H4F':w,h=28,27;y+=11
 geo=box(x-w/2,y-h/2,x+w/2,y+h/2)
 if k=='EL':geo=Point(x,y).buffer(5)
 assert box(-5.6 if k=='XT' else 0,0,W,H).covers(geo),ref
 for hx,hy in holes:assert geo.distance(Point(hx,hy))>=3,(ref,hx,hy)
 bodies[ref]=geo
assert W<=100 and H<=100 and W-bodies['J1'].bounds[0]<=100
for (i,a),(j,b) in combinations(bodies.items(),2):
 assert a.distance(b)>=.19,(i,j,a.distance(b))
for ref,j,num,n,x,y,w,h,t in pads():
 for i,g in bodies.items():
    if i!=ref:assert not g.intersects(box(x-w/2,y-h/2,x+w/2,y+h/2)),(ref,num,i)
print('PASS   173 package envelopes and all foreign pads')
