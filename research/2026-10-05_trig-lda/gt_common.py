from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
sys.path.insert(0,str(WORK/'research/2026-10-11_spectral-soft-transfer'))
import st_common as old
t=old.t
read,save,sha,utc=old.read,old.save,old.sha,old.utc


def config():
    profiles=[]
    for view in ['global','hard','joint']:
        for init in (['random'] if view=='global' else ['random','spectral']):
            profiles.append(dict(name=f'map_{view}_{init}',engine='map',view=view,init=init,rho=0.))
    for rho in [.1,1.,10.]:
        profiles.append(dict(name=f'map_joint_spectral_r{rho:g}',engine='map',view='joint',init='spectral',rho=rho))
    profiles.append(dict(name='map_joint_random_r1',engine='map',view='joint',init='random',rho=1.))
    for view in ['overlap','duration','sqrt_duration']:
        for rho in ([0.,1.] if view!='sqrt_duration' else [1.]):
            profiles.append(dict(name=f'map_{view}_spectral_r{rho:g}',engine='map',view=view,init='spectral',rho=rho))
    for view in ['overlap_shuffle','duration_shuffle']:
        profiles.append(dict(name=f'map_{view}_spectral_r1',engine='map',view=view,init='spectral',rho=1.))
    for view in ['hard','joint']:
        for init in ['random','spectral']:
            profiles.append(dict(name=f'gibbs_{view}_{init}',engine='gibbs',view=view,init=init,rho=0.))
    return dict(profiles=profiles,seeds=list(range(501,506)),K=11,min_df=6,
        map=dict(theta_prior=1.5,phi_prior_excess_base=.03,max_iter=600,min_iter=40,objective_tol=1e-7,theta_tol=1e-4,stable=3,theta_sweeps=3),
        gibbs=dict(alpha=.5,eta_base=.03,iterations=1000,infer_iterations=500,infer_tol=1e-8),
        spectral_init_mass=.9,shuffle_seed=20261022,
        primary=['gibbs_joint_spectral','map_joint_spectral_r1','map_duration_spectral_r1'],
        graph='Exact hard3 legacy32 spectral graph, train-only. Laplacian penalty rho*mean_train_token_mass*tr(theta.T L theta); graph mean weighted degree=1.',
        probability='MAP model has Dirichlet(1.5) document prior, Dirichlet(1+.03/blocks) topic-word prior, and graph-coupled prior proportional to exp(-lambda tr(theta.T L theta)). Generalized EM optimizes joint posterior, not collapsed Gibbs or variational Bayes. Positive real counts use a weighted/power likelihood.',
        representation='Global df>=6 on training counts, tiled per channel. Global/hard have N tokens. Literal joint [counts,hard3] has 2N tokens; compare random/warm under identical counts. Overlap joint preserves the same 2N mass. Duration weights are (end-start+1)^power, then temporal row rescaled to retained global count mass; intervals are hulls, not proven continuous graphlet occupancy.',
        prediction='Fixed learned Phi. Gibbs uses library fold-in. MAP infers each query theta independently; graph uses query-to-train links only, fixed training theta, no query-query edges.',
        evaluation='Fit and save before activity scoring. Full score argmax learned theta, never initialization labels. Macro mean of heldout-day V, V/ARI/AMI, all seeds. MAP nested selection over fixed profiles; Gibbs outer-only.',
        deterministic_reuse='Canonicalize spectral topic IDs by first appearance. For MAP spectral initialization, identical train partitions imply identical deterministic optimization; reuse exact results within/across seed blocks and disclose actual optimization count. Gibbs and random MAP always refit.',
        robustness='After initial scoring freeze primary three plus best MAP full and best MAP day, remove duplicates, add seeds601..605 on full and five heldout days. No parameter retuning. Report 5 and10 seeds separately.',
        bootstrap=dict(repetitions=5000,seed=20261022),
        limits=['Same five previously explored days; retrospective, not independent confirmation.',
                'Warm-start and likelihood improvement do not guarantee higher external V.',
                'LapPLSI is not identical to LDA; MAP priors differ from Gibbs priors.',
                'Overlap conserves one occurrence mass; duration weighting is a separate hypothesis.',
                'Full clip boundary/length and K=11 known. New seeds are not new days.'])


def data():
    import joblib
    path=OUT/'prepared.joblib';assert sha(path)==read(OUT/'preparation.json')['sha256']
    return joblib.load(path)


def register():
    import importlib.metadata
    paths=[ROOT/n for n in ['gt_common.py','gt_core.py','gt_run.py','gt_prepare.py']]
    paths += [WORK/'research/2026-09-23_tssc'/n for n in ['core.py','common.py','outputs/v1/prepared.joblib','outputs/v1/splits.json']]
    paths += [WORK/'research/2026-09-07_duckworth-reproduction/temporal/encoding.py',WORK/'research/2026-09-28_spectral-validation/pipeline.py']
    value=dict(protocol=config(),files={str(p.relative_to(WORK)):sha(p) for p in paths},
        environment={p:importlib.metadata.version(p) for p in ['numpy','scipy','scikit-learn','numba','lda','joblib']})
    dest=OUT/'registration.json'
    if dest.exists():
        old=read(dest);old.pop('created_utc');assert old==value,'Frozen implementation changed'
    else:save(dest,dict(value,created_utc=utc()))
