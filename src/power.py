from board import *

# Copper for the switched bus, bridge currents, regulator hot loops and output paths.
traces=[]
vias=[]
def path(net,w,*xy):
    for p,q in zip(xy,xy[1:]):
        traces.append((net,1,w,*p,*q))
def bank(net,x,y,n=3,pitch=1.05):
    for k in range(n):vias.append((net,x+pitch*(k-(n-1)/2),y,.72,.35))
path('BAT',3.2,(10,62.6),(13.65,62.6),(13.65,68.26),(17.14,68.26))
path('BAT',3.2,(13.65,62.6),(13.65,56.26),(17.14,56.26))
for y in (54,66):
    path('VM',4.8,(24.1,y),(28.7,y))
    for x in (28,29.15):
        for k in range(-2,3):vias.append(('VM',x,y+k*1.05,.72,.35))
for i,x in enumerate(motors,1):
    for s in [-1,1]:
        u=x+10.6*s
        bank('VM',u,7.8,4)
        path('VM',3.4,(u,8.15),(u,11.5))
    path('MA'+str(i),1.45,(x-6.25,3.8),(x-6.25,16),(x-8.3,18.05),(x-8.3,22.9),(x-9,23.6))
    path('MB'+str(i),1.45,(x+6.25,3.8),(x+6.25,20.85),(x+9,23.6),(x+10,23.6),(x+12.9,20.7),(x+12.9,18.1))
    path('SP'+str(i),1.4,(x-6.7,30.6),(x-5,30.6),(x-4.3,29.9),(x+2.3,29.9),(x+3,30.6),(x+5.35,28.25),(x+10,28.25),(x+11.3,29.55),(x+11.3,30.6))
    bank('GND',x,33.75,4)
    path('GND',2.9,(x,33.75),(x,35.8))
for i,(x,y) in enumerate(bucks):
    out='SV'+str(i) if i else '5V'
    sw='SW'+str(i)
    path(sw,.39,(x+.4,y+.8),(x+.4,y+1.9),(x,y+2.3),(x,y+2.9))
    path(sw,.89,(x,y+2.9),(x,y+4.1),(x+.75,y+4.85),(x+.75,y+8))
    path('VM',.58,(x+1.1,y+.1),(x+1.1,y-3.1),(x+2.6,y-4.6),(x+2.6,y-5.3))
    path('VM',.8,(x+1.3,y-.3),(x+2.4,y-.3),(x+3.3,y+.6),(x+4,y+.6))
    bank('VM',x+3.8,y+2.2,2)
    path('VM',1.2,(x+3.8,y+.6),(x+3.8,y+2.2))
    path('GND',.43,(x-.2,y),(x-.2,y-3.1))
    path('GND',.8,(x-.2,y-3.1),(x-.6,y-3.5),(x-.6,y-5.3))
    bank('GND',x-1.8,y-3.1,2)
    path('GND',.7,(x-.2,y-3.1),(x-1.9,y-3.1))
    path(out,1.25,(x-12,y+7),(x-3.8,y+7))
    if i:path(out,1.5,(x-3.8,y+7),(x-3.8,y+12.5),(x-2,y+14.3),(x-2,y+16))
    else:path('5V',.86,(70.2,89),(70.2,93),(71.2,94),(77.4,94),(79.4,92),(79.4,89.8),(80.9,88.3))
path('GND',.32,(31.2,74),(32.6,74))
vias.append(('GND',32.6,74,.55,.3))
