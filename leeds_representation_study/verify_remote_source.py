"""Re-fetch bounded original ZIP members; no source cache mutation."""
from datetime import datetime,timezone
import hashlib,json,sys,time,zlib
from pathlib import Path
import requests
from remotezip import RemoteZip
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'duckworth_reproduction'
sys.path.insert(0,str(SOURCE/'scripts'))
from audit_leeds import URL,ETAG,ARCHIVE_BYTES,validate_partial_response,inventory

def main():
    old=json.loads((SOURCE/'outputs/leeds_inventory.json').read_text())
    byday={}
    for clip in old['clip_ids']:
        day=old['clips'][clip]['ground_truth_for_scoring_only']['date']
        byday.setdefault(day,clip)
    start=time.perf_counter();checks=[]
    with requests.Session() as session:
        session.hooks['response'].append(validate_partial_response)
        with RemoteZip(URL,session=session,timeout=(15,60),initial_buffer_size=1024**2) as archive:
            clips,counts,index_hash=inventory(archive.infolist())
            assert index_hash==old['archive_index_sha256']
            for day,clip in sorted(byday.items()):
                rec=clips[clip];frame=min(rec['skeleton'])
                names=[rec['label'][0],rec['skeleton'][frame],rec['robot'][frame]]
                for name in names:
                    info=archive.getinfo(name);assert info.file_size<1024**2
                    payload=archive.read(name)
                    assert zlib.crc32(payload)==info.CRC
                    local=SOURCE/'raw/text'/name
                    assert payload==local.read_bytes()
                    checks.append({'date':day,'member':name,'bytes':len(payload),
                                   'sha256':hashlib.sha256(payload).hexdigest(),'exact_local_match':True})
                print(f'Original network bytes checked: {day} {clip}',flush=True)
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'url':URL,'etag':ETAG,'archive_bytes':ARCHIVE_BYTES,
            'index_sha256':index_hash,'entire_archive_index_matches':True,'checks':checks,
            'scope':'Fresh network spot check of 15 files from five dates, not a re-download of every member',
            'seconds':time.perf_counter()-start}
    (ROOT/'outputs/remote_source_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}),flush=True)

if __name__=='__main__':main()
