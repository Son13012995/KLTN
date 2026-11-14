from common import *
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor

SOURCES={
 'parisi2017.pdf':'https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf',
 'gammagwr_reference.py':'https://raw.githubusercontent.com/giparisi/gwr-tb/master/gammagwr.py',
 'gwr_license.txt':'https://raw.githubusercontent.com/giparisi/gwr-tb/master/LICENSE',
 'cssr.html':'https://www.bactra.org/CSSR/',
 'hoffman2010.pdf':'https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010b.pdf',
 'cad120_https.html':'https://pr.cs.cornell.edu/humanactivities/data.php',
 'cad120_http.html':'http://pr.cs.cornell.edu/humanactivities/data.php',
 'cad120_www.html':'https://www.cs.cornell.edu/~hema/CAD120/',
 'saxena_projects.html':'https://cs.stanford.edu/~asaxena/projects-page.html',
 'parisi2018.html':'https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2018.00078/full'
}
def fetch(item):
 name,url=item;d={'name':name,'url':url,'checked_utc':datetime.now(timezone.utc).isoformat()}
 try:
  with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as response:
   raw=response.read(20_000_001);assert len(raw)<=20_000_000
   d.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'),bytes=len(raw))
  p=ROOT/'references'/name;p.parent.mkdir(exist_ok=True);p.write_bytes(raw);d['sha256']=sha(p)
 except Exception as e:d['error']=str(e)
 return d
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=5) as p:result=list(p.map(fetch,SOURCES.items()))
 save(ROOT/'references/source_checks.json',result)
 for r in result:print(r['name'],r.get('status',r.get('error')))
