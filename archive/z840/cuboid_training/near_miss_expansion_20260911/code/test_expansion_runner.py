"""Isolated runner provenance, process-resume and presentation-census controls.

Only temporary experiment directories are mutated. No real worker, candidate
bridge, service or previous experimental data is invoked.
"""
from contextlib import redirect_stderr, redirect_stdout
import copy
import hashlib
import io
import json
from math import prod
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import expansion_runner as r

CODE=Path(__file__).resolve().parent
IDENT='fixture40_0000'
BLOCKS=(15,77,221,437)
INPUT_DIGEST=hashlib.sha256(b'isolated-composite-block-fixture').hexdigest()


def generated(*args,**kwargs):
    result=r.refine_components.refine(BLOCKS,max_components=5,prime_bound=1000)
    result['baseline']=dict(input_digest=INPUT_DIGEST,recipe={'fixture_only':True},generator_sha256=r.refine_components.BASELINE_SHA256,generation_wall_seconds=0)
    return result


def fixture_worker(base,mode):
    """A fresh child process, with the real scorer and temporary persistence."""
    real=r.mathcore.score_components
    def scoring(x,components,**kwargs):
        checkpoint=kwargs.get('checkpoint')
        event=dict(components=len(components),resumed_targets=checkpoint.get('targets_processed') if checkpoint else None,mode=mode)
        with (base/'calls.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
        if mode=='pause' and len(components)==5:kwargs['max_targets_this_call']=5
        if mode=='capacity':kwargs['partner_cap']=20
        return real(x,components,**kwargs)
    with patch.object(r.refine_components,'generate_refined',generated),patch.object(r.mathcore,'score_components',scoring),patch.object(r.os,'sched_setaffinity'):
        r.run_case(base,IDENT,0)


class RunnerControls(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name)
        (self.base/'code').mkdir()
        for name in ('expansion_runner.py','expansion_math.py','refine_components.py'):
            shutil.copyfile(CODE/name,self.base/'code'/name)
        self.plan=dict(title='ISOLATED RUNNER CONTROL',seed='fixture',max_components=5,prime_bound=1000,
            case_wall_seconds=60,max_case_work_bytes=64<<20,job_wall_seconds=120,
            levels=[dict(height=40,target_inputs=1)])
        r.atomic(self.base/'plan.json',self.plan);self.plan_sha=r.digest(self.base/'plan.json')
        initial=generated();baseline=r.mathcore.score_components(initial['x'],initial['stages'][0]['components'],thresholds=r.THRESHOLDS)
        self.task=dict(id=IDENT,height=40,index=0,priority=0,plan_sha256=self.plan_sha,baseline_input_digest=INPUT_DIGEST,baseline_recipe={'seed':'fixture'},
            baseline_summary_sha256='a'*64,baseline_relative=baseline['best_by_metric']['relative_fracT'],
            x_hex_sha256=hashlib.sha256(r.mathcore.encode(initial['x']).encode()).hexdigest(),baseline_x_hex_sha256=hashlib.sha256(r.mathcore.encode(initial['x']).encode()).hexdigest())
        r.atomic(self.base/'work/cases'/(IDENT+'.json'),self.task);self.task_sha=r.digest(self.base/'work/cases'/(IDENT+'.json'))
        r.atomic(self.base/'work/admission.json',dict(plan_sha256=self.plan_sha,case_sha256={IDENT:self.task_sha}))
        release=dict(plan_sha256=self.plan_sha,admission_sha256=r.digest(self.base/'work/admission.json'),
            source_sha256={'code/'+name:r.digest(self.base/'code'/name) for name in ('expansion_runner.py','expansion_math.py','refine_components.py')})
        r.atomic(self.base/'release.json',release);self.release_sha=r.digest(self.base/'release.json')
        pinned=SimpleNamespace(generate_blocks=lambda *a,**k:dict(blocks=[r.mathcore.integer(v) for v in BLOCKS],x=r.mathcore.integer(prod(BLOCKS)),digest=INPUT_DIGEST))
        mocked=patch.object(r.refine_components,'pinned_generator',lambda:pinned);mocked.start();self.addCleanup(mocked.stop)

    def worker(self,mode):
        value=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--fixture-worker',str(self.base),mode],capture_output=True,text=True,timeout=30)
        self.assertEqual(value.returncode,0,value.stdout+'\n'+value.stderr)
        return value

    def receipt(self):return r.read(self.base/'work/results'/(IDENT+'.json.gz'))

    def test_frozen_plan_source_and_admission_reject_changes(self):
        self.assertEqual(r.frozen(self.base)[0],self.plan)
        for path in (self.base/'plan.json',self.base/'work/admission.json',self.base/'code/expansion_math.py'):
            original=path.read_bytes();path.write_bytes(original+b' ')
            with self.subTest(path=path.name),self.assertRaises(ValueError):r.frozen(self.base)
            path.write_bytes(original)

    def test_unadmitted_task_refused_before_scoring(self):
        task_path=self.base/'work/cases'/(IDENT+'.json');r.atomic(task_path,{**self.task,'index':1})
        with patch.object(r.os,'sched_setaffinity'),patch.object(r.mathcore,'score_components') as score:
            with self.assertRaises(ValueError):r.run_case(self.base,IDENT,0)
            score.assert_not_called()

    def test_process_restart_reuses_stage_and_resumes_target_checkpoint(self):
        self.worker('pause')
        self.assertIsNone(self.receipt());held=r.read(self.base/'work/held'/(IDENT+'.json'));self.assertEqual(held['status'],'PAUSED')
        baseline_path=self.base/'work/stages'/(IDENT+'_r4.json.gz');saved_sha=r.digest(baseline_path)
        checkpoint=r.read(self.base/'work/checkpoints'/(IDENT+'_r5.json'));self.assertEqual(checkpoint['checkpoint']['targets_processed'],5)
        self.worker('resume');receipt=self.receipt();r.validate_receipt(receipt,self.task,self.task_sha,self.release_sha)
        self.assertEqual(receipt['status'],'COMPLETE');self.assertEqual(r.digest(baseline_path),saved_sha)
        calls=[json.loads(v) for v in (self.base/'calls.jsonl').read_text().splitlines()]
        self.assertEqual([v['components'] for v in calls],[4,5,5]);self.assertEqual(calls[-1]['resumed_targets'],5)
        self.assertEqual(receipt['stages'][-1]['targets_processed'],121)

    def test_capacity_hold_without_timing_is_durable(self):
        self.worker('capacity')
        self.assertIsNone(self.receipt());held=r.read(self.base/'work/held'/(IDENT+'.json'));self.assertEqual(held['status'],'HOLD')
        self.assertFalse((self.base/'work/stages'/(IDENT+'_r4.json.gz')).exists())

    def test_complete_receipt_identity_and_count_tampering_rejected(self):
        self.worker('resume');value=self.receipt();r.validate_receipt(value,self.task,self.task_sha,self.release_sha)
        for field,bad in [('case_id','other'),('full_partner_set',True),('coverage_credit',True)]:
            altered=copy.deepcopy(value);altered[field]=bad
            with self.subTest(field=field),self.assertRaises(ValueError):r.validate_receipt(altered,self.task,self.task_sha,self.release_sha)
        altered=copy.deepcopy(value);altered['stages'][-1]['targets_processed']-=1
        with self.assertRaises(ValueError):r.validate_receipt(altered,self.task,self.task_sha,self.release_sha)

    def test_cached_stage_recipe_must_match_generated_components(self):
        self.worker('resume');stage=generated()['stages'][0];row=r.read(self.base/'work/stages'/(IDENT+'_r4.json.gz'))
        r.validate_stage(row,stage,self.task_sha,self.release_sha)
        for mutation in ('x','component'):
            altered=copy.deepcopy(row)
            if mutation=='x':altered['result']['recipe']['x_hex_sha256']='0'*64
            else:altered['result']['recipe']['components_hex'][0][0]='0x3'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):r.validate_stage(altered,stage,self.task_sha,self.release_sha)

    def test_receipt_recipe_cannot_silently_change_odd_edge(self):
        self.worker('resume');value=self.receipt();altered=copy.deepcopy(value)
        altered['stages'][-1]['recipe']['x_hex_sha256']='0'*64
        with self.assertRaises(ValueError):r.validate_receipt(altered,self.task,self.task_sha,self.release_sha)

    def test_publication_before_child_exit_has_disjoint_accounting(self):
        self.worker('resume');value=self.receipt();summary=r.compact(value,r.digest(self.base/'work/results'/(IDENT+'.json.gz')))
        levels=r.aggregate(self.plan,{IDENT:self.task},{IDENT:summary},{IDENT:{}},{},{})
        self.assertEqual(levels[0]['completed'],1);self.assertEqual(levels[0]['running'],0);self.assertEqual(levels[0]['pending'],0)
        self.assertEqual(levels[0]['baseline_threshold_input_counts'],{k:int(v) for k,v in summary['stages'][0]['input_tail_flags'].items()})

    def test_candidate_storage_failures_attempt_both_paths_and_preserve_payload(self):
        raw=dict(phase='EXACT_ZERO_PENDING',x=3,y=4,z=5,target=7,indices=(0,1,2))
        # Synthetic notification envelope only: no verifier or notification API.
        for failed in ('alerts','halt','both'):
            calls=[];output=io.StringIO();real=r.atomic
            def failing(path,value,**kwargs):
                path=Path(path);calls.append((path,copy.deepcopy(value)))
                if failed=='both' or (failed=='alerts' and path.parent.name=='alerts') or (failed=='halt' and path.name=='CANDIDATE_HALT.json'):
                    raise OSError('isolated storage failure')
                return real(path,value,**kwargs)
            with self.subTest(failed=failed),patch.object(r,'atomic',failing),redirect_stderr(output),redirect_stdout(output):
                try:r.persist_candidate(self.base,IDENT,raw)
                except OSError:pass
                self.assertTrue(any(p.parent.name=='alerts' for p,v in calls));self.assertTrue(any(p.name=='CANDIDATE_HALT.json' for p,v in calls))
                for p,v in calls:self.assertEqual(v['coordinates_hex']['x'],'0x3')
                self.assertIn('coordinates_hex',output.getvalue());self.assertIn('0x7',output.getvalue())


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--fixture-worker':fixture_worker(Path(sys.argv[2]),sys.argv[3])
    else:unittest.main()
