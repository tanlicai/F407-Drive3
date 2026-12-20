"""Drive3 circuit and placement. Coordinates in mm, y increases down the board."""
from pathlib import Path
import json
lib=json.loads(Path(__file__).with_name('footprints.json').read_text(encoding='utf8'))
lib['H4I']=lib['H4']
W,H=94,99
holes=[(4,4),(W-4,4),(4,H-4),(W-4,H-4)]
motors=[17,47,77]
# One continuous through-cut, with a single west-facing neck.
slot=[(58.9,55.1),(58.9,51.9),(70.1,51.9),(70.1,65.2),(58.9,65.2),(58.9,61.7),
      (60.1,61.7),(60.1,64.0),(68.9,64.0),(68.9,53.1),(60.1,53.1),(60.1,55.1)]
parts={}
pages=['母线与逻辑电源','三路舵机电源','主控与时钟','传感器与接口','电机一','电机二','电机三','驱动与联锁']
def add(ref,pkg,value,nets,x,y,a=0,pins=''):
    if isinstance(nets,str):nets=nets.split()
    if not pins:pins=' '.join(str(i+1) for i in range(len(nets)))
    assert ref not in parts and len(pins.split())==len(nets)
    assert set(range(1,len(nets)+1))=={int(p[0]) for p in lib[pkg]['pads']}
    parts[ref]=dict(page=page,pkg=pkg,value=value,nets=nets,pins=pins.split(),x=x,y=y,a=a%360)
def r(i,val,n,x,y,a=0):add('R'+str(i),'R',val,n,x,y,a)
def c(i,n,x,y,a=0,k='C',val=None):
    add('C'+str(i),k,val or dict(C='100n',U1='1u/50V',U2='2.2u',U10='10u/50V',U22='22u/25V',EL='470u/25V',TA='22u/Ta')[k],n,x,y,a)

page=1
add('J1','XT','XT60PW-F','- - BAT GND',7,59,90,'FIX FIX + -')
add('SW1','SW','C319012','- SW_CTL GND',3.7,40,90,'OFF COM ON')
add('F2','PTCMAIN','20A / 451','BAT FUSED',16,62.6)
add('Q1','PM','AOD403','P_GATE VM FUSED',23.5,67.45,-90,'G D S')
add('Q2','PM','AOD403','P_GATE VM FUSED',21.8,54.4,0,'G D S')
r(1,'47k','P_GATE FUSED',19.8,49)
r(2,'1k','P_GATE SW_CTL',10.7,68.5,180)
add('D1','Z','BZT52C12','FUSED P_GATE',14,49,0)
add('D2','SMC','SMCJ13A','VM GND',33.95,51.5)
add('D3','SMA','SMAJ13A','FUSED GND',23.6,59.95)
c(1,'VM GND',33.1,65.7,0,'EL')
add('J2','PH','PH-2.0','AUX12 GND',4,71,90,'+12V GND')
add('F1','PTC','750mA','VM AUX12',10,72,180)
r(3,'56k','VM VB_SNS',60.5,69.5)
r(4,'10k','VB_SNS GND',60.5,71.5,180)
c(2,'VB_SNS GND',57.5,70.5,90)
add('FB1','BEAD','220R @100MHz','5V 5V_L',75.5,73.8,90)
add('U2','LDO','AMS1117-3.3','GND 3V3 5V_L 3V3',80.2,63,0,'GND OUT IN TAB')
c(3,'5V_L GND',86.8,61,-90,'U10')
c(4,'3V3 GND',73.7,62.8,90,'TA')
c(5,'3V3 GND',74.1,67,180)
c(6,'5V_L GND',79,71,0,'U22')
def led(n,k,v,src,dst,x,y,rx,ry):
    r(70+n,v,f'{src} LED{n}',rx,ry)
    add('D'+str(10+n),k,dict(LG='GREEN',LR='RED',LY='AMBER')[k],f'LED{n} {dst}',x,y,180,'A K')
led(0,'LG','6.8k','VM','GND',4,81,4,84)
led(1,'LG','2.2k','5V','GND',9.5,81,9.5,84)
led(2,'LY','1k','3V3','GND',14,77.8,14,80.2)

page=2
add('U3','BUCK','TPS51388','VM SW GND PG5 EN5 EN5 VFB 5V GND VCC5 GND SW BST',29,86,0,
    'VIN SW PGND PG MODE EN FB BYP FBG VCC PGND SW VBST')
add('L1','L','1.5uH','SW 5V',38,82.55)
c(10,'VM GND',25.9,85.2,-90)
for j in range(5):c(11+j,'VM GND',23.45-j*2.25,84.9,-90,'U10')
c(16,'VCC5 GND',31.7,88,-90,'U2')
c(17,'BST SW',31.7,83.5,90)
c(18,'5V GND',27.1,89.7,90,'U1')
for j in range(6):c(20+j,'5V GND',45.3+2.55*j,84.5,-90,'CM','22u/25V')
c(26,'5V GND',64,84.5,-90,'POL','220u/16V')
r(10,'110k','5V VFB',37.35,90,180)
r(11,'15k','VFB GND',29.6,89.93,180)
r(12,'1k','5V FF',37.35,88.15,180)
c(27,'FF VFB',34.85,88.68,180,'C','470p')
r(13,'30.1k','VM EN5',25,88.55)
r(14,'10k','EN5 GND',25,90.6)
r(15,'10k','3V3 PG5',22,89.6)
for i,x in enumerate([29,41,53],1):
    add('JS'+str(i),'H3','SERVO '+str(i),f'GND 5V S{i}',x,95.3,0,'GND +5V PWM')
    r(20+i,'100',f'SERVO{i} S{i}',x+5.6,96.25 if i<3 else 91.4)
page=3
pin_names="""PE2 PE3 PE4 PE5 PE6 VBAT PC13 PC14 PC15 VSS VDD PH0 PH1 NRST PC0 PC1 PC2 PC3 VDD VSSA VREF+ VDDA PA0 PA1 PA2
PA3 VSS VDD PA4 PA5 PA6 PA7 PC4 PC5 PB0 PB1 PB2 PE7 PE8 PE9 PE10 PE11 PE12 PE13 PE14 PE15 PB10 PB11 VCAP1 VDD
PB12 PB13 PB14 PB15 PD8 PD9 PD10 PD11 PD12 PD13 PD14 PD15 PC6 PC7 PC8 PC9 PA8 PA9 PA10 PA11 PA12 PA13 VCAP2 VSS VDD
PA14 PA15 PC10 PC11 PC12 PD0 PD1 PD2 PD3 PD4 PD5 PD6 PD7 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 PE0 PE1 VSS VDD""".split()
io=dict(VBAT='3V3',VDD='3V3',VSS='GND',VSSA='GND',VDDA='VDDA',PH0='OSC_IN',PH1='OSC_OUT',PC0='VB_SNS',PB2='BOOT1',
        PC1='I1',PC2='I2',PC3='I3',PA0='SERVO1',PA1='SERVO2',PA2='SERVO3',PA6='E1A',PA7='E1B',PD12='E2A',PD13='E2B',PC6='E3A',PC7='E3B',
        PE8='ARM',PE9='PWM1',PE11='PWM2',PE13='PWM3',PE14='DRV_RUN',PD8='PG5',PD9='OC_RST',PD10='OC_N',
        PC10='SCK3',PC11='MISO3',PC12='MOSI3',PD2='DRV_CS',
        PA9='TX1',PA10='RX1',PA13='SWDIO',PA14='SWCLK',PB6='SCL',PB7='SDA',PB12='IMU_CS',PB13='SCK2',PB14='MISO2',PB15='MOSI2',PB1='IMU_INT')
io['VREF+']='VDDA'
for n in ['NRST','BOOT0','VCAP1','VCAP2']:io[n]=n
add('U1','MCU','STM32F407VET6',[io.get(p,'-') for p in pin_names],47,60,0,' '.join(pin_names))
for k,(x,y,a) in enumerate([(44,70,90),(50,70,90),(57,65,0),(57,54,0),(40,50,90),(38.3,69.9,90),(42,70,90)]):
    c(50+k,'3V3 GND',x,y,a)
c(57,'3V3 GND',34,59,0,'U10')
c(58,'VCAP1 GND',57,56,0,'U2')
c(59,'VCAP2 GND',43,50,90,'U2')

r(50,'10R','3V3 VDDA',52,74,-90)
c(60,'VDDA GND',52,70,90)
c(61,'VDDA GND',55,71.1,0,'U1')
add('Y1','XTAL','8MHz / 12p','OSC_IN GND OSC_OUT GND',46.5,72,0,'IN CASE OUT CASE')
c(62,'OSC_IN GND',44,74,-90,'C','18p')
c(63,'OSC_OUT GND',49.4,74,-90,'C','18p')
add('SW2','KEY','RESET','NRST GND',32,74.2)
r(51,'10k','3V3 NRST',40.1,70.1,90)
c(64,'NRST GND',40.3,72.5,180)
for i in range(2):
    add('JP'+str(i+1),'H2','BOOT'+str(i),f'3V3 BOOT{i}',9+i*7,90)
    r(52+i,'10k',f'BOOT{i} GND',9+i*7,94)
add('J3','H5','SWD','3V3 SWDIO GND SWCLK NRST',90.5,40,90,'VTref DIO GND CLK RST')
r(54,'10k','DRV_RUN GND',57.8,60)
page=4
add('U7','IMU','ICM-42688-P','MISO2 - - IMU_INT 3V3 GND GND 3V3 GND - - IMU_CS SCK2 MOSI2',63.2,57.8,0,'SDO RSV RSV INT1 VIO GND RSV VDD FSYNC RSV RSV CS SCK SDI')
c(65,'3V3 GND',62.5,60.8,-90)
c(66,'3V3 GND',66,58.6,-90)
c(67,'3V3 GND',65.8,62,180,'U1')
r(55,'10k','3V3 IMU_CS',63.2,54.5)
add('U8','BUF','74LVC14A','A1 E1A B1 E1B A2 E2A GND E2B B2 E3A A3 E3B B3 3V3',32.5,36.5,0,'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC')
c(68,'3V3 GND',28,33.8,180)
for i,(k,s) in enumerate([(i,s)for i in range(1,4)for s in 'AB']):
    r(60+i,'4.7k',f'5V {s}{k}',30.2+i%3*2.4,42.5+i//3*3.1,-90)
add('J4','H4','USART1','GND 3V3 TX1 RX1',64.5,96,0,'GND VCC TX RX')
add('J5','H4I','I2C1','GND 3V3 SCL SDA',80.5,96,0,'GND VCC SCL SDA')
add('J6','H4F','OLED 0.96 in','GND 3V3 SCL SDA',79,51,0,'GND VCC SCL SDA')
r(56,'4.7k','3V3 SCL',87,79)
r(57,'4.7k','3V3 SDA',90.5,79)
c(69,'3V3 GND',72.6,50.5)
for i,x in enumerate(motors,1):
    page=i+4
    j=100*i
    def net(ns):return ' '.join(n if n in ['GND','VM','5V','3V3','DRV_RUN','-'] else n+str(i) for n in ns.split())
    add('M'+str(i),'XH','XH-6A / 2.50',net('MA 5V A B GND MB'),x,3.8,0,'OUT1 VCC A B GND OUT2')
    for t,(side,d) in enumerate([('A',-1),('B',1)]):
        add('Q'+str(j+2*t+1),'NM','AOD4184A',net(f'G{side}H VM M{side}'),x+d*10.6,14.55,90,'G D S')
        add('Q'+str(j+2*t+2),'NM','AOD4184A',net(f'G{side}L M{side} SP'),x+d*9,27.3,90,'G D S')
    add('RS'+str(i),'RS','20mR / 2W',net('SP GND'),x,32.7,-90)
    c(j,'VM GND',x,15.1,0,'EL')
    c(j+1,'VM GND',x+3.4,9,0)
    c(j+2,'VM GND',x+2.6,24.25,0,'U10')
    add('U'+str(9+i),'INA','INA301A1',f'3V3 I{i} LIM{i} GND OC_RST OC_N GND SP{i}',x-5.65,35.5,-90,'VS OUT LIMIT GND RESET ALERT- IN- IN+')
    c(j+3,'3V3 GND',x-9.27,35.3,-90)
    r(j,'15k',net('LIM GND'),x-7.65,38.5)
    led(4+i,'LY','1k','PWM'+str(i),'GND',x+9.5,38.6,x+9.5,41.3)
page=8
dn='SCLK SDI SDO IN1 IN2 IN3 IN4 nSLEEP DRVOFF AREF AGND SO1 SO2 BRAKE SP1 SN1 SP2 SN2 GL1 SH1 GH1 GH2 SH2 GL2 PGND1 GL3 SH3 GH3 GH4 SH4 GL4 GND CP2L CP2H CP1L CP1H VCP PVDD DRAIN NC GL5 SH5 GH5 GH6 SH6 GL6 PGND2 GL7 SH7 GH7 GH8 SH8 GL8 DGND DVDD nSCS EP'
add('U9','DRV','DRV8718S-Q1',
    'SCK3 MOSI3 MISO3 PWM1 PWM2 PWM3 GND DRV_RUN DRVOFF GND GND - - GND GND GND GND GND '
    'GBL3 MB3 GBH3 GAH3 MA3 GAL3 GND GBL2 MB2 GBH2 - - - GND CPL2 CPH2 CPL1 CPH1 VCP VM VM - '
    '- - - GAH2 MA2 GAL2 GND GBL1 MB1 GBH1 GAH1 MA1 GAL1 GND 3V3 DRV_CS GND',47,44.1,90,dn)
c(70,'CPL2 CPH2',49.8,37.4,180)
c(71,'CPL1 CPH1',47,37.85,180)
c(72,'VCP VM',43.95,38.2,180,'U1')
c(73,'VM GND',41.45,38.35,90)
c(74,'VM GND',38.1,40.35,180,'U10')
c(75,'3V3 GND',38.7,45.9,180,'U1')
add('U13','NAND','74LVC1G10','ARM GND DRV_RUN DRVOFF 3V3 OC_N',61.8,42,0,'A GND B Y VCC C')
c(76,'3V3 GND',62.2,39.1)
r(80,'10k','ARM GND',61,45)
r(81,'4.7k','3V3 OC_N',65.2,41.2)
r(82,'10k','3V3 OC_RST',65.2,43.5)
r(83,'10k','3V3 DRV_CS',34.25,47.85)
led(3,'LY','1k','3V3','DRVOFF',75,86,75,89)
led(4,'LR','2.2k','3V3','OC_N',85,86,85,89)

def pads():
    for ref,b in parts.items():
        for j,(num,u,v,a,shape,h,ra) in enumerate(lib[b['pkg']]['pads']):
            if shape['padType']=='POLYGON':
                path=[v for v in shape['path'] if type(v)!=str]
                w,l=[2*max(abs(q-c)for q in path[t::2])*.0254 for t,c in enumerate((u,v))]
            else:w,l=shape['width']*.0254,shape['height']*.0254
            if (a+b['a'])%180:w,l=l,w
            for _ in range(b['a']//90):u,v=-v,u
            yield ref,j,num,b['nets'][int(num)-1],b['x']+u*.0254,b['y']-v*.0254,w,l,bool(h)
