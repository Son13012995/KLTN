from common import *
from datetime import datetime,timezone

def run():
    selection=read(OUT/'baseline_selection.json');manifest=read(CACHE/'data_manifest.json')
    result_path=OUT/'evaluation.json'
    source={'label':'Leeds Kitchen, thực nghiệm V8 v2 trên dữ liệu gốc',
      'files':[str(OUT/'evaluation.json'),str(OUT/'registration.json'),str(CACHE/'data_manifest.json')],
      'evidenceFlow':[{'title':'Dữ liệu gốc','detail':'Leeds Research Data DOI 10.5518/86; 493 segmented clips, skeleton/robot text, 14 automatic object centres; SHA-256 in data_manifest.json.'},
        {'title':'Dự báo trước khi học','detail':'Fit 05/06 April excluding audit/anchor recordings; predict each 07/08/11 April recording before updates; five fixed seeds 101–105.'},
        {'title':'Tính lại điểm','detail':'evaluate.py recomputes expected Brier from saved probabilities and geometric target frequencies, then recording means. Bootstrap averages seeds within recordings before 5000 paired draws.'}],
      'metricDefinitions':[{'label':'Brier','definition':'Mean expected multiclass Brier over future valid frames; average windows within recording then recordings. Lower is better. Primary horizon 16 observation steps.','componentIds':['results-table']},
        {'label':'Quên','definition':'Audit Brier after learning minus initial Brier, on disjoint old recordings. Positive means deterioration.','componentIds':['results-table']}]}
    queries={'development':{'rows':[{'method':m,'brier':v} for m,v in selection['development_recording_brier'].items()],
        'source':{'label':'Tập phát triển 06/04','files':[str(OUT/'baseline_selection.json')]}}}
    if result_path.exists():
        evaluation=read(result_path)
        queries['results']={'rows':evaluation['aggregate'],'source':source}
        queries['comparisons']={'rows':evaluation['comparisons'],'source':dict(source,files=[str(OUT/'comparisons.csv')],metricDefinitions=[])}
        detail=read(OUT/'stratified_metrics.json');days=[]
        for m in ['v8','v8_frozen','v7_refit','decoder_only','gamma_gwr']:
            for day in protocol()['test_days']:
                vals=[d for d in detail if d['method']==m and d['horizon']==16 and d['tag']=='grid' and d['day']==day]
                days.append({'method':m,'day':day,'brier':sum(d['brier'] for d in vals)/len(vals),'recordings':vals[0]['recordings'],'windows':vals[0]['windows']})
        queries['days']={'rows':days,'source':dict(source,files=[str(OUT/'stratified_metrics.json')],metricDefinitions=[])}
    doc={'surface':'report','title':'V8: kiểm chứng việc tự cải tiến cấu trúc hành vi','generatedAt':datetime.now(timezone.utc).isoformat(),
         'status':'reviewed','buildStatus':'creating','filters':[],'queries':queries,
         'report':{'asOf':'2016-04-11'},'scope':{'clips':493,'frames':sum(c['frames'] for c in manifest['clips']),'selectedBaseline':selection['selected']}}
    save(ROOT/'reviewed_report.json',doc)
if __name__=='__main__':run()
