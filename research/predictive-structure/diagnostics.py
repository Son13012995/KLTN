"""Post-benchmark, descriptive failure analysis. Does not change any model."""
from common import *
from data import load_samples
from evaluate import rows,rec_values
from collections import Counter,defaultdict
import numpy as np

def run():
    samples,manifest,split=load_samples();initial=set(split['train']);test=set(split['test'])
    eligible={s['recording'] for s in samples};grid={s['recording'] for s in samples if 'grid' in s['tags'] and 16 in s['targets']}
    audit={'original_clips':len(manifest['clips']),'original_recordings':len({m['recording'] for m in manifest['clips']}),
      'original_frames':sum(m['frames'] for m in manifest['clips']),'unknown_frames':sum(m['unknown_frames'] for m in manifest['clips']),
      'none_frames':sum(m['none_frames'] for m in manifest['clips']),'negative_timestamp_steps':sum(m['negative_dt'] for m in manifest['clips']),
      'zero_timestamp_steps':sum(m['zero_dt'] for m in manifest['clips']),
      'eligible_clips':len({s['clip'] for s in samples}),'excluded_clips':[m['clip_id'] for m in manifest['clips'] if m['clip_id'] not in {s['clip'] for s in samples}],
      'split_recordings':{k:len(v) for k,v in split.items()},'test_stream_eligible_recordings':len(test&eligible),'test_primary_eligible_recordings':len(test&grid),
      'test_recordings_without_eligible_window':sorted(test-eligible),'test_recordings_without_primary_window':sorted(test-grid),
      'exclusion_reason':'No complete forecast horizon at requested cuts in supplied segmented clip; no unknown-hand frames found by finite/depth>0 test.',
      'target_masks':[]}
    for h in [16,32]:
        for tag in ['grid','prefix_0.25','prefix_0.5','prefix_0.75']:
            ss=[s for s in samples if s['recording'] in test and h in s['targets'] and tag in s['tags']]
            audit['target_masks'].append({'horizon':h,'tag':tag,'windows':len(ss),'clips':len({s['clip'] for s in ss}),'recordings':len({s['recording'] for s in ss}),'valid_target_frames_with_overlap':sum(s['counts'][h] for s in ss),'unknown_target_frames':sum(h-s['counts'][h] for s in ss)})
    save(OUT/'cohort_audit.json',audit)
    events=[];reason_counts=Counter()
    for seed in protocol()['seeds']:
        for event in read(OUT/'final'/f'v8_{seed}'/'updates.json'):
            e=dict(event,seed=seed)
            if 'validated_through' in e:
                reasons=[]
                if not e['enough_recordings']:reasons.append('insufficient_future_recordings')
                if e['active_loss']-e['candidate_loss']<.005:reasons.append('future_brier_gain_below_0.005')
                if e['anchor_after']-e['anchor_before']>.01:reasons.append('anchor_deterioration_above_0.01')
                e['decision_reasons']=reasons or ['accepted_gain_and_preservation_passed']
                for reason in e['decision_reasons']:reason_counts[reason]+=1
            else:e['decision_reasons']=[e.get('reason','no_gate')]
            events.append(e)
    save(OUT/'v8_update_decisions.json',{'events':events,'counts':dict(reason_counts),'definition':'Decision reasons derived from immutable updates.json thresholds; split-proposal reason remains distinct from model-promotion reason.'})
    scores=defaultdict(dict)
    for method in ['v8','v7_refit','decoder_only','v8_no_split','v8_frozen']:
        for seed in protocol()['seeds']:
            rr=[r for r in rows(OUT/'final'/f'{method}_{seed}'/'predictions.jsonl.gz') if r['horizon']==16 and 'grid' in r['tags']]
            scores[method][seed]=rec_values(rr)
    records=sorted(scores['v8'][101]);cases=[]
    for recording in records:
        means={m:float(np.mean([scores[m][s][recording] for s in protocol()['seeds']])) for m in scores}
        clips=sorted({s['clip'] for s in samples if s['recording']==recording},key=lambda x:int(x[3:]))
        cases.append({'recording':recording,'clips':clips,**means,'v8_minus_v7':means['v8']-means['v7_refit']})
    ordered=sorted(cases,key=lambda r:r['v8_minus_v7'])
    save(OUT/'failure_cases.json',{'selection':'Post-hoc examples ranked by recording-macro V8 minus V7-refit, averaged over fixed five seeds; descriptive, not held-out selection.',
      'largest_v8_advantages':ordered[:5],'largest_v8_disadvantages':ordered[-5:][::-1],'all_recordings':cases})
    print(json.dumps({'cohort':audit,'gate_reasons':dict(reason_counts)},indent=2))
if __name__=='__main__':run()
