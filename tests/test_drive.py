"""Run with python -m unittest discover -s tests -v from the repository root."""
import json
from pathlib import Path
import sys
import unittest
import zipfile
import re

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from board import parts, lib, pages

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
            self.assertEqual(parts['U'+str(8+i)]['pkg'],'DRV')
            self.assertEqual([parts[f'Q{i}0{k}']['pkg'] for k in range(1,5)],['NM']*4)
            self.assertEqual(net[f'RS{i}',1],f'SP{i}')
            self.assertEqual(net[f'RS{i}',2],'GND')

    def test_02_power(self):
        def kohm(ref):return float(parts[ref]['value'].removesuffix('k'))
        for i in range(4):
            j=10*(i+1)
            out='5V' if i==0 else f'SV{i}'
            self.assertEqual(parts[f'L{i+1}']['nets'],[f'SW{i}',out])
            self.assertAlmostEqual(.6*(1+kohm('R'+str(j))/kohm('R'+str(j+1))),4.992)
            if i:self.assertEqual(parts['JS'+str(i)]['nets'],['GND',out,f'S{i}'])
        self.assertEqual(parts['U2']['nets'],['GND','3V3','5V','3V3'])
        self.assertNotIn('VM',parts['SW1']['nets'])
        self.assertAlmostEqual(12*kohm('R4')/(kohm('R3')+kohm('R4')),1.81818,places=4)
        self.assertAlmostEqual((4.8*10/(10+kohm('R100'))-.05)/(20*.05),2.913,places=3)

    def test_03_interfaces(self):
        m=dict(zip(parts['U1']['pins'],parts['U1']['nets']))
        for pins,nets in [('PB6 PB7','SCL SDA'),('PA9 PA10','TX1 RX1'),('PA13 PA14','SWDIO SWCLK'),
            ('PA6 PA7 PD12 PD13 PC6 PC7','E1A E1B E2A E2B E3A E3B'),
            ('PE9 PE11 PE13','PWM1 PWM2 PWM3'),('PA0 PA1 PA2','SERVO1 SERVO2 SERVO3'),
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

    def test_05_reject_wrong_vcc(self):
        sample=parts['M1']['nets'].copy()
        sample[1]='3V3'
        with self.assertRaisesRegex(ValueError,'pin 2 expected 5V'):check_motor(sample,1)

    def test_06_drill(self):
        self.assertTrue(all(p[5] is None for p in lib['KEY']['pads']))
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevB-Gerber.zip')as z:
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
        with zipfile.ZipFile(ROOT/'docs/Drive3-RevB-Gerber.zip') as z:
            edges=z.read('Gerber_BoardOutlineLayer.GKO')
            self.assertIn(b'%MOMM*%',edges)
            self.assertIn(b'%FSLAX45Y45*%',edges)
            xy=re.findall(rb'G01X(-?\d+)Y(-?\d+)D0[12]',edges)
            self.assertEqual(xy[0],xy[-1])
            for axis,target in zip(zip(*xy),(94,99)):
                nums=list(map(int,axis))
                self.assertEqual((max(nums)-min(nums))/100000,target)
            holes=z.read('Drill_NPTH_Through.DRL')
            self.assertEqual({(float(x),float(y)) for x,y in re.findall(rb'X([.\d]+)Y-([.\d]+)',holes)},
                             {(4,4),(4,95),(90,4),(90,95)})
if __name__=='__main__':unittest.main()

