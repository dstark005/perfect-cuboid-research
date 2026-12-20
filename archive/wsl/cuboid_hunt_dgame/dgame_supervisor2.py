#!/usr/bin/env python3
"""workstation: keep the far-band hunt and the OpenEvolve remote worker running until RUN_UNTIL.json (each relaunched at most
4 times an hour). Create SUPERVISOR_PAUSE to suspend relaunches."""
import json,os,subprocess,time
from datetime import datetime
D='/home/researcher/cuboid_hunt_dgame'
JOBS=[('far-band hunt','hunt_far_dgame --band',D+'/hunt_command.sh'),('openevolve worker','oe_remote_worker.py',D+'/oe_worker_command.sh'),
      ('idle-priority filler hunt','hunt_far_dgame_filler --band',D+'/filler_command.sh'),
      ('GPU hunt','hunt_gpu --band',D+'/gpu_hunt_command.sh'),   # launched only once gpu_hunt_command.sh and gpu/hunt256_gpu exist
      ('GPU dashboard','gpu_dashboard.py',D+'/gpu_dashboard_command.sh')]
hist={n:[] for n,_,_ in JOBS}


def alive(marker):
    me=os.getpid()
    for pid in os.listdir('/proc'):
        if not pid.isdigit() or int(pid)==me:continue
        try:cl=open(f'/proc/{pid}/cmdline','rb').read().replace(b'\0',b' ').decode()
        except Exception:continue
        if marker in cl and 'dgame_supervisor' not in cl and not cl.startswith('bash '):return True
    return False


def until():
    try:return datetime.fromisoformat(json.load(open(D+'/RUN_UNTIL.json'))['until_utc'].replace('Z','+00:00')).timestamp()
    except Exception:return 0


while True:
    if time.time()<until() and not os.path.exists(D+'/SUPERVISOR_PAUSE'):
        for name,marker,script in JOBS:
            if not os.path.exists(script):continue
            if name=='GPU hunt' and not os.path.exists(D+'/gpu/hunt256_gpu'):continue
            if alive(marker):continue
            hist[name]=[t for t in hist[name] if time.time()-t<3600]
            if len(hist[name])>=4:continue
            subprocess.Popen(['bash',script],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);hist[name].append(time.time())
            with open(D+'/supervisor.log','a') as f:f.write(datetime.now().isoformat()+f' relaunched {name}\n')
    time.sleep(30)
