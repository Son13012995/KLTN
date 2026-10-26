"""Record actual follow-up retrievals; preserve failed initial attempts."""
from common import *
from datetime import datetime,timezone

def run():
    ref=ROOT/'references';attempts=read(ref/'source_checks.json')
    for name,url,status in [
      ('parisi2017.pdf','https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf',200),
      ('hoffman2010.pdf','https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf',200),
      ('cad120_saxena.html','https://www.cs.cornell.edu/~asaxena/humanactivities/data.php',404)]:
        p=ref/name
        if status==200:assert p.read_bytes().startswith(b'%PDF-')
        attempts.append({'name':name,'url':url,'status':status,'retriever':'curl.exe; OS TLS validation; no insecure flag','retrieved_file_mtime_utc':datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat(),'bytes':p.stat().st_size,'sha256':sha(p)})
    save(ref/'source_checks_complete.json',attempts)
    save(ref/'cad120_status.json',{'status':'not_evaluated_original_data_unavailable','source_discovered_from':'https://cs.stanford.edu/~asaxena/projects-page.html',
      'author_link_checked':'https://www.cs.cornell.edu/~asaxena/humanactivities/data.php','author_link_http_status':404,
      'original_project':'https://pr.cs.cornell.edu/humanactivities/data.php','original_project_failure':'DNS resolution failed in this environment',
      'downloaded_original_archives':0,'integrity_verified_archives':0,'benchmark_runs':0,
      'remaining':'Obtain an author-verifiable original archive, validate its format/checksums, implement geometry-specific adapter, then four held-out-subject evaluations using Leeds-locked settings. No 2D bounding box treated as 3D; no replacement synthetic or unverified repackaged data used.'})
if __name__=='__main__':run()
