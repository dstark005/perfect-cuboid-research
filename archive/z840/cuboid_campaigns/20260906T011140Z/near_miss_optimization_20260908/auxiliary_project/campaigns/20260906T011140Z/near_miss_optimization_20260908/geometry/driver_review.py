#!/usr/bin/env python3
"""Driver controls use only real boundary/near-cuboid data; no fabricated PC."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
import geometry_tables as tab


def main():
    work=Path(tempfile.mkdtemp(prefix='TEST_ONLY_DRIVER_REVIEW_',dir=tab.HERE));checks=[]
    def run(name,extra=(),expect=0):
        dest=work/name
        command=[sys.executable,str(tab.HERE/'geometry_driver.py'),'--output-dir',str(dest),*extra]
        r=subprocess.run(command,capture_output=True,text=True,timeout=90)
        (work/(name+'.stderr')).write_text(r.stderr)
        if r.returncode!=expect:raise AssertionError((name,r.returncode,r.stderr,r.stdout))
        result=json.loads((dest/'result.json').read_text()) if (dest/'result.json').exists() else json.loads((dest/'failure.json').read_text())
        checks.append({'name':name,'returncode':r.returncode,'status':result['status']})
        return dest,result
    base,result=run('default',('--bound','1000000'))
    if result['status']!='COMPLETE_STATED_COEFFICIENT_SEARCH' or result['boundaries']!=1 or result['verified_cuboids']:raise AssertionError('default complete boundary control')
    _,result=run('original_capacity_fallback',('--generator-mode','original','--bound','1000000'))
    if result['status']!='COMPLETE_STATED_COEFFICIENT_SEARCH' or result['boundaries']!=1 or not result['cosets'][0]['native_summary']['pointwise_fallback']:raise AssertionError('original-generator fallback not complete')
    _,result=run('expanded',('--generator-mode','original','--torsion','both','--images','full','--prime-policy','fixed','--one-block','1','--bound','1000000'))
    if result['status']!='COMPLETE_STATED_COEFFICIENT_SEARCH' or result['boundaries']!=2 or result['verified_cuboids']:raise AssertionError('expanded domain control')
    _,result=run('pending',('--reconstruct','none','--bound','24'))
    if result['status']!='SIEVE_COMPLETE_RECONSTRUCTION_PARTIAL' or not result['pending_reconstruction']:raise AssertionError('pending scope lost')
    _,result=run('state_cap',('--prime-count','2','--bound','24','--state-cap','1'),3)
    if result['status']!='INCOMPLETE':raise AssertionError('capacity credited completion')
    _,result=run('bit_cap',('--prime-count','2','--bound','12','--max-reconstruction-bits','64'))
    if result['status']!='SIEVE_COMPLETE_RECONSTRUCTION_PARTIAL' or not result['pending_reconstruction']:raise AssertionError('exact budget not preserved')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in base.iterdir() if p.is_file()}
    r=subprocess.run([sys.executable,str(tab.HERE/'geometry_driver.py'),'--output-dir',str(base)],capture_output=True,text=True)
    after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in base.iterdir() if p.is_file()}
    if r.returncode!=3 or hashes!=after:raise AssertionError('repeat changed existing result')
    checks.append({'name':'existing_directory_unchanged','returncode':r.returncode})
    wrong=work/'wrong_binary_executable';wrong.write_bytes((tab.HERE/'native_geometry').read_bytes()+b'changed')
    _,result=run('wrong_binary',('--binary',str(wrong)),3)
    if 'digest' not in result['error']:raise AssertionError('wrong hash not diagnosed')
    bad=work/'bad_config.json';doc=dict(tab.DEFAULT);doc['fiber']=[6,5];doc['face']=[11,60,61];doc['generators']=[['-1980','77220'],['-3300','56100']];bad.write_text(json.dumps(doc))
    _,result=run('eliminated_face',('--config',str(bad)),3)
    if 'canonical live list' not in result['error']:raise AssertionError('closed face accepted')
    result={'status':'PASS','checks':checks,'artifacts':str(work),'perfect_cuboid_fixture_used':False,
            'driver_sha256':hashlib.sha256((tab.HERE/'geometry_driver.py').read_bytes()).hexdigest()}
    (tab.HERE/'driver_review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
