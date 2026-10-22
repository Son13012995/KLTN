"""Export reusable probability models, reload them, and refit public API controls."""
import gt_common as c
import gt_core as a
import numpy as np,joblib
from threadpoolctl import threadpool_limits


def main():
    c.register();data=c.data();splits=c.read(c.OUT/'splits.json')[:6]
    profiles=c.read(c.OUT/'robustness_plan.json')['profiles'];exports=[];refits=[]
    for profile in profiles:
        for split in splits:
            base=c.OUT/'models'/split['name']/profile/'501';fit=c.read(base/'fit.json')
            for fn,digest in fit['files'].items():assert c.sha(base/fn)==digest
            art=joblib.load(base/'model.joblib');member=art['models'][0];z=np.load(base/'assignments.npz')
            model=a.GraphTemporalLDA(profile,501)
            model.artifact_={**art,'models':[member],'seeds':[501]}
            model.theta_=member['theta'];model.phi_=member['phi'];model.labels_=member['theta'].argmax(1)
            target=c.ROOT/'outputs/export'/profile/split['name']/'model_501.joblib'
            target.parent.mkdir(parents=True,exist_ok=True);joblib.dump(model,target,compress=3)
            loaded=joblib.load(target)
            np.testing.assert_array_equal(loaded.labels_,z['train_clusters'][0])
            np.testing.assert_array_equal(loaded.theta_,z['train_theta'][0])
            np.testing.assert_array_equal(loaded.phi_,member['phi'])
            if split['name']!='full':
                inferred=loaded.transform(data,split['test'])
                np.testing.assert_allclose(inferred,z['test_theta'][0],rtol=1e-12,atol=1e-12)
                np.testing.assert_array_equal(inferred.argmax(1),z['test_clusters'][0])
            exports.append(dict(profile=profile,split=split['name'],seed=501,path=str(target.relative_to(c.ROOT)),
                sha256=c.sha(target),theta_shape=list(loaded.theta_.shape),phi_shape=list(loaded.phi_.shape)))
            if profile in c.config()['primary'] and split['name'] in ['full',splits[1]['name']]:
                fresh=a.GraphTemporalLDA(profile,501).fit(data,split['train'])
                np.testing.assert_allclose(fresh.theta_,model.theta_,rtol=1e-12,atol=1e-12)
                np.testing.assert_allclose(fresh.phi_,model.phi_,rtol=1e-12,atol=1e-12)
                np.testing.assert_array_equal(fresh.labels_,model.labels_)
                refits.append(dict(profile=profile,split=split['name'],seed=501))
            print('exported',profile,split['name'],flush=True)
    manifest=dict(models=exports,public_refits=refits,full_score_uses_learned_train_theta=True,
        seed_selection='Fixed seed501; not best score.',source_sha256=c.sha(__file__),completed_utc=c.utc())
    c.save(c.ROOT/'outputs/export/manifest.json',manifest)
    print('exports',len(exports),'fresh public fits',len(refits),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
