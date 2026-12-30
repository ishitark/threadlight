"""Build a standalone read-only demo from a clean temporary DB."""
import os, tempfile, json
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ["MG_DB"]=str(Path(tmp)/"example.db")
    import app
    with app.connect() as c:
        rows=app.graph(c,'')
    assert len(rows)==25 and all(n['source']=='Example' for n in rows)
html=Path('index.html').read_text()
def replace_block(start,end,replacement):
    global html
    i=html.index(start)
    html=html[:i]+replacement+html[html.index(end,i):]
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
    $('add').onclick=()=>panel('Threadlight in action','<video controls autoplay playsinline style="width:100%" src="demo.mp4"></video><p>Sample data only. The private Sprite supports imports, voice search and saved memories.</p><a href="demo.mp4">Open full video ↗</a>');
""")
replace_block('    $("mic").onclick','    function rand()', '') if '$("mic").onclick' in html else None
html=html.replace('</style>','#mic,#reflect,#draft,.plain{display:none!important}</style>').replace('＋ Add memory','▶ Watch demo').replace('Pinecone settings','View project on GitHub').replace('>Tools</button>','>GitHub ↗</button>').replace('My atlas','Sample atlas').replace('No path yet. Add a bridging note or run Memory tools.','No path in this sample. Try two other memories.')
assert 'fetch(' not in html and 'getUserMedia' not in html
Path('docs/index.html').write_text(html)
