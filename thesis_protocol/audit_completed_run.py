"""Verify a completed fresh run without fitting or overwriting its results."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
from datetime import datetime
import argparse
import csv
import hashlib
import json
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from thesis_protocol.runner import Protocol, read, read_csv, save_csv, save_json


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(2**20), b''):
            value.update(block)
    return value.hexdigest()


def audit(run):
    started = time.perf_counter()
    run = Path(run).resolve()
    assert (ROOT / 'thesis_protocol/results').resolve() in run.parents
    dest = run / 'audit'
    dest.mkdir(exist_ok=True)
    manifest = read(run / 'run_manifest.json')
    assert manifest['status'] == 'passed' and manifest['mode'] == 'fresh'
    assert manifest['arguments']['family'] == 'chapter4'
    p = Protocol(ROOT, dest)
    data = p.data()
    np = p.np
    cfg = p.c.config()
    seeds = cfg['seeds']
    assert seeds == list(range(501, 506))
    profiles = {v['name']: v for v in cfg['profiles']}
    splits = {v['name']: v for v in p.splits}
    jobs = {(s['name'], name, seed): 'topic' for s in p.splits for name, profile in profiles.items()
            if not s['name'].startswith('inner_') or profile['engine'] == 'map' for seed in seeds}
    jobs.update({(s['name'], name, seed): 'controls' for s in p.splits[:6]
                 for name in ['source_gibbs', 'spectral_native', 'pam_l2'] for seed in seeds})
    jobs.update({(s['name'], f'phase{m}_spectral', seed): 'segments' for s in p.splits[:6]
                 for m in range(1, 9) for seed in seeds})
    rows = read_csv(run / 'fresh_runs.csv') + read_csv(run / 'fresh_segments.csv')
    rowmap = {(r['split'], r['method'], int(r['seed'])): r for r in rows}
    assert len(rowmap) == len(rows) == len(jobs) == manifest['new_benchmark_fits'] == 1730
    assert rowmap.keys() == jobs.keys()
    paths = list((run / 'models').glob('*/*/*/fit.json'))
    assert len(paths) == sum(v != 'segments' for v in jobs.values())
    assert len(list((run / 'models').glob('*/*/*/model.joblib'))) == len(jobs)
    assert len(list((run / 'models').glob('*/*/*/assignments.npz'))) == len(jobs)
    errors, differences, checked = [], [], []
    source_changes = []
    for rel, expected in manifest['sources'].items():
        path = ROOT / rel
        if not path.is_file() or digest(path) != expected:
            source_changes.append(rel)
    mask = {s['name']: np.asarray((data['counts'][s['train']] > 0).sum(0)).ravel() >= 6 for s in p.splits}
    hist_cache = {}
    max_metric_error = max_theta_error = max_probability_error = max_objective_error = 0.
    artifact_hashes = theta_phi_models = map_traces = fresh_topic_optimizations = 0
    artifact_snapshots = {}

    def check_probabilities(value):
        nonlocal max_probability_error
        assert np.isfinite(value).all() and (value > 0).all()
        err = float(abs(value.sum(1)-1).max())
        max_probability_error = max(max_probability_error, err)
        assert err < 1e-10

    def independent_v(y, pred):
        _, a = np.unique(y, return_inverse=True)
        _, b = np.unique(pred, return_inverse=True)
        counts = np.zeros((a.max()+1, b.max()+1), dtype=float)
        np.add.at(counts, (a, b), 1)
        joint = counts / len(y)
        left, right = joint.sum(1), joint.sum(0)
        entropy = lambda x: float(-np.sum(x[x > 0]*np.log(x[x > 0])))
        hy, hc = entropy(left), entropy(right)
        hj = entropy(joint.ravel())
        h = 1. if hy == 0 else 1.-(hj-hc)/hy
        c = 1. if hc == 0 else 1.-(hj-hy)/hc
        return 0. if h+c == 0 else 2*h*c/(h+c)

    def historical(key, family):
        split, method, seed = key
        if family == 'topic':
            folder = ROOT / 'research/2026-10-05_trig-lda/outputs/v1/models' / split / method / '501'
            field, member = 'test_clusters', seed-501
        elif family == 'segments':
            folder = ROOT / 'research/2026-09-23_tssc/outputs/v1/models' / split / method
            field, member = 'test_clusters', seed-501
        elif method == 'source_gibbs':
            folder = ROOT / 'research/2026-09-12_classical-sequence/outputs/v1/models' / split / f'lda_{seed}'
            field, member = 'test_clusters', None
        else:
            profile = 'linear_mix_medoids' if method == 'pam_l2' else 'hard_legacy_spectral'
            folder = ROOT / 'research/2026-10-11_soft-gaussian-centroid/outputs/v1/models' / split / profile
            field, member = ('feature_l2' if method == 'pam_l2' else 'native'), seed-501
        cachekey = str(folder)
        if cachekey not in hist_cache:
            oldfit = read(folder / 'fit.json')
            path = folder / 'assignments.npz'
            assert digest(path) == oldfit['files']['assignments.npz']
            with np.load(path) as z:
                hist_cache[cachekey] = {k: z[k] for k in z.files}
        old = hist_cache[cachekey]
        pred = old[field] if member is None else old[field][member]
        return old, member, pred

    for count, (key, family) in enumerate(jobs.items(), 1):
        splitname, method, seed = key
        split = splits[splitname]
        folder = run / 'models' / splitname / method / str(seed)
        try:
            has_fit_record = (folder / 'fit.json').is_file()
            fit = read(folder / 'fit.json') if has_fit_record else {}
            if has_fit_record:
                assert (fit['split'], fit['method'], int(fit['seed'])) == key
            else:
                assert family == 'segments'
            for filename in ['model.joblib', 'assignments.npz']:
                actual = digest(folder / filename)
                artifact_snapshots[str((folder / filename).relative_to(run))] = actual
                if has_fit_record:
                    assert actual == fit['files'][filename], filename + ' hash differs'
                    artifact_hashes += 1
            with np.load(folder / 'assignments.npz') as z:
                assignment = {k: z[k] for k in z.files}
            tr, te = assignment['train_indices'], assignment['test_indices']
            np.testing.assert_array_equal(tr, split['train'])
            np.testing.assert_array_equal(te, split['test'])
            pred, train_pred = assignment['test_clusters'], assignment['train_clusters']
            assert len(pred) == len(te) and len(train_pred) == len(tr)
            if splitname != 'full':
                assert not set(tr) & set(te)
                assert not {p.meta[i]['recording'] for i in tr} & {p.meta[i]['recording'] for i in te}
            y = p.labels[te]
            measured = p.score(y, pred)
            v_independent = independent_v(y, pred)
            assert abs(v_independent-measured['v']) < 1e-12
            for metric in measured:
                err = abs(measured[metric]-float(rowmap[key][metric]))
                max_metric_error = max(max_metric_error, err)
                assert err < 1e-12, metric + ' differs from fresh CSV'
                if metric in fit:
                    assert abs(measured[metric]-float(fit[metric])) < 1e-12
            old, member, old_pred = historical(key, family)
            np.testing.assert_array_equal(old['test_indices'], te)
            old_equal = bool(np.array_equal(pred, old_pred))
            if not old_equal:
                differences.append({'key': key, 'kind': 'historical_prediction_difference',
                                    'changed_clips': int((pred != old_pred).sum())})
            model = p.joblib.load(folder / 'model.joblib')
            converged, engine, iterations = None, family, None
            if family == 'topic':
                engine = profiles[method]['engine']
                np.testing.assert_array_equal(model.labels_, train_pred)
                np.testing.assert_array_equal(model.theta_, assignment['train_theta'])
                np.testing.assert_array_equal(assignment['test_theta'].argmax(1), pred)
                check_probabilities(model.theta_)
                check_probabilities(model.phi_)
                check_probabilities(assignment['test_theta'])
                theta_phi_models += 1
                np.testing.assert_array_equal(model.artifact_['encoder'].keep, mask[splitname])
                np.testing.assert_array_equal(model.artifact_['encoder'].train_indices, tr)
                np.testing.assert_array_equal(model.artifact_['graph_encoder'].train_indices, tr)
                learned = model.artifact_['models'][0]
                assert model.artifact_['actual_optimizations'] == 1
                assert learned['reused_deterministic_optimization'] is False
                fresh_topic_optimizations += 1
                theta_error = max(float(abs(model.theta_-old['train_theta'][member]).max()),
                                  float(abs(assignment['test_theta']-old['test_theta'][member]).max()))
                max_theta_error = max(max_theta_error, theta_error)
                if theta_error > 1e-10:
                    differences.append({'key': key, 'kind': 'historical_theta_difference', 'max_error': theta_error})
                iterations = int(learned['iterations'])
                if engine == 'map':
                    trace = learned['objective']
                    assert np.isfinite(trace).all() and len(trace) == iterations+1
                    assert (np.diff(trace) >= -1e-7*np.maximum(1., abs(trace[:-1]))).all()
                    converged = bool(learned['converged'])
                    assert str(converged) == rowmap[key]['converged']
                    map_traces += 1
                    if method == 'map_joint_spectral_r1' and seed == 501 and not splitname.startswith('inner_'):
                        x = model.artifact_['encoder'].transform(data, tr)
                        theta, phi = model.theta_, model.phi_
                        ll = 0.
                        for i in range(x.shape[0]):
                            left, right = x.indptr[i:i+2]
                            cols = x.indices[left:right]
                            ll += float(x.data[left:right] @ np.log(theta[i] @ phi[:, cols]))
                        w = model.artifact_['graph'].tocoo()
                        energy = .5*np.sum(w.data*np.sum((theta[w.row]-theta[w.col])**2, axis=1))
                        objective = ll+learned['alpha_excess']*np.log(theta).sum()+learned['beta_excess']*np.log(phi).sum()-learned['lam']*energy
                        err = float(abs(objective-trace[-1]))
                        max_objective_error = max(max_objective_error, err)
                        assert err < 1e-5
            elif method == 'source_gibbs':
                np.testing.assert_array_equal(model['model']['assignments'], train_pred)
                check_probabilities(model['model']['document_topics'])
                check_probabilities(model['model']['topic_words'])
                theta_phi_models += 1
            elif family == 'segments':
                np.testing.assert_array_equal(model['model']['labels'], train_pred)
                np.testing.assert_array_equal(model['encoder'].train_indices, tr)
            else:
                np.testing.assert_array_equal(model.labels_, train_pred)
                np.testing.assert_array_equal(model.train_indices_, tr)
            checked.append(dict(split=splitname, method=method, seed=seed, family=family, engine=engine,
                                v=measured['v'], iterations=iterations, converged=converged,
                                historical_predictions_equal=old_equal,
                                artifact_hashes_valid=True if has_fit_record else None,
                                artifact_hash_origin='original_fit_record' if has_fit_record else 'snapshot_at_audit'))
        except Exception as exc:
            errors.append({'key': key, 'error': f'{type(exc).__name__}: {exc}'})
        if count % 100 == 0 or count == len(jobs):
            print(f'Checked {count}/{len(jobs)} models; errors={len(errors)}, differences={len(differences)}', flush=True)

    nested = []
    for outer in sorted({m['day'] for m in p.meta}):
        means = {}
        for method, profile in profiles.items():
            if profile['engine'] != 'map':
                continue
            values = []
            for day in sorted({m['day'] for m in p.meta} - {outer}):
                split = next(s for s in p.splits if s['name'].startswith('inner_') and set(s['excluded_days']) == {outer, day})
                positions = [i for i, ix in enumerate(split['test']) if p.meta[ix]['day'] == day]
                ids = np.asarray(split['test'])[positions]
                for seed in seeds:
                    with np.load(run/'models'/split['name']/method/str(seed)/'assignments.npz') as z:
                        values.append(independent_v(p.labels[ids], z['test_clusters'][positions]))
            means[method] = mean(values)
        chosen = max(means, key=means.get)
        outer_value = mean(float(rowmap[outer, chosen, seed]['v']) for seed in seeds)
        nested.append(dict(day=outer, chosen=chosen, inner_v=means[chosen], outer_v=outer_value))
    declared_nested = read_csv(run / 'fresh_nested_selection.csv')
    for row in nested:
        old = next(v for v in declared_nested if v['day'] == row['day'])
        if row['chosen'] != old['chosen'] or abs(row['inner_v']-float(old['inner_v'])) > 1e-12 or abs(row['outer_v']-float(old['outer_v'])) > 1e-12:
            errors.append({'kind': 'nested_selection_mismatch', 'details': row})
    perday = []
    for method in sorted({r['method'] for r in checked}):
        for day in sorted({m['day'] for m in p.meta}):
            values = [r['v'] for r in checked if r['method'] == method and r['split'] == day]
            if values:
                perday.append(dict(method=method, day=day, seed_count=len(values), v=mean(values)))
    summary = dict(status='passed' if not errors and not source_changes and not differences else 'review_required',
                   run=str(run), audited_local=datetime.now().isoformat(), elapsed_run_hours=manifest['seconds']/3600,
                   declared_new_fits=manifest['new_benchmark_fits'], expected_fits=len(jobs), checked_models=len(checked),
                   family_counts=dict(Counter(v['family'] for v in checked)), artifact_hashes_checked=artifact_hashes,
                   artifact_hashes_snapshotted=len(artifact_snapshots),
                   segment_fit_metadata_limit='The runner saved 240 segment models and predictions without per-fit fit.json; their hashes were first recorded by this audit, not compared with training-time hashes.',
                   probability_models_checked=theta_phi_models, map_objective_traces_checked=map_traces,
                   fresh_topic_optimizations_confirmed=fresh_topic_optimizations,
                   max_metric_error=max_metric_error, max_historical_theta_error=max_theta_error,
                   max_probability_row_sum_error=max_probability_error, main_objective_checks=6,
                   max_main_objective_recalculation_error=max_objective_error,
                   historical_prediction_differences=differences, source_hash_changes=source_changes,
                   map_fits=sum(r['engine']=='map' for r in checked),
                   map_not_converged=sum(r['engine']=='map' and r['converged'] is False for r in checked),
                   main_map_convergence=[r for r in checked if r['method']=='map_joint_spectral_r1' and not r['split'].startswith('inner_')],
                   nested_decisions=nested, nested_macro_v=mean(v['outer_v'] for v in nested),
                   errors=errors, audit_seconds=time.perf_counter()-started,
                   limits=['Five seeds 501–505; no new confirmation block 601–605.',
                           'Prepared graphlet features reused; no fresh raw/QSR extraction.',
                           'No bootstrap or extended-convergence run in this chapter4 run.',
                           'Saved model distributions and assignment metrics checked; test inference was not rerun for every model.'])
    save_csv(dest / 'model_checks.csv', checked)
    save_csv(dest / 'per_day_checked.csv', perday)
    save_csv(dest / 'nested_checked.csv', nested)
    save_json(dest / 'artifact_hashes.json', artifact_snapshots)
    save_json(dest / 'verification.json', summary)
    print(json.dumps({k: summary[k] for k in ['status','checked_models','family_counts','artifact_hashes_checked','max_metric_error','max_historical_theta_error','map_fits','map_not_converged','nested_macro_v','audit_seconds','errors','source_hash_changes']}, ensure_ascii=False, indent=2), flush=True)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    args = parser.parse_args()
    result = audit(args.run)
    raise SystemExit(0 if result['status']=='passed' else 1)
