"""Drive3 circuit and placement. Coordinates in mm, y increases down the board."""
from pathlib import Path
import json
lib=json.loads(Path(__file__).with_name('footprints.json').read_text(encoding='utf8'))
lib['H4I']=lib['H4']
W,H=94,99
holes=[(4,4),(W-4,4),(4,H-4),(W-4,H-4)]
motors=[17,47,77]
bucks=[(74,82),(14.5,79),(34.5,79),(54.5,79)]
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
add('J1','XT','XT60PW-F','- - BAT GND',7,59,90,'FIX FIX + -')
add('SW1','SW','C319012','- SW_CTL GND',3.7,40,90,'OFF COM ON')
for i,y in enumerate([66,54],1):
    add('Q'+str(i),'PM','AOD403','P_GATE VM BAT',20.6,y,0,'G D S')
r(1,'47k','P_GATE BAT',20,49)
r(2,'1k','P_GATE SW_CTL',10.7,68.5,180)
add('D1','Z','BZT52C12','BAT P_GATE',14,49,0)
add('D2','TVS','SMBJ15A','VM GND',33.8,52)
c(1,'VM GND',33.1,65.7,0,'EL')
add('J2','PH','PH-2.0','AUX12 GND',4,71,90,'+12V GND')
add('F1','PTC','750mA','VM AUX12',10,72,180)
r(3,'56k','VM VB_SNS',60.5,69.5)
r(4,'10k','VB_SNS GND',60.5,71.5,180)
c(2,'VB_SNS GND',57.5,70.5,90)
add('U2','LDO','AMS1117-3.3','GND 3V3 5V 3V3',84,86,180,'GND OUT IN TAB')
c(3,'5V GND',81,91,0,'U10')
c(4,'3V3 GND',91,86,90,'TA')
c(5,'3V3 GND',90,82)
for i,(x,y) in enumerate(bucks):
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
add('U1','MCU','STM32F407VET6',[io.get(p,'-') for p in pin_names],47,60,0,' '.join(pin_names))
for k,(x,y,a) in enumerate([(44,70,90),(50,70,90),(57,65,0),(57,54,0),(41,50,90),(38.3,69.9,90),(42,70,90)]):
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
add('SW2','KEY','RESET','NRST GND',29,74)
r(51,'10k','3V3 NRST',40.1,70.1,90)
c(64,'NRST GND',40.3,72.5,180)
for i in range(2):
    add('JP'+str(i+1),'H2','BOOT'+str(i),f'3V3 BOOT{i}',16.7+i*7,71.3)
    r(52+i,'10k',f'BOOT{i} GND',21+i*3.3,75.4)
add('J3','H5','SWD','3V3 SWDIO GND SWCLK NRST',90.5,40,90,'VTref DIO GND CLK RST')
r(54,'10k','DRV_RUN GND',57.8,60)
page=4
add('U7','IMU','ICM-42688-P','MISO2 - - IMU_INT 3V3 GND GND 3V3 GND - - IMU_CS SCK2 MOSI2',62,57,0,'SDO RSV RSV INT1 VIO GND RSV VDD FSYNC RSV RSV CS SCK SDI')
c(65,'3V3 GND',61,60,-90)
c(66,'3V3 GND',64,60,-90)
c(67,'3V3 GND',62.5,63,180,'U1')
r(55,'10k','3V3 IMU_CS',62,53)
add('U8','BUF','74LVC14A','A1 E1A B1 E1B A2 E2A GND E2B B2 E3A A3 E3B B3 3V3',32.5,36.5,0,'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC')
c(68,'3V3 GND',28,33.8,180)
for i,(k,s) in enumerate([(i,s)for i in range(1,4)for s in 'AB']):
    r(60+i,'4.7k',f'5V {s}{k}',30.2+i%3*2.4,42.5+i//3*3.1,-90)
add('J4','H4','USART1','GND 3V3 TX1 RX1',64.5,96,0,'GND VCC TX RX')
add('J5','H4I','I2C1','GND 3V3 SCL SDA',80.5,96,0,'GND VCC SCL SDA')
add('J6','H4F','OLED 0.96 in','GND 3V3 SCL SDA',79,51,0,'GND VCC SCL SDA')
r(56,'4.7k','3V3 SCL',87,79)
r(57,'4.7k','3V3 SDA',90.5,79)
c(69,'3V3 GND',63,50)
for i,x in enumerate(motors,1):
    page=i+4
    j=100*i
    def net(ns):return ' '.join(n if n in ['GND','VM','5V','3V3','DRV_RUN','-'] else n+str(i) for n in ns.split())
    add('M'+str(i),'XH','XH-6A / 2.50',net('MA 5V A B GND MB'),x,3.8,0,'OUT1 VCC A B GND OUT2')
    pins='VM VCP CPH CPL GND VREF AVDD DVDD nFAULT SNSOUT SO IDRIVE nSLEEP EN PH GND GH1 SH1 GL1 SN SP GL2 SH2 GH2 EP'
    add('U'+str(i+8),'DRV','DRV8701E',net('VM CP CH CL GND REF AV DV FLT - SO ID DRV_RUN PWM DIR GND GBH MB GBL GND SP GAL MA GAH GND'),x,40.8,-90,pins)
    for t,(side,d) in enumerate([('A',-1),('B',1)]):
        add('Q'+str(j+2*t+1),'NM','AOD4184A',net(f'G{side}H VM M{side}'),x+d*10.6,14.55,90,'G D S')
        add('Q'+str(j+2*t+2),'NM','AOD4184A',net(f'G{side}L M{side} SP'),x+d*9,27.3,90,'G D S')
    add('RS'+str(i),'RS','50mR / 2W',net('SP GND'),x,32.7,-90)
    c(j,'VM GND',x,15.1,0,'EL')
    c(j+1,'VM GND',x-4,37.8,180)
    c(j+2,'VM GND',x-7.1,35.7,0,'U10')
    c(j+3,net('CP VM'),x-5.1,40.1,180,'U1')
    c(j+4,net('CH CL'),x-4,42.5,-90)
    c(j+5,net('AV GND'),x-2,45.8,-90,'U1')
    c(j+6,net('DV GND'),x+.5,45.8,-90,'U1')
    r(j, '6.2k',net('AV REF'),x-5,45.8,180)
    r(j+1,'10k',net('REF GND'),x-8,45.8,180)
    r(j+2,'200k',net('ID GND'),x+4,46.8)
    r(j+3,'10k',net('3V3 FLT'),x+8,46.8)
    r(j+4,'10k',net('SO I'),x+6,43.8,0)
    r(j+5,'12k',net('I GND'),x+9,43.8,0)

def pads():
    for ref,b in parts.items():
        for j,(num,u,v,a,shape,h,ra) in enumerate(lib[b['pkg']]['pads']):
            w,l=shape['width']*.0254,shape['height']*.0254
            if (a+b['a'])%180:w,l=l,w
            for _ in range(b['a']//90):u,v=-v,u
            yield ref,j,num,b['nets'][int(num)-1],b['x']+u*.0254,b['y']-v*.0254,w,l,bool(h)
