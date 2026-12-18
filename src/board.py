"""Drive3 circuit and placement. Coordinates in mm, y increases down the board."""
from pathlib import Path
import json
lib=json.loads(Path(__file__).with_name('footprints.json').read_text(encoding='utf8'))
lib['H4I']={**lib['H4'],'title':'HDR-TH_1x4_P2.54_I2C'}
lib['H4F']={**lib['H4'],'title':'SOCKET-TH_1x4_P2.54_OLED'}
W,H=166,116
holes=[(4,4),(162,4),(4,112),(162,112)]
parts={}
pages=['母线与逻辑电源','三路舵机电源','主控与时钟','传感器与接口','电机一','电机二','电机三']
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
add('J1','XT','XT60PW-F','- - BAT GND',17,7,0,'FIX FIX + -')
add('SW1','SW','C319012','- SW_CTL GND',7,42,90,'OFF COM ON')
for i,x in enumerate([10,22],1):
    add('Q'+str(i),'PM','AOD403','P_GATE VM BAT',x,22,-90,'G D S')
r(1,'47k','P_GATE BAT',28,18)
r(2,'1k','P_GATE SW_CTL',28,23,-90)
add('D1','Z','BZT52C12','BAT P_GATE',30,13,90)
add('D2','TVS','SMBJ15A','VM GND',17,34)
c(1,'VM GND',20,41,0,'EL')
add('J2','PH','PH-2.0','AUX12 GND',6,57,90,'+12V GND')
add('F1','PTC','750mA','VM AUX12',13,57,180)
r(3,'56k','VM VB_SNS',92,76)
r(4,'10k','VB_SNS GND',92,78,180)
c(2,'VB_SNS GND',89,77,90)
add('U2','LDO','AMS1117-3.3','GND 3V3 5V 3V3',48,68,180,'GND OUT IN TAB')
c(3,'5V GND',40,70,0,'U10')
c(4,'3V3 GND',56,68,0,'TA')
c(5,'3V3 GND',55,71)
for i,(x,y) in enumerate([(31,61),(21,95),(49,95),(111,95)]):
    page=1 if i==0 else 2
    out='5V' if not i else 'SV'+str(i)
    fb,sw,bt=[n+str(i) for n in ('FB','SW','BST')]
    j=10*(i+1)
    add('U'+str(i+3),'BUCK','TPS56637',f'- {fb} GND - - {sw} {bt} VM GND GND',x,y,0,'EN FB AGND PG NC SW BOOT VIN PGND MODE')
    add('L'+str(i+1),'L','3.3uH',f'{sw} {out}',x-1.5,y+8,180)
    c(j,'VM GND',x+.5,y-3.1,180)
    c(j+1,'VM GND',x+1,y-5.3,180,'U10')
    c(j+2,'VM GND',x+4,y-1,90,'U10')
    c(j+3,f'{bt} {sw}',x+.7,y+2.9,180)
    for m in range(3):c(j+4+m,f'{out} GND',x-7.2-m*2.4,y+8,-90,'U22')
    r(j,'73.2k',f'{out} {fb}',x-5.5,y-.9)
    r(j+1,'10k',f'{fb} GND',x-3.3,y+.95,-90)
    if i:
        r(j+2,'100',f'SERVO{i} S{i}',x+4,y+13)
        add('JS'+str(i),'H3','SERVO '+str(i),f'GND {out} S{i}',x-2,y+16,0,'GND +5V PWM')

page=3
pin_names="""PE2 PE3 PE4 PE5 PE6 VBAT PC13 PC14 PC15 VSS VDD PH0 PH1 NRST PC0 PC1 PC2 PC3 VDD VSSA VREF+ VDDA PA0 PA1 PA2
PA3 VSS VDD PA4 PA5 PA6 PA7 PC4 PC5 PB0 PB1 PB2 PE7 PE8 PE9 PE10 PE11 PE12 PE13 PE14 PE15 PB10 PB11 VCAP1 VDD
PB12 PB13 PB14 PB15 PD8 PD9 PD10 PD11 PD12 PD13 PD14 PD15 PC6 PC7 PC8 PC9 PA8 PA9 PA10 PA11 PA12 PA13 VCAP2 VSS VDD
PA14 PA15 PC10 PC11 PC12 PD0 PD1 PD2 PD3 PD4 PD5 PD6 PD7 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 PE0 PE1 VSS VDD""".split()
io=dict(VBAT='3V3',VDD='3V3',VSS='GND',VSSA='GND',VDDA='VDDA',PH0='OSC_IN',PH1='OSC_OUT',PC0='VB_SNS',PB2='BOOT1',
        PC1='I1',PC2='I2',PC3='I3',PA0='SERVO1',PA1='SERVO2',PA2='SERVO3',PA6='E1A',PA7='E1B',PD12='E2A',PD13='E2B',PC6='E3A',PC7='E3B',
        PE8='DIR1',PE9='PWM1',PE10='DIR2',PE11='PWM2',PE12='DIR3',PE13='PWM3',PE14='DRV_RUN',PD8='FLT1',PD9='FLT2',PD10='FLT3',
        PA9='TX1',PA10='RX1',PA13='SWDIO',PA14='SWCLK',PB6='SCL',PB7='SDA',PB12='IMU_CS',PB13='SCK2',PB14='MISO2',PB15='MOSI2',PB1='IMU_INT')
io['VREF+']='VDDA'
for n in ['NRST','BOOT0','VCAP1','VCAP2']:io[n]=n
add('U1','MCU','STM32F407VET6',[io.get(p,'-') for p in pin_names],82,67,0,' '.join(pin_names))
for k,(x,y,a) in enumerate([(79,77,90),(85,77,90),(92,72,0),(92,61,0),(76,57,90),(72,73,180),(77,77,90)]):
    c(50+k,'3V3 GND',x,y,a)
c(57,'3V3 GND',69,67,0,'U10')
c(58,'VCAP1 GND',92,63,0,'U2')
c(59,'VCAP2 GND',78,57,90,'U2')

r(50,'10R','3V3 VDDA',87,81,-90)
c(60,'VDDA GND',87,77,90)
c(61,'VDDA GND',89,81,-90,'U1')
add('Y1','XTAL','8MHz / 12p','OSC_IN GND OSC_OUT GND',81.5,79,0,'IN CASE OUT CASE')
c(62,'OSC_IN GND',79,81,-90,'C','18p')
c(63,'OSC_OUT GND',84.4,81,-90,'C','18p')
add('SW2','KEY','RESET','NRST GND',72,88)
r(51,'10k','3V3 NRST',73,79)
c(64,'NRST GND',73,81,180)
for i in range(2):
    add('JP'+str(i+1),'H2','BOOT'+str(i),f'3V3 BOOT{i}',61+i*7,85)
    r(52+i,'10k',f'BOOT{i} GND',61+i*7,81)
add('J3','H5','SWD','3V3 SWDIO GND SWCLK NRST',62,57,0,'VTref DIO GND CLK RST')
r(54,'10k','DRV_RUN GND',96,65)
page=4
add('U7','IMU','ICM-42688-P','MISO2 - - IMU_INT 3V3 GND GND 3V3 GND - - IMU_CS SCK2 MOSI2',110,63,0,'SDO RSV RSV INT1 VIO GND RSV VDD FSYNC RSV RSV CS SCK SDI')
c(65,'3V3 GND',109,66,-90)
c(66,'3V3 GND',113,64,-90)
c(67,'3V3 GND',116,64,-90,'U1')
r(55,'10k','3V3 IMU_CS',111,59)
add('U8','BUF','74LVC14A','A1 E1A B1 E1B A2 E2A GND E2B B2 E3A A3 E3B B3 3V3',85,49,0,'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC')
c(68,'3V3 GND',80,46,180)
for i,(k,s) in enumerate([(i,s)for i in range(1,4)for s in 'AB']):
    r(60+i,'4.7k',f'5V {s}{k}',72+i*2.4,49,-90)
add('J4','H4','USART1','GND 3V3 TX1 RX1',128,54,0,'GND VCC TX RX')
add('J5','H4I','I2C1','GND 3V3 SCL SDA',149,54,0,'GND VCC SCL SDA')
add('J6','H4F','OLED 0.96 in','GND 3V3 SCL SDA',139,76,0,'GND VCC SCL SDA')
r(56,'4.7k','3V3 SCL',135,62)
r(57,'4.7k','3V3 SDA',135,64)
c(69,'3V3 GND',135,72)
for i,x in enumerate([51,94,137],1):
    page=i+4
    j=100*i
    def net(ns):return ' '.join(n if n in ['GND','VM','5V','3V3','DRV_RUN','-'] else n+str(i) for n in ns.split())
    add('M'+str(i),'XH','XH-6A / 2.50',net('MA 5V A B GND MB'),x,6,0,'OUT1 VCC A B GND OUT2')
    pins='VM VCP CPH CPL GND VREF AVDD DVDD nFAULT SNSOUT SO IDRIVE nSLEEP EN PH GND GH1 SH1 GL1 SN SP GL2 SH2 GH2 EP'
    add('U'+str(i+8),'DRV','DRV8701E',net('VM CP CH CL GND REF AV DV FLT - SO ID DRV_RUN PWM DIR GND GBH MB GBL GND SP GAL MA GAH GND'),x,39,-90,pins)
    for t,(side,d) in enumerate([('A',-1),('B',1)]):
        add('Q'+str(j+2*t+1),'NM','AOD4184A',net(f'G{side}H VM M{side}'),x+d*14,12,90,'G D S')
        add('Q'+str(j+2*t+2),'NM','AOD4184A',net(f'G{side}L M{side} SP'),x+d*9,25,90,'G D S')
    add('RS'+str(i),'RS','50mR / 2W',net('SP GND'),x,31,-90)
    c(j,'VM GND',x,17,0,'EL')
    c(j+1,'VM GND',x-4,36,180)
    c(j+2,'VM GND',x-8.5,36,0,'U10')
    c(j+3,net('CP VM'),x-5.1,38.3,180,'U1')
    c(j+4,net('CH CL'),x-4,40.7,-90)
    c(j+5,net('AV GND'),x-2,44,-90,'U1')
    c(j+6,net('DV GND'),x+.5,44,-90,'U1')
    r(j, '6.2k',net('AV REF'),x-5,44,180)
    r(j+1,'10k',net('REF GND'),x-8,44,180)
    r(j+2,'200k',net('ID GND'),x+4,45)
    r(j+3,'10k',net('3V3 FLT'),x+8,45)
    r(j+4,'10k',net('SO I'),x+6,42,0)
    r(j+5,'12k',net('I GND'),x+9,42,0)

def pads():
    for ref,b in parts.items():
        for j,(num,u,v,a,shape,h,ra) in enumerate(lib[b['pkg']]['pads']):
            w,l=shape['width']*.0254,shape['height']*.0254
            if (a+b['a'])%180:w,l=l,w
            for _ in range(b['a']//90):u,v=-v,u
            yield ref,j,num,b['nets'][int(num)-1],b['x']+u*.0254,b['y']-v*.0254,w,l,bool(h)




