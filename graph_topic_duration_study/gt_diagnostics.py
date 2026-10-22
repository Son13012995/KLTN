"""Post-hoc stability and April8 printing-cluster diagnostic; never used to tune."""
import gt_common as c
from gt_verify import labels,independent_v
import numpy as np,joblib
from collections import Counter
from sklearn.metrics import adjusted_rand_score


def main():
    evaluation=c.read(c.OUT/'confirmation_evaluation.json');data=c.data();y=labels(data['metadata'])
    selected=c.read(c.OUT/'robustness_plan.json')['profiles'];full=[];case=[]
    activities=['printing_interface','printing_take_printout'];assert all(name in y for name in activities)
    for method in selected:
        for start in [501,601]:
            base=c.OUT/'models/full'/method/str(start);fit=c.read(base/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(base/fn)==h
            art=joblib.load(base/'model.joblib');z=np.load(base/'assignments.npz')
            for j,member in enumerate(art['models']):
                theta=member['theta'];entropy=-np.sum(theta*np.log(theta),axis=1)
                full.append(dict(method=method,seed=member['seed'],clusters=int(len(set(theta.argmax(1)))),
                    initial_final_ari=float(adjusted_rand_score(member['initial_theta'].argmax(1),theta.argmax(1))),
                    spectral_final_ari=float(adjusted_rand_score(z['spectral_clusters'][j],theta.argmax(1))),
                    mean_max_probability=float(theta.max(1).mean()),mean_topic_entropy=float(entropy.mean())))
            base=c.OUT/'models/2016-04-08'/method/str(start);fit=c.read(base/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(base/fn)==h
            z=np.load(base/'assignments.npz')
            for j,seed in enumerate(fit['seeds']):
                entry=dict(method=method,seed=seed)
                for cohort,ids,pp in [('train',z['train_indices'],z['train_clusters'][j]),
                                      ('test',z['test_indices'],z['test_clusters'][j])]:
                    distributions={name:{str(k):int(n) for k,n in sorted(Counter(pp[y[ids]==name]).items())} for name in activities}
                    majors=[max(distributions[name],key=distributions[name].get) for name in activities]
                    mask=np.isin(y[ids],activities)
                    entry[cohort]=dict(activity_clusters=distributions,majority_topics_same=majors[0]==majors[1],
                        printing_v=independent_v(y[ids][mask],pp[mask]),
                        total_v=independent_v(y[ids],pp))
                case.append(entry)
    summary={}
    for method in selected:
        rr=[r for r in full if r['method']==method];cc=[r for r in case if r['method']==method]
        summary[method]=dict(full_spectral_final_ari=float(np.mean([r['spectral_final_ari'] for r in rr])),
            full_initial_final_ari=float(np.mean([r['initial_final_ari'] for r in rr])),
            full_clusters_range=[min(r['clusters'] for r in rr),max(r['clusters'] for r in rr)],
            april8_train_printing_same_majority_seeds=sum(r['train']['majority_topics_same'] for r in cc),
            april8_test_printing_same_majority_seeds=sum(r['test']['majority_topics_same'] for r in cc),
            april8_printing_v=float(np.mean([r['test']['printing_v'] for r in cc])),
            april8_v=float(np.mean([r['test']['total_v'] for r in cc])))
        expected=next(r['v'] for r in evaluation['per_day'] if r['method']==method and r['day']=='2016-04-08')
        assert abs(summary[method]['april8_v']-expected)<1e-12
    result=dict(summary=summary,full_rows=full,april8_rows=case,posthoc_only_not_for_tuning=True,
        source_sha256=c.sha(__file__),evaluation_sha256=c.sha(c.OUT/'confirmation_evaluation.json'),completed_utc=c.utc())
    c.save(c.OUT/'diagnostics.json',result);print(summary,flush=True)


if __name__=='__main__':main()
