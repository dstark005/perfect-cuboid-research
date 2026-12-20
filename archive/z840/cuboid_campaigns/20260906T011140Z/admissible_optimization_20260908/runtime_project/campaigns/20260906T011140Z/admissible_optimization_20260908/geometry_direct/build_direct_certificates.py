#!/usr/bin/env python3
"""Prepare exact certificates and refreshed pins for this isolated direct driver."""
from pathlib import Path
from hashlib import sha256
import argparse,json,sys
from geometry_tables import load_config,model
from paired_models import axis_model
from gram_height_certificate import build_gram
from direct_height import cap_from_certificate

HERE=Path(__file__).resolve().parent
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path);a=p.parse_args()
    doc,original,live_hash=load_config(a.config);records=[]
    for mode in ('original','doubled'):
        data=model(doc,original,mode);curve=axis_model(*doc['fiber'],'P')
        cert=build_gram(curve,list(data['seeds']),steps=4)
        path=HERE/('direct_height_'+mode+'.json');path.write_text(json.dumps(cert,indent=2)+'\n')
        cap=cap_from_certificate(cert,curve,data['seeds'],[None,data['torsion']],5000000000000000000000000000)
        records.append({'generator_mode':mode,'path':path.name,'sha256':digest(path),
                        'effective_seeds':[list(map(str,P)) for P in data['seeds']],'cap_100T_odd_upper':cap})
    (HERE/'certificate_manifest.json').write_text(json.dumps({'status':'PREPARED_EXACT_CERTIFICATES','fiber':doc['fiber'],
        'face':doc['face'],'live_fibre_sha256':live_hash,'records':records,'full_basis_claimed':False},indent=2)+'\n')
    manifest=json.loads((HERE/'build_manifest.json').read_text())
    manifest['geometry_tables_sha256']=digest(HERE/'geometry_tables.py')
    manifest['direct_height_sources']={name:digest(HERE/name) for name in ['geometry_driver.py','direct_height.py','direct_tiny.py',
        'paired_models.py','height_certificate.py','gram_height_certificate.py']}
    manifest['note']='Native binary and modular implementation copied unchanged; direct-map body predicate and certified height wrapper staged separately.'
    (HERE/'build_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'status':'PASS','records':records},indent=2))
if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
