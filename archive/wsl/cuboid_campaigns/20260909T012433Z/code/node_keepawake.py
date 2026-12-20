#!/usr/bin/env python3
"""Run the existing Windows wakefulness helper while the worker unit is active."""
import os,subprocess,sys
from pathlib import Path
script=Path(__file__).resolve().with_name('campaign_keepawake.ps1')
winpath=subprocess.check_output(['wslpath','-w',str(script)],text=True).strip()
exe='/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
os.execv(exe,[exe,'-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',winpath,'-DeadlineUtc',sys.argv[1]])
