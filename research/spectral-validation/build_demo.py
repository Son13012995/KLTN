"""Offline replay of measured model decisions on original observation coordinates."""
import json
from pathlib import Path
import pipeline as p

DELIVERY=p.ROOT.parents[1]/'archive/progress-reports'/'08_V7_2017'

def main():
    DELIVERY.mkdir(parents=True,exist_ok=True)
    summary=p.read(p.OUT/'summary.json');rows=p.read(p.OUT/'robot_scored_predictions.json')
    selected=[r for r in rows if r['seed']==101]
    clips=sorted({r['clip_id'] for r in selected},key=lambda c:int(c[3:]))
    values=[]
    for c in clips:
        obs=p.read(p.OUT/'observations'/f'{c}.json')
        predictions={r['method']+'/'+r['branch']:{k:r[k] for k in ['predicted_region','correct','frame_coverage','model_id','train_n','cluster_id','fallback','decision_latency_ms']}
                     for r in selected if r['clip_id']==c}
        values.append(dict(obs,predictions=predictions,day=next(r['day'] for r in selected if r['clip_id']==c)))
    primary=[r for r in selected if r['method']=='v7_2017' and r['branch']=='updated']
    def example(correct):
        rr=[r for r in primary if bool(r['correct'])==correct]
        if not rr:return None
        changed=[r for r in rr if r['changed_region']]
        return sorted(changed or rr,key=lambda r:int(r['clip_id'][3:]))[0]['clip_id']
    payload={'summary':summary,'objects':p.read(p.SOURCE/'raw/objects.json')['objects'],
             'clips':values,'examples':{'success':example(True),'failure':example(False)},'seed':101}
    p.save(DELIVERY/'demo_data.json',payload)
    template=(p.ROOT/'demo_template.html').read_text(encoding='utf-8')
    (DELIVERY/'DEMO_QUAN_SAT.html').write_text(template.replace('__DATA__',json.dumps(payload,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
    p.save(p.OUT/'demo_selection.json',{'seed':101,'rule':'earliest numeric clip of each outcome; prefer changed-region examples; no best-seed selection',
                                     'examples':payload['examples'],'all_test_clips_available':len(values)})
    print(json.dumps(payload['examples']))

if __name__=='__main__':main()
