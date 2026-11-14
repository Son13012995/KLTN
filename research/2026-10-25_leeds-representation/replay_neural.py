"""Fresh deterministic AE fit, separate from frozen benchmark evidence."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import json
from pathlib import Path
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from run_study import fit_neural,fit_weighting,transform_counts
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs/neural_replay'
if (OUT/'verification.json').exists():raise RuntimeError('Completed replay exists')
OUT.mkdir(parents=True,exist_ok=True)
config=_layout_json.loads((ROOT/'protocol.json').read_text())
counts=np.load(ROOT.parents[1]/'research/2026-09-07_duckworth-reproduction/outputs/author_2017/features.npz')['counts']
keep,idf=fit_weighting(counts,config['minimum_document_frequency'])
x=transform_counts(counts,keep,idf)
torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
with threadpool_limits(limits=1):
    effective=torch.get_num_threads()
    a,b=fit_neural(x,x,config,101,'ae32',OUT)
old=np.load(ROOT/'outputs/benchmark_v1/full/ae32_seed101/unsupervised.npz')
np.testing.assert_array_equal(a,old['train_embedding']);np.testing.assert_array_equal(b,old['test_embedding'])
loss=_layout_json.loads((OUT/'losses.json').read_text())
expected=_layout_json.loads((ROOT/'outputs/benchmark_v1/full/ae32_seed101/losses.json').read_text())
assert loss==expected
result={'fresh_100_epoch_AE_seed101':True,'all_losses_and_embeddings_exact':True,
        'effective_torch_threads_in_replay':effective,'source_features_reused':True,
        'scope':'One fresh full-cohort AE fit; not all 65 neural models rerun'}
(OUT/'verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
