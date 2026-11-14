"""Joint retrospective assessment of all registered phase-three hybrids."""
import ensemble as b
import hybrid_common as c
import numpy as np,csv,importlib.util,sys
loader=importlib.util.spec_from_file_location('hybrid_first_evaluator',c.ROOT/'evaluate.py')
first=importlib.util.module_from_spec(loader);sys.modules['hybrid_first_evaluator']=first;loader.loader.exec_module(first)
from sklearn import metrics
from threadpoolctl import threadpool_limits


def write_csv(name,rows):
    with (b.OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));writer.writeheader();writer.writerows(rows)


def load():
    pred={};trainpred={};splits=c.read(c.OUT/'splits.json')
    for root in [c.OUT,b.OUT]:
        complete=c.read(root/'training_complete.json')
        for name,h in complete['fit_hashes'].items():
            fp=root/name;assert c.sha(fp)==h;fit=c.read(fp)
            for fn,digest in fit['files'].items():assert c.sha(fp.parent/fn)==digest
            z=np.load(fp.parent/'assignments.npz');s=next(s for s in splits if s['name']==fit['split'])
            np.testing.assert_array_equal(z['train_indices'],s['train']);np.testing.assert_array_equal(z['test_indices'],s['test'])
            key=(s['name'],fit['spec']['name']);pred[key]=z['test_clusters'];trainpred[key]=z['train_clusters']
    for method,prior in [('global_root_reference','sqrt_global_medoids'),('global_mix_reference','sqrt_mix25_medoids')]:
        for s in splits[:6]:
            dest=c.WORK/'research/2026-09-23_tssc/outputs/v1/models'/s['name']/prior;fit=c.read(dest/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
            z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],s['test']);pred[s['name'],method]=z['test_clusters']
    return pred,trainpred,splits


def main():
    b.register();pred,trainpred,splits=load();outer=splits[:6];data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);days=sorted(set(day))
    methods=[s['name'] for s in c.config()['methods']]+[s['name'] for s in b.protocol()['methods']]
    c.save(b.OUT/'scoring_registration.json',{'source_sha256':c.sha(__file__),'training_sha256':c.sha(b.OUT/'training_complete.json'),'before_label_read_utc':c.utc()})
    label_time=c.utc();y,_=first.e.read_labels(meta);inner=[];selections=[]
    for held in days:
        means={};trainmeans={}
        for method in methods:
            scores=[];trscores=[]
            for val in days:
                if held==val:continue
                name='inner_'+'_'.join(sorted([held,val]));s=next(s for s in splits if s['name']==name);te=np.array(s['test']);tr=np.array(s['train']);mask=day[te]==val
                assert not set(day[tr])&{held,val}
                vv=[metrics.v_measure_score(y[te[mask]],p[mask]) for p in pred[name,method]]
                tv=[metrics.v_measure_score(y[tr],p) for p in trainpred[name,method]]
                scores.append(np.mean(vv));trscores.append(np.mean(tv))
                inner.append({'outer_day':held,'validation_day':val,'method':method,'validation_v':float(np.mean(vv)),'train_v':float(np.mean(tv))})
            means[method]=float(np.mean(scores));trainmeans[method]=float(np.mean(trscores))
        threshold=trainmeans['phase3_baseline']-.005
        for policy,allowed in [('nested_joint_day',methods),('nested_joint_preserve',[m for m in methods if trainmeans[m]>=threshold-1e-10])]:
            best=allowed[0]
            for m in allowed[1:]:
                if means[m]>means[best]+1e-10:best=m
            selections.append({'day':held,'policy':policy,'chosen':best,'inner_day_v':means[best],'inner_train_v':trainmeans[best],
                'train_threshold':threshold,'all_inner_day_means':means,'all_inner_train_means':trainmeans,'uses_outer_labels':False})
            pred[held,policy]=pred[held,best].copy()
    c.save(b.OUT/'nested_selection.json',{'decisions':selections,'saved_before_outer_scoring_utc':c.utc(),'inner_activity_labels_used':True})
    allmethods=methods+['global_root_reference','global_mix_reference','nested_joint_day','nested_joint_preserve'];rows=[];summary={};perday=[]
    for s in outer:
        ids=np.array(s['test'])
        for method in allmethods:
            if (s['name'],method) not in pred:continue
            pp=pred[s['name'],method]
            for j,p in enumerate(pp):rows.append({'split':s['name'],'method':method,'run':j,'final_models':len(pp),**first.score(y[ids],p)})
    for method in allmethods:
        summary[method]={}
        for cohort in ['full','day']:
            chosen=[r for r in rows if r['method']==method and (r['split']=='full')==(cohort=='full')]
            if not chosen:continue
            # Equal weight for each day regardless of variable numbers of final models in nested policies.
            splitnames=sorted({r['split'] for r in chosen})
            summary[method][cohort]={key:float(np.mean([np.mean([r[key] for r in chosen if r['split']==d]) for d in splitnames])) for key in ['v','ari','ami']}
        for d in days:
            chosen=[r for r in rows if r['method']==method and r['split']==d]
            perday.append({'day':d,'method':method,**{key:float(np.mean([r[key] for r in chosen])) for key in ['v','ari','ami']}})
    bs={};bc=c.config()['bootstrap']
    for j,s in enumerate(outer):
        ids=np.array(s['test']);selected=[meta[i] for i in ids];w,recs=first.e.bootstrap_weights(selected,bc['repetitions'],bc['seed']+j)
        for method in allmethods:
            if (s['name'],method) in pred:bs[s['name'],method]=first.e.bootstrap_v(y[ids],pred[s['name'],method],selected,w,recs)
        print('bootstrap',s['name'],flush=True)
    comparisons=[];factor=len(methods)-1
    for method in methods+['nested_joint_day','nested_joint_preserve']:
        for ref in ['phase3_baseline','global_mix_reference']:
            if method==ref:continue
            for cohort,names in [('full',['full']),('day',days)]:
                if cohort not in summary[method]:continue
                delta=np.mean([bs[d,method]-bs[d,ref] for d in names],axis=0)
                comparisons.append({'candidate':method,'reference':ref,'cohort':cohort,
                    'delta_v':summary[method][cohort]['v']-summary[ref][cohort]['v'],
                    'lower95':float(np.quantile(delta,.025)),'upper95':float(np.quantile(delta,.975)),
                    'two_endpoint_lower97_5':float(np.quantile(delta,.0125)),'two_endpoint_upper97_5':float(np.quantile(delta,.9875)),
                    'family_adjusted_lower':float(np.quantile(delta,.025/factor)),'family_adjusted_upper':float(np.quantile(delta,1-.025/factor)),
                    'delta_ari':summary[method][cohort]['ari']-summary[ref][cohort]['ari']})
    points=[]
    for method in methods:
        f=summary[method]['full']['v'];d=summary[method]['day']['v']
        dominated=any(summary[m]['full']['v']>=f-1e-10 and summary[m]['day']['v']>=d-1e-10 and (summary[m]['full']['v']>f+1e-10 or summary[m]['day']['v']>d+1e-10) for m in methods if m!=method)
        points.append({'method':method,'full_v':f,'day_v':d,'delta_full_vs_phase3':f-summary['phase3_baseline']['full']['v'],
          'delta_day_vs_phase3':d-summary['phase3_baseline']['day']['v'],'delta_day_vs_global_mix':d-summary['global_mix_reference']['day']['v'],
          'pareto':not dominated,'both_improve_vs_phase3':f>summary['phase3_baseline']['full']['v']+1e-10 and d>summary['phase3_baseline']['day']['v']+1e-10,
          'both_exceed_best_historical_endpoints':f>summary['phase3_baseline']['full']['v']+1e-10 and d>summary['global_mix_reference']['day']['v']+1e-10})
    for fn,values in [('runs.csv',rows),('per_day.csv',perday),('inner_runs.csv',inner),('comparisons.csv',comparisons),('pareto.csv',points)]:write_csv(fn,values)
    primary=[r for r in comparisons if r['candidate']==b.protocol()['primary'] and r['reference']=='phase3_baseline']
    c.save(b.OUT/'evaluation.json',{'summary':summary,'comparisons':comparisons,'pareto':points,'primary_comparisons':primary,
        'primary_success':all(r['delta_v']>0 and r['two_endpoint_lower97_5']>0 for r in primary),
        'label_read_utc':label_time,'training_completed_utc':c.read(b.OUT/'training_complete.json')['completed_utc'],
        'model_counts':{'new_deterministic_models':240,'v1_final_models':3520,'v1_auxiliary_models':720},
        'limits':b.protocol()['limits']})
    for p in sorted(points,key=lambda p:-p['full_v']):print(p['method'],round(p['full_v'],5),round(p['day_v'],5),'JOINT',p['both_improve_vs_phase3'],flush=True)
    print('NESTED',summary['nested_joint_day']['day']['v'],summary['nested_joint_preserve']['day']['v'],flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
