"""Read-only inventory and parse check of first-party project files."""
from pathlib import Path
from collections import Counter,defaultdict
import os,sys,json,csv,ast,gzip,zipfile,hashlib,re,time
R=Path('D:/KLTN');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT/'python_deps'))
import fitz

PRUNE={'node_modules','__pycache__','_runtime','vendor','reference','python_deps','dist','.git','cad120_investigation_20261012'}
TEXT={'.py','.md','.rst','.txt','.plt','.js','.mjs','.jsx','.ts','.tsx','.ps1','.sh','.html','.css','.toml','.yaml','.yml','.ini','.cfg','.log','.xml','.tex','.json','.jsonl','.csv','.tsv'}
ZIPLIKE={'.npz','.zip','.pptx','.docx','.xlsx'}
stats=defaultdict(lambda:Counter())
issues=[];docs=[];missing_links=[];pdfs=[];large_json=[];examples={}
start=time.time()

def add_issue(path,kind,detail):
    issues.append({'path':str(path.relative_to(R)),'kind':kind,'detail':str(detail)[:250]})

for base,dirs,files in os.walk(R):
    dirs[:]=[d for d in dirs if d not in PRUNE and not d.startswith('.venv') and not d.startswith('.chart-data-')]
    folder=Path(base);top=folder.relative_to(R).parts[0] if folder!=R else '(root)'
    for name in files:
        p=folder/name;ext=p.suffix.lower()
        try: size=p.stat().st_size
        except OSError as e:add_issue(p,'stat',e);continue
        rec=stats[top];rec['files']+=1;rec['bytes']+=size
        try:
            if ext in TEXT and size<30_000_000:
                b=p.read_bytes();rec['text_files']+=1;rec['text_bytes']+=len(b)
                try: t=b.decode('utf8-sig')
                except UnicodeDecodeError:
                    t=b.decode('cp1252');rec['non_utf8_text']+=1
                if ext=='.py':
                    try:ast.parse(t,filename=str(p));rec['python_parsed']+=1
                    except SyntaxError as e:add_issue(p,'python_syntax',f'{e.lineno}: {e.msg}')
                elif ext=='.json':
                    try: json.loads(t);rec['json_parsed']+=1
                    except json.JSONDecodeError as e:add_issue(p,'json_syntax',f'{e.lineno}: {e.msg}')
                elif ext=='.jsonl':
                    for line in t.splitlines():
                        if line.strip():json.loads(line);rec['jsonl_rows']+=1
                elif ext in ('.csv','.tsv'):
                    rows=csv.reader(t.splitlines(),delimiter=',' if ext=='.csv' else '\t')
                    next(rows,None)
                    rec['delimited_rows']+=sum(1 for _ in rows)
                elif ext=='.md':
                    docs.append(str(p.relative_to(R)))
                    for target in re.findall(r'\]\(([^)]+)\)',t):
                        target=target.split('#',1)[0].strip('<>')
                        if not target or '://' in target or target.startswith('#') or target.startswith('mailto:') or target.startswith('data:'):continue
                        if '?' in target:target=target.split('?',1)[0]
                        if not (p.parent/target).exists():
                            missing_links.append({'doc':str(p.relative_to(R)),'target':target})
            elif ext=='.json':large_json.append({'path':str(p.relative_to(R)),'bytes':size})
            elif ext=='.gz':
                with gzip.open(p,'rb') as f:
                    n=0;first=None
                    while True:
                        chunk=f.read(1024*1024)
                        if not chunk:break
                        n+=len(chunk)
                        if first is None:first=chunk[:200]
                    rec['gzip_decoded']+=1;rec['gzip_decoded_bytes']+=n
            elif ext in ZIPLIKE:
                with zipfile.ZipFile(p) as z:
                    bad=z.testzip()
                    if bad:add_issue(p,'zip_crc',bad)
                    else:rec['zip_crc_ok']+=1
            elif ext=='.pdf':
                with fitz.open(p) as d:
                    rec['pdf_opened']+=1
                    pdfs.append({'path':str(p.relative_to(R)),'pages':len(d),'size':size})
                    if len(d):_=(d[0].get_text()[:250],d[-1].get_text()[:250])
            else:
                # Fully consume opaque project data and saved models without loading pickle code.
                with p.open('rb') as f:
                    while f.read(1024*1024):pass
                rec['opaque_read']+=1;rec['opaque_bytes']+=size
        except Exception as e:add_issue(p,'read_or_parse',type(e).__name__+': '+str(e))
    if folder==R or folder.parent==R:
        print('scanned',top,rec['files'] if 'rec' in locals() else 0,'elapsed',round(time.time()-start,1),flush=True)

report={'policy':'First-party tree. Virtual environments, bundled/vendor/reference code, node_modules, runtime and dist are inventoried separately; first-party text/structured files and opaque data here are read.',
 'stats':{k:dict(v) for k,v in stats.items()},'issue_count':len(issues),'issues':issues[:300],
 'missing_markdown_links_count':len(missing_links),'missing_markdown_links':missing_links[:300],
 'pdfs':pdfs,'large_json':large_json,'elapsed_seconds':round(time.time()-start,1)}
(OUT/'takeover_file_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'stats':report['stats'],'issue_count':len(issues),'issues':issues[:30],'missing_link_count':len(missing_links),'missing_links':missing_links[:30],'pdf_count':len(pdfs),'large_json':large_json,'elapsed_seconds':report['elapsed_seconds']},ensure_ascii=False,indent=2),flush=True)
