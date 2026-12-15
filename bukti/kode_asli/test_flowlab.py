import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from flowlab import features,consensus,metrics,validate_bundle,check_test,messages,request_payload,PROVIDERS

class IntegrityTests(unittest.TestCase):
    def test_provider_specific_nonthinking_parameters(self):
        msg=[{'role':'user','content':'TEST ONLY'}]
        a=request_payload('deepinfra','deepseek-ai/DeepSeek-V4-Flash-0731',msg,64)
        b=request_payload('deepseek','deepseek-v4-flash',msg,64)
        self.assertEqual(a['reasoning_effort'],'none');self.assertNotIn('thinking',a)
        self.assertEqual(b['thinking'],{'type':'disabled'});self.assertNotIn('reasoning_effort',b)
        self.assertEqual(a['messages'],b['messages']);self.assertEqual(a['response_format'],b['response_format'])
        self.assertEqual(PROVIDERS['deepinfra']['base_url'],'https://api.deepinfra.com/v1/openai')
    def test_unknown_provider_cannot_receive_credentials(self):
        with self.assertRaises(ValueError):request_payload('unknown','model',[],64)
    def trades(self,n=8):
        return [{'a':i,'T':i*900000,'p':'100','q':'2','m':bool(i%2)} for i in range(n)]
    def test_side_and_context(self):
        bars,samples=features(self.trades(),0,8*900000)
        self.assertEqual(bars[0]['delta_btc'],'2');self.assertEqual(bars[1]['delta_btc'],'-2')
        self.assertEqual(bars[1]['cvd_btc'],'0');self.assertEqual(len(samples),4)
        self.assertEqual(len(samples[0]['context']),4)
        self.assertEqual(samples[0]['target']['start_ms'],3600000)
    def test_duplicate_missing_and_boolean_rejected(self):
        rows=self.trades()
        with self.assertRaises(ValueError):features(rows+[rows[0]],0,8*900000)
        with self.assertRaises(ValueError):features(rows[:2]+rows[3:],0,8*900000)
        rows[0]['m']='false'
        with self.assertRaises(ValueError):features(rows,0,8*900000)
    def test_midnight_context_exclusion(self):
        bars,s=features(self.trades(100),0,100*900000)
        self.assertFalse(any(x['target']['start_ms']>=86400000 for x in s))
        self.assertEqual(bars[96]['cvd_btc'],'2')
    def test_consensus_tie_not_neutral_and_panel(self):
        v=[{'sample_id':'x','rater_id':str(i),'label':l} for i,l in enumerate(['akumulasi','distribusi','netral'])]
        c=consensus(v);self.assertIsNone(c['labels'][0]['label']);self.assertEqual(c['excluded_no_majority'],1)
        with self.assertRaises(ValueError):consensus(v+[v[0]])
        with self.assertRaises(ValueError):consensus(v[:2])
    def test_invalid_output_counts_as_wrong(self):
        m=metrics(['akumulasi','distribusi','netral'],['akumulasi',None,'netral'])
        self.assertAlmostEqual(m['accuracy'],2/3);self.assertEqual(m['invalid'],1)
        self.assertEqual(m['per_class']['distribusi']['recall'],0)
    def test_unreviewed_bundle_cannot_evaluate(self):
        with self.assertRaises(ValueError):validate_bundle({'status':'draft','expert_review':'pending'})
    def bundle(self):
        examples=[{'sample_id':str(i),'split':'development','label':l,'context':[], 'target':{},'target_end_ms':i+1} for i,l in enumerate(['akumulasi','distribusi','netral','akumulasi','distribusi'])]
        return {'status':'frozen','expert_review':'completed','approved_by':'TEST ONLY','frozen_at_utc':'test',
                'label_definitions':{l:'TEST ONLY' for l in ['akumulasi','distribusi','netral']},'examples':examples,
                'development_end_ms':10,'sampling_plan':'TEST ONLY','main_sample_size_justification':'TEST ONLY', 'instruction':'TEST ONLY'}
    def test_test_context_cannot_overlap_development(self):
        b=self.bundle()
        with self.assertRaises(ValueError):check_test([{'sample_id':'x','split':'test','context_start_ms':9}],b)
        self.assertTrue(check_test([{'sample_id':'x','split':'test','context_start_ms':10}],b))
    def test_same_target_and_exactly_five_examples(self):
        b=self.bundle();s={'context':[{'value':1}],'target':{'value':2}}
        z=messages(s,b,'zero_shot');f=messages(s,b,'five_shot')
        self.assertEqual(z[0],f[0]);self.assertEqual(z[-1],f[-1]);self.assertEqual(len(f)-len(z),10)
        b['examples']=b['examples'][:4]
        with self.assertRaises(ValueError):validate_bundle(b)

if __name__=='__main__':unittest.main()
