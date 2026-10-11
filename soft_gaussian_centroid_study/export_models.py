"""Export Gaussian + L2 and matched linear + L2 variants without replacing old models."""
import sg_common as c
import sg_core as a
from sg_model import SoftCentroidModel,package
import numpy as np,joblib
from threadpoolctl import threadpool_limits
OUT=c.ROOT/'outputs/export'
METHODS=['gauss_narrow_mix_medoids__feature_l2','linear_mix_medoids__feature_l2','hard_legacy_spectral__global_l2']


def main():
    c.register();data=c.data();splits=c.read(c.OUT/'splits.json')[:6];files={};checked=0
    for s in splits:
        tr=np.array(s['train']);te=np.array(s['test'])
        for method in METHODS:
            profile,transfer=method.split('__');dest=c.OUT/'models'/s['name']/profile;fit=c.read(dest/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
            art=joblib.load(dest/'model.joblib');z=np.load(dest/'assignments.npz')
            for j,seed in enumerate(c.config()['seeds']):
                model=package(art,transfer,j);pred=model.labels_ if s['name']=='full' else model.predict(data,te)
                np.testing.assert_array_equal(pred,z[transfer][j])
                if s['name']!='full':np.testing.assert_array_equal(model.predict(data,te[:1]),pred[:1])
                fp=OUT/method/s['name']/f'model_{seed}.joblib';fp.parent.mkdir(parents=True,exist_ok=True);joblib.dump(model,fp,compress=3)
                restored=joblib.load(fp);np.testing.assert_array_equal(restored.labels_ if s['name']=='full' else restored.predict(data,te),pred)
                files[str(fp.relative_to(OUT))]=c.sha(fp);checked+=1
            fresh=SoftCentroidModel(profile,transfer,501).fit(data,tr)
            np.testing.assert_array_equal(fresh.labels_,z['train_clusters'][0])
            np.testing.assert_array_equal(fresh.labels_ if s['name']=='full' else fresh.predict(data,te),z[transfer][0])
    c.save(OUT/'manifest.json',{'methods':METHODS,'models_verified':checked,'public_fit_refits_verified':len(METHODS)*len(splits),
      'files':files,'model_source_sha256':c.sha(c.ROOT/'sg_model.py'),'exporter_sha256':c.sha(__file__),
      'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verified_utc':c.utc(),
      'status':'Research variants with different full/day tradeoffs; exports do not imply independent new-day validation.'})
    print('Exported and replayed',checked,'models; refit API checks',len(METHODS)*len(splits),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
