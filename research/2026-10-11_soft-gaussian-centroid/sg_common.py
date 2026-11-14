from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
sys.path.insert(0,str(WORK/'research/2026-10-11_hybrid-phase3'))
import hybrid_common as prior
t=prior.t
read,save,sha,utc=prior.read,prior.save,prior.sha,prior.utc


def config():
    profiles=[{'name':'hard_legacy_spectral','raw':'hard3','bins':3,'weighting':'legacy32','backend':'spectral'},
      {'name':'hard_shared_spectral','raw':'hard3','bins':3,'shared':True,'weighting':'log','backend':'spectral'},
      {'name':'linear_log_spectral','raw':'soft3','bins':3,'shared':True,'weighting':'log','backend':'spectral'}]
    for width in ['narrow','medium','wide']:
        profiles.append({'name':f'gauss_{width}_log_spectral','raw':f'gauss_{width}','bins':3,'shared':True,'weighting':'log','backend':'spectral'})
    for mode,raw in [('linear','soft3')]+[(f'gauss_{w}',f'gauss_{w}') for w in ['narrow','medium','wide']]:
        profiles.append({'name':f'{mode}_root_spectral','raw':raw,'bins':3,'shared':True,'weighting':'sqrt','backend':'spectral'})
        profiles.append({'name':f'{mode}_mix_medoids','raw':raw,'bins':3,'shared':True,'weighting':'sqrt','backend':'medoids','global_fraction':.75})
    return {'name':'soft_gaussian_centroid_v1','date_local':'2026-10-20','profiles':profiles,
      'transfers':['native','global_mean','global_l2','feature_mean','feature_l2'],
      'seeds':[501,502,503,504,505],'sigma':{'narrow':1/12,'medium':1/6,'wide':1/3},
      'primary':'gauss_medium_log_spectral__global_l2','secondary':'gauss_medium_mix_medoids__feature_l2',
      'decision':'Compare fixed primary and secondary against hard_legacy_spectral__global_mean, hard_legacy_spectral__native, linear_mix_medoids__native. Claim cross-day superiority only with a positive conditional 97.5% paired interval, +0.01 V and >=4/5 day wins; full-cohort point loss must not exceed .005 to call the observed tradeoff acceptable. Do not call this a noninferiority proof.',
      'gaussian':'t=(start+end)/(2*frames); centers=(1/6,1/2,5/6); weights=softmax(-(t-center)^2/(2*sigma^2)). Preserve unit occurrence mass. No truncation or activity labels.',
      'vocabulary':'Gaussian tails are positive in every bin. Use global train-only df>=6 and shared IDF for Gaussian and matched hard/linear controls, rather than counting arbitrarily small Gaussian tails as independent phase observations.',
      'weights':'Centroids use equal total weights for training days, normalized within each cluster. L2 changes only the stored mean direction; it does not reassign train clusters.',
      'nested':'Choose among all 70 candidates by mean four-inner-day V; second policy also requires mean inner train V >= hard legacy baseline minus .005. Inner human labels used explicitly for selection, outer labels excluded.',
      'robustness':'After scoring, freeze the primary, secondary, normalization-only control and best joint Gaussian candidate with full V loss <=.005 (if none, best Gaussian day candidate); run five further fixed 5-seed blocks 601..605 through 1001..1005. No parameter changes.',
      'bootstrap':{'repetitions':5000,'seed':20261020},
      'limits':['Retrospective study on the same previously explored five days.','Fixed K=11 and provided clip boundaries.','Conditional recording bootstrap does not include refitting or model-selection uncertainty.','Normalized mean argmax is cosine assignment, not a fitted general von Mises-Fisher mixture.']}


def data():
    import joblib
    p=OUT/'prepared.joblib';assert sha(p)==read(OUT/'preparation.json')['sha256']
    return joblib.load(p)


def register():
    files=[ROOT/n for n in ['sg_common.py','sg_core.py','run.py']]
    files += [WORK/'research/2026-09-23_tssc'/n for n in ['core.py','common.py','outputs/v1/prepared.joblib','outputs/v1/splits.json']]
    files += [WORK/'research/2026-10-17_cross-day-generalization'/n for n in ['cd_common.py','cd_core.py']]
    files += [WORK/'research/2026-10-11_hybrid-phase3/hybrid_common.py',WORK/'research/2026-09-12_classical-sequence/core.py']
    value={'files':{str(p.relative_to(WORK)):sha(p) for p in files},'protocol':config()}
    p=OUT/'registration.json'
    if p.exists():
        before=read(p);before.pop('created_utc');assert before==value,'Frozen source changed'
    else:save(p,{**value,'created_utc':utc()})
    save(OUT/'protocol.json',config())
