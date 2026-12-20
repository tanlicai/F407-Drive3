"""Run with python -m unittest discover -s tests -v from the repository root."""
import json
from pathlib import Path
import sys
import unittest
import zipfile
import re

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from board import parts, lib, pages, slot

def records(path):
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line:continue
        a,b=line.split('||',1)
        k=json.loads(a)
        yield k['type'],k.get('id'),json.loads(b.rstrip('|') or 'null')

def read_pcb():
    by_id={}
    padnets={}
    lines=[]
    for t,i,b in records(ROOT/'F407-Drive3/pcb/Drive3.epcb2'):
        if t=='DOCHEAD':is_pcb=b['docType']=='PCB'
        if not is_pcb or not b:continue
        lines.append((t,i,b))
        if t=='ATTR' and b['key']=='Designator':by_id[b['parentId']]=b['value']
        if t=='PAD_NET':
            _,cid,n,pad=json.loads(i)
            padnets[cid,int(n),pad]=b['padNet'] or '-'
    return [(by_id[cid],n,net)for (cid,n,pad),net in padnets.items()],lines

def check_motor(nets,i):
    expected=[f'MA{i}','5V',f'A{i}',f'B{i}','GND',f'MB{i}']
    for n,(given,required) in enumerate(zip(nets,expected,strict=True),1):
        if given!=required:
            raise ValueError(f'M{i} pin {n} expected {required}, found {given}')

class Drive3(unittest.TestCase):
    def test_01_motor(self):
        net={(r,i):n for r,i,n in read_pcb()[0]}
        for i in (1,2,3):
            check_motor([net[f'M{i}',j] for j in range(1,7)],i)
            self.assertEqual(parts[f'U{9+i}']['pkg'],'INA')
            self.assertEqual([parts[f'Q{i}0{k}']['pkg'] for k in range(1,5)],['NM']*4)
            self.assertEqual(net[f'RS{i}',1],f'SP{i}')
            self.assertEqual(net[f'RS{i}',2],'GND')
            self.assertEqual(net[f'U{i+9}',6],'OC_N')
            self.assertEqual(net[f'U{i+9}',8],f'SP{i}')
            self.assertEqual(net[f'U{i+9}',7],'GND')
        self.assertEqual(parts['U9']['value'],'DRV8718S-Q1')
        self.assertEqual(parts['U13']['nets'],'ARM GND DRV_RUN DRVOFF 3V3 OC_N'.split())
        for hb,side in [(8,'A1'),(7,'B1'),(6,'A2'),(3,'B2'),(2,'A3'),(1,'B3')]:
            pins=dict(zip(parts['U9']['pins'],parts['U9']['nets']))
            self.assertEqual(pins[f'SH{hb}'],'M'+side)
            self.assertEqual(pins[f'GH{hb}'],'G'+side[0]+'H'+side[1])
            self.assertEqual(pins[f'GL{hb}'],'G'+side[0]+'L'+side[1])
        self.assertTrue(all(pins[p+str(i)]=='-' for i in [4,5] for p in ('SH','GH','GL')))

    def test_02_power(self):
        def kohm(ref):return float(parts[ref]['value'].removesuffix('k'))
        self.assertEqual(parts['U3']['value'],'TPS51388')
        self.assertEqual(parts['L1']['nets'],['SW','5V'])
        self.assertEqual(sum(b['pkg']=='BUCK' for b in parts.values()),1)
        self.assertAlmostEqual(.6*(1+kohm('R10')/kohm('R11')),5)
        for i in range(1,4):
            self.assertEqual(parts['JS'+str(i)]['nets'],['GND','5V',f'S{i}'])
            self.assertAlmostEqual(80e-6*kohm(f'R{i}00')*1000/(20*.02),3)
        self.assertEqual(parts['FB1']['nets'],['5V','5V_L'])
        self.assertEqual(parts['U2']['nets'],['GND','3V3','5V_L','3V3'])
        self.assertEqual(parts['F2']['nets'],['BAT','FUSED'])
        self.assertEqual(parts['D2']['nets'],['VM','GND'])
        self.assertEqual(parts['D3']['nets'],['FUSED','GND'])
        self.assertEqual({r for r,d in parts.items() if 'BAT' in d['nets']},{'J1','F2'})
        self.assertAlmostEqual(12*kohm('R4')/(kohm('R3')+kohm('R4')),1.81818,places=4)

    def test_03_interfaces(self):
        m=dict(zip(parts['U1']['pins'],parts['U1']['nets']))
        for pins,nets in [('PB6 PB7','SCL SDA'),('PA9 PA10','TX1 RX1'),('PA13 PA14','SWDIO SWCLK'),
            ('PA6 PA7 PD12 PD13 PC6 PC7','E1A E1B E2A E2B E3A E3B'),
            ('PE9 PE11 PE13','PWM1 PWM2 PWM3'),('PA0 PA1 PA2','SERVO1 SERVO2 SERVO3'),
            ('PC10 PC11 PC12 PD2','SCK3 MISO3 MOSI3 DRV_CS'),('PE8 PE14 PD9 PD10','ARM DRV_RUN OC_RST OC_N'),
            ('PB12 PB13 PB14 PB15','IMU_CS SCK2 MISO2 MOSI2')]:
            self.assertEqual([m[k]for k in pins.split()],nets.split())
        self.assertEqual(parts['J6']['nets'],['GND','3V3','SCL','SDA'])
        self.assertEqual(parts['U7']['nets'][11:],['IMU_CS','SCK2','MOSI2'])
        self.assertEqual(parts['U8']['nets'][13],'3V3')

    def test_04_project(self):
        entries,objs=read_pcb()
        self.assertEqual(len(entries),sum(len(lib[b['pkg']]['pads'])for b in parts.values()))
        self.assertEqual(set(r for r,_,_ in entries),set(parts))
        for r,i,n in entries:self.assertEqual(n,parts[r]['nets'][i-1],(r,i))
        self.assertEqual({(b['layerId'],b['netName']) for t,_,b in objs if t=='POUR'},{(15,'GND'),(16,'VM')})
        self.assertEqual(sum(t=='POURED' and bool(b['pourFill']) for t,_,b in objs),2)
        self.assertEqual(len(list((ROOT/'F407-Drive3/sch').rglob('*.esch2'))),len(pages))
        self.assertGreater(sum(t=='LINE' for t,i,b in objs),1000)

    def test_08_isolation_and_indicators(self):
        entries,objs=read_pcb()
        cuts=[b['path'][0]for t,i,b in objs if t=='FILL' and b['layerId']==12]
        self.assertEqual(len(cuts),1)
        pts=[v for v in cuts[0]if isinstance(v,(int,float))]
        self.assertEqual([(round(x*.0254,2),round(-y*.0254,2))for x,y in zip(pts[::2],pts[1::2])],slot+[slot[0]])
        self.assertEqual(len([k for k,b in parts.items() if b['pkg'] in ('LG','LY','LR')]),8)
        labels={b['text']for t,i,b in objs if t=='STRING'}
        self.assertTrue({'M_EN','OC','5V','3V3','M1 PWM','M2 PWM','M3 PWM'}<=labels)

    def test_09_bus_and_returns(self):
        # Test finished board records, including the actual ground return geometry.
        _,objs=read_pcb()
        vias=[b for t,i,b in objs if t=='VIA']
        traces=[b for t,i,b in objs if t=='LINE']
        for i in range(1,4):
            for net in ('MA','MB'):
                self.assertTrue(any(t['netName']==net+str(i) and t['width']*.0254>=1.64 for t in traces))
        self.assertGreaterEqual(sum(b['netName']=='VM' and b['holeDiameter']*.0254>.34 for b in vias),48)
        self.assertTrue(any(t['netName']=='5V' and t['width']*.0254>2.45 for t in traces))
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevC-Gerber.zip') as z:
            plane=z.read('Gerber_InnerLayer1.G1')
            # No narrow radial spokes from the XT60 or servo ground pad centres.
            for x,y in [(10,55.40006),(26.46,95.3),(38.46,95.3),(50.46,95.3)]:
                self.assertNotIn(f'G01X{round(x*1e5)}Y-{round(y*1e5)}D02*'.encode(),plane)

    def test_10_stencil(self):
        from board import pads
        from math import hypot
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevC-Gerber.zip') as z:
            gtp=z.read('Gerber_TopPasteMaskLayer.GTP').decode()
        flashes=[(int(x)/1e5,int(y)/1e5) for x,y in re.findall('G01X([0-9]+)Y-([0-9]+)D03',gtp)]
        split={(r,n)for r,j,n,_,x,y,w,h,t in pads() if not t and
               not any(hypot(x-u,y-v)<.03 for u,v in flashes)}
        self.assertEqual(split,{('U3','1'),('U9','57')})
        shapes=re.findall(r'G36[*](.*?)G37[*]',gtp,re.DOTALL)
        windows={'U3':0,'U9':0}
        for region in shapes:
            pts=[(int(x)/1e5,int(y)/1e5)for x,y in re.findall('G01X([0-9]+)Y-([0-9]+)D0[12]',region)]
            self.assertEqual(pts[0],pts[-1])
            if all(27.48<=x<=30.01 and 83.5<=y<=84.9 for x,y in pts):windows['U3']+=1
            if all(44.4<=x<=49.6 and 41.5<=y<=46.7 for x,y in pts):windows['U9']+=1
        self.assertEqual(windows,{'U3':2,'U9':16})

    def test_05_reject_wrong_vcc(self):
        sample=parts['M1']['nets'].copy()
        sample[1]='3V3'
        with self.assertRaisesRegex(ValueError,'pin 2 expected 5V'):check_motor(sample,1)

    def test_06_drill(self):
        self.assertTrue(all(p[5] is None for p in lib['KEY']['pads']))
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevC-Gerber.zip')as z:
            self.assertTrue({'.G1','.G2','.GTL','.GBL','.GKO'}.issubset({Path(x).suffix for x in z.namelist()}))
            for f in z.namelist():
                if f.endswith('.DRL'):
                    diam=[float(v)for v in re.findall(rb'T\d+C([\d.]+)',z.read(f))]
                    self.assertGreaterEqual(min(diam),.299)
    def test_07_board_size(self):
        # Compare the native outline and the actual exported cut path in mm.
        outlines=[b['path']for t,_,b in read_pcb()[1] if t=='POLY' and b['polyType']=='BOARD_OUTLINE']
        self.assertEqual(len(outlines),1)
        self.assertEqual([round(n*.0254,3) for n in outlines[0][3:5]],[94,99])
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevC-Gerber.zip') as z:
            edges=z.read('Gerber_BoardOutlineLayer.GKO')
            self.assertIn(b'%MOMM*%',edges)
            self.assertIn(b'%FSLAX45Y45*%',edges)
            contour,outer=edges.split(b'G04 Rect Start*')
            xy=re.findall(rb'G01X(-?\d+)Y(-?\d+)D0[12]',outer)
            inner=re.findall(rb'G01X(-?\d+)Y(-?\d+)D0[12]',contour)
            self.assertEqual([(int(x)/1e5,-int(y)/1e5)for x,y in inner],slot+[slot[0]])
            self.assertEqual(xy[0],xy[-1])
            for axis,target in zip(zip(*xy),(94,99)):
                nums=list(map(int,axis))
                self.assertEqual((max(nums)-min(nums))/100000,target)
            holes=z.read('Drill_NPTH_Through.DRL')
            self.assertEqual({(float(x),float(y)) for x,y in re.findall(rb'X([.\d]+)Y-([.\d]+)',holes)},
                             {(4,4),(4,95),(90,4),(90,95)})
if __name__=='__main__':unittest.main()

