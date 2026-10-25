from pathlib import Path
import argparse, json, gzip, sys
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def results():
 d=read('adaptive_graphlet_study/outputs/v1/evaluation.json')['summary']
 print('V-measure: mean 5 seeds; heldout = equal mean of 5 held-out days')
 print(f"{'method':25} {'full':>12} {'heldout_day':>12}")
 for m in ['lda','v7_2017','histogram_medoids','phase3_spectral','graphlet_dtw','adaptive','uniform_matched']:
  print(f"{m:25} {d[m]['full']['v_measure']['mean']:12.8f} {d[m]['heldout_day_macro']['v_measure']['mean']:12.8f}")
 print('\nV8 Brier: h16/grid, lower is better')
 for r in read('v8_predictive_structure/outputs/v2/evaluation.json')['aggregate']:
  if r['method'] in ['v7_refit','online_lda','decoder_only','v8','v8_frozen']:print(r['method'],f"{r['brier']:.8f}")
def brier():
 import numpy as np
 p=ROOT/'v8_predictive_structure/outputs/v2/final/v8_101/predictions.jsonl.gz'
 with gzip.open(p,'rt',encoding='utf-8') as f:r=json.loads(next(f))
 prob=np.asarray(r['probabilities']);y=np.asarray(r['target_frequency'])
 value=float(prob@prob-2*prob@y+1)
 print('REAL saved prediction:',r['id'],'horizon',r['horizon'],'seed',r['seed'])
 print('p =',prob.round(5).tolist());print('target_frequency =',y.tolist())
 print('sum(p^2) =',float(prob@prob));print('p dot y =',float(prob@y))
 print('Expected one-hot Brier =',value,'saved =',r['brier'])
 print('Squared distance to frequency histogram =',float(np.sum((prob-y)**2)))
 print('Difference = 1 - sum(y^2) =',float(1-y@y))
 assert abs(value-r['brier'])<1e-12
def graphlet(clip):
 from collections import Counter
 d=read('duckworth_reproduction/outputs/global_temporal_graphlets_v4/cache/'+clip+'.json')
 h=Counter();ph=[Counter(),Counter(),Counter()]
 for w,s,e in d['occurrences']:
  h[w]+=1;b=min(int(((s+e)/2)/(d['frames']/3)),2);ph[b][w]+=1
 print('REAL clip',clip,'observation steps',d['frames'],'occurrences',sum(h.values()))
 print('Graphword identifiers are structural codes, not activity labels')
 for w,n in h.most_common(5):print(w,'total',n,'thirds',[v[w] for v in ph])
 total=ph[0]+ph[1]+ph[2];assert total==h
 print('CHECK: thirds sum equals original histogram')
 print('First occurrence (word,start,end):',d['occurrences'][0])
def segments(clip):
 sys.path.insert(0,str(ROOT/'adaptive_graphlet_study'))
 import adaptive_common as a
 import adaptive_core
 import joblib
 data=joblib.load(ROOT/'adaptive_graphlet_study/outputs/v1/prepared.joblib')
 i=next(i for i,m in enumerate(data['metadata']) if m['clip_id']==clip)
 model=joblib.load(ROOT/'adaptive_graphlet_study/outputs/v1/models/full/adaptive_501/model.joblib')
 seq,meta=model.encoder.transform_clip(data,i)
 print('REAL clip',clip,'saved model adaptive/full/501')
 print(json.dumps(meta,indent=2));print('Predicted cluster',int(model.predict(data,[i])[0]))
 print('ends_atomic counts 4-observation windows, not seconds or named phases')
def metrics():
 print('TOY EXAMPLES ONLY, not Leeds results')
 h,c=.8,.6;print('h=0.8 c=0.6 V=2hc/(h+c) =',2*h*c/(h+c))
 p=[.8,.2];print('p=[0.8,0.2], true category 2, Brier =',p[0]**2+(p[1]-1)**2)
 print('Support 2/4 days =',2/4,'conditional frequency 2/3 =',2/3)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('part',choices=['results','brier','graphlet','segments','metrics']);parser.add_argument('--clip',default='vid1');args=parser.parse_args()
 {'results':results,'brier':brier,'graphlet':lambda:graphlet(args.clip),'segments':lambda:segments(args.clip),'metrics':metrics}[args.part]()
