"""Export the conservative extension; verify against all 30 scored v1 models."""
import hybrid_common as c
import hybrid_core as a
from phase3_average_model import Phase3AverageModel
import numpy as np,joblib
from threadpoolctl import threadpool_limits


def main():
    c.register();data=c.data();out=c.ROOT/'outputs/phase3_average_export';splits=c.read(c.OUT/'splits.json')[:6];files={};verified=0
    for s in splits:
        dest=c.OUT/'models'/s['name']/'phase3_global_average';fit=c.read(dest/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
        saved=joblib.load(dest/'model.joblib');z=np.load(dest/'assignments.npz');tr=z['train_indices'];te=z['test_indices']
        for j,model in enumerate(saved['models']):
            packed=Phase3AverageModel(model['seed'])._set_fitted(data,tr,saved['encoders'],model['labels'])
            pred=packed.labels_ if s['name']=='full' else packed.predict(data,te)
            np.testing.assert_array_equal(pred,z['test_clusters'][j])
            if s['name']!='full':np.testing.assert_array_equal(packed.predict(data,te[:1]),pred[:1])
            target=out/s['name']/f'model_{model["seed"]}.joblib';target.parent.mkdir(parents=True,exist_ok=True);joblib.dump(packed,target,compress=3)
            restored=joblib.load(target)
            np.testing.assert_array_equal(restored.labels_ if s['name']=='full' else restored.predict(data,te),pred)
            files[str(target.relative_to(out))]=c.sha(target);verified+=1
        # Refit one seed per cohort through the public API, rather than only packaging saved arrays.
        fresh=Phase3AverageModel(501).fit(data,tr)
        np.testing.assert_array_equal(fresh.labels_,z['train_clusters'][0])
        np.testing.assert_array_equal(fresh.labels_ if s['name']=='full' else fresh.predict(data,te),z['test_clusters'][0])
    c.save(out/'manifest.json',{'model':'phase3_global_average','models_verified':verified,'public_api_refits_verified':6,
      'source_sha256':c.sha(c.ROOT/'phase3_average_model.py'),'exporter_sha256':c.sha(__file__),'files':files,
      'original_evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verified_utc':c.utc(),
      'status':'Optional conservative extension; original clustering unchanged; statistical superiority across new days is unconfirmed.'})
    print('Exported and verified',verified,'models; public fit API verified on all six cohorts.',flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
