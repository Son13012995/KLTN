"""Separate checkpoint/audit verification and measured deployment resources.

Measurements include Python/scientific-runtime overhead. They are NOT retroactive
per-method benchmark peak RSS, which was unavailable in the original runner.
"""
from common import *
from models import *
from data import load_samples
from runner import ContinualExperiment
from collections import Counter
from threadpoolctl import threadpool_limits
import ctypes,sys

class MemoryCounters(ctypes.Structure):
    _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong)]+[(n,ctypes.c_size_t) for n in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage']]

def process_memory():
    k=ctypes.WinDLL('kernel32',use_last_error=True);p=ctypes.WinDLL('psapi',use_last_error=True)
    k.GetCurrentProcess.restype=ctypes.c_void_p
    p.GetProcessMemoryInfo.argtypes=[ctypes.c_void_p,ctypes.POINTER(MemoryCounters),ctypes.c_ulong]
    m=MemoryCounters();m.cb=ctypes.sizeof(m)
    if not p.GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(m),m.cb):raise ctypes.WinError(ctypes.get_last_error())
    return {'working_set_bytes':m.WorkingSetSize,'peak_working_set_bytes':m.PeakWorkingSetSize}

def record_losses(model,audits):
    by=defaultdict(list);p,_=model.predict([visible(s) for s in audits],16)
    for s,q in zip(audits,p):by[s['recording']].append(brier(q,s['targets'][16]))
    return {r:float(np.mean(v)) for r,v in by.items()}

def run():
    samples,_,splits=load_samples();cfg=protocol();answer=[];curves=[]
    for seed in cfg['seeds']:
        memory=bounded([s for s in samples if s['recording'] in splits['train']],seed)
        audits=[s for s in samples if s['recording'] in splits['audit'] and 'grid' in s['tags'] and 16 in s['targets']]
        tick=time.perf_counter();base=GWRModel(seed).fit(memory);fit_seconds=time.perf_counter()-tick
        for method in ['gamma_gwr','v8_frozen','decoder_only','v8_no_split','v8_no_guard','v8_shuffle','v8']:
            folder=OUT/'final'/f'{method}_{seed}'
            state=pickle.loads((folder/'checkpoint.pkl').read_bytes())
            assert len(state.memory)<=2048 and max(Counter(s['recording'] for s in state.memory).values())<=16
            assert len(state.anchors)<=256 and len(state.block)<=80
            assert not {s['recording'] for s in state.memory}&set(splits['audit']+splits['anchor'])
            assert len(state.model.gwr.ids)<=128
            initial=GWRModel(seed).fit(memory,shuffle=True) if method=='v8_shuffle' else base
            before=record_losses(initial,audits);after=record_losses(state.model,audits)
            summary=read(folder/'summary.json')
            assert abs(np.mean(list(before.values()))-summary['audit_initial'])<1e-12
            assert abs(np.mean(list(after.values()))-summary['audit_final'])<1e-12
            curves.append({'method':method,'seed':seed,'before':before,'after':after})
            if method!='v8':continue
            observations=[visible(s) for s in samples if s['recording'] in splits['test'] and 'grid' in s['tags']][:300]
            for s in observations[:10]:state.model.predict([s],16)
            elapsed=[]
            for s in observations:
                tick=time.perf_counter();state.model.predict([s],16);elapsed.append(1000*(time.perf_counter()-tick))
            answer.append({'seed':seed,'measured_initial_fit_seconds':fit_seconds,'single_window_h16_ms_median':float(np.median(elapsed)),
                'single_window_h16_ms_p95':float(np.quantile(elapsed,.95)),'latency_windows':len(elapsed),
                'model_pickle_bytes':len(pickle.dumps(state.model,protocol=5)),'checkpoint_bytes':(folder/'checkpoint.pkl').stat().st_size,
                'memory_windows':len(state.memory),'anchor_windows':len(state.anchors),'pending_block_windows':len(state.block),
                'states':len(state.model.gwr.ids),**process_memory()})
        print('verified checkpoint seed',seed,flush=True)
    rng=np.random.default_rng(8102);records=sorted(curves[0]['before']);ix=rng.integers(0,len(records),(5000,len(records)))
    intervals=[]
    for m in sorted({c['method'] for c in curves}):
        diff=np.mean([[c['after'][r]-c['before'][r] for r in records] for c in curves if c['method']==m],axis=0)
        intervals.append({'method':m,'mean_forgetting':float(diff.mean()),'ci95':[float(v) for v in np.quantile(diff[ix].mean(axis=1),[.025,.975])]})
    save(OUT/'instrumentation.json',{'scope':'Separate post-benchmark checkpoint experiment; process working set includes loaded data, Python, libraries, and audit models. Latency includes PCA, Gamma recurrence and decoder only; excludes skeleton acquisition/QSR extraction.',
        'v8':answer,'forgetting_ci':intervals,'audits':curves,'checkpoint_methods_checked':len(curves)})

if __name__=='__main__':
    with threadpool_limits(limits=1):run()
