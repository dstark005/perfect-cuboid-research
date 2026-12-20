#!/usr/bin/env python3
"""Pin an isolated self-contained paired runtime; never edits upstream files."""
import hashlib,json,pathlib,shutil
HERE=pathlib.Path(__file__).resolve().parent
UPSTREAM=HERE.parent/'geometry'
RUNTIME=('paired_search.py','paired_core.py','paired_ec.py','paired_models.py',
         'height_certificate.py','sample_17_16.json','sample_height_certificates.json',
         'README.md','benchmark.py','review.py','io_review.py','make_fixture.py','freeze.py')


def main():
    upstream={}
    for name in ('paired_models.py','height_certificate.py'):
        data=(UPSTREAM/name).read_bytes()
        upstream[name]=hashlib.sha256(data).hexdigest()
        target=HERE/name
        if target.exists() and target.read_bytes()!=data:
            raise ValueError('refusing to replace a different frozen helper')
        target.write_bytes(data)
    rows=[]
    for name in RUNTIME:
        path=HERE/name;data=path.read_bytes()
        rows.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
    bundle=hashlib.sha256(''.join(r['path']+' '+r['sha256']+'\n' for r in rows).encode()).hexdigest()
    manifest={'schema_version':1,'source_bundle_sha256':bundle,'files':rows,'upstream_helpers':upstream,
        'dependencies':{'runtime':'Python3.11+ stdlib (tested3.12); frozen helper modules; current selected live-fibre text file',
                        'new_height_certificate_builder':'optional SymPy; not needed with supplied certificates'},
        'scope':'two supplied subgroup coefficient boxes; optional certified rank-one body caps',
        'campaign_interval_credit':False,'production_selection':'not selected by this implementation',
        'default_method':'paired','default_height_cap':'off'}
    (HERE/'SOURCE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':main()
