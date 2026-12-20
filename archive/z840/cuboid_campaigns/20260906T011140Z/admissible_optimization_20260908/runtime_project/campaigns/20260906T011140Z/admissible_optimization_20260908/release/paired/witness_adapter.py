"""Independent Python/GMP boundary, with durable candidate-first transport.

No notifications, remote access, or campaign receipts. A failed/unavailable
verifier is unresolved, never a rejected perfect cuboid. Real negative controls
exercise this module without inventing a positive perfect cuboid.
"""
import hashlib,json,math,os,pathlib,stat,subprocess,time

MAX_RECORD=8*1024*1024


def sha(path):
    h=hashlib.sha256()
    with pathlib.Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def directory_sync(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


def canonical(record):
    raw=(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n').encode()
    if len(raw)>MAX_RECORD:raise ValueError('candidate record exceeds bounded transport capability')
    return raw


def append(path,record):
    raw=canonical(record)
    fd=os.open(path,os.O_WRONLY|os.O_APPEND|os.O_CREAT|os.O_NOFOLLOW|os.O_NONBLOCK,0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):raise ValueError('candidate journal must be a regular file')
        offset=0
        while offset<len(raw):
            written=os.write(fd,raw[offset:])
            if written<=0:raise OSError('candidate journal short write')
            offset+=written
        os.fsync(fd)
    finally:os.close(fd)
    directory_sync(pathlib.Path(path).parent)


def save(path,record):
    raw=canonical(record);path=pathlib.Path(path)
    tmp=path.with_name(path.name+'.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
    try:
        offset=0
        while offset<len(raw):
            n=os.write(fd,raw[offset:])
            if n<=0:raise OSError('status short write')
            offset+=n
        os.fsync(fd)
    finally:os.close(fd)
    os.replace(tmp,path);directory_sync(path.parent)


def decimal(v):
    if not isinstance(v,str) or not v or len(v)>400000 or any(c<'0' or c>'9' for c in v):
        raise ValueError('strict positive decimal string required')
    n=int(v)
    if n<=0:raise ValueError('positive length required')
    return n


def normalize_record(record):
    """Accept paired fields or geometry's exact seven-entry integer_lengths.

An outer durable transport event may wrap the original in `candidate`.
Conflicting redundant fields are refused, never silently overwritten.
"""
    if not isinstance(record,dict):raise ValueError('candidate must be an object')
    raw=record
    for _ in range(4):
        if 'edges' in raw or 'integer_lengths' in raw:break
        if not isinstance(raw.get('candidate'),dict):break
        raw=raw['candidate']
    normalized=dict(raw)
    if 'integer_lengths' in raw:
        values=raw['integer_lengths']
        if not isinstance(values,list) or len(values)!=7:raise ValueError('integer_lengths must have exactly seven entries')
        strings=[]
        for value in values:
            if type(value) is int:value=str(value)
            strings.append(str(decimal(value)))
        derived={'edges':strings[:3],'face_diagonals':strings[3:6],'body_diagonal':strings[6]}
        for key,value in derived.items():
            if key in raw and raw[key]!=value:raise ValueError('conflicting redundant candidate lengths: '+key)
            normalized[key]=value
    return normalized


# Public spelling shared with the geometry production selector.
normalize_candidate=normalize_record


def python_check(record):
    record=normalize_record(record)
    edges=record.get('edges')
    if not isinstance(edges,list) or len(edges)!=3:raise ValueError('three edges required')
    a,b,c=map(decimal,edges)
    norms=(a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c)
    roots=[math.isqrt(n) for n in norms]
    flags=[r*r==n for r,n in zip(roots,norms)]
    primitive=math.gcd(a,b,c)==1
    given=record.get('face_diagonals')
    supplied_ok=False
    if isinstance(given,list) and len(given)==3 and 'body_diagonal' in record:
        supplied=[decimal(v) for v in given]+[decimal(record['body_diagonal'])]
        supplied_ok=supplied==roots
    return {'edges':list(map(str,(a,b,c))),'diagonals':list(map(str,roots)),
            'square_flags':flags,'perfect_cuboid':all(flags),'primitive':primitive,
            'supplied_seven_lengths_match':supplied_ok}


def inspect_verifier(path,expected):
    if not isinstance(expected,str) or len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected):
        raise ValueError('strict SHA256 required')
    try:
        path=pathlib.Path(path)
        if not path.is_file() or not os.access(path,os.X_OK):return {'status':'UNAVAILABLE'}
        actual=sha(path)
        return {'status':'PIN_OK' if actual==expected else 'PIN_MISMATCH','sha256':actual}
    except OSError as exc:return {'status':'UNAVAILABLE','error':str(exc)}


def verify(record,verifier,verifier_sha256,output_dir,*,claimed_perfect=True,timeout=30):
    """Preserve and print the supplied record BEFORE any verifier dependency."""
    out=pathlib.Path(output_dir)
    out.mkdir(parents=True,mode=0o700,exist_ok=False)
    pending={'status':'CANDIDATE_PENDING','candidate':record,'claimed_perfect':bool(claimed_perfect),
             'coverage_credited':0,'notifications_sent':False}
    # Stream copy comes first, so a subsequent disk failure retains the numbers.
    try:print(json.dumps(pending),flush=True)
    except OSError:
        try:print(json.dumps(pending),file=__import__('sys').stderr,flush=True)
        except OSError:pass
    append(out/'CANDIDATE_PENDING.jsonl',pending)
    save(out/'status.json',pending)
    result=dict(pending);result['verifier_expected_sha256']=verifier_sha256
    try:
        result['normalized_candidate']=normalize_record(record)
        result['python']=python_check(record)
    except (ValueError,TypeError,KeyError) as exc:
        result.update(status='INVALID_CANDIDATE_PENDING',error=str(exc))
        save(out/'status.json',result);return result
    pin=inspect_verifier(verifier,verifier_sha256);result['verifier']=pin
    if pin['status']!='PIN_OK':
        result.update(status='GMP_VERIFICATION_PENDING',reason='GMP_'+pin['status'])
        save(out/'status.json',result);return result
    if type(timeout) is not int or not 1<=timeout<=300:raise ValueError('verifier timeout capability')
    started=time.monotonic()
    try:
        completed=subprocess.run([str(verifier),*result['python']['edges']],capture_output=True,timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        completed=None;result.update(status='GMP_VERIFICATION_PENDING',reason='GMP_TIMEOUT')
        stdout=exc.stdout or b'';stderr=exc.stderr or b''
    except OSError as exc:
        completed=None;result.update(status='GMP_VERIFICATION_PENDING',reason='GMP_EXECUTION_FAILED',error=str(exc))
        stdout=b'';stderr=str(exc).encode()
    else:
        stdout,stderr=completed.stdout,completed.stderr
        result['verifier_returncode']=completed.returncode
    result['verifier_seconds']=time.monotonic()-started
    for name,data in (('gmp.stdout',stdout),('gmp.stderr',stderr)):
        fd=os.open(out/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
    directory_sync(out)
    if completed is None:
        save(out/'status.json',result);return result
    try:
        answer=json.loads(stdout)
        if not isinstance(answer,dict) or answer.get('edges')!=result['python']['edges']:
            raise ValueError('GMP response does not identify the exact supplied edges')
        py=result['python'];success=(completed.returncode==0 and answer.get('status')=='VERIFIED' and answer.get('perfect_cuboid') is True)
        rejected=(completed.returncode==1 and answer.get('status')=='REJECTED' and answer.get('perfect_cuboid') is False)
        if success:
            if not (py['perfect_cuboid'] and py['primitive'] and py['supplied_seven_lengths_match'] and
                    answer.get('diagonals')==py['diagonals'] and answer.get('square_flags')==[True]*4 and
                    answer.get('gcd')=='1' and answer.get('primitive') is True):
                result['status']='DISAGREEMENT'
            else:result['status']='VERIFIED_BY_PYTHON_AND_GMP'
        elif rejected:
            if answer.get('square_flags')!=py['square_flags'] or answer.get('floor_roots')!=py['diagonals']:
                raise ValueError('GMP rejection arithmetic does not match the independent Python check')
            if py['perfect_cuboid'] or claimed_perfect:result['status']='DISAGREEMENT'
            else:result['status']='REJECTED_BY_BOTH'
        else:raise ValueError('GMP exit/status does not certify acceptance or rejection')
        result['gmp']=answer
    except (ValueError,TypeError) as exc:
        result.update(status='GMP_VERIFICATION_PENDING',reason='GMP_PROTOCOL_INVALID',error=str(exc))
    append(out/'VERIFICATION_RESULTS.jsonl',result)
    save(out/'status.json',result)
    try:print(json.dumps(result),flush=True)
    except OSError:pass
    return result
