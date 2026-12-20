#!/usr/bin/env python3
"""Snapshot exact supplied subgroup data; no rank computation or search."""
import hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'geometry'))
from paired_models import axis_model,selected_seed


def main():
    original=ROOT/'data/trackC/mw_basis_certs.jsonl'
    rows=[json.loads(s) for s in original.read_text().splitlines()]
    rows=[r for r in rows if (r.get('m'),r.get('n'))==(17,16)]
    groups={}
    for side in ('P','Q'):
        model=axis_model(17,16,side);seed=selected_seed(side)
        old=next(r for r in rows if r['curve']==side)
        if list(map(str,model.to_legacy(seed)))!=old['basis'][0]:
            raise ArithmeticError('archived generator transport mismatch')
        encode=lambda pt:None if pt is None else list(map(str,pt))
        groups[side]={'generators':[encode(seed)],'offsets':[encode(t) for t in model.torsion_points()],
                      'provenance':{'archived_row':old,'scope':'supplied subgroup and eight explicit offsets; archive certification not re-proved'}}
    result={'schema_version':1,'fiber':[17,16],'groups':groups,
            'provenance':{'basis_file':str(original.relative_to(ROOT)),
             'basis_file_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),
             'transport':'x_old=4(X+U²)−middle, y_old=8Y; current t is reciprocal of legacy t',
             'complete_basis_claim':False}}
    path=HERE/'sample_17_16.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    certificates={side:json.loads((HERE.parent/'geometry'/('height_'+side+'.json')).read_text()) for side in ('P','Q')}
    (HERE/'sample_height_certificates.json').write_text(json.dumps(certificates,indent=2)+'\n')
    print(json.dumps({'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'groups':2,'generators_each':1,'offsets_each':8}))


if __name__=='__main__':main()
