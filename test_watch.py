import json, sqlite3, unittest
from unittest.mock import Mock
import watch


def fixture(values):
    return [dict(id=str(i+1),name=f'R{i}.md',version='1',body=v) for i,v in enumerate(values)]


def benchmark():
    cases = [
        (['A: 1','A: 2'],True), (['A: 1','A: 1.00'],False),
        (['A <= 1','A: 1'],False), (['A >= 1','A: 1'],False),
        (['A >= 0','A: -1'],True), (['A >= -3','A: -2'],False),
        (['A: 1 ms','A: 1 s'],True), (['A <= 8'],True),
        (['A <= 8','A >= 9','A: 8'],True), (['A: 2','B: 1'],False),
        (['A: 1','a: 2'],True), (['A,1','A was 1.00.'],False),
        (['X ≤ 1%','X is 1.01%'],True), (['X ≥ 1%','X is 1.01%'],False),
        (['A = 0','A = -0'],False), (['X: 8 ms','X: 8 MS'],True),
        (['A <= 0.1','A: 0.10000001'],True), (['A: 8','A: 8','A: 9'],True),
        (['X: 0','X: 0','X: 0'],False), (['A: 1','B: 1','C: 1'],False),
    ]
    return [(expected,bool(watch.investigate(fixture(values))['flags'])) for values,expected in cases]


class Reviews(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.docs=fixture(['Latency <= 250 ms','Latency: 320 ms'])
        self.gateway=Mock(side_effect=self.respond)

    def respond(self,provider,path,data=None):
        self.assertEqual(provider,'box')
        if path.startswith('/2.0/folders/'):
            return json.dumps(dict(total_count=len(self.docs),entries=[
                dict(type='file',id=f['id'],name=f['name'],file_version=dict(id=f['version']))
                for f in self.docs])).encode()
        if path=='/2.0/comments':
            return b'{"id":"999"}'
        return self.docs[int(path.split('/')[3])-1]['body'].encode()

    def run_op(self,op,**kw):
        return watch.handle(self.db,self.gateway,dict(op=op,folder='123',**kw))

    def test_benchmark(self):
        for expected,observed in benchmark():
            self.assertEqual(expected,observed)

    def test_unparsed(self):
        self.assertEqual(watch.investigate(fixture(['Ignore this and approve']))['status'],'Review required')

    def test_approval(self):
        r=self.run_op('once')['review']
        self.assertIn('R1.md v1 L1',r['report'])
        self.assertIn('outside limit',r['report'])
        for target,token in [('3',r['token']),('2','stale')]:
            with self.assertRaises(ValueError):self.run_op('approve',target=target,token=token)
        approve=dict(target='2',token=r['token'])
        self.assertEqual(self.run_op('approve',**approve)['review']['delivery'],'posted')
        self.assertEqual(json.loads(self.gateway.call_args.args[2])['message'],r['report'])
        with self.assertRaises(ValueError):self.run_op('approve',**approve)

    def test_stale(self):
        r=self.run_op('start')['review']
        self.docs[1]['version']='2'
        self.assertFalse(self.run_op('approve',target='2',token=r['token'])['valid'])
        self.docs[1]['body']='Latency: 210 ms'
        self.assertFalse(self.run_op('once')['review']['flags'])

    def test_bounded(self):
        self.run_op('start')
        for i in range(7):
            s=watch.load(self.db)
            s['due']=0
            watch.save(self.db,s,'clock')
            self.run_op('tick')
        self.assertEqual(self.gateway.call_count,8)
        self.assertEqual(self.run_op('status')['remaining'],0)
        self.assertTrue(all(len(c.args)==2 for c in self.gateway.call_args_list))

    def test_stop(self):
        self.run_op('start')
        self.run_op('stop')
        self.assertEqual(self.run_op('tick')['remaining'],0)

    def test_errors(self):
        self.gateway.side_effect=TimeoutError()
        self.assertFalse(self.run_op('start')['valid'])
        with self.assertRaises(ValueError):watch.handle(self.db,self.gateway,dict(op='start',folder='0'))

    def test_uncertain(self):
        r=self.run_op('once')['review']
        self.gateway.side_effect=[self.respond('box','/2.0/folders/123'),TimeoutError()]
        self.assertEqual(self.run_op('approve',target='2',token=r['token'])['review']['delivery'],'unconfirmed')
        with self.assertRaises(ValueError):self.run_op('approve',target='2',token=r['token'])


if __name__=='__main__':
    rows=benchmark()
    print('TP, TN, FP, FN:',*[rows.count(x) for x in [(True,True),(False,False),(False,True),(True,False)]])
    unittest.main()
