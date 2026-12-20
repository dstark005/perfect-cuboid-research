#!/usr/bin/env python3
"""Read-only exact corpus census and fixed-split feasibility, never NN fitting.

By default all JSON rows are parsed. An optional pinned-producer fast path
skips central-branch JSON decoding, but hashes/counts every byte and record.
The inputs are immutable COMPLETE shards; only the requested new report is
written. The query-level purge keeps test, then validation, then training.
"""
from __future__ import annotations
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import gzip
import hashlib
import json
from math import gcd,isqrt,prod
import os
from pathlib import Path
import time

SPLIT_SEED='exact-lift-cofactor-feasibility-20260914-v1'
NAMES=('train','validation','test')
PINNED_COMPACT_PRODUCER='f171aaf776f7a35bc9d9be45b51c3fc6cae4d876cbb05ceaa29476e26034ac8d'


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def controller_hash(value):
    return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()).hexdigest()


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def split(cofactor):
    bucket=int(hashlib.sha256((SPLIT_SEED+':'+cofactor).encode()).hexdigest(),16)%10
    return 0 if bucket<6 else 1 if bucket<8 else 2


def discover(args):
    if args.records:
        assert not args.run_dir and not args.campaign_manifest and not args.require_all
        return [{'records':str(p.resolve()),'cohort':'manual_control'} for p in args.records],None
    assert args.run_dir and args.campaign_manifest
    manifest=json.loads(args.campaign_manifest.read_text());pin=controller_hash(manifest)
    window=json.loads((args.run_dir/'RUN.json').read_text())
    assert window['manifest_hash']==pin
    tasks={task['id']:task for task in manifest['tasks']};inputs=[];seen=set()
    for receipt_path in sorted((args.run_dir/'tasks').glob('*/attempt-*/COMPLETE.json')):
        receipt=json.loads(receipt_path.read_text());task_id=receipt['task_id']
        assert task_id in tasks and task_id not in seen;seen.add(task_id)
        task=tasks[task_id];attempt=receipt_path.parent
        assert receipt['status']=='COMPLETE' and receipt['manifest_hash']==pin
        assert receipt['task_hash']==controller_hash(task)
        assert receipt['source_hashes']==manifest['source_hashes']
        assert receipt['deadline_epoch']==window['deadline_epoch']
        task_input=json.loads((attempt/'TASK.json').read_text())
        assert task_input['task']==task and task_input['manifest_hash']==pin
        assert task_input['deadline_epoch']==window['deadline_epoch']
        raw_path=attempt/'RAW_RESULT.json';assert sha(raw_path)==receipt['raw_sha256']
        raw=json.loads(raw_path.read_text());result=raw['result']
        assert raw['task_id']==task_id and raw['manifest_hash']==pin
        assert raw['source_hashes']==manifest['source_hashes']
        assert raw['finished_epoch']<=window['deadline_epoch']
        assert result['status']=='COMPLETE' and result['id']==task_id and not result['hits']
        assert result['coverage']=={'type':'data_collection','complete':True}
        assert result['cuboid_coverage_credit']==receipt['cuboid_coverage_credit']==0
        assert {k:str(v) for k,v in result['counters'].items()}==receipt['counters']
        artifacts={item['relative_path']:item for item in receipt['dataset_artifacts']}
        assert set(artifacts)=={'manifest.json','records.jsonl.gz'}
        assert {x['relative_path'] for x in result['dataset_artifacts']}==set(artifacts)
        for item in result['dataset_artifacts']:
            other=artifacts[item['relative_path']]
            assert item['sha256']==other['sha256'] and int(item['bytes'])==int(other['bytes'])
        inputs.append({'records':str((attempt/'dataset'/'records.jsonl.gz').resolve()),
                       'cohort':task.get('data_cohort','unspecified'),'task':task,
                       'source_hashes':manifest['source_hashes'],'artifacts':artifacts,
                       'receipt_sha256':sha(receipt_path),'expected_result_counters':result['counters']})
    assert inputs,'No accepted COMPLETE data blocks'
    if args.require_all:assert len(inputs)==len(tasks),'Not every manifest task is COMPLETE'
    scope={'campaign_manifest_sha256':sha(args.campaign_manifest),'campaign_canonical_hash':pin,
           'named_tasks':len(tasks),'completed_blocks_in_snapshot':len(inputs),
           'all_named_tasks_complete':len(inputs)==len(tasks),'uncovered_task_count':len(tasks)-len(inputs),
           'cpus_in_data_campaign':manifest['cpus']}
    return inputs,scope


def read_block(item):
    source=Path(item['records']);assert source.name=='records.jsonl.gz'
    mp=source.with_name('manifest.json');manifest=json.loads(mp.read_text())
    assert manifest['status']=='COMPLETE' and manifest['coverage']['complete'] is True
    assert manifest['cuboid_coverage_credit']==0
    compressed_pin=sha(source)
    assert manifest['shard']=={'relative_path':source.name,'bytes':source.stat().st_size,'sha256':compressed_pin}
    assert manifest['records_relative_path']==source.name and manifest['records_sha256']==compressed_pin
    assert manifest['records_bytes']==source.stat().st_size
    if 'artifacts' in item:
        for name,path in [('records.jsonl.gz',source),('manifest.json',mp)]:
            evidence=item['artifacts'][name]
            assert evidence['sha256']==(compressed_pin if name==source.name else sha(path))
            assert int(evidence['bytes'])==path.stat().st_size
    content=hashlib.sha256();uncompressed=0;rows=0;previous=0;counts=Counter();queries={}
    geometry=Counter();positive_records=0;all_bricks=set();positive_bricks=set();positive_families=set()
    with gzip.open(source,'rb') as stream:
        first=next(stream);content.update(first);uncompressed+=len(first);header=json.loads(first)
        assert header==manifest['header'] and header['schema_version']=='body-lift-config-v1'
        assert header['type']=='header'
        cofactor=header['cofactor_id'];cofactor_split=split(cofactor)
        assert cofactor==canonical_hash(['cofactor',header['factors']])
        assert int(header['m'])==prod(int(p)**int(e) for p,e in header['factors'])
        if 'task' in item:
            assert header['task_id']==item['task']['id'] and header['factors']==item['task']['factors']
            assert header['collector_sha256']==item['source_hashes']['collect_lift_data.py']
            assert header['kernel_sha256']==item['source_hashes']['body_kernel_frozen.py']
            assert header['family_classifier_sha256']==item['source_hashes']['brick_families_frozen.py']
            expected_seed=item['task']['sample_seed']
            expected_seed=int(expected_seed,16) if isinstance(expected_seed,str) else expected_seed
            assert int(header['sampling_design']['sample_seed_hex'],16)==expected_seed
        fast=item.get('fast_eee',False) and header['collector_sha256']==PINNED_COMPACT_PRODUCER
        for line in stream:
            content.update(line);uncompressed+=len(line);rows+=1
            if fast:
                # These fields occur exactly once in the audited compact
                # producer schema; arbitrary format/source pins fall back.
                branches=[b for b in ('EEE','CEE','EEC') if ('"branch":"'+b+'"').encode() in line]
                strata=[s for s in ('rational_root','hard_negative','easy_negative')
                        if ('"stratum":"'+s+'"').encode() in line]
                assert len(branches)==len(strata)==1
                if branches[0]!='EEE':
                    assert b'"has_nonclassical_eee_lift":null' in line
                    counts[branches[0]+':'+strata[0]]+=1
                    continue
            row=json.loads(line)
            assert row['type']=='configuration' and row['schema_version']==header['schema_version']
            assert row['cofactor_id']==cofactor
            ordinal=row['configuration_ordinal'];assert ordinal>previous;previous=ordinal
            branch=row['branch'];assert branch in ('EEE','CEE','EEC')
            stratum=row['sampling']['stratum'];assert stratum in ('rational_root','hard_negative','easy_negative')
            assert row['record_id']==canonical_hash([cofactor,branch,row['indices']])
            counts[branch+':'+stratum]+=1
            roots=row['oracle']['roots'];assert bool(roots)==row['has_rational_slope']==(stratum=='rational_root')
            root_bricks=set();root_positive=set()
            for root in roots:
                geometry[branch+':rational_roots']+=1
                geometry[branch+(':nondegenerate_real_roots' if root['nondegenerate_real'] else ':degenerate_roots')]+=1
                if root['is_eee_euler_brick'] is True:
                    assert branch=='EEE';geometry['EEE:euler_brick_roots']+=1
                    assert root['is_perfect_cuboid'] is False
                    bid=root['canonical_brick_id'];assert isinstance(bid,str) and len(bid)==64
                    assert bid==canonical_hash(['primitive-brick',root['edges']])
                    root_bricks.add(bid)
                    if root['nonclassical'] is True:
                        edges=tuple(map(int,root['edges']));assert len(edges)==3 and min(edges)>0 and gcd(*edges)==1
                        for i,j in ((0,1),(0,2),(1,2)):
                            face=edges[i]*edges[i]+edges[j]*edges[j];assert isqrt(face)**2==face
                        body=sum(e*e for e in edges);assert isqrt(body)**2!=body
                        assert body==int(root['body_N'])
                        geometry['EEE:nonclassical_roots']+=1;root_positive.add(bid)
                    else:
                        assert root['nonclassical'] is False;geometry['EEE:known_family_roots']+=1
            assert root_bricks==set(row['canonical_brick_ids'])
            all_bricks.update(root_bricks);positive_bricks.update(root_positive)
            if branch!='EEE':
                assert row['has_nondegenerate_eee_lift'] is None and row['has_nonclassical_eee_lift'] is None
                continue
            assert row['has_nondegenerate_eee_lift']==bool(root_bricks)
            assert row['has_nonclassical_eee_lift']==bool(root_positive)
            fid=row['normalized_rotation_family_id'];assert isinstance(fid,str) and len(fid)==64
            qid=row['shared_pair_id'];assert isinstance(qid,str) and len(qid)==64
            # Two grouping namespaces cannot collide even if their digests do.
            query=queries.setdefault(qid,{'rows':0,'families':set(),'bricks':set(),'positives':[]})
            query['rows']+=1;query['families'].add(fid);query['bricks'].update(root_bricks)
            if root_positive:
                positive_records+=1;positive_families.add(fid)
                query['positives'].append((row['record_id'],fid,tuple(sorted(root_positive))))
    assert content.hexdigest()==manifest['storage']['uncompressed_sha256']
    assert uncompressed==manifest['storage']['uncompressed_bytes_submitted']
    assert rows==manifest['records_count']==manifest['storage']['records_including_header']-1
    assert dict(counts)==manifest['retained_counts']
    expected_geometry=manifest['geometry_counts']
    if fast:expected_geometry={k:v for k,v in expected_geometry.items() if k.startswith('EEE:')}
    assert dict(geometry)==expected_geometry
    counters=manifest['kernel_counters'];assert counters['dataset_configuration_records']==rows
    assert counters['dataset_compressed_bytes']==source.stat().st_size
    assert counters['dataset_uncompressed_bytes']==uncompressed
    assert counters['dataset_records_including_header']==rows+1
    assert counters.get('dataset_distinct_eee_bricks_in_block',0)==len(all_bricks)
    assert counters.get('dataset_distinct_nonclassical_eee_bricks_in_block',0)==len(positive_bricks)
    assert counters.get('dataset_nonclassical_eee_configurations',0)==positive_records
    if 'expected_result_counters' in item:assert counters==item['expected_result_counters']
    population=manifest['population_counts'];assert manifest['interrupted_unclassified_counter']==0
    assert sum(population.values())==manifest['population_classified_configurations']==counters['quadratics_evaluated']
    N=prod(2*e+1 for p,e in header['factors']);K=prod(24*e-4 for p,e in header['factors']);F=2**len(header['factors'])
    expected={'EEE':(K-3*F*N+3*F)//4,'EEC':(K-F*F)//8,'CEE':(K-F*F-F*(N-1))//4}
    for branch,total in expected.items():
        assert sum(v for k,v in population.items() if k.startswith(branch+':'))==total==counters['quadratics_'+branch]
        assert counts[branch+':rational_root']==population.get(branch+':rational_root',0)
    return {'cofactor_id':cofactor,'split':cofactor_split,'cohort':item['cohort'],'m':header['m'],
            'records':rows,'compressed_bytes':source.stat().st_size,'uncompressed_bytes':uncompressed,
            'queries':queries,'all_bricks':all_bricks,'positive_bricks':positive_bricks,
            'positive_families':positive_families,'positive_records':positive_records,
            'population':population,'retained':dict(counts),
            'block_evidence':{'task_id':header['task_id'],'records_sha256':compressed_pin,
                              'manifest_sha256':sha(mp),'collector_sha256':header['collector_sha256'],
                              'cofactor_id':cofactor,'records':rows}}


def summarize_and_purge(blocks):
    global_bricks=set();global_positive=set();global_families=set();global_positive_families=set()
    bysplit=[[] for _ in NAMES];cohorts={};rows=0;population=Counter();retained=Counter()
    seen_cofactors=set();seen_queries=set()
    for block in blocks:
        cid=block['cofactor_id'];assert cid not in seen_cofactors;seen_cofactors.add(cid)
        rows+=block['records'];population.update(block['population']);retained.update(block['retained'])
        global_bricks.update(block['all_bricks']);global_positive.update(block['positive_bricks'])
        global_positive_families.update(block['positive_families'])
        cohort=cohorts.setdefault(block['cohort'],{'blocks':0,'rows':0,'positive_configurations':0,'bricks':set(),'families':set()})
        cohort['blocks']+=1;cohort['rows']+=block['records'];cohort['positive_configurations']+=block['positive_records']
        cohort['bricks'].update(block['positive_bricks']);cohort['families'].update(block['positive_families'])
        for qid,query in block['queries'].items():
            assert qid not in seen_queries;seen_queries.add(qid)
            global_families.update(query['families'])
            bysplit[block['split']].append((qid,cid,query))
    def summarize(entries):
        families=set();positive_families=set();bricks=set();positive=set();cofactors=set();records=0;cfg=0
        for qid,cid,query in entries:
            cofactors.add(cid);records+=query['rows'];families.update(query['families']);bricks.update(query['bricks'])
            for rid,fid,bids in query['positives']:
                cfg+=1;positive_families.add(fid);positive.update(bids)
        return {'cofactors_with_retained_EEE':len(cofactors),'EEE_pair_queries':len(entries),'EEE_records':records,
                'positive_configurations':cfg,'relative_families':len(families),'primitive_bricks':len(bricks),
                'nonclassical_primitive_bricks':len(positive),'positive_relative_families':len(positive_families)}
    raw={name:summarize(bysplit[i]) for i,name in enumerate(NAMES)}
    kept=[[] for _ in NAMES];rejected=Counter();used_families=set();used_bricks=set();positive_plan=[]
    assignment=hashlib.sha256()
    for index in (2,1,0):
        # Update higher-priority group sets only after deciding the entire fold.
        add_families=set();add_bricks=set()
        for qid,cid,query in sorted(bysplit[index]):
            conflict_f=bool(query['families']&used_families);conflict_b=bool(query['bricks']&used_bricks)
            accept=not(conflict_f or conflict_b)
            assignment.update((NAMES[index]+':'+qid+':'+str(int(accept))+'\n').encode())
            if accept:
                kept[index].append((qid,cid,query));add_families.update(query['families']);add_bricks.update(query['bricks'])
            else:rejected[NAMES[index]+':'+('family_and_brick' if conflict_f and conflict_b else 'family' if conflict_f else 'brick')]+=1
            for rid,fid,bids in query['positives']:
                positive_plan.append({'record_id':rid,'cofactor_id':cid,'query_id':qid,'split':NAMES[index],
                                      'retained_after_group_purge':accept,'relative_family_id':fid,
                                      'nonclassical_brick_ids':list(bids)})
        used_families.update(add_families);used_bricks.update(add_bricks)
    post={name:summarize(kept[i]) for i,name in enumerate(NAMES)}
    for i in range(3):
        fi=set().union(*(q['families'] for _,_,q in kept[i])) if kept[i] else set()
        bi=set().union(*(q['bricks'] for _,_,q in kept[i])) if kept[i] else set()
        for j in range(i):
            assert all(not(fi&q['families']) and not(bi&q['bricks']) for _,_,q in kept[j])
    for cohort in cohorts.values():
        cohort['distinct_nonclassical_bricks']=len(cohort.pop('bricks'))
        cohort['distinct_positive_relative_families']=len(cohort.pop('families'))
    return {'corpus':{'complete_blocks':len(blocks),'retained_rows':rows,
                      'population_configurations':sum(population.values()),'population_by_stratum':dict(population),
                      'retained_by_stratum':dict(retained),'primitive_bricks':len(global_bricks),
                      'nonclassical_primitive_bricks':len(global_positive),'relative_families':len(global_families),
                      'positive_relative_families':len(global_positive_families),
                      'positive_configurations':sum(x['positive_records'] for x in blocks)},
            'cohorts':cohorts,'raw_cofactor_split':raw,'after_whole_query_priority_purge':post,
            'purged_query_reasons':dict(rejected),'query_assignment_sha256':assignment.hexdigest(),
            'positive_split_records':positive_plan}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--records',type=Path,nargs='+')
    parser.add_argument('--run-dir',type=Path);parser.add_argument('--campaign-manifest',type=Path)
    parser.add_argument('--require-all',action='store_true');parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--fast-eee',action='store_true',help='Only audited pinned compact producer: hash/count all lines, JSON-decode all EEE and skip central rows.')
    parser.add_argument('--cpus');parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    assert 1<=args.workers<=4 and not args.output.exists()
    started=time.monotonic();inputs,scope=discover(args)
    for item in inputs:item['fast_eee']=args.fast_eee
    if args.cpus:
        cpus={int(v) for v in args.cpus.split(',')};assert len(cpus)>=args.workers
        if scope:assert cpus.isdisjoint(scope['cpus_in_data_campaign'])
        assert cpus<=os.sched_getaffinity(0);os.sched_setaffinity(0,cpus)
    if args.workers==1:blocks=[read_block(item) for item in inputs]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:blocks=list(pool.map(read_block,inputs,chunksize=1))
    answer=summarize_and_purge(blocks)
    answer.update({'status':'EXACT_COMPLETE_SHARD_CENSUS_AND_SPLIT_FEASIBILITY_NOT_TRAINING',
                   'campaign_scope':scope,'block_evidence':[x['block_evidence'] for x in blocks],
                   'method':{'split_seed':SPLIT_SEED,'initial_assignment':'SHA256(seed:cofactor_id) modulo 10; buckets 0..5 train,6..7 validation,8..9 test.',
                             'purge':'Test kept first; remove each entire validation pair query touching any test brick or relative family; then remove each entire training query touching kept test/validation groups.',
                             'groups':'All observed EEE relative families and all actual primitive bricks, including classical outcomes; query IDs are cofactor-scoped.',
                             'semantic_checks':'All file/receipt hashes and row/stratum totals checked. All EEE JSON decoded; pinned compact central rows may bypass JSON decoding when fast_eee is enabled. Every nonclassical brick has primitive positivity, all three face squares and nonsquare body independently rechecked. Large root/orientation and family-tag derivations rely on the separately audited pinned collector.',
                             'limits':'Feasibility on the retained observed corpus only. No guarantee against unknown equivalences, no untouched prospective experiment, no threshold chosen after fitting.'},
                   'fast_eee':args.fast_eee,'NN_training_performed':False,'cuboid_coverage_credit':0,'input_mutations':False,
                   'source_sha256':sha(Path(__file__)),'elapsed_seconds':time.monotonic()-started})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as out:json.dump(answer,out,indent=2);out.write('\n')
    print(json.dumps({k:v for k,v in answer.items() if k not in ('block_evidence','positive_split_records')},indent=2))


if __name__=='__main__':main()
