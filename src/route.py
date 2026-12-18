from power import *
import subprocess,sys
keys=['-','GND','VM','3V3','5V']
P=list(pads())
for _,_,_,n,*_ in P:
    if n not in keys: keys.append(n)
lines=[]
for i,j,num,n,x,y,w,h,t in P:
    include=True
    if i in ('Q1','Q2') and n in ('VM','BAT'):include=False
    if i.startswith('Q') and len(i)>2 and n in ('VM','MA'+i[1],'MB'+i[1],'SP'+i[1]):include=False
    if i.startswith('RS') or i.startswith('M') and num in ['1','6']:include=False
    if i in ['U3','U4','U5','U6'] and num in ('6','8','9'):include=False
    if i.startswith('L') and num=='1':include=False
    if i.startswith('JS') and num=='2':include=False
    lines.append(('pad',keys.index(n) or -1,0 if t else 1,w,x,y,h,int(include)))

    if n!='-' and i in ['U1','U8','U9','U10','U11','U7'] and max(w,h)<2:
        b=parts[i]
        f=0.8 if i=='U1' else (.85 if i=='U8' else .5)
        dx=f*(1 if x>b['x'] else -1) if w>h else 0
        dy=f*(1 if y>b['y'] else -1) if w<h else 0
        lines.append(('guard',keys.index(n),1,.13,x,y,x+dx,y+dy))
for x,y in holes:lines.append(('pad',-1,0,5.8,x,y,5.8,0))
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
for l in r.stdout.splitlines():
    i,z,w,x,y,u,v=map(float,l.split());n=keys[int(i)]
    if z:traces.append((n,int(z),w,x,y,u,v))
    else:vias.append((n,x,y,w,.3))
print(len(traces),'tracks',len(vias),'vias')
Path('src/routes.json').write_text(json.dumps([traces,vias],separators=(',',':')),encoding='utf8')
