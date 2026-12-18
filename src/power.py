from board import *

# Copper for the switched bus, bridge currents, regulator hot loops and output paths.
traces=[]
vias=[]
def path(net,w,*xy):
    for p,q in zip(xy,xy[1:]):
        traces.append((net,1,w,*p,*q))
def bank(net,x,y,n=3,pitch=1.05):
    for k in range(n):vias.append((net,x+pitch*(k-(n-1)/2),y,.72,.35))
path('BAT',3.2,(13.4,10),(13.4,14),(7.7,14),(7.7,18.5))
path('BAT',3.2,(13.4,14),(19.7,14),(19.7,18.5))
for x in (10,22):
    path('VM',4.8,(x,25.5),(x,30.1))
    for y in (29.4,30.55):bank('VM',x,y,5)
for i,x in enumerate([51,94,137],1):
    for s in [-1,1]:
        u=x+14*s
        bank('VM',u,4.5,4)
        path('VM',3.8,(u,4.5),(u,8.7))
    path('MA'+str(i),1.45,(x-6.25,6),(x-8.8,8.55),(x-8.8,12.4),(x-11.7,15.3),(x-11.7,19),(x-9,21.7))
    path('MB'+str(i),1.45,(x+6.25,6),(x+8.6,8.35),(x+8.6,21.7),(x+12,21.7),(x+16.3,17.4),(x+16.3,15.3))
    path('SP'+str(i),1.4,(x-6.7,28.3),(x+3,28.3),(x+5.35,25.95),(x+10,25.95),(x+11.3,27.25),(x+11.3,28.3))
    bank('GND',x,32.1,4)
    path('GND',2.9,(x,32.1),(x,34.1))
for i,(x,y) in enumerate([(31,61),(21,95),(49,95),(111,95)]):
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
    else:path('5V',.86,(x-3.8,y+7),(x-3.8,y+13),(x-1.8,y+15),(39,y+15),(39,70))
path('GND',.32,(74.2,88),(75.6,88))
vias.append(('GND',75.6,88,.55,.3))
