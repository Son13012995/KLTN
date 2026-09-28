import unittest
from unittest.mock import patch
import numpy as np
import pipeline as p

class PipelineTests(unittest.TestCase):
    def test_train_only_weighting(self):
        train=np.array([[1,0,2],[1,0,0],[0,0,3]])
        keep,idf=p.fit_weighting(train,2)
        np.testing.assert_array_equal(keep,[True,False,True])
        np.testing.assert_allclose(idf,np.log(3/2))
        np.testing.assert_array_equal(p.transform(np.array([[0,100,0]]),keep,idf),[[0,0]])

    def test_prefix_excludes_future_before_filtering(self):
        obs=p.load_clip(p.SOURCE/'raw/text/vid1')
        objects=p.read(p.SOURCE/'raw/objects.json')['objects'];cfg=p.read(p.SOURCE/'configs/author_2017.json')
        first,cut=p.prefix_histogram(obs,objects,cfg)
        t,c,r,y=obs
        mutated=(t.copy(),{k:v.copy() for k,v in c.items()},r.copy(),y.copy())
        for array in [mutated[0],*mutated[1].values(),mutated[2],mutated[3]]:array[cut:]+=1000
        second,cut2=p.prefix_histogram(mutated,objects,cfg)
        self.assertEqual(first['histogram'],second['histogram'])
        self.assertEqual(first['observation_arrays_sha256'],second['observation_arrays_sha256'])
        self.assertEqual(cut,cut2)

    def test_label_free_fit_predict_update_and_zero_fallback(self):
        rng=np.random.RandomState(7);counts=rng.poisson(1,(45,40));counts[:,0]=np.arange(45)%3
        cfg=dict(p.config(),n_clusters=3,minimum_document_frequency=2,pca_components=5)
        regions=np.eye(3)[np.arange(45)%3]
        original=p.Path.open
        def deny_labels(path,*args,**kwargs):
            if path.name=='label.txt':raise AssertionError('Unexpected activity label access')
            return original(path,*args,**kwargs)
        with patch.object(p.Path,'open',deny_labels):
            learner=p.BatchLearner('v7_2017',101,cfg).fit(counts[:30],[f'c{i}' for i in range(30)],regions[:30])
            old=learner.model['model_id']
            result=learner.predict(np.zeros((1,40)))
            self.assertTrue(result['fallback'][0]);self.assertEqual(result['assignments'][0],-1)
            np.testing.assert_allclose(result['probabilities'][0],regions[:30].mean(axis=0))
            learner.update(counts[30:],[f'c{i}' for i in range(30,45)],regions[30:])
            self.assertNotEqual(old,learner.model['model_id'])
            self.assertEqual(len(learner.model['train_clip_ids']),45)
            with self.assertRaises(ValueError):learner.update(counts[:1],['c0'],regions[:1])

    def test_transfer_uses_cluster_ids_not_class_names(self):
        cfg=dict(p.config(),n_clusters=3,minimum_document_frequency=1)
        counts=np.random.RandomState(21).poisson(1,(16,20))
        model=p.train_model(counts,[str(i) for i in range(16)],'tfidf_kmeans',101,cfg)
        a=p.predict(model,counts)['assignments']
        mapping={0:40,1:20,2:80};model['assignments']=np.array([mapping[int(c)] for c in model['assignments']])
        b=p.predict(model,counts)['assignments']
        np.testing.assert_array_equal(b,[mapping[int(c)] for c in a])

    def test_local_graph_matches_original_v7_geometry(self):
        import sys
        sys.path.insert(0,str(p.SOURCE))
        from manifold.model import word_graph
        x=np.random.RandomState(9).uniform(size=(30,10));x/=np.linalg.norm(x,axis=1,keepdims=True)
        ours,_=p.graph(x,6)
        np.testing.assert_allclose(ours,word_graph(x,6)['affinity'],atol=1e-14)

if __name__=='__main__':unittest.main(verbosity=2)
