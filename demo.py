"""Run the board-file demonstration. No debugger or physical board needed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/'tests'))
from test_drive import read_pcb,check_motor

rows,objects=read_pcb()
pins={(r,i):v for r,i,v in rows}
print(f"PCB    {len({r for r,i,v in rows})} components    {len(rows)} pads    {len(set(pins.values())-{'-'})} nets")
print("Layers TOP / GND / VM / BOTTOM")
for i in range(1,4):
    motor=[pins[f'M{i}',j] for j in range(1,7)]
    check_motor(motor,i)
    print(f"M{i}   {'  '.join(motor)}    PASS")
print()
print("Fault injection in RAM only")
motor=[pins['M1',j] for j in range(1,7)]
motor[1]='3V3'
try:
    check_motor(motor,1)
except ValueError as exc:
    print("REJECT",exc)
else:
    raise AssertionError("Wrong supply accepted")
motor[1]=pins['M1',2]
check_motor(motor,1)
print("RESTORED  M1 pin 2 =",motor[1],"   PASS")
print()
print("Battery model, Vref = 3.3 V, nominal 12-bit ADC")
for val in [10.0,12.0,12.6]:
    sense=val*10/66
    print(f"VM {val:4.1f} V   PC0 {sense:.3f} V   ADC {round(sense/3.3*4095)}")

