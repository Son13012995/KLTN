"""Predeclared full-cohort optimizer sensitivity, without reading activity labels."""
import gt_common as c
import gt_core as a
import numpy as np,joblib,time
from threadpoolctl import threadpool_limits
from sklearn import metrics
PROFILES=['map_joint_spectral','map_joint_spectral_r1','map_overlap_spectral_r1','map_duration_spectral_r1']
OUT=c.ROOT/'outputs/convergence'


def main():
    value=dict(profiles=PROFILES,max_total_iterations=2000,seed=501,
        reason='Label-free pilot found some MAP models hit600 before theta convergence; fixed full-cohort sensitivity only. Do not replace original-budget main comparison.',
        core_sha256=c.sha(c.ROOT/'gt_core.py'),source_sha256=c.sha(__file__))
    dest=OUT/'registration.json'
    if dest.exists():
        previous=c.read(dest);previous.pop('created_utc');assert previous==value
    else:c.save(dest,dict(value,created_utc=c.utc()))
    data=c.data();entries=[]
    for profile in PROFILES:
        base=c.OUT/'models/full'/profile/'501';fit=c.read(base/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(base/fn)==h
        art=joblib.load(base/'model.joblib');m=art['models'][0]
        for other in art['models'][1:]:np.testing.assert_array_equal(m['theta'],other['theta'])
        x=art['encoder'].transform(data,art['encoder'].train_indices);w=art['graph']
        result={**m};theta=m['theta'].copy();phi=m['phi'].copy();trace=list(m['objective']);stable=0;tick=time.perf_counter()
        change=m['theta_change'];relative=m['relative_objective_change'];converged=m['converged']
        if not converged:
            for iteration in range(m['iterations'],2000):
                nd,nw,_=a.expectations(x.indptr,x.indices,x.data,theta,phi)
                newphi=nw+m['beta_excess'];newphi/=newphi.sum(1,keepdims=True)
                newtheta=a.graph_theta(nd+m['alpha_excess'],theta,w.indptr,w.indices,w.data,m['lam'],3)
                obj=a.objective(x,newtheta,newphi,w,m['lam'],m['alpha_excess'],m['beta_excess'])
                assert obj>=trace[-1]-1e-6
                change=float(np.max(abs(newtheta-theta)));relative=(obj-trace[-1])/max(1,abs(trace[-1]))
                theta,phi=newtheta,newphi;trace.append(obj)
                stable=stable+1 if relative<1e-7 and change<1e-4 else 0
                if stable>=3:converged=True;break
        result.update(theta=theta,phi=phi,objective=np.array(trace),iterations=len(trace)-1,converged=converged,
            theta_change=change,relative_objective_change=relative)
        target=OUT/profile;target.mkdir(parents=True,exist_ok=True);joblib.dump(result,target/'model.joblib',compress=3)
        entry=dict(profile=profile,initial_iterations=m['iterations'],final_iterations=result['iterations'],converged=converged,
            theta_change=change,relative_objective_change=relative,seconds=time.perf_counter()-tick,
            same_initial_model_all_five_full_seeds=True,labels_read=False,source_artifact_sha256=c.sha(base/'model.joblib'),
            artifact_sha256=c.sha(target/'model.joblib'),initial_to_final_ari=float(metrics.adjusted_rand_score(m['theta'].argmax(1),theta.argmax(1))))
        c.save(target/'fit.json',entry);entries.append(entry);print(profile,entry['final_iterations'],converged,entry['seconds'],flush=True)
    c.save(OUT/'complete.json',dict(entries=entries,labels_read=False,completed_utc=c.utc()))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
