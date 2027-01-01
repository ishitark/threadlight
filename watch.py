"""Bounded, opt-in Box reviews. No write is initiated by the polling loop."""
import hashlib
import json
import re
import threading
import time
from decimal import Decimal

lock = threading.Lock()
numeric = re.compile(r'[0-9]{1,24}')
claim = re.compile(r'([^:=<>|,]{1,70}?)\s*(<=|>=|≤|≥|:|=|,|\s+is\s+|\s+was\s+)\s*(-?\d{1,12}(?:\.\d{1,8})?)\s*([a-zA-Z%/$]*)', re.I)


def investigate(files):
    groups, skipped = {}, 0
    for f in files:
        for line, raw in enumerate(f['body'].splitlines(), 1):
            if not raw.strip():
                continue
            match = claim.fullmatch(raw.strip().rstrip('.;'))
            if not match:
                skipped += 1
                continue
            label, op, value, unit = match.groups()
            key = ' '.join(label.lower().split())
            if not key:
                skipped += 1
                continue
            op = '<=' if op in ('≤','<=') else '>=' if op in ('≥','>=') else '='
            cite = f"{f['name']} v{f['version']} L{line}"
            groups.setdefault(key, []).append((op, Decimal(value), unit, cite))
    flags, evidence = [], []
    for key, rows in groups.items():
        actual = [r for r in rows if r[0] == '=']
        limits = [r for r in rows if r[0] != '=']
        reasons = []
        if len({r[2] for r in rows}) > 1:
            reasons.append('units differ')
        else:
            if not actual:
                reasons.append('missing reading')
            if len({r[1] for r in actual}) > 1:
                reasons.append('readings disagree')
            if any((op == '<=' and v > cap) or (op == '>=' and v < cap)
                   for _,v,_,_ in actual for op,cap,_,_ in limits):
                reasons.append('outside limit')
            if any(op == '<=' and op2 == '>=' and low > high
                   for op,high,_,_ in limits for op2,low,_,_ in limits):
                reasons.append('incompatible limits')
        if reasons:
            flags.append(key+' · '+', '.join(reasons))
        evidence.append(key+' '+', '.join(f'{op}{val}{unit} [{cite}]' for op,val,unit,cite in rows))
    status = 'Review required' if flags or skipped or not groups else 'No numeric discrepancy found'
    report = '\n'.join(['Threadlight · '+status, *flags,
                        f'{skipped} unparsed lines · {len(groups)} metrics',
                        'Check units, scope and source dates before acting.', *evidence])
    return dict(report=report, flags=flags, skipped=skipped, status=status)


def manifest(call, folder):
    if not numeric.fullmatch(folder) or folder == '0':
        raise ValueError('Select a dedicated folder')
    path = f'/2.0/folders/{folder}/items?limit=100&fields=id,name,type,file_version'
    listing = json.loads(call('box', path))
    if listing['total_count'] > 100:
        raise ValueError('Folder too large')
    docs = []
    for item in listing['entries']:
        if item['type'] != 'file' or not item['name'].lower().endswith(('.txt','.md','.csv')):
            continue
        fid, version = item['id'], item['file_version']['id']
        if not numeric.fullmatch(fid) or not numeric.fullmatch(version):
            raise ValueError()
        docs.append(dict(id=fid, version=version, name=item['name']))
    if len(docs) > 8:
        raise ValueError('Choose at most eight documents')
    return sorted(docs, key=lambda r:r['id'])


def load(c):
    c.execute('CREATE TABLE IF NOT EXISTS box_watch (id INTEGER PRIMARY KEY, state TEXT)')
    row = c.execute('SELECT state FROM box_watch WHERE id=1').fetchone()
    return json.loads(row[0]) if row else dict(remaining=0, events=[])


def save(c, state, event):
    state['events'] = (state['events'] + [dict(at=int(time.time()), text=event)])[-30:]
    c.execute('INSERT OR REPLACE INTO box_watch VALUES(1,?)', (json.dumps(state),))
    c.commit()


def review(c, call, state):
    state.update(remaining=max(0,state['remaining']-1), due=int(time.time())+900, valid=False)
    save(c,state,'Checking folder '+state['folder'])
    docs = manifest(call,state['folder'])
    if not docs:
        state.pop('review',None)
        save(c,state,'Waiting for text, Markdown or CSV documents')
        return
    token = hashlib.sha256(json.dumps([state['folder'],docs]).encode()).hexdigest()
    if state.get('review',{}).get('token') == token:
        state['valid'] = True
        save(c,state,'Versions unchanged · reused investigation')
        return
    files = []
    for doc in docs:
        raw = call('box', '/2.0/files/'+doc['id']+'/content?version='+doc['version'])
        if not raw.strip() or len(raw)>100000:
            raise ValueError()
        files.append(dict(doc,body=raw.decode('utf-8-sig')))
    save(c,state,f'Read {len(files)} pinned versions')
    result = investigate(files)
    state.update(valid=True, review=dict(result, files=files, token=token, delivery='draft'))
    save(c,state,result['status']+' · report ready for approval')


def handle(c, call, d):
    with lock:
        s = load(c)
        op = d.get('op','status')
        if op == 'status':
            return s
        if op == 'stop':
            s['remaining'] = 0
            save(c,s,'Monitoring stopped')
        elif op in ('start','once','tick'):
            if op == 'tick':
                if not s['remaining'] or s['due'] > time.time():
                    return s
            else:
                folder = d['folder']
                if not numeric.fullmatch(folder) or folder=='0':
                    raise ValueError()
                if s.get('folder') != folder:
                    s = dict(folder=folder,events=[])
                s['remaining'] = 6 if op=='start' else 1
            try:
                review(c,call,s)
            except Exception:
                s.update(remaining=0,valid=False)
                save(c,s,'Check failed · stopped. Verify access, file sizes and folder limits.')
        elif op == 'approve':
            r = s['review']
            if (not s.get('valid') or d.get('token') != r['token'] or r['delivery']!='draft'
                    or d.get('target') not in [f['id'] for f in r['files']]
                    or len(r['report'])>1000):
                raise ValueError()
            docs = manifest(call,s['folder'])
            if docs != [{k:f[k] for k in ('id','version','name')} for f in r['files']]:
                s['valid']=False
                save(c,s,'Versions changed · delivery blocked. Run a new check.')
                return s
            r.update(delivery='unconfirmed',target=d['target'])
            save(c,s,'Approval recorded · sending once to file '+d['target'])
            payload = dict(item=dict(type='file',id=d['target']),message=r['report'])
            try:
                response = json.loads(call('box','/2.0/comments',json.dumps(payload).encode()))
                if not response.get('id'):
                    raise ValueError()
                r.update(delivery='posted',comment=response['id'])
                save(c,s,'Box confirmed comment '+str(response['id']))
            except Exception:
                save(c,s,'Delivery unconfirmed · inspect Box before any manual retry')
        else:
            raise ValueError()
        return s


def start(connect,call):
    def loop():
        while True:
            try:
                with connect() as c:
                    handle(c,call,dict(op='tick'))
            except Exception:
                print('Watch unavailable',flush=True)
            time.sleep(30)
    threading.Thread(target=loop,daemon=True).start()
