"""Read back a saved project with the installed EasyEDA Pro CLI (4.1.117)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
from board import parts

exe=os.getenv('LCEDA_CLI') or shutil.which('lceda-pro') or 'D:/Program Files/lceda-pro/lceda-pro.exe'
def cli(*args):
    p=subprocess.run([exe,*args],capture_output=True,timeout=165)
    r=json.loads(p.stdout.decode('utf8'))
    if not r['ok']:raise RuntimeError(r['error'])
    return r['value']

def call(js):
    return cli('invoke','--session',session,'--timeout','125000','--code',js)

def activate(uuid):
    ok=call("const e=eda.dmt_EditorControl,t=await e.openDocument("+json.dumps(uuid)+");await e.activateDocument(t);return await e.waitForDocumentReady(t,60000)")
    if not ok:raise RuntimeError('Document unavailable')

def compare(data):
    actual={c['props']['Designator']:{int(i):p['net'] or '-' for i,p in c['pinInfoMap'].items()}for c in json.loads(data)['components'].values()}
    expected={ref:dict(enumerate(b['nets'],1))for ref,b in parts.items()}
    assert actual==expected,[k for k in actual.keys()|expected.keys() if actual.get(k)!=expected.get(k)]
    print('Verified',len(actual),'components and',sum(map(len,actual.values())),'pins')

if __name__=='__main__':
    path=Path('F407-Drive3/F407-Drive3.eprj3').resolve()
    session=cli('open','--path',path.as_posix(),'--headless')['sessionId']
    try:
        for _ in range(30):
            sheets=call('return await eda.dmt_Schematic.getAllSchematicPagesInfo()')
            if sheets and len(sheets)==8:break
            time.sleep(1)
        assert len(sheets)==8
        for page in sheets:activate(page['uuid'])
        compare(call('return await eda.sch_Netlist.getNetlist()'))
        sch=call('return await eda.sch_Drc.check(true,false,true)')
        print('Schematic DRC',sch)
        pcb=call('return await eda.dmt_Pcb.getAllPcbsInfo()')
        activate(pcb[0]['uuid'])
        compare(call('return await eda.pcb_Net.getNetlist()'))
        errors=call('return await eda.pcb_Drc.check(true,false,true)')
        print('PCB DRC',errors)
        assert not errors and not any(v['type']=='error' for v in sch)
    finally:
        print(cli('session','close','--session',session,'--destroy')['status'])

