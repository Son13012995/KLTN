"""Post-hoc secondary, transductive clip clustering; never used to tune V8.

All 493 clips; known K=11, L2 state-occupancy histograms then KMeans(n_init=20).
V8 representation is frozen at either initial or final forecasting checkpoint.
This supplementary protocol is declared after the forecasting protocol was locked;
it is exploratory, not confirmatory and not an intermediate-state action label test.
"""
from common import *
from models import *
from runner import ContinualExperiment
from threadpoolctl import threadpool_limits
from sklearn.metrics import v_measure_score,adjusted_rand_score
import importlib.util

def run():
    manifest=read(CACHE/'data_manifest.json');clips=[m['clip_id'] for m in manifest['clips']]
    assignments=[]
    spec=importlib.util.spec_from_file_location('historical_v7',WORK/'research/2026-09-28_spectral-validation/pipeline.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    src=np.load(SOURCE/'outputs/author_2017/features.npz');lookup={str(c):i for i,c in enumerate(src['clip_ids'])}
    counts=src['counts'][[lookup[c] for c in clips]]
    cfg=old.config()
    for seed in protocol()['seeds']:
        for method in ['v7_2017','pca32_kmeans']:
            tick=time.perf_counter();m=old.train_model(counts,clips,method,seed,cfg)
            assignments.append({'method':method,'seed':seed,'assignments':m['assignments'].tolist(),'fit_seconds':time.perf_counter()-tick})
        for method,checkpoint in [('v8_initial_clip','v8_frozen'),('v8_final_clip','v8')]:
            tick=time.perf_counter();experiment=pickle.loads((OUT/'final'/f'{checkpoint}_{seed}'/'checkpoint.pkl').read_bytes());model=experiment.model
            hists=[]
            for clip in clips:
                x=np.load(CACHE/'clips'/f'{clip}.npz')['x'];n=len(x);windows=[]
                for t in sorted(set(list(range(16,n+1,8))+[n])):
                    q=x[max(0,t-16):t];q=np.pad(q,((16-len(q),0),(0,0)),mode='edge')
                    windows.append({'seq':q})
                z=model.states(windows);hist=np.array([np.sum(z==i) for i in model.gwr.ids],dtype=float);hists.append(hist)
            hists=normalize(hists);labels=KMeans(11,n_init=20,random_state=seed).fit_predict(hists)
            assignments.append({'method':method,'seed':seed,'assignments':labels.tolist(),'fit_seconds':time.perf_counter()-tick})
        print('clip assignments frozen',seed,flush=True)
    destination=OUT/'secondary_clip_assignments.json'
    save(destination,{'clips':clips,'protocol':'exploratory transductive known-K11 clip clustering; V8 fixed initial/final state occupancies then normalized KMeans; V7/PCA exact historical all-clip code','assignment_runs':assignments})
    # Ground-truth activity names enter only AFTER every assignment is persisted.
    truth=[(SOURCE/'raw/text'/c/'label.txt').read_text().splitlines()[1].strip() for c in clips]
    result=[]
    for a in assignments:
        result.append({'method':a['method'],'seed':a['seed'],'v_measure':v_measure_score(truth,a['assignments']),
            'ari':adjusted_rand_score(truth,a['assignments']),'clips':len(clips),'fit_seconds':a['fit_seconds']})
    save(OUT/'secondary_clip_metrics.json',{'assignment_sha256_before_labels':sha(destination),'protocol':'exploratory; all 493 clips fit cluster head and are scored; no train/test generalization claim; all known K=11','results':result})
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    with threadpool_limits(limits=1):run()
