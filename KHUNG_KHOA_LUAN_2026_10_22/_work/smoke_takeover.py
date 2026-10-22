"""Load verified saved models and replay a held-out day; no training or output overwrite."""
from pathlib import Path
import os
import sys
import json

BASE = Path(__file__).resolve().parents[1]
WORK = BASE.parent
sys.path.insert(0, str(WORK / 'duckworth_reproduction/.venv/Lib/site-packages'))
sys.path.insert(0, str(WORK / 'graph_topic_duration_study'))
os.environ['NUMBA_CACHE_DIR'] = str(BASE / '_work/takeover_numba_cache')
import gt_common as c
import gt_core
import joblib
import numpy as np
from sklearn.metrics import v_measure_score
from threadpoolctl import threadpool_limits
import importlib.metadata

data = c.data()
meta = data['metadata']
labels = [(WORK / 'duckworth_reproduction/raw/text' / m['clip_id'] / 'label.txt').read_text(encoding='utf-8-sig').splitlines()[1].strip() for m in meta]
splits = c.read(c.OUT / 'splits.json')
profile = 'map_joint_spectral_r1'
result = {'date_local': '2026-10-25', 'fresh_training': False, 'python': sys.version,
          'packages': {name: importlib.metadata.version(name) for name in ['numpy','scipy','scikit-learn','numba','lda','joblib']},
          'models': []}
with threadpool_limits(limits=1):
    for name in ['full', '2016-04-08']:
        split = next(s for s in splits if s['name'] == name)
        model = joblib.load(c.ROOT / 'outputs/export' / profile / name / 'model_501.joblib')
        for arr in [model.theta_, model.phi_]:
            assert (arr > 0).all()
            np.testing.assert_allclose(arr.sum(1), 1., atol=1e-12)
        theta_before, phi_before = model.theta_.copy(), model.phi_.copy()
        z = np.load(c.OUT / 'models' / name / profile / '501/assignments.npz')
        if name == 'full':
            pred = model.labels_
            np.testing.assert_array_equal(pred, z['train_clusters'][0])
            y = [labels[i] for i in split['train']]
            item = {'split': name, 'clips': len(y), 'theta_shape': list(model.theta_.shape), 'phi_shape': list(model.phi_.shape)}
        else:
            theta = model.transform(data, split['test'])
            np.testing.assert_allclose(theta, z['test_theta'][0], atol=1e-12, rtol=1e-12)
            pred = theta.argmax(1)
            np.testing.assert_array_equal(pred, z['test_clusters'][0])
            singleton = model.transform(data, split['test'][:1])
            np.testing.assert_allclose(singleton[0], theta[0], atol=1e-7)
            y = [labels[i] for i in split['test']]
            item = {'split': name, 'clips': len(y), 'max_theta_replay_error': float(abs(theta-z['test_theta'][0]).max()), 'singleton_batch_max_error': float(abs(singleton[0]-theta[0]).max())}
        np.testing.assert_array_equal(model.theta_, theta_before)
        np.testing.assert_array_equal(model.phi_, phi_before)
        item.update(v=float(v_measure_score(y, pred)), assignments_match_saved=True, train_parameters_unchanged=True)
        result['models'].append(item)
result['status'] = 'passed'
(BASE / '_work/takeover_runtime_2026_10_25.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
