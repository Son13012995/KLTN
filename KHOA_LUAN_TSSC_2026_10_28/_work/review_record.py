from pathlib import Path
import re,json
W=Path(__file__).parent
old=Path(r'C:\KLTN\KLTN\BAN_THAO_KHOA_LUAN_SUA_FEEDBACK_2026_10_26\_work')
def sections(t):
    matches=list(re.finditer(r'^### (4\.4\.\d+) .*$',t,re.M));out={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else t.index('## 4.5',m.start())
        out[m[1]]=len(t[m.start():end].split())
    return out
before=sections((old/'chuong4.md').read_text(encoding='utf8'));after=sections((W/'chuong4.md').read_text(encoding='utf8'))
record={
 'source_preserved':'BAN_NGUOI_DUNG_DA_SUA.docx',
 'skill_sources':[r'C:\KLTN\KLTN\.agents\skills\nature-writing\SKILL.md',r'C:\KLTN\KLTN\.agents\skills\nature-polishing\SKILL.md'],
 'allocation':[
   {'result':'TSSC full scores and h/c/ARI/AMI','role':'core_discovery','destination':'4.4.2, Table4.6,Figure4.4'},
   {'result':'m1–8 survey','role':'necessary_support','destination':'4.4.1,Table4.4,Figure4.2'},
   {'result':'MAP core ablations and objective trace','role':'necessary_support','destination':'4.4.1,Table4.5,Figure4.3'},
   {'result':'Gibbs matched protocol versus Duckworth historical .63','role':'qualification','destination':'4.4.2,Table4.7'},
   {'result':'same cohort used for m selection; knownK and clip boundaries','role':'qualification','destination':'1.2,4.5,5.1'},
   {'result':'extended MAP variants and SD','role':'robustness','destination':'AppendixB.1'},
   {'result':'quantitative stopping','role':'provenance_detail','destination':'4.4.1 andAppendixB.2'},
   {'result':'class distribution','role':'necessary_support','destination':'Figure4.1 andAppendixA'},
   {'result':'crossday protocol','role':'outside current fullset research scope','destination':'preserved original experiment repository; removedfromdeliveredthesis'}],
 'replacements':['Removed rawLaTeX andASCIIequations','Replaced unsupported globaloptimality/absolute stability claims','Distinguished Lsym fromL','Corrected spectral coordinates and n_init20','Replaced .71 superiority framing with automatedobjects .63historicalcontext andmatchedreproducedbaseline','Removed prior-only causal attribution','Retained h/c comparison onlywhereitexplainsdifferentoutputs'],
 'claim_map':{'abstract':'introduce TSSC, keyeffect andscope','1.2.4':'state contributionwithoutresultsreplay','3.3':'define actualalgorithm','4.4.2':'demonstrate matchedcomparison','4.5':'interpretandbound','5.1':'synthesize'},
 'word_counts':{'before':before,'after':after},
 'consistency_checker':'One NUMERIC_PRECISION_VARIANT warning examined: 1.000 denotes one thousand Gibbs sweeps in Vietnamese notation, not precision of integer1. No actual inconsistency.'
}
(W/'NATURE_REVISION_RECORD.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(record['word_counts'])
