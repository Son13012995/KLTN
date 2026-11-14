"""Post-fit descriptive timing audit; does not fit/select new models."""
from run import t,c
import numpy as np,joblib
from evaluate import write_csv

def main():
    data=joblib.load(c.OUT/'prepared.joblib');rows=[];positions=[];spans=[];fractions=[]
    for m in data['metadata']:
        r=c.read(c.WORK/f"research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache/{m['clip_id']}.json")
        start=np.asarray([o[1] for o in r['occurrences']]);end=np.asarray([o[2] for o in r['occurrences']]);n=r['frames']
        p=(start+end)/2/n;length=(end-start+1)/n;positions.extend(p);spans.extend(length)
        fractions.append({'clip_id':m['clip_id'],'central_10_percent':float(np.mean(np.abs(p-.5)<=.05)),
            'span_over_half':float(np.mean(length>=.5)),'whole_clip_interval':float(np.mean((start==0)&(end==n-1)))})
        for bins in range(1,9):
            assigned=np.minimum((p*bins).astype(int),bins-1)
            before=np.minimum((np.clip(p-1/n,0,1-1e-12)*bins).astype(int),bins-1)
            after=np.minimum((np.clip(p+1/n,0,1-1e-12)*bins).astype(int),bins-1)
            near=np.min(np.abs(p[:,None]-np.arange(1,bins)[None,:]/bins),axis=1) if bins>1 else np.full(len(p),np.inf)
            rows.append({'clip_id':m['clip_id'],'day':m['day'],'bins':bins,'occurrences':len(p),
                'fraction_within_one_observation_boundary':float(np.mean(near<=1/n)),
                'fraction_changed_shift_plus_one':float(np.mean(after!=assigned)),
                'fraction_changed_shift_minus_one':float(np.mean(before!=assigned)),
                'nonempty_bins':int(len(set(assigned)))})
    result={'description':'Pure descriptive audit of graphlet interval hull midpoints, NOT semantic stage annotation or causal proof; one-observation shift is a perturbation of the positional assignment only.',
        'overall_occurrences':len(positions),'midpoint_quantiles':np.quantile(positions,[0,.1,.25,.5,.75,.9,1]).tolist(),
        'span_fraction_quantiles':np.quantile(spans,[0,.1,.25,.5,.75,.9,1]).tolist(),
        'clip_macro_central_10_percent':float(np.mean([f['central_10_percent'] for f in fractions])),
        'clip_macro_span_over_half':float(np.mean([f['span_over_half'] for f in fractions])),
        'clip_macro_whole_clip_interval':float(np.mean([f['whole_clip_interval'] for f in fractions])),
        'by_bins':[{ 'bins':bins,**{key:float(np.mean([r[key] for r in rows if r['bins']==bins])) for key in ['fraction_within_one_observation_boundary','fraction_changed_shift_plus_one','fraction_changed_shift_minus_one','nonempty_bins']}} for bins in range(1,9)]}
    c.save(c.OUT/'geometry_diagnosis.json',result);write_csv(c.OUT/'geometry_by_clip.csv',rows)
    np.savez_compressed(c.OUT/'geometry_histogram.npz',midpoints=np.asarray(positions),spans=np.asarray(spans))
    print(result,flush=True)

if __name__=='__main__':main()
