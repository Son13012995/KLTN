"""Minh họa giảng giải Duckworth (2017), không phải mã gốc/tái lập benchmark.
Run: python demo_thesis.py --section all
Chỉ cần NumPy. Xem README.md về nguồn, quy ước và giới hạn.
"""
from pathlib import Path
from collections import Counter
import argparse, json, math
import numpy as np

OUT=Path(__file__).resolve().parent/'outputs'

def qdc(distance, thresholds=(1,2,4,8)):
    """Quy ước biên: d <= ngưỡng; cấu hình quỹ đạo tr.107 / PDF131."""
    if distance<0: raise ValueError('Khoang cach phai khong am')
    return ('touch','near','medium','far','ignore')[int(np.searchsorted(thresholds,distance,side='left'))]

def qtc_static(distances, tolerance=0.0):
    """QTC_B: vật thể đứng yên. Demo khoảng cách, không thay QSRLib đầy đủ."""
    return [('−' if b<a-tolerance else '+' if b>a+tolerance else '0','0')
            for a,b in zip(distances,distances[1:])]

def intervals(labels):
    """Nén các nhãn liên tiếp trùng nhau; thời gian là chỉ số khung rời rạc."""
    result=[]
    for t,label in enumerate(labels):
        if result and result[-1]['label']==label: result[-1]['end']=t
        else: result.append(dict(start=t,end=t,label=label))
    return result

def allen(a,b):
    """13 quan hệ Allen với đoạn nửa mở [start,end); không chấp nhận đoạn rỗng.
    Với khung hình đóng [s,e], gọi bằng (s,e+1). Vì vậy e+1=s2 là meets.
    """
    s,e=a;t,f=b
    if not(s<e and t<f): raise ValueError('Interval must have positive length')
    if e<t:return 'before'
    if e==t:return 'meets'
    if s>f:return 'after'
    if s==f:return 'met_by'
    if s==t and e==f:return 'equals'
    if s==t:return 'starts' if e<f else 'started_by'
    if e==f:return 'finishes' if s>t else 'finished_by'
    if s<t and e<f:return 'overlaps'
    if s>t and e>f:return 'overlapped_by'
    if s>t and e<f:return 'during'
    return 'contains'

# Thời gian được chọn để minh họa đúng thứ tự Hình 4.7, không phải timestamp gốc.
NODES={1:('R',0,2,'green'),2:('R',3,6,'blue'),3:('L',0,0,'yellow'),
       4:('L',1,4,'red'),5:('L',5,6,'purple')}
INVERSE={'met_by':'meets','overlapped_by':'overlaps','started_by':'starts',
         'finished_by':'finishes','contains':'during'}

def interval_graph():
    """Giữ giao nhau/kề nhau; bỏ cặp cùng đầu/cùng cuối; chuẩn hóa cạnh nghịch."""
    edges=[]; lo=min(n[1] for n in NODES.values());hi=max(n[2] for n in NODES.values())
    for i,a in NODES.items():
        for j,b in NODES.items():
            if j<=i:continue
            if (a[1]==b[1]==lo) or (a[2]==b[2]==hi):continue
            rel=allen((a[1],a[2]+1),(b[1],b[2]+1))
            if rel in ('before','after'):continue
            if rel in INVERSE:edges.append((j,i,INVERSE[rel]))
            else:edges.append((i,j,rel))
    return sorted(edges)

def paths(edges,max_edges=2,max_entity_sets=2):
    adjacency={i:[] for i in NODES}
    for a,b,_ in edges:adjacency[a].append(b)
    result=[]
    def visit(path):
        if len({NODES[i][0] for i in path})>max_entity_sets:return
        result.append(tuple(path))
        if len(path)-1<max_edges:
            for j in adjacency[path[-1]]:
                if j not in path:visit(path+[j])
    for i in NODES:visit([i])
    return sorted(result,key=lambda p:(len(p),p))

def canonical_word(path,edges):
    """Demo khóa theo nhãn đỉnh/quan hệ, không theo số ID; chưa phải graph hash QSRLib."""
    lookup={(a,b):rel for a,b,rel in edges}
    return tuple((NODES[i][0],NODES[i][3]) for i in path),tuple(lookup[a,b] for a,b in zip(path,path[1:]))

SOURCE_PATHS=[(1,),(2,),(3,),(4,),(5,),(1,2),(1,4),(3,4),(4,2),(4,5),
              (1,4,5),(3,4,2),(3,4,5)]
SOURCE_BAGS=[[1,2,3,4,5,6,7],[2,3,6,8,9]] # Hình 5.1, tr.80–81, PDF104–105.

def source_histogram():
    c=np.zeros((2,9),dtype=int)
    for d,bag in enumerate(SOURCE_BAGS):
        for w in bag:c[d,w-1]+=1
    return c

def lsa(c):
    binary=(c>0).astype(float)
    idf=np.log(len(c)/np.maximum(1,binary.sum(axis=0)))
    weighted=binary*idf
    u,s,vt=np.linalg.svd(weighted,full_matrices=False)
    return dict(binary_tf=binary.tolist(),idf=idf.tolist(),weighted=weighted.tolist(),
                singular_values=s.tolist(),document_coordinates=(u*s).tolist(),
                word_directions=vt.tolist())

def kmeans(c,k=2,seed=42):
    # Chọn chuẩn hóa L1 minh bạch cho ví dụ; dữ liệu 2 hàng KHÔNG chứng minh chất lượng.
    x=c/np.maximum(c.sum(axis=1,keepdims=True),1)
    rng=np.random.default_rng(seed); centers=x[rng.choice(len(x),k,replace=False)].copy()
    for _ in range(30):
        labels=((x[:,None,:]-centers[None,:,:])**2).sum(axis=2).argmin(axis=1)
        new=np.array([x[labels==i].mean(axis=0) if np.any(labels==i) else centers[i] for i in range(k)])
        if np.allclose(new,centers):break
        centers=new
    return dict(normalized=x.tolist(),labels=labels.tolist(),centroids=centers.tolist())

def lda_gibbs(c,k=2,alpha=0.5,beta=0.5,iterations=200,seed=42):
    """Gibbs thu gọn giáo khoa: số đếm + prior, chuẩn hóa bằng tổng prior đầy đủ.
    Đây là minh họa ch.5; KHÔNG phải online VB của thí nghiệm D1.
    """
    rng=np.random.default_rng(seed);d,v=c.shape
    docs=[np.repeat(np.arange(v),row) for row in c]
    assignments=[rng.integers(k,size=len(words)) for words in docs]
    ndk=np.zeros((d,k),int);nkw=np.zeros((k,v),int);nk=np.zeros(k,int)
    for di,words in enumerate(docs):
        for wi,z in zip(words,assignments[di]):ndk[di,z]+=1;nkw[z,wi]+=1;nk[z]+=1
    for _ in range(iterations):
        for di,words in enumerate(docs):
            for ni,wi in enumerate(words):
                z=assignments[di][ni];ndk[di,z]-=1;nkw[z,wi]-=1;nk[z]-=1
                p=(ndk[di]+alpha)*(nkw[:,wi]+beta)/(nk+v*beta);p=p/p.sum()
                z=rng.choice(k,p=p);assignments[di][ni]=z
                ndk[di,z]+=1;nkw[z,wi]+=1;nk[z]+=1
    theta=(ndk+alpha)/(ndk.sum(axis=1,keepdims=True)+k*alpha)
    phi=(nkw+beta)/(nk[:,None]+v*beta)
    return dict(theta=theta.tolist(),phi=phi.tolist(),seed=seed,alpha=alpha,beta=beta,iterations=iterations,
                warning='Toy example only: 2 documents, 9 words; no benchmark claim; not online VB.')

def v_measure(truth,clusters):
    if len(truth)!=len(clusters) or not truth:raise ValueError('Labels must have equal nonzero length')
    n=len(truth);ct=Counter(truth);cc=Counter(clusters);joint=Counter(zip(truth,clusters))
    entropy=lambda counts:-sum((x/n)*math.log(x/n) for x in counts)
    ht=entropy(ct.values());hc=entropy(cc.values())
    ht_c=-sum((x/n)*math.log(x/cc[c]) for (t,c),x in joint.items())
    hc_t=-sum((x/n)*math.log(x/ct[t]) for (t,c),x in joint.items())
    h=1 if ht==0 else 1-ht_c/ht;co=1 if hc==0 else 1-hc_t/hc
    return dict(homogeneity=h,completeness=co,v_measure=0 if h+co==0 else 2*h*co/(h+co))

def cosine(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if np.linalg.norm(a)==0 or np.linalg.norm(b)==0:raise ValueError('Zero vector has undefined cosine')
    return float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))

def demo_qsr():
    distances=[4.5,3.0,1.5,0.8,0.8,1.5]
    qc=[qdc(d) for d in distances];qt=qtc_static(distances)
    aligned=[(a,list(b)) for a,b in zip(qc[1:],qt)]
    return dict(input_kind='Illustrative distances in metres, not experimental data',distances=distances,
                qdc=qc,qtc=qt,aligned_qdc_qtc=aligned,intervals=intervals(aligned),
                note='Drop first QDC to align QTC requiring two frames. No median filter in this demo.')

def demo_graph():
    edges=interval_graph();allpaths=paths(edges)
    return dict(timestamp_note='Chosen discrete indices preserve Fig4.7 ordering; not original timestamps',
                nodes=NODES,edges=edges,all_directed_paths=allpaths,all_count=len(allpaths),
                source_listed_paths=SOURCE_PATHS,source_count=len(SOURCE_PATHS),
                extra_paths=[p for p in allpaths if p not in SOURCE_PATHS],
                conclusion='Unresolved: plain directed path enumeration adds (1,4,2). Do not claim exact reproduction of source 13 paths.',
                canonical_example=canonical_word((1,4,5),edges))

def demo_histogram():
    return dict(source='Figure5.1 and printed p81 / PDF105',source_bags=SOURCE_BAGS,
                columns=[f'w{i}' for i in range(1,10)],C=source_histogram().tolist(),
                note='Reconstructed from published bags; not derived from our all-path enumeration.')

def demo_learning():
    c=source_histogram()
    return dict(input=demo_histogram(),kmeans=kmeans(c),lsa=lsa(c),lda=lda_gibbs(c))

def demo_metrics():
    truth=[0,0,1,1];clusters=[1,1,0,0]
    return dict(input_kind='Constructed teaching example, not thesis experiment',truth=truth,clusters=clusters,
                accuracy_without_label_mapping=float(np.mean(np.array(truth)==clusters)),
                **v_measure(truth,clusters),cosine_same_direction=cosine([1,2,0],[2,4,0]),
                note='Cluster IDs may be permuted: V=1 despite raw accuracy=0. Cosine is directional similarity, not classification accuracy.')

def main():
    functions=dict(qsr=demo_qsr,graph=demo_graph,histogram=demo_histogram,learning=demo_learning,metrics=demo_metrics)
    parser=argparse.ArgumentParser();parser.add_argument('--section',choices=['all',*functions],default='all')
    args=parser.parse_args();OUT.mkdir(exist_ok=True)
    selected=functions if args.section=='all' else {args.section:functions[args.section]}
    for name,func in selected.items():
        result=func();dest=OUT/f'{name}.json'
        dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(f'{name}: {dest}')
        if name=='graph':print('Source listed = 13; all directed paths = 14; extra = (1,4,2)')
        if name=='histogram':print(np.array(result['C']))
        if name=='metrics':print('V-measure = 1; raw accuracy without mapping = 0; cosine = 1')
    np.savetxt(OUT/'source_C.csv',source_histogram(),delimiter=',',fmt='%d',header=','.join(f'w{i}' for i in range(1,10)),comments='')

if __name__=='__main__':main()
