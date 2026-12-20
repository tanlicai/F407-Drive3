from power import *
import subprocess,sys
keys=['-','GND','VM','3V3','5V']
P=list(pads())
for _,_,_,n,*_ in P:
    if n not in keys: keys.append(n)
lines=[]
for i,j,num,n,x,y,w,h,t in P:
    include=True
    if i in ('Q1','Q2') and n in ('VM','FUSED'):include=False
    if i.startswith('Q') and len(i)>2 and n in ('VM','MA'+i[1],'MB'+i[1],'SP'+i[1]):include=False
    if i.startswith('RS') or i.startswith('M') and num in ['1','6']:include=False
    if i=='U3' and num in ('1','2','3','11','12','13'):include=False
    if i in ['U10','U11','U12'] and num in ('7','8'):include=False
    if i=='U9' and num in ('57','32','38','39'):include=False
    if i=='L1' or (i.startswith('JS') and num=='2'):include=False
    if i in ('F1','F2','D3'):include=False
    if i=='D2' or i=='J1' and num=='3':include=False
    if n in ('CPL1','CPH1','CPL2','CPH2','VCP'):include=False
    if i=='U3' and num=='1':
        x=28.74;y=84.19;w=2.52;h=1.36
    lines.append(('pad',keys.index(n) or -1,0 if t else 1,w,x,y,h,int(include)))

    if n!='-' and i in ['U1','U8','U9','U10','U11','U7','U12'] and max(w,h)<2:
        b=parts[i]
        f=0.8 if i=='U1' else (.85 if i=='U8' else .5)
        dx=f*(1 if x>b['x'] else -1) if w>h else 0
        dy=f*(1 if y>b['y'] else -1) if w<h else 0
        lines.append(('guard',keys.index(n),1,.13,x,y,x+dx,y+dy))
for x,y in holes:lines.append(('pad',-1,0,5.8,x,y,5.8,0))
for x,y,w,h in [(59.5,53.5,1.2,3.2),(64.5,52.5,11.2,1.2),(69.5,58.55,1.2,13.3),(64.5,64.6,11.2,1.2),(59.5,63.45,1.2,3.5)]:
    lines.append(('pad',-1,0,w+.6,x,y,h+.6,0))
for n,l,w,*xy in traces:lines.append(('line',keys.index(n),l,w,*xy))
for n,x,y,d,h in vias:lines.append(('via',keys.index(n),0,d,x,y,x,y))
def priority(n):
    if n in sys.argv[1:]:return 0.5+sys.argv.index(n)*.01
    if n in ['VM','GND']:return 0
    if n.startswith(('OSC','VCAP','BST','MA','MB','SP','CH','CL','CP','FB')):return 1
    if n in ['3V3','5V']:return 2.01
    p=[a[4:6] for a in P if a[3]==n]
    return 2+(max(x for x,y in p)-min(x for x,y in p)+max(y for x,y in p)-min(y for x,y in p))/100
for n in sorted(keys[1:],key=priority):lines.append(('order',keys.index(n)))
r=subprocess.run(['.work/route.exe'],input=''.join(' '.join(map(str,s))+'\n' for s in lines),stdout=subprocess.PIPE,stderr=open('.work/report','w'),text=True,check=True)
if 'conflicts 0 retry 0' not in Path('.work/report').read_text():raise RuntimeError('Routing conflicts remain, see .work/report')
if 'open ' in Path('.work/report').read_text().split('0 conflicts')[0]:raise RuntimeError('Unrouted plane pad')
for l in r.stdout.splitlines():
    i,z,w,x,y,u,v=map(float,l.split());n=keys[int(i)]
    if z:traces.append((n,int(z),w,x,y,u,v))
    else:vias.append((n,x,y,w,.3))
print(len(traces),'tracks',len(vias),'vias')
# Preserve the dedicated power paths. Increase other supply, gate and
# sense tracks up to the clearance available along each whole segment.
from shapely.geometry import LineString,Point,box,Polygon
from shapely import STRtree
fixed=[]
for ref,j,num,n,x,y,w,h,t in P:
    shape=lib[parts[ref]['pkg']]['pads'][j][4]
    g=box(x-w/2,y-h/2,x+w/2,y+h/2)
    if shape['padType']=='POLYGON':
        xy=[v for v in shape['path'] if type(v)!=str]
        g=Polygon([(parts[ref]['x']+u*.0254,parts[ref]['y']-v*.0254)for u,v in zip(xy[::2],xy[1::2])]).buffer(0)
    fixed.append((n,0 if t else 1,g))
fixed.extend((n,0,Point(x,y).buffer(d/2))for n,x,y,d,h in vias)
fixed.extend(('-',0,Point(x,y).buffer(3))for x,y in holes)
fixed.append(('-',0,Polygon(slot).buffer(.25)))
for rail in [True,False]:
    geometries=fixed+[(n,l,LineString([(x,y),(u,v)]).buffer(w/2)) for n,l,w,x,y,u,v in traces]
    tree=STRtree([g for n,l,g in geometries])
    for i,(n,l,w,x,y,u,v) in enumerate(traces):
        if w>.235 or n.startswith(('SP','CPL','CPH','VCP','VFB','BST')):continue
        is_rail=n in ('3V3','5V','GND','VM','5V_L')
        if is_rail!=rail:continue
        centre=LineString([(x,y),(u,v)])
        targets=(.8,.65,.5,.4,.32,.25,.2,.16) if rail else ((.25,.2,.16) if n.startswith(('GA','GB','MA','MB')) else (.16,))
        limit=2*min(x,y,u,v,W-x,H-y,W-u,H-v)-1
        for k in tree.query(centre,predicate='dwithin',distance=.75):
            other,layer,g=geometries[k]
            if other!=n and layer in (0,l):
                d=centre.distance(g)-.165
                # Two neighbours in the same pass can both expand.
                if k>=len(fixed) and (other in ('3V3','5V','GND','VM','5V_L'))==rail:
                    limit=min(limit,d+w/2)
                else:limit=min(limit,2*d)
        traces[i]=(n,l,next((z for z in targets if limit>=z>w),w),x,y,u,v)
Path('src/routes.json').write_text(json.dumps([traces,vias],separators=(',',':')),encoding='utf8')
