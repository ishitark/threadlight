"""Build a standalone read-only demo from a clean temporary DB."""
import os, tempfile, json
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ["MG_DB"]=str(Path(tmp)/"example.db")
    import app
    with app.connect() as c:
        rows=app.graph(c,'')
    assert len(rows)==25 and all(n['source']=='Example' for n in rows)
html=Path('index.html').read_text().replace('const browserModelEnabled = false;', 'const browserModelEnabled = true;')
def replace_block(start,end,replacement,drop_end=False):
    global html
    i=html.index(start)
    j=html.index(end,i)+(len(end) if drop_end else 0)
    html=html[:i]+replacement+html[j:]
replace_block('      // Box controls start','      // Box controls end','',True)
replace_block('        // Private inference','        // End private inference','',True)
replace_block('    async function api','    window.onunhandledrejection',r"""
    const sample=DATA;
    async function api(action,data={}){
      if(action!=='graph') throw Error('Read-only demo');
      const terms=(data.q||'').toLowerCase().match(/[\p{L}\p{N}]{3,}/gu)||[];
      return sample.map(n=>{
        let text=(n.title+' '+n.body+' '+n.topic).toLowerCase();
        let score=terms.filter(t=>!['the','how','what','can','and','does','are'].includes(t)&&text.includes(t)).length;
        return {...n,score};
      });
    }
""".replace('DATA',json.dumps(rows).replace('<',r'\u003c')))
replace_block('    $("ai").onclick','    function rand()',"""    $('ai').onclick=()=>window.open('https://github.com/ishitark/threadlight','_blank','noopener');
    $("watchDemo").onclick=()=>{
      const dialog=document.createElement("dialog");
      dialog.setAttribute("aria-label","Threadlight demo");
      dialog.style.cssText="width:min(1080px,95vw);max-width:95vw;max-height:95dvh;background:#101322;color:white;border:1px solid #474564;border-radius:14px;padding:14px";
      dialog.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><strong>Would you ship? · 60 seconds</strong><button id="filmClose">Close ×</button></div>
        <video controls playsinline preload="metadata" poster="demo-cover.jpg" style="display:block;width:100%;max-height:68dvh;aspect-ratio:16/9;background:black" src="demo.mp4"></video>
        <p>Recorded GitHub import · Simulated Box gateway · <a href="demo.mp4" target="_blank" rel="noopener">Open full video ↗</a></p>`;
      document.body.append(dialog);
      const video=dialog.querySelector("video");
      dialog.onclose=()=>{video.pause();dialog.remove()};
      dialog.querySelector("button").onclick=()=>dialog.close();
      dialog.showModal();
      video.play().catch(()=>{});
    };
""")
# Remove write controls and handlers at build time, including the microphone.
replace_block('      /><button\n        type="button"\n        id="mic"', '    </form>', '      />\n')
replace_block('          \'<button class=plain onclick="removeNote(', '      );\n      if (prior)', '          "",\n')
replace_block('    async function removeNote', '    function browse()', '')
replace_block('        $("draft").onclick', '      };\n      renderBrief();', '')
replace_block('      $("reflect").onclick', '    }\n    let canvas', '')
html=html.replace('<button id=draft>Save as a note</button>', '').replace('<button class=primary id=reflect>Write a reflection</button>', '')
html=html.replace('id="add" class="primary">＋ Add memory','id="watchDemo" class="primary">▶ Watch demo').replace('Pinecone settings','View project on GitHub').replace('>Tools</button>','>GitHub ↗</button>').replace('My atlas','Sample atlas').replace('No path yet. Add a bridging note or run Memory tools.','No path in this sample. Try two other memories.')
import hashlib, watch
receipt=json.loads(Path('docs/receipt.json').read_text())
files=[]
for item in receipt['files']:
    assert item['name'] in ('QA.md','Requirements.txt','Engineering.csv')
    raw=(Path('examples/launch')/item['name']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==item['sha256']
    files.append(dict(item,body=raw.decode(),version=receipt['revision'][:7]))
review=watch.investigate(files)
events=[dict(step='01',text='GitHub connector · retrieved three pinned sources'),
        dict(step='02',text='Compared two observations against the 250 ms limit'),
        dict(step='03',text='Flagged 320 ms · 70 ms above limit'),
        dict(step='04',text='Prepared cited report · no delivery')]
sample=dict(receipt,events=events,review=dict(review,files=files),valid=True)
html=html.replace('Box monitor</button>', 'Investigation timeline</button>').replace(
    'async()=>renderWatch(await api("watch",{op:"status"}))',
    '()=>renderWatch('+json.dumps(sample).replace('<',r'\u003c')+',true)')
replace_block('      async function request(op,extra={})','    function caseEditor(', '    }\n')

assert all(x not in html for x in ['private inference', 'fetch("/api"', 'getUserMedia', 'removeNote(', 'Save as a note','Write a reflection','"add"', 'id="mic"', 'api("delete"'])
assert 'id="watchDemo"' in html and 'id="research"' in html
Path('docs/index.html').write_text(html)
