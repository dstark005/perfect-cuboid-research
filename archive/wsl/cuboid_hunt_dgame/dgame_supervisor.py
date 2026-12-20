#!/usr/bin/env python3
"""workstation: relaunch the far-band hunt if it is not running and RUN_UNTIL.json is still in the future (max 4/hour)."""
import json,os,subprocess,time
from datetime import datetime,timezone
D='/home/researcher/cuboid_hunt_dgame'
CMD=open(D+'/hunt_command.sh').read()
hist=[]
def alive():
    me=os.getpid()
    for pid in os.listdir('/proc'):
        if not pid.isdigit() or int(pid)==me:continue
        try:cl=open(f'/proc/{pid}/cmdline','rb').read().replace(b'\0',b' ').decode()
        except Exception:continue
        if 'hunt_loop.py' in cl and '--base '+D+'/hunt_far_dgame' in cl and 'dgame_supervisor' not in cl:return True
    return False
def until():
    try:return datetime.fromisoformat(json.load(open(D+'/RUN_UNTIL.json'))['until_utc'].replace('Z','+00:00')).timestamp()
    except Exception:return 0
while True:
    if not alive() and time.time()<until() and not os.path.exists(D+'/SUPERVISOR_PAUSE'):
        hist=[t for t in hist if time.time()-t<3600]
        if len(hist)<4:
            subprocess.Popen(['bash',D+'/hunt_command.sh'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);hist.append(time.time())
            with open(D+'/supervisor.log','a') as f:f.write(datetime.now(timezone.utc).isoformat()+' relaunched far-band hunt\n')
    time.sleep(30)
