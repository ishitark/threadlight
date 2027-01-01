"""Read only published fixtures from an immutable revision through the GitHub connector."""
import base64, datetime, hashlib, json
import app
revision='53a87ec1a6e5c05ec12620db522b54105e31a588'
files=[]
for name in ('Requirements.txt','Engineering.csv','QA.md'):
    path='examples/launch/'+name
    data=json.loads(app.call('github','/repos/ishitark/threadlight/contents/'+path+'?ref='+revision))
    raw=base64.b64decode(data['content'])
    files.append(dict(name=name,sha256=hashlib.sha256(raw).hexdigest()))
print(json.dumps(dict(revision=revision,at=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files)))
