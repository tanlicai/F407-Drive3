from board import *
from hashlib import sha256
from itertools import count
from math import cos,sin,pi

root=Path('F407-Drive3')
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def uid(x):return sha256(('DRIVE3_R1_'+str(x)).encode()).hexdigest()[:16]
tm=1797611000000
def doc(t,key,**fields):
    global rows,seq,base
    base=key
    seq=count(1)
    rows=[enc(dict(type='DOCHEAD'))+'||'+enc(dict(docType=t,client=uid('writer'),uuid=uid(key),updateTime=tm,version=str(tm),editVersion='4.1.117',user={}))+'|']
    put('META','META',**fields)
def put(t,id=None,**b):
    k=next(seq)
    if id is None:id=uid(base+str(k))
    if isinstance(id,list):id=enc(id)
    if t in ['RECT','ATTR','TEXT','POLY','COMPONENT','PIN','LINE'] and 'layerId' not in b:b['yAxisDirection']='up'
    if 'zIndex' in b and b['zIndex']==-1:b['zIndex']=k
    rows.append(enc(dict(type=t,ticket=k,id=id))+'||'+enc(b)+'|')
    return id
def unit(n):return round(n/.0254,4)
def save(path,chunks):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('\n'.join(chunks).rstrip('|'),encoding='utf8',newline='\n')
def pinmap(b):
    k=b['pkg'];N=len(b['nets'])
    if k in ['R','C','U1','U2','U10','U22','TA','EL','RS','L','TVS','Z','PTC','KEY','PTCMAIN','SMA','SMC','BEAD','CM','POL','LG','LR','LY']:
        return 14,8,[(1,-30,0),(2,30,0)]
    p=list(range(1,N+1))
    left,right=p,[];step=25;w=50
    if k=='MCU':
        left=[6,11,19,28,50,75,100,22,21,20,10,27,74,99,49,73,12,13,14,94,37,72,76,68,69,92,93,51,52,53,54,36,15,16,17,18,23,24,25,31,32,59,60,63,64,40,42,44,45,39]
        right=[41,43,55,56,57]+[a for a in p if a not in left+[41,43,55,56,57]]
        w=100;step=18
    if k=='DRV':
        left=[38,39,37,35,36,33,34,55,56,1,2,3,4,5,6,7,8,9,14,10,11,12,13,15,16,17,18,40,57]
        right=[53,52,51,48,49,50,46,45,44,26,27,28,24,23,22,19,20,21,29,30,31,41,42,43,25,47,32,54]
        w=110;step=27
    if k=='INA':left,right=[8,7,1,4],[2,3,6,5];w=65;step=35
    if k=='NAND':left,right=[1,3,6],[5,4,2];w=45;step=32
    if k=='BUF':left=[1,3,5,9,11,13,14];right=[2,4,6,8,10,12,7];w=65;step=30
    if k=='IMU':left=[8,5,6,7,9,2,3];right=[12,13,14,1,4,10,11];w=65;step=30
    if k=='BUCK':left=[1,6,5,4,10,3,11];right=[13,2,12,8,7,9];w=75;step=28
    if k=='LDO':left,right=[3,1],[2,4]
    if k=='XTAL':left,right=[1,2],[3,4]
    if k in ['PM','NM']:left,right=[1],[2,3];w=35;step=50
    if k=='XT':left=[3,4,1,2]
    if k.startswith('H') or k in ['XH','PH','SW','XT']:w=40
    return w,(max(len(left),len(right))-1)*step/2+17,[(a,side*(w+20),round((i-(len(group)-1)/2)*step/5)*5) for side,group in [(-1,left),(1,right)]for i,a in enumerate(group)]
ink='#143653';navy='#123754';teal='#007975';blue='#1B52AC';green='#137653';grey='#557086'
def font(size,color,align):
    return dict(fontSize=size,fontFamily=None,fontWeight=False,color=color,align=align,rotation=0,underline=False,italic=False,strikeout=False,fillColor=None)
def attr(parent,k,v,x=None,y=None,align='LEFT_MIDDLE',size=12,col=ink,part=None):
    f=font(size,col,align)
    if part:f['partId']=part
    put('ATTR',parentId=parent,key=k,value=str(v),keyVisible=False,valueVisible=x!=None,x=x,y=None if y==None else -y,locked=False,zIndex=-1,**f)
def pen(col=ink,w=1):return dict(locked=False,zIndex=-1,strokeColor=col,strokeStyle='SOLID',strokeWidth=w,fillColor=None,fillStyle='NONE')
def rect(x,y,x2,y2,col=ink,width=1,**kw):
    put('RECT',dotX1=x,dotY1=-y2,dotX2=x2,dotY2=-y,radiusX=0,radiusY=0,rotation=0,**pen(col,width),**kw)
def poly(*points,col=ink,width=1,**kw):
    put('POLY',points=[dict(x=x,y=-y) for x,y in points],closed=False,**pen(col,width),**kw)
def text(x,y,s,size=14,col=ink,align='LEFT_MIDDLE'):
    put('TEXT',x=x,y=-y,value=s,locked=False,zIndex=-1,**font(size,col,align))
def symbol(b):
    k=b['pkg'];pid='pid'+uid(k)[:13]
    doc('SYMBOL','S'+k,title='D3_'+k,description='',source='',docType=2,tags=[])
    put('CANVAS','CANVAS',originX=0,originY=0)
    w,h,P=pinmap(b);simple=w==14
    put('PART',pid,title='',BBOX=[-w,-h,w,h])
    def line(*p):poly(*p,partId=pid,width=1.6)
    if k in ['C','U1','U2','U10','U22','TA','EL','CM','POL']:
        line((-14,0),(-3,0));line((3,0),(14,0));line((-3,-9),(-3,9));line((3,-9),(3,9))
        if k in ['EL','TA','POL']:line((-12,-6),(-6,-6));line((-9,-9),(-9,-3))
    elif k in ('LR','LG','LY'):
        line((-14,0),(-7,0),(-7,-7),(7,0),(-7,7),(-7,0));line((7,-7),(7,7));line((7,0),(14,0))
        for i in (-3,2):line((i,-7),(i+5,-12),(i+2,-12))
    elif k in ('PTC','PTCMAIN'):
        rect(-13,-5,13,5,width=1.3,partId=pid);line((-14,0),(14,0))
    elif k in ['Z','TVS','SMA','SMC']:
        line((-14,0),(14,0));line((-10,-8),(-8,-8),(-8,8),(-6,8));line((8,-8),(-8,0),(8,8),(8,-8))
    elif k=='KEY':
        line((-14,0),(-10,0),(9,-8));line((9,0),(14,0))
    elif k in ['L','BEAD']:
        line(*[(i-14,-round(7*abs(sin(i*pi/7)),2))for i in range(29)])
    elif k in ('PM','NM'):
        line((-35,0),(-16,0));line((-16,-16),(-16,16))
        for v in [-14,0,14]:line((-10,v-4),(-10,v+4))
        line((-10,-14),(8,-14),(8,-25),(35,-25))
        line((-10,14),(8,14),(8,25),(35,25))
        line((-10,0),(8,0),(8,14))
        if k=='NM':line((-3,-4),(-9,0),(-3,4))
        else:line((-7,-4),(-1,0),(-7,4))
    else:rect(-w,-h,w,h,width=1.5,partId=pid)
    for num,x,y in P:
        d=1 if x<0 else -1
        pin=put('PIN',uid('pin'+k+str(num)),partId=pid,locked=False,zIndex=-1,x=x,y=-y,length=abs(x)-w,rotation=0 if x<0 else 180,color=ink,display=True,pinShape='NONE')
        attr(pin,'Pin Number',num,None if simple else x+d*9,y-6,'CENTER_MIDDLE',9.5,grey,pid)
        attr(pin,'Pin Name',b['pins'][num-1],None if simple or k in ['NM','PM'] else d*(-w+6),y,'LEFT_MIDDLE' if d>0 else 'RIGHT_MIDDLE',12,ink,pid)
        attr(pin,'Pin Type','Passive',part=pid)
    return rows
def devicekey(ref):return 'D'+parts[ref]['pkg']+'_'+parts[ref]['value']
order=json.loads(Path(__file__).with_name('order.json').read_text(encoding='utf8'))
def device(ref):
    b=parts[ref];k=b['pkg'];d=lib[k];val=b['value']
    a={'Symbol':uid('S'+k),'Footprint':uid('F'+k),'Designator':ref.rstrip('0123456789')+'?','Name':'={Manufacturer Part}','Value':val,'Add into BOM':'yes','Convert to PCB':'yes'}
    code,mpn,mfr,src,name,value=order[devicekey(ref)[1:]]
    a.update({'Value':value,'Name':name,'Function':val,'Manufacturer Part':mpn,'Manufacturer':mfr,'Supplier Part':code,'Supplier':'LCSC'})
    doc('DEVICE',devicekey(ref),title='D3_'+k+'_'+val.replace('/','_'),attributes=a,source=src,images=[],tags=[])
    return rows
def layer(i,t,name,col):
    put('LAYER',['LAYER',i],layerId=i,layerType=t,layerName=name,use=True,show=True,locked=False,activeColor=col,inactiveColor=col,activateTransparency=1,inactiveTransparency=1)
def canvas(pcb=False):
    put('CANVAS','CANVAS',originX=0,originY=0,unit='mm',gridXSize=10,gridYSize=10,snapXSize=1,snapYSize=1,gridType='NONE',multiGridType='NONE',highlightValue=.5,layerBrightness='NORMAL')
    for i,t in enumerate('TOP BOTTOM TOP_SILK BOT_SILK TOP_SOLDER_MASK BOT_SOLDER_MASK TOP_PASTE_MASK BOT_PASTE_MASK TOP_ASSEMBLY BOT_ASSEMBLY OUTLINE MULTI DOCUMENT MECHANICAL'.split(),1):
        layer(i,t,t.title(),['#DD4141','#3564C9','#EDC954','#61C50C','#9856C2','#A763CA','#888888','#999999','#eeeeee','#eeeeee','#d766d8','#b38a55','#eeeeee','#aaaaaa'][i-1])
    if pcb:
        layer(15,'SIGNAL','L2 GND','#9D9956');layer(16,'SIGNAL','L3 VM','#168365')
        for i in range(361,364):layer(i,'SUBSTRATE','FR4-'+str(i-360),'#000000')
        for i,z,t in [(3,1,0),(7,2,0),(5,3,.394),(1,1000,1.378),(361,1001,8),(15,1002,1.378),(362,1003,40.7),(16,1004,1.378),(363,1005,8),(2,9000,1.378),(6,10000,.394),(8,10001,0),(4,10002,0)]:
            put('LAYER_PHYS',['LAYER_PHYS',i],material='FR4' if i>=361 else None,thickness=t,permittivity=4.5 if i>=361 else None,lossTangent=0.02 if i>=361 else None,isKeepIsland=True,zIndex=z)
def copper(layerId,n=''):
    return dict(groupId=0,locked=False,zIndex=-1,netName=n,layerId=layerId)
def pad(i,num,x,y,a,shape,hole,ra,plated=True,paste=None):
    put('PAD',i,num=num,centerX=x,centerY=y,padAngle=a,hole=hole,defaultPad=shape,specialPad=[],padOffsetX=0,padOffsetY=0,relativeAngle=ra,plated=plated,padType='NORMAL',topSolderExpansion=1.6,bottomSolderExpansion=1.6,topPasteExpansion=paste,bottomPasteExpansion=paste,connectMode='DIRECT' if hole and plated else None,spokeSpace=None,spokeWidth=None,spokeAngle=None,padLen=0,**copper(12 if hole else 1))
def footprint(k):
    d=lib[k];doc('FOOTPRINT','F'+k,title=d['title'],description='',source='',tags=[])
    canvas()
    for j,p in enumerate(d['pads']):
        paste=None
        if (k,p[0]) in [('BUCK','1'),('DRV','57')]:paste=-3937
        if k=='BUCK' and p[0] in ['2','12']:paste=unit(-.047)
        if k=='BUCK' and p[0] in ['3','11']:paste=unit(-.06)
        if k=='DRV' and p[0]=='57':
            half=unit(2.6)
            p=list(p)
            p[4]=dict(padType='POLYGON',path=[-half,-half,'L',half,-half,half,half,-half,half,-half,-half])
        pad('p'+str(j),*p,paste=paste)
    def stencil(pts):
        path=[unit(pts[0][0]),unit(pts[0][1]),'L']
        for x,y in pts[1:]+pts[:1]:path.extend((unit(x),unit(y)))
        put('FILL',width=0,fillStyle='SOLID',path=[path],isBridgingCopper=False,networkList=[],refs=[],**copper(7))
    if k=='BUCK':
        # Two windows within the chamfered VAB pin 1, preserving the edge to VBST.
        stencil([(-1.43,1.21),(-.34,1.21),(-.34,2.40),(-1.43,2.40)])
        stencil([(-.16,1.21),(.41,1.21),(.90,1.70),(.90,2.40),(-.16,2.40)])
    if k=='DRV':
        # TI RVJ0056A stencil pattern, 1.07 mm square on 1.27 mm pitch.
        for x in (-1.905,-.635,.635,1.905):
            for y in (-1.905,-.635,.635,1.905):
                stencil([(x-.535,y-.535),(x+.535,y-.535),(x+.535,y+.535),(x-.535,y+.535)])
    for width,path in d['silk']:
        put('POLY',width=width,path=path,polyType='NORMAL',**copper(3))
    return rows
seen=set()
def library(refs):
    out=[]
    for ref in refs:
        b=parts[ref];k=b['pkg']
        if k not in seen:
            out.extend(symbol(b));out.extend(footprint(k));seen.add(k)
        if devicekey(ref) not in seen:out.extend(device(ref));seen.add(devicekey(ref))
    return out

def note(x,y,lines):
    for i,s in enumerate(lines):text(x,y+i*26,s,14,grey)
def zone(x,y,u,v,title):
    rect(x,y,u,v,'#A2B8C4',.7)
    text(x+17,y+22,title,17,teal)
    poly((x+15,y+40),(u-15,y+40),col='#C0CDD3',width=.6)
def wire(n,p,q,align=None,bends=()):
    w=put('WIRE',zIndex=-1)
    for a,b in zip((p,*bends),(*bends,q)):
        put('LINE',lineGroup=w,startX=a[0],startY=-a[1],endX=b[0],endY=-b[1],strokeColor=green,strokeWidth=1.1,strokeStyle='SOLID',fillColor=None,fillStyle='NONE')
    attr(w,'NET',n,q[0] if align else None,q[1]-7,align or 'LEFT_BOTTOM',12,blue)
def place(ref,x,y,omit=()):
    x,y=round(x/5)*5,round(y/5)*5
    b=parts[ref];k=b['pkg'];placed.add(ref);w,h,P=pinmap(b)
    id=put('COMPONENT',uid('sch'+ref),partId='pid'+uid(k)[:13],x=x,y=-y,rotation=0,isMirror=False,attrs={'Footprints':'[]','Devices':'[]','Symbols':'[]','pinClass':{},'differentialPairClass':{}},zIndex=-1)
    for key,value in [('Symbol',uid('S'+k)),('Device',uid(devicekey(ref))),('Footprint',uid('F'+k)),('Unique ID',uid(ref))]:
        attr(id,key,value)
    attr(id,'Designator',ref,x,y-h-11,'CENTER_MIDDLE',14,ink)
    attr(id,'Name',order[devicekey(ref)[1:]][4])
    attr(id,'Function',b['value'],x,y+h+12,'CENTER_MIDDLE',13,ink)
    for num,u,v in P:
        n=b['nets'][num-1];a=x+u;t=y+v;d=1 if u>0 else -1
        if num in omit:continue
        if n=='-':
            attr(id+'-'+uid('pin'+k+str(num)),'NO_CONNECT','yes',a,t,'LEFT_BOTTOM')
        else:wire(n,(a,t),(a+d*(70 if k=='MCU' else 60),t),'RIGHT_MIDDLE' if d==1 else 'LEFT_MIDDLE')
def pair(ref1,ref2,x,y):
    x,y=round(x/5)*5,round(y/5)*5
    place(ref1,x,y,[2]);place(ref2,x+190,y,[1])
    n=parts[ref1]['nets'][1];assert n==parts[ref2]['nets'][0]
    wire(n,(x+30,y),(x+160,y),'RIGHT_MIDDLE')
    
def stack(x,y,refs,step=72):
    for j,r in enumerate(refs.split()):place(r,x,y+step*j)
def sch(pg):
    global placed
    placed=set()
    name=f'{pg:02d} '+pages[pg-1]
    refs=[r for r,b in parts.items() if b['page']==pg]
    allrows=library(refs)
    doc('SCH_PAGE',name,title=name,schematic=uid('sch'),source='',zIndex=pg)
    put('CANVAS','CANVAS',originX=0,originY=0)
    rect(0,0,1560,1160,ink,1.5)
    text(32,39,name,26,navy)
    text(1525,37,'DRIVE 3    /    STM32F407VET6      •      REV C      /      0'+str(pg)+'   OF   08',16,grey,'RIGHT_MIDDLE')
    poly((28,68),(1532,68),col=teal,width=2)
    text(30,1137,'F407-DRIVE3     /     12 V BRUSHED MOTOR CONTROL',13,grey)
    text(1525,1137,'同名网络跨页相连      ×  预留或未用       /       工程样板 · 待实测',13,grey,'RIGHT_MIDDLE')
    if pg==1:
        zone(25,86,1535,395,'01   电池输入与保护     /     标称 12 V，按满电不高于 12.6 V 设计')
        place('J1',196,230)
        stack(409,179,'F2 D3 D2',74)
        stack(644,179,'D1 R1 R2',74)
        place('SW1',925,219)
        place('Q1',1156,222);place('Q2',1405,222)
        text(861,344,'F2 先于开关。电池端还需独立保险，主板无反接保护。',15,grey)
        zone(25,410,920,752,'02   逻辑供电     /     5V 经磁珠与本地电容滤波，再降至 3V3')
        stack(155,505,'FB1 C6 C3',85)
        place('U2',445,572)
        stack(732,505,'C4 C5',87)
        text(334,702,'5V_L 仅供主控稳压器。大电流 5V 来自第 2 页。',15,grey)
        zone(934,410,1535,752,'03   开关后电压检测    /    PC0')
        pair('R3','R4',1135,530);place('C2',1230,625)
        text(987,698,'VM = 6.6 × VSNS    /    VM 为 12 V 时约 1.82 V',15,grey)
        zone(25,766,705,1110,'04   电源指示    /    上电可见')
        for i in range(3):
            pair('R'+str(70+i),'D'+str(10+i),191,865+82*i)
            text(520,865+82*i,['VM  /  12V','5V  /  总线','3V3  /  逻辑'][i],16,teal)
        zone(720,766,1535,1110,'05   母线储能与小功率 12 V 引出')
        place('C1',856,886);place('F1',1102,886);place('J2',1410,902)
        note(779,1004,['J2 为 PH 2P。F1 标称保持电流 0.75 A，不作动力输出。','板载 TVS 用于瞬态抑制，不能持续吸收制动能量。'])
    if pg==2:
        zone(25,86,1535,470,'01   单路同步降压    /    TPS51388   ·   600 kHz   ·   5 V   ·   12 A 器件等级')
        place('U3',250,288)
        stack(568,190,'C10 C11 C12 C13',69);stack(808,190,'C14 C15 C16 C17',69)
        stack(1058,190,'C18 R13 R14 R15',69)
        place('L1',1377,208)
        note(1204,290,['EN5 同时选择工作频率。','PG5 接 PD8。','BYP 连接 5V 输出。','FBG 接本地地。'])
        zone(25,485,716,824,'02   反馈与前馈    /    VFB = 0.6 V')
        pair('R10','R11',247,609);pair('R12','C27',247,709)
        text(97,782,'0.6 × (1 + 110 / 15) = 5.00 V',16,teal)
        zone(731,485,1535,824,'03   输出储能    /    共用 5V，外接负载电容需计入')
        for j in range(6):place('C'+str(20+j),877+j%3*255,584+j//3*76)
        place('C26',878,748)
        text(1015,752,'标称合计 352 μF，需复核直流偏压降容。',14,grey)
        for i in range(1,4):
            x=25+(i-1)*507
            zone(x,840,x+495,1110,f'0{i+3}   舵机 {i}   /   PA{i-1}   TIM5_CH{i}')
            place('R'+str(i+20),x+120,970);place('JS'+str(i),x+386,973)
            text(x+21,1079,'单路短峰目标 3 A，不能用此口反灌电源。',14,grey)
    if pg==3:
        zone(25,85,560,1110,'01   主控     /     LQFP100')
        place('U1',290,603)
        zone(575,85,1535,410,'02   数字去耦与内核稳压     /     C50 至 C55 分别靠近六组 VDD')
        for i in range(10):place('C'+str(50+i),687+i%4*241,180+i//4*88)
        note(1100,338,['VCAP1 与 VCAP2 各接独立 2.2 µF。','VBAT 接 3V3，未装备用电池。'])
        zone(575,425,1055,742,'03   HSE   /   8 MHz')
        place('Y1',818,554);place('C62',695,665);place('C63',932,665)
        text(604,711,'负载电容按 CL = 12 pF、寄生约 3 pF 估算。',14,grey)
        zone(1070,425,1535,742,'04   模拟供电与复位')
        stack(1185,525,'R50 C60 C61',72);stack(1420,525,'R51 C64 SW2',72)
        zone(575,756,1060,1110,'05   启动选择与驱动使能')
        place('JP1',760,870);place('JP2',982,870)
        place('R52',690,966);place('R53',938,966);place('R54',696,1040)
        note(816,1024,['双开路启动 Flash。','仅短接 JP1 进入系统存储器。','DRV_RUN 默认拉低。'])
        zone(1075,756,1535,1110,'06   SWD 调试口')
        place('J3',1330,919)
        note(1111,1042,['1 脚仅作电平参考，下载器与主板共地。','PA13  SWDIO      /      PA14  SWCLK'])
    if pg==4:
        zone(25,86,759,552,'01   ICM-42688-P    /    SPI2，独立片选')
        place('U7',251,322);stack(594,199,'R55 C65 C66 C67',77)
        text(61,513,'INT1 接 PB1。未使用外部同步，FSYNC 接地。',14,grey)
        zone(775,86,1535,552,'02   串口、I²C 与 0.96 英寸 OLED')
        place('J4',990,258);place('J5',1240,258);place('J6',1470,258)
        for i,n in enumerate(['R56','R57','C69']):place(n,912+i*240,425)
        text(809,510,'J5 与 J6 共用 I2C1。OLED 仅适配 GND / VCC / SCL / SDA 顺序。',14,grey)
        zone(25,568,1010,1110,'03   六路编码器电平转换    /    5 V 输入 → 3.3 V 输出')
        place('U8',266,833)
        for i in range(6):place('R'+str(60+i),592+i%2*249,693+i//2*108)
        place('C68',717,1013)
        text(63,1071,'A、B 同时反相，保留正交相序。开漏输出由 R60 至 R65 上拉。',14,grey)
        zone(1025,568,1535,1110,'04   定时器与信号分配')
        note(1064,665,['ENC 1    PA6  /  PA7           TIM3','ENC 2    PD12  /  PD13       TIM4','ENC 3    PC6  /  PC7           TIM8','','电机 PWM    PE9 / PE11 / PE13    TIM1','方向与桥臂选择    SPI3','舵机              PA0 / PA1 / PA2       TIM5','','USART1      PA9 / PA10    ·    3.3 V TTL','I2C1            PB6 / PB7','SPI2            PB12 至 PB15','','PE14 唤醒，PE8 允许驱动。','详见第 8 页的硬件联锁。'])
    if 5<=pg<=7:
        i=pg-4;j=i*100
        zone(25,86,584,619,'01   独立电流检测    /    通道 '+str(i))
        place('U'+str(i+9),305,275)
        place('R'+str(j),175,451);place('C'+str(j+3),435,451)
        note(63,527,['20 mΩ 分流器两端独立取样，增益 20 V/V。','I'+str(i)+' 送 PC'+str(i)+'。低侧续流时读数不代表电机绕组电流。'])
        zone(602,86,1140,619,'02   外置 N 沟道全桥')
        for m in range(2):
            x=745+m*260
            top='Q'+str(j+2*m+1);low='Q'+str(j+2*m+2)
            place(top,x,245,[3]);place(low,x,460,[2])
            n=parts[top]['nets'][2]
            wire(n,(x+55,270),(x+55,435),'LEFT_MIDDLE',[(x+100,270),(x+100,435)])
        text(634,574,'MA 与 MB 为桥臂中点。两只低侧管共用分流器。',14,grey)
        zone(1156,86,1535,619,'03   电机与编码器     /     直插 6P')
        place('M'+str(i),1387,273)
        note(1190,426,['1   OUT1      /      6   OUT2','2   +5 V         /      5   GND','3   编码器 A   /      4   编码器 B','','目标 2 A 持续、3 A 短峰。','端子温升与插拔方向须实测。'])
        zone(25,635,800,1110,'04   母线去耦与分流器')
        for m in range(3):place('C'+str(j+m),166+m*246,751)
        place('RS'+str(i),166,905)
        note(312,879,['INA301A1 阈值电流典型值 80 μA。','15 kΩ 设定 1.2 V，标称约 3.0 A 触发。','检测到过流后锁存，三路共同关断。'])
        text(68,1041,'三路保护共用 OC_N 与 OC_RST，复位前先撤销 ARM。',15,grey)
        zone(815,635,1535,1110,'05   控制与指示    /    U9 见第 8 页')
        pair('R'+str(74+i),'D'+str(14+i),1060,770)
        a,b=[(8,7),(6,3),(2,1)][i-1]
        note(862,877,[f'MA{i} 对应半桥 {a}，MB{i} 对应半桥 {b}。',f'IN{i} 接 PWM{i}。方向由 SPI 分配，换向前先进入高阻。','指示灯显示 PWM 指令，不能据此判断电机在旋转。','电机口目标持续 2 A，短峰触发点和温升待实测。'])
    if pg==8:
        zone(25,86,614,1110,'01   DRV8718S-Q1    /    8 半桥栅极驱动器')
        place('U9',321,594)
        text(54,1053,'HB4 和 HB5 不使用，上电保持高阻。',15,teal)
        zone(630,86,1535,424,'02   电荷泵与电源旁路    /    外部检测，片内两组放大器不用')
        for j in range(6):place('C'+str(70+j),794+282*(j%3),196+91*(j//3))
        text(662,376,'SPI3   PC10 SCK   /   PC11 MISO   /   PC12 MOSI   /   PD2 CS',15,grey)
        zone(630,440,1535,800,'03   硬件联锁    /    DRVOFF 高电平禁止驱动')
        place('U13',845,605);stack(1166,541,'C76 R80 R81',77);stack(1410,541,'R82 R83',77)
        text(664,747,'DRV_RUN、ARM、OC_N 全高才放行。必须保留默认 DRVOFF 输入模式。',15,grey)
        zone(630,815,1535,1110,'04   电机使能许可与过流指示')
        pair('R73','D13',830,918);pair('R74','D14',830,1032)
        note(1192,907,['M_EN 表示外部硬件许可。','SPI 另需设置 EN_DRV。','','OC 亮表示过流线被拉低。','排除故障后由 PD9 复位。'])
    assert placed==set(refs),placed.symmetric_difference(refs)
    save(root/'sch'/'Drive3'/(name+'.esch2'),allrows+rows)
def project():
    seen.clear()
    board=uid('board');s=uid('sch');pc=uid('pcb')
    profile=dict(boards={board:dict(uuid=board,title='Drive3',zIndex=1)},schematics={s:dict(uuid=s,name='Drive3',board=board,source='',version=str(tm),updateTime=tm)},sheets={},pcbs={pc:dict(uuid=pc,title='Drive3',board=board,parent_uuid='',source='',version=str(tm),updateTime=tm)},panels={},blockSymbols={},owner={'uuid':''},simSchematics={},simulations={})
    for p,title in enumerate(pages,1):
        name=f'{p:02d} '+title
        profile['sheets'][uid(name)]=dict(uuid=uid(name),title=name,schematic_uuid=s,zIndex=p,source='',version=str(tm),updateTime=tm)
        sch(p)
    data=dict(name=root.name,owner_uuid='',creator_uuid='',modifier_uuid='',content='',archive=False,cbb_project=0,thumb='',ticket=1,g_ticket=1,boards=[],block_symbol_attrs_groups={},branch_uuid='',pcb_count=1,format='folder',profile=profile,config=dict(defaultSheet=next(iter(profile['sheets'])),settings={}))
    (root/(root.name+'.eprj3')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')



def lettering(x,y,size):
    return dict(layerId=3,x=unit(x),y=unit(-y),fontFamily='default',fontSize=unit(size),strokeWidth=unit(max(.13,size*.13)),bold=False,italic=False,origin='CENTER_MIDDLE',angle=0,reverse=False,expansion=0,mirror=False,locked=False,zIndex=-1,groupId=0)
def pcb():
    doc('PCB','pcb',board=uid('board'),parent='',title='Drive3',source='',zIndex=None)
    canvas(True)
    put('POLY',width=5,path=['R',0,0,unit(W),unit(H),0,0],polyType='BOARD_OUTLINE',**copper(11))
    path=[unit(slot[0][0]),unit(-slot[0][1]),'L']
    for x,y in slot[1:]+[slot[0]]:path.extend((unit(x),unit(-y)))
    put('FILL',width=0,fillStyle='SOLID',path=[path],isBridgingCopper=False,networkList=[],refs=[],**copper(12))
    for n in sorted({n for b in parts.values() for n in b['nets'] if n!='-'}):
        put('NET',['NET',n],netType=None,specialColor=None,retLine=True,differentialName=None,isPositiveNet=False,equalLengthGroupName=None)
    for i,(x,y) in enumerate(holes):
        h=unit(3.2)
        pad('hole'+str(i),'',unit(x),unit(-y),0,dict(padType='ELLIPSE',width=h,height=h),dict(holeType='ROUND',width=h,height=h),0,False)
    # Reference positions outside pad areas. Keep user-facing connector labels on the perimeter.
    occupied=[(x-w/2-.28,y-h/2-.28,x+w/2+.28,y+h/2+.28) for _,_,_,_,x,y,w,h,_ in pads()]
    def label(x,y,s,h=1.1):
        put('STRING',text=s,**lettering(x,y,h))
        occupied.append((x-.48*h*len(s),y-h,x+.48*h*len(s),y+h))
    occupied.extend((x-3,y-3,x+3,y+3) for x,y in holes)
    label(6.3,59,'12V',1.1)
    label(7,62.6,'+',1.2);label(7,55.4,'-',1.2)
    label(4,48.5,'PWR',.9)
    label(4.7,76,'12V OUT',.88)
    label(8,69.8,'+',1);label(8,73,'-',1)
    for i,x in enumerate(motors,1):
        label(x,.81,'M%d   OUT1  5V  A  B  G  OUT2'%i,.72)
    for i,x in enumerate([29,41,53],1):label(x,97.93,'S%d G 5V P'%i,.8)
    for x,v in [(4,'12V'),(9.5,'5V'),(15,'3V3')]:label(x,79.1,v,.84)
    for i,x in enumerate(motors,1):label(x+8.7,36.9,'M%d PWM'%i,.72)
    label(75,83.65,'M_EN',1);label(85,83.65,'OC',1)
    label(16.3,65.35,'F2 20A',.75)
    for i,t in enumerate(['3V','IO','G','CK','R']):
        label(87.9,45.08-2.54*i,t,.76)
    label(90,31.8,'SWD',.86)
    label(9,97,'BOOT0',.76);label(16,97,'BOOT1',.76)
    label(31.6,76.5,'RST',.78)
    label(64.5,93.5,'UART   G  3V  TX  RX',.81)
    label(80.5,93.5,'I2C   G  3V  C  D',.81)
    label(79,54,'OLED   G  3V  C  D',1)
    put('POLY',width=5,path=['R',unit(65),unit(-48.5),unit(28),unit(27),0,0],polyType='NORMAL',**copper(3))
    label(80.6,56,'F407 / DRIVE 3',1.2)
    label(84.5,74,'REV C  12V',.94)
    label(63,66.45,'IMU',.82)
    occupied.extend([(58.5,51.6,70.4,53.35),(58.5,63.75,70.4,65.5),(68.6,52,70.45,65),(58.5,53,60.4,55.5),(58.5,61.3,60.4,64)])
    occupied.extend([(12.1,61,19.9,64.2),(36.8,52.35,39.1,53.3),(28.8,47.9,39,54.9),(15,61,19,66.1)])
    for b in parts.values():
        x,y,k=b['x'],b['y'],b['pkg']
        w,l={'MCU':(14,14),'DRV':(8,8),'NAND':(3,3.2),'INA':(5,3),'POL':(8,8),'BUCK':(3,3),'IMU':(3,2.5),'EL':(10,10),'XT':(17.3,15.6),'L':(11.3,10),'PM':(7,10),'NM':(7,10),'XH':(17.6,6.9),'LDO':(8,6.6),'SW':(6.8,13),'BUF':(5,6.4),'PH':(7,6),'KEY':(4,3),'XTAL':(3.2,2.5)}.get(k,(0,0))
        if k=='XT':x-=3.85
        if w:occupied.append((x-w/2,y-l/2,x+w/2,y+l/2))
    for ref,b in parts.items():
        x,y,k=b['x'],b['y'],b['pkg'];cid=uid('pcb'+ref)
        a={'Unique ID':uid(ref),'Reuse Block':'','Group ID':'','Channel ID':'','DeviceName':enc(dict(name=b['value'],source='',uuid=uid(devicekey(ref))))}
        put('COMPONENT',cid,groupId=0,layerId=1,x=unit(x),y=unit(-y),angle=b['a'],attrs=a,locked=False,zIndex=-1,pinSwap=False,pinSwapInfo={},footprintPrimitives=True)
        for j,p in enumerate(lib[k]['pads']):
            num=p[0];n=b['nets'][int(num)-1]
            put('PAD_NET',['PAD_NET',cid,num,'p'+str(j)],padNet=n if n!='-' else '',padLen=None,propagationDelay=None,attrsMap={})
        for key,value in [('Footprint',uid('F'+k)),('Device',uid(devicekey(ref))),('Designator',ref)]:
            show=key=='Designator'
            px,py=x,y
            if show:
                w=.30*len(ref)+.21
                for step in range(3,38):
                    found=False
                    for dx,dy in [(0,-1),(0,1),(-1,0),(1,0),(-.8,-.7),(.8,-.7),(-.8,.7),(.8,.7)]:
                        px,py=x+step*dx*.4,y+step*dy*.4
                        if not (w+1<px<W-w-1 and 1.3<py<H-1.3):continue
                        if not any(px+w>l and px-w<r and py+.59>t and py-.59<u for l,t,r,u in occupied):
                            occupied.append((px-w,py-.59,px+w,py+.59));found=True;break
                    if found:break
                if not found:raise ValueError('No space for '+ref)
            put('ATTR',cid+uid(key)[:5],parentId=cid,key=key,value=value,keyVisible=False,valueVisible=show,**lettering(px,py,.8))
    traces,vias=json.loads(Path('src/routes.json').read_text())
    for n,z,w,x,y,u,v in traces:
        # Wider bus sections consist of overlapping conductors within the 100 mil segment limit.
        for off in ([0] if w<=2.5 else [-(w-2.5)/2,0,(w-2.5)/2]):
            dx,dy=(off,0) if x==u else (0,off)
            put('LINE',startX=unit(x+dx),startY=unit(-y-dy),endX=unit(u+dx),endY=unit(-v-dy),width=unit(min(w,2.5)),**copper(z,n))
    for n,x,y,d,h in vias:
        put('VIA',groupId=0,locked=False,zIndex=-1,netName=n,ruleName='',centerX=unit(x),centerY=unit(-y),holeDiameter=unit(h),viaDiameter=unit(d),viaType='NORMAL',topSolderExpansion=None,bottomSolderExpansion=None)
    for i,n in enumerate(['GND','VM']):
        pid=put('POUR',width=.2,name=n,order=i,path=[['R',unit(.5),unit(-.5),unit(W-1),unit(H-1),0,0]],pourType=dict(pourType='SOLID',fineness=6),keepIsland=False,**copper(15+i,n))
        put('POURED',['POURED',pid],pourFill=[])
    save(root/'pcb'/'Drive3.epcb2',rows)
if __name__=='__main__':
    project()
    pcb()
