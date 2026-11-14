"""Post-scoring explanation of the April 8 bottleneck; never used for model choice."""
import st_common as c
import numpy as np
from collections import Counter


def counts(labels,clusters):
    return {lab:{str(int(k)):int(n) for k,n in sorted(Counter(clusters[labels==lab]).items())} for lab in sorted(set(labels))}


def main():
    data=c.data();meta=data['metadata']
    y=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text().splitlines()[1].strip() for m in meta])
    s=next(s for s in c.read(c.OUT/'splits.json') if s['name']=='2016-04-08');tr=np.array(s['train']);te=np.array(s['test'])
    rows=[];examples={};sources={}
    for start in [501]+c.config()['extra_starts']:
        for name in ['spectral','pam']:
            if name=='spectral':src=c.OUT/'models'/s['name']/'preserve'/str(start);field='mix25_g50'
            else:
                src=c.prior.ROOT/'outputs'/('v1' if start==501 else 'robustness')/'models'/s['name']/'linear_mix_medoids'
                if start!=501:src=src/str(start)
                field='feature_l2'
            fit=c.read(src/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(src/fn)==h
            sources[str(src.relative_to(c.WORK))]=c.sha(src/'assignments.npz')
            z=np.load(src/'assignments.npz')
            for j in range(5):
                train=z['train_clusters'][j];test=z[field][j]
                p1=train[y[tr]=='printing_interface'];p2=train[y[tr]=='printing_take_printout']
                t1=test[y[te]=='printing_interface'];t2=test[y[te]=='printing_take_printout']
                rows.append(dict(model=name,seed=start+j,
                    printing_train_one_cluster=len(set(p1)|set(p2))==1,
                    printing_test_one_cluster=len(set(t1)|set(t2))==1,
                    printing_train_clusters=len(set(p1)|set(p2)),printing_test_clusters=len(set(t1)|set(t2))))
                if start==501 and j==0:
                    traincounts=counts(y[tr],train)
                    examples[name]=dict(train_counts={lab:traincounts[lab] for lab in sorted(set(y[te]))},test_counts=counts(y[te],test))
    summary={name:{'printing_train_merged_seeds':sum(r['printing_train_one_cluster'] for r in rows if r['model']==name),
                   'printing_test_merged_seeds':sum(r['printing_test_one_cluster'] for r in rows if r['model']==name)} for name in ['spectral','pam']}
    ev=c.read(c.OUT/'evaluation.json');methods=['preserve__mix0_g0','preserve__mix25_g50','preserve__mix25_g100','pam_l2']
    outside={m:float(np.mean([r['v'] for r in ev['per_day'] if r['method']==m and r['day']!='2016-04-08'])) for m in methods}
    c.save(c.OUT/'april8_diagnostic.json',dict(summary=summary,examples_seed501=examples,rows=rows,
        other_four_days_mean_for_diagnosis_only=outside,sources=sources,
        labels_used_only_after_scoring=True,no_tuning_or_training_changes=True,source_sha256=c.sha(__file__),created_utc=c.utc()))
    print(summary);print('Other four days, diagnostic only',outside)


if __name__=='__main__':main()
