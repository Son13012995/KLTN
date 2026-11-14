"""Separate, frozen experiment; historical studies remain immutable."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parents[1]
OUT=ROOT/'outputs/v1'
sys.path.insert(0,str(WORK/'research/2026-10-11_soft-gaussian-centroid'))
import sg_common as prior
t=prior.t
read,save,sha,utc,data=prior.read,prior.save,prior.sha,prior.utc,prior.data


def config():
    profiles=[dict(name='preserve',alpha=0.,min_df=6,raw='soft3',reuse=True),
              dict(name='hard_df5',alpha=0.,min_df=5,raw='soft3')]
    for df in [6,5]:
        for alpha in [.25,.5]:
            profiles.append(dict(name=f'blend{int(alpha*100)}_df{df}',alpha=alpha,min_df=df,raw='soft3'))
    profiles.append(dict(name='gauss_medium_hardidf',alpha=1.,min_df=6,raw='gauss_medium'))
    return dict(profiles=profiles,seeds=list(range(501,506)),extra_starts=[601,701,801,901,1001],
        primary='preserve__mix25_g100',secondary='preserve__mix25_g50',
        robust_profiles=['preserve','blend25_df6','blend50_df6'],
        decision='Primary fixed lambda=.25 gamma=1 versus preserved global mean. Require day delta>=.01, conditional 97.5% interval lower>0, >=4/5 day wins, identical full partition. Secondary gamma=.5. Other configurations exploratory.',
        training='Phase-specific df and IDF fit ONLY on hard3 train. TF=(1-alpha)*hard3+alpha*soft before float32 log1p, IDF and L2. K=11 and exact historical spectral graph.',
        transfer='Separate train-only shared-global-IDF Hellinger encoder, z=[sqrt(1-lambda)*global,sqrt(lambda)*linear_soft3], L2. Day-balanced centers of SPECTRAL labels; divide center by norm**gamma. No PAM labels.',
        sensitivity='Preserved partition lambda in {0,.25,.5,1}, gamma in {0,.5,1}; softened fits only global_mean, mix25 gamma 0/.5/1, native. df5 hard control isolates threshold from smoothing.',
        nested='Select by four inner validation-day V means, without outer day labels. Compare preserve-only, all candidates, and candidates with inner train V >= preserve-.005.',
        bootstrap=dict(repetitions=5000,seed=20261021),
        limits=['Retrospective experiments on the same five previously explored days.',
                'New seeds do not provide new independent days.',
                'Recording bootstrap is conditional on fitted models; no refitting or selection uncertainty.',
                'Full V scores fit labels, not predict(train). V is not accuracy.'])


def transfers(profile):
    pairs=[(l,g) for l in [0,.25,.5,1] for g in [0,.5,1]] if profile['name']=='preserve' else [(0,0),(.25,0),(.25,.5),(.25,1)]
    return {'native':None,**{f'mix{int(l*100)}_g{int(g*100)}':(l,g) for l,g in pairs}}


def source_dir(split,start):
    base=prior.ROOT/'outputs'/('v1' if start==501 else 'robustness')/'models'/split/'hard_legacy_spectral'
    return base if start==501 else base/str(start)


def register():
    paths=[ROOT/n for n in ['st_common.py','st_core.py','st_run.py']]
    paths += [prior.ROOT/n for n in ['sg_common.py','sg_core.py','outputs/v1/prepared.joblib']]
    paths += [WORK/'research/2026-09-23_tssc'/n for n in ['core.py','common.py','outputs/v1/splits.json']]
    paths += [WORK/'research/2026-10-17_cross-day-generalization/cd_core.py',WORK/'research/2026-09-28_spectral-validation/pipeline.py']
    value={'files':{str(p.relative_to(WORK)):sha(p) for p in paths},'protocol':config()}
    dest=OUT/'registration.json'
    if dest.exists():
        old=read(dest);old.pop('created_utc');assert old==value,'Frozen source changed'
    else:save(dest,{**value,'created_utc':utc()})
    save(OUT/'splits.json',read(WORK/'research/2026-09-23_tssc/outputs/v1/splits.json'))
