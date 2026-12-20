#!/usr/bin/env python3
"""Actual journal fault controls with explicitly TEST_ONLY non-witness records."""
import json,os,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent
from paired_search import Journal


def main():
    work=pathlib.Path(tempfile.mkdtemp(prefix='TEST_ONLY_IO_',dir=HERE))
    artifact=work/'durable.jsonl'
    fixture={'status':'TEST_ONLY_NOT_A_CUBOID','values':[str(2**100+1),str(3*2**90),str(4*2**90)],'purpose':'journal persistence only'}
    program='import json,os,pathlib,sys;sys.path.insert(0,sys.argv[1]);from paired_search import Journal;j=Journal(pathlib.Path(sys.argv[2]));j.write(json.loads(sys.argv[3]),durable=True);os._exit(27)'
    r=subprocess.run([sys.executable,'-c',program,str(HERE),str(artifact),json.dumps(fixture)],capture_output=True,text=True,timeout=20)
    if r.returncode!=27 or json.loads(artifact.read_text())!=fixture:raise AssertionError('abrupt exit lost durable record')
    if artifact.stat().st_mode&0o777!=0o600:raise AssertionError('record permissions')
    try:Journal(artifact)
    except FileExistsError:pass
    else:raise AssertionError('existing journal overwritten')
    link=work/'link.jsonl';link.symlink_to(artifact)
    try:Journal(link)
    except OSError:pass
    else:raise AssertionError('symlink journal accepted')
    if json.loads(artifact.read_text())!=fixture:raise AssertionError('conflict damaged record')
    result={'status':'PASS','checks':4,'abrupt_exit':27,'synthetic_record_is_not_a_cuboid':True,
            'GPU_used':False,'services_changed':False,'artifact_directory':str(work)}
    (work/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':main()
