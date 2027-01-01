import watch
import base64,collections,functools,http.server,json,math,os,re,sqlite3,subprocess,urllib.request
from pathlib import Path
os.chdir(Path(__file__).parent)
db=os.environ.get('MG_DB','memory.sqlite3')
def connect():
    return sqlite3.connect(db,timeout=10)
with connect() as c:
    c.execute('CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY AUTOINCREMENT,title,body,topic,source,vector)')
    if not c.execute('select count(*) from notes').fetchone()[0]:
        for line in Path('samples.txt').read_text().splitlines():
            c.execute("insert into notes(topic,title,body,source) values(?,?,?,'Example')",line.split('|'))
@functools.lru_cache()
def gateways():
    data=json.loads(subprocess.check_output(['sprite-env','connectors','list'],timeout=10))
    return {i['provider']:i['gateway_base_url'] for i in data['connections']}
def call(provider,path,data=None,mime='application/json'):
    req=urllib.request.Request(gateways()[provider]+path,data,{'Content-Type':mime,'User-Agent':'MindGalaxy/1'})
    with urllib.request.urlopen(req,timeout=35) as f:
        raw=f.read(1500000)
    if len(raw)>=1500000:raise ValueError('File too large')
    return raw
def words(t):
    return collections.Counter(w for w in re.findall(r'[^\W_]{3,}',t.lower()) if w not in 'the and for with into this that from are was have can how what why when which your about does its than through their use one not each also'.split())
def dot(a,b):
    return sum(v*b.get(k,0) for k,v in a.items())
def graph(c,q):
    rows=[dict(zip(['id','title','body','topic','source','vec'],r)) for r in c.execute('select * from notes order by id desc')]
    bags=[words(n['title']+' '+n['title']+' '+n['body']) for n in rows]
    df=collections.Counter(w for b in bags for w in b)
    def weight(b):
        v={w:(1+math.log(f))*math.log(2+len(rows)/(1+df[w])) for w,f in b.items()}
        norm=math.sqrt(dot(v,v)) or 1
        return {k:x/norm for k,x in v.items()}
    vectors=list(map(weight,bags))
    sem=[json.loads(n.pop('vec') or '[]') for n in rows]
    for i,n in enumerate(rows):
        links=[]
        for j,m in enumerate(rows):
            if i==j:continue
            shared=bags[i].keys() & bags[j].keys()
            value=dot(vectors[i],vectors[j])
            if sem[i] and sem[j]: value+=max(0,sum(a*b for a,b in zip(sem[i],sem[j]))-.55)
            if n['topic']==m['topic']:value+=.08
            if value>0:links.append((value,m['id'],sorted(shared,key=lambda w:(df[w],w))[:3]))
        n['links']=sorted(links,reverse=True)[:4]
        n['embedded']=bool(sem[i])
        n['score']=dot(weight(words(q)),vectors[i])+int(bool(q) and q.lower() in (n['title']+' '+n['body']+' '+n['topic']).lower())
    return rows
topics=['Intelligence','Design','Engineering','Science','Learning']
import threading
model_slot = threading.BoundedSemaphore(1)

STOP=set('the and that this with from have been were what which when where there their about would could should into than then them they your only also does not are for was but can how why who its our out any all'.split())
def content_words(text):
    return {w for w in re.findall(r'[a-z0-9]+',text.lower()) if len(w)>3 and w not in STOP}
def grounded(answer,evidence):
    # Cheap guard for the small model: most content words must occur in the evidence.
    if answer.strip().strip('."\'').lower()=='insufficient evidence':return True
    corpus = ' '.join(evidence)
    def numbers(text):
        return set(re.findall(r'(?<![\w.])[-+]?\d+(?:[.,]\d+)*%?',text))
    if numbers(answer) - numbers(corpus):
        return False
    for sentence in re.split(r'(?<=[.!?])\s+|\n+',answer.strip()):
        words = content_words(sentence)
        if not words or len(words & content_words(corpus)) / len(words) < 0.6:
            return False
        neg = r"\b(?:not|never|none|no|without|cannot)\b|n['’]t\b"
        if not any(bool(re.search(neg, sentence.lower())) == bool(re.search(neg, part.lower()))
                   and len(words & content_words(part)) >= min(2, len(words))
                   for excerpt in evidence for part in re.split(r'(?<=[.!?])\s+',excerpt)):
            return False
    return True

def summarize(d):
    question, evidence = d['question'], d['evidence']
    if not isinstance(question,str) or not 0 < len(question) <= 240:
        raise ValueError()
    if not isinstance(evidence,list) or not 1 <= len(evidence) <= 3 or not all(
        isinstance(x,str) and 0 < len(x) <= 420 for x in evidence
    ):
        raise ValueError()
    if not model_slot.acquire(blocking=False):
        raise RuntimeError()
    try:
        output = subprocess.run(
            ['node','synthesize.mjs'], check=True, timeout=45,
            input=json.dumps(dict(question=question,evidence=evidence)),
            capture_output=True, text=True
        )
        answer = json.loads(output.stdout.strip().splitlines()[-1])
        if not isinstance(answer,str) or not answer.strip():
            raise ValueError()
        return dict(answer=answer,supported=grounded(answer,evidence))
    finally:
        model_slot.release()

def box_versions(ref):
    if not isinstance(ref,str) or not re.fullmatch(r'[0-9]{1,24}',ref):
        raise ValueError()
    path='/2.0/files/'+ref
    info=json.loads(call('box',path+'?fields=name,file_version'))
    if not info['name'].lower().endswith(('.md','.txt','.csv')):
        raise ValueError()
    current=info['file_version']['id']
    history=json.loads(call('box',path+'/versions?limit=100&fields=id,trashed_at,created_at'))
    prior=next((v['id'] for v in history['entries']
                if v['id']!=current and not v.get('trashed_at')),None)
    if not all(isinstance(v,str) and re.fullmatch(r'[0-9]{1,24}',v) for v in (prior,current)):
        raise ValueError()
    result=[]
    for label,version in [('Previous',prior),('Current',current)]:
        raw=call('box',path+'/content?version='+version)
        if not raw or len(raw)>100000: raise ValueError()
        result.append(dict(name=label+' · '+info['name'],body=raw.decode('utf-8-sig')))
    return result

def run(c,d):
    action=d['action']
    if action=='watch':return watch.handle(c,call,d)
    if action=='versions':return box_versions(d['ref'])
    if action=='summarize':return summarize(d)
    if action=='graph':return graph(c,d.get('q',''))
    if action=='voice':
        x=json.loads(call('deepgram','/v1/listen?model=nova-3&smart_format=true',base64.b64decode(d['audio']),'audio/webm'))
        return x['results']['channels'][0]['alternatives'][0]['transcript']
    if action=='embed':
        rows=c.execute('select id,title,body from notes where vector is null limit 32').fetchall()
        if not rows:return 0
        payload={'model':'multilingual-e5-large','parameters':{'input_type':'passage','truncate':'END'},'inputs':[{'text':(t+' '+b)[:1500]} for _,t,b in rows]}
        res=json.loads(call('pinecone','/embed',json.dumps(payload).encode()))
        for r,v in zip(rows,res['data'],strict=True):
            c.execute('update notes set vector=? where id=?',(json.dumps(v['values']),r[0]))
        return len(rows)
    if action=='delete':
        c.execute('delete from notes where id=?',(int(d['id']),));return True
    if action!='add':raise ValueError()
    src=d.get('source','Note');ref=d.get('ref','').strip()
    t=d.get('title','').strip();b=d.get('body','').strip()
    if src=='GitHub' and re.fullmatch(r'[\w-]+/[\w.-]+',ref) and not ref.endswith(('/.','/..')):
        data=json.loads(call('github','/repos/'+ref+'/readme'))
        t=ref;b=base64.b64decode(data['content']).decode();src='https://github.com/'+ref
    elif src=='Box' and ref.isdigit():
        t=json.loads(call('box','/2.0/files/'+ref+'?fields=name'))['name']
        if not t.lower().endswith(('.md','.txt')):raise ValueError()
        b=call('box','/2.0/files/'+ref+'/content').decode('utf-8-sig');src='https://app.box.com/file/'+ref
    elif src!='Note':raise ValueError()
    if not t or not b or len(b)>100000:raise ValueError()
    topic=d['topic']
    if topic not in topics:
        scores=collections.Counter()
        for n in graph(c,t+' '+b[:800]):scores[n['topic']]+=n['score']
        topic=max(scores,key=scores.get) if sum(scores.values()) else 'Learning'
    return c.execute('insert into notes(title,body,topic,source) values(?,?,?,?)',(t[:120],b,topic,src)).lastrowid
class Handler(http.server.BaseHTTPRequestHandler):
    def send(self,data,mime='application/json',status=200):
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=='/':
            from build_sprite import bundle
            self.send(bundle().encode(),'text/html; charset=utf-8')
        else:self.send_error(404)
    def do_POST(self):
        if self.path!='/api' or self.headers.get('X-MindGalaxy')!='1':return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<6000000:raise ValueError()
            with connect() as c:out=run(c,json.loads(self.rfile.read(size)))
            self.send(json.dumps(out).encode())
        except Exception as e:
            print(type(e).__name__,getattr(e,'code',''),flush=True)
            self.send(b'{"error":"Could not complete request. Check the source, size and connector access."}',status=400)
if __name__=='__main__':
    watch.start(connect,call)
    http.server.ThreadingHTTPServer((os.getenv('MG_HOST','127.0.0.1'),8080),Handler).serve_forever()
