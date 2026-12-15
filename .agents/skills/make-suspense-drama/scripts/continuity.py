"""Run from the drama project. Python 3.9+, no dependencies."""
import sys,json,hashlib,re
from pathlib import Path
from datetime import datetime, timezone

def check(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def save(p,x):
    with Path(p).open('x',encoding='utf8') as f:
        json.dump(x,f,ensure_ascii=False,indent=2)
def digest(file):
    p=Path(file).resolve()
    check(p.is_relative_to(Path.cwd()) and p.is_file(),f"Missing or outside project: {file}")
    return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,*args):
    policy=Path('image-policy.json')
    if cmd=='init':
        save(policy,dict(first=None,later=None,series=100,overrides={}))
        return
    if cmd in ('book','status'):
        ep=args[0]
        check(re.fullmatch('E[0-9]+',ep) and ep==f'E{int(ep[1:]):02d}' and int(ep[1:])>0,'Use E01, E02, ...')
        cfg=read(policy)
        limit=cfg['overrides'].get(ep,cfg['first' if ep=='E01' else 'later'])
        total=cfg['series']
        check(all(v is None or (type(v)==int and v>=0) for v in (limit,total)),'Invalid limits')
        folder=Path('image-log')
        folder.mkdir(exist_ok=True)
        records=[read(p) for p in folder.glob('*.json')]
        used=sum(x['episode']==ep for x in records)
        if cmd=='book':
            _,key,why=args
            check((limit is None or used<limit) and (total is None or len(records)<total),'STOP: image budget exhausted')
            check(why.strip() and key.strip() and not any(x['key']==key for x in records),'Empty reason or duplicate request key')
            save(folder/f'{len(records)+1:05d}.json',dict(episode=ep,key=key,reason=why,utc=datetime.now(timezone.utc).isoformat()))
            used+=1
            records.append(None)
        print(ep,used,'/',limit if limit is not None else 'unlimited','series',len(records),'/',total if total is not None else 'unlimited')
        return
    if cmd=='lock':
        out,*paths=args
        check(paths,'List the actual asset files')
        save(out,{p:digest(p) for p in paths})
        return
    check(cmd=='check','Commands: init | status | book | lock | check')
    plan=read(args[0])
    shots=plan['shots']
    order=read(plan['order'])['shots']
    check(shots and len(set(order))==len(order) and [s['id'] for s in shots]==order[:len(shots)],'Wrong shot order')
    if '--final' in args: check(len(order)==len(shots),'Missing shots')
    last=plan['initial']
    check(isinstance(last,dict),'initial must be an object')
    end=0
    for s in shots:
        name=s['id']
        check(s['start']==end and type(s['start']) is int and type(s['frames']) is int and s['frames']>0,name+' frame gap/overlap')
        end+=s['frames']
        check(isinstance(s['in'],dict) and isinstance(s['out'],dict) and set(last)==set(s['in'])==set(s['out']),name+' incomplete state')
        for key,val in last.items():
            if val!=s['in'][key]: check(str(s.get('bridge',{}).get(key,'')).strip(),name+' discontinuity '+key)
            if s['in'][key]!=s['out'][key]: check(str(s.get('action',{}).get(key,'')).strip(),name+' unexplained change '+key)
        check(s['locks'],name+' no locks')
        for lock in s['locks']:
            files=read(lock)
            check(files,name+' empty lock')
            for path,h in files.items(): check(digest(path)==h,name+' changed '+path)
        for clue in s.get('visible',[]):
            check(clue in plan['reveal'] and order.index(plan['reveal'][clue])<=order.index(name),name+' early clue '+clue)
        last=s['out']
    if '--final' in args: check(end==plan['totalFrames'],'Duration mismatch')
    print('OK',len(shots),'shots,',end,'frames')
if __name__=='__main__':
    try: run(*sys.argv[1:])
    except (ValueError,TypeError,KeyError,OSError,IndexError) as e: sys.exit('Check failed: '+str(e))

