import os, tempfile, unittest, json
from unittest.mock import patch
from pathlib import Path
tmp = tempfile.TemporaryDirectory()
os.environ['MG_DB'] = str(Path(tmp.name) / 'test.db')
import app

class EngineTests(unittest.TestCase):
    def test_box_versions(self):
        with patch.object(app,'call',side_effect=[
            b'{"name":"QA.md","file_version":{"id":"42"}}',
            b'{"entries":[{"id":"41","trashed_at":"yesterday"},{"id":"40"}]}',
            b"Latency: 220 ms",b"Latency: 310 ms"
        ]) as gateway:
            pair=app.run(None,dict(action='versions',ref="123"))
            self.assertEqual([r['body'] for r in pair],["Latency: 220 ms","Latency: 310 ms"])
            self.assertEqual([c.args[1] for c in gateway.call_args_list[-2:]],
                             ['/2.0/files/123/content?version=40','/2.0/files/123/content?version=42'])
        with patch.object(app,'call',side_effect=[
            b'{"name":"QA.txt","file_version":{"id":"42"}}',b'{"entries":[]}']):
            with self.assertRaises(ValueError): app.box_versions("123")
        with self.assertRaises(ValueError): app.box_versions("123/other")

    def test_draft_checks(self):
        facts = ["Gravity draws gas into halos.", "The review lasted 12 days."]
        for claim in ["Gravity never draws gas into halos.",
                      "The review lasted 13 days.",
                      "Gravity draws gas into halos. Bananas ripen quickly."]:
            self.assertFalse(app.grounded(claim, facts))
        self.assertTrue(app.grounded("The review lasted 12 days.", facts))

    def test_local_draft(self):
        with patch.object(app.subprocess, 'run') as run:
            run.return_value.stdout = '"Graphs connect notes."'
            self.assertEqual(app.summarize(dict(question='Why?', evidence=['Graphs connect notes.'])), dict(answer='Graphs connect notes.',supported=True))
            self.assertEqual(run.call_args.kwargs['timeout'],45)
            for bad in [[], [''] , ['x'*421], ['x']*4]:
                with self.assertRaises(ValueError):
                    app.summarize(dict(question='Why?', evidence=bad))
            run.assert_called_once()

    def test_unsupported_draft(self):
        ev=['Graph databases store relationships between notes.']
        for out,ok in [('"Graph databases store relationships."',True),('"Insufficient evidence"',True),
                       ('"Bananas ripen quickly near warm windows."',False),
                       ('"Insufficient evidence, but bananas ripen near warm windows."',False)]:
            with patch.object(app.subprocess, 'run') as run:
                run.return_value.stdout = out
                self.assertEqual(app.summarize(dict(question='Why?', evidence=ev))['supported'],ok)

    def setUp(self):
        self.c = app.connect()
        self.addCleanup(self.c.close)
    def run_action(self, action, **params):
        return app.run(self.c, dict(action=action, **params))
    def test_graph(self):
        rows=self.run_action('graph',q='gravity')
        self.assertEqual(len(rows),25)
        self.assertEqual(max(rows,key=lambda x:x['score'])['topic'],'Science')
        self.assertTrue(all(i!=n['id'] for n in rows for _,i,_ in n['links']))
    def test_notes(self):
        i=self.run_action('add',body='Graph and memory',title='test',topic='Auto')
        self.assertEqual(self.run_action('graph')[0]['id'],i)
        self.run_action('delete',id=i)
        self.assertEqual(len(self.run_action('graph')),25)
    @patch('app.call',side_effect=[b'{"name":"demo.md"}',b'Example text'])
    def test_box(self,call):
        self.run_action('add',source='Box',ref='123',topic='Design')
        self.assertEqual(self.run_action('graph')[0]['source'],'https://app.box.com/file/123')
        self.assertEqual([v.args[1] for v in call.call_args_list],['/2.0/files/123?fields=name','/2.0/files/123/content'])
    @patch('app.call',return_value=b'{"results":{"channels":[{"alternatives":[{"transcript":"hello"}]}]}}')
    def test_voice(self,call):
        self.assertEqual(self.run_action('voice',audio='YWJj'),'hello')
    @patch('app.call')
    def test_unsafe_imports(self,call):
        for provider in ('Box','GitHub'):
            with self.assertRaises(ValueError):
                self.run_action('add',source=provider,ref='../admin',topic='Science')
        call.assert_not_called()
if __name__=='__main__':unittest.main()
