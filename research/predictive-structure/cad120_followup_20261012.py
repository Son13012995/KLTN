"""Read-only source diagnostics; does not change the locked V8 experiment."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import concurrent.futures, datetime, hashlib, json, pathlib, socket, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'cad120_investigation_20261012'
URLS = {
    'original_http': 'http://pr.cs.cornell.edu/humanactivities/data.php',
    'original_https': 'https://pr.cs.cornell.edu/humanactivities/data.php',
    'saxena_exact_author_link': 'http://www.cs.cornell.edu/~asaxena/humanactivities/data.php',
    'saxena_https': 'https://www.cs.cornell.edu/~asaxena/humanactivities/data.php',
    'hema_cad120': 'https://www.cs.cornell.edu/~hema/CAD120/',
    'cornell_control': 'https://www.cs.cornell.edu/',
    'saxena_projects': 'https://cs.stanford.edu/~asaxena/projects-page.html',
    'author_repo_readme': 'https://raw.githubusercontent.com/hemakoppula/human_activity_labeling/master/README.md',
    'author_repo_tree': 'https://api.github.com/repos/hemakoppula/human_activity_labeling/git/trees/master?recursive=1',
    'author_repo_issues': 'https://api.github.com/repos/hemakoppula/human_activity_labeling/issues?state=all&per_page=30',
    'public_dns': 'https://dns.google/resolve?name=pr.cs.cornell.edu&type=A',
    'anticipation_readme': 'https://raw.githubusercontent.com/hemakoppula/human_activity_anticipation/master/README.md',
    'raw_archive_http': 'http://web3.cs.cornell.edu/pr/CAD-120/data/Subject1_rgbd_rawtext.tar.gz',
    'raw_archive_https': 'https://web3.cs.cornell.edu/pr/CAD-120/data/Subject1_rgbd_rawtext.tar.gz',
    'annotations_archive': 'http://pr.cs.cornell.edu/humanactivities/data/Subject1_annotations.tar.gz',
    'public_dns_web3': 'https://dns.google/resolve?name=web3.cs.cornell.edu&type=A',
    'wayback_page_lookup': 'https://archive.org/wayback/available?url=http%3A%2F%2Fpr.cs.cornell.edu%2Fhumanactivities%2Fdata.php',
    'wayback_annotations_lookup': 'https://archive.org/wayback/available?url=http%3A%2F%2Fpr.cs.cornell.edu%2Fhumanactivities%2Fdata%2FSubject1_annotations.tar.gz',
    'inferred_www_raw_archive': 'https://www.cs.cornell.edu/pr/CAD-120/data/Subject1_rgbd_rawtext.tar.gz',
    'inferred_www_annotations_archive': 'https://www.cs.cornell.edu/humanactivities/data/Subject1_annotations.tar.gz',
}

def request(item):
    name, url = item
    body = OUT / (name + '.body')
    headers = OUT / (name + '.headers.txt')
    args = ['curl.exe', '-L', '--silent', '--show-error', '--connect-timeout', '10',
            '--max-time', '30', '--max-filesize', '3000000', '-D', str(headers),
            '-o', str(body), '-w', '%{json}', url]
    if 'archive' in name:
        args.insert(1, '--head')
    result = subprocess.run(args, capture_output=True, text=True, timeout=40)
    try:
        info = _layout_json.loads(result.stdout)
    except json.JSONDecodeError:
        info = {'unparsed_stdout': result.stdout}
    # Do not retain environment/proxy information: only retrieval evidence.
    fields = ('http_code','url_effective','num_redirects','remote_ip','ssl_verify_result',
              'size_download','time_total','content_type','exitcode','errormsg')
    row = {'name':name, 'url':url, 'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'curl_exit':result.returncode, 'stderr':result.stderr.strip(),
           'request_method':'HEAD' if 'archive' in name else 'GET',
           'link_status':'inferred_path_probe' if name.startswith('inferred_') else 'recorded_source_or_diagnostic',
           'transport':{k:info[k] for k in fields if k in info}, 'tls_validation':'enabled; Windows Schannel'}
    if body.exists():
        row.update(bytes=body.stat().st_size, sha256=hashlib.sha256(body.read_bytes()).hexdigest(), body=str(body))
    return row

def main():
    OUT.mkdir(exist_ok=True)
    dns = []
    for host in ('pr.cs.cornell.edu','web3.cs.cornell.edu','www.cs.cornell.edu','cs.stanford.edu'):
        try:
            dns.append({'host':host,'addresses':sorted({v[4][0] for v in socket.getaddrinfo(host,443)})})
        except OSError as e:
            dns.append({'host':host,'error':str(e)})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        attempts = list(pool.map(request,URLS.items()))
    result = {'scope':'fresh source investigation; no benchmark rerun', 'dns_local':dns, 'attempts':attempts}
    (OUT/'diagnostics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'dns':dns,'attempts':[{k:r.get(k) for k in ('name','curl_exit','transport','bytes')} for r in attempts]},indent=2))

if __name__ == '__main__': main()
