"""Publish the reviewed model archive to the existing private repository only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = 'Son13012995/KLTN'
TAG = 'thesis-artifacts-2026-11-15'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    credential = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
        text=True, capture_output=True, check=True, env={**os.environ, 'GIT_TERMINAL_PROMPT':'0', 'GCM_INTERACTIVE':'Never'})
    fields = dict(line.split('=',1) for line in credential.stdout.splitlines() if '=' in line)
    token = fields.get('password')
    if not token:
        raise RuntimeError('GitHub credential unavailable')

    def call(url, method='GET', body=None, binary=False):
        if urllib.parse.urlparse(url).hostname not in {'api.github.com', 'uploads.github.com'}:
            raise ValueError('Unexpected authenticated host')
        headers = {'User-Agent':'KLTN-delivery', 'Authorization':'Bearer '+token,
                   'Accept':'application/vnd.github+json', 'Content-Type':'application/octet-stream' if binary else 'application/json'}
        data = body if binary else (json.dumps(body).encode() if body is not None else None)
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method=method), timeout=300) as response:
            return json.load(response)

    api = 'https://api.github.com/repos/'+REPO
    repo = call(api)
    if not repo['private']:
        raise ValueError('Expected private repository; refusing to change distribution scope')
    spec = json.loads((ROOT/'docs/LOCAL_ARTIFACT_BUNDLE.json').read_text(encoding='utf-8'))
    archive = Path(spec['path'])
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != spec['sha256']:
        raise ValueError('Archive hash mismatch')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    remote_head=call(api+'/branches/thesis-delivery-2026-11-13')['commit']['sha']
    if head != remote_head:
        raise ValueError('Push the reviewed delivery commit before publishing its model release')
    try:
        release = call(api+'/releases/tags/'+TAG)
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
        if not args.publish:
            print('Private repository verified; release does not exist yet.'); return
        release = call(api+'/releases', 'POST', dict(tag_name=TAG,
            target_commitish=head,
            name='KLTN — 140 model artifacts, verified SHA-256', draft=True,
            body='Pinned model artifacts for the thesis demo. 140 joblib files (104 original + 36 exported query models) plus ARTIFACT_MANIFEST.csv. '
                 'SHA-256: '+spec['sha256']+'. Sources: Leeds kitchen dataset (DOI 10.5518/86, CC BY 4.0) '
                 'and existing project experiments. No raw videos or credentials. Install using '
                 'tools/install_delivery_artifacts.py in the thesis-delivery-2026-11-13 branch. '
                 'Access follows the private repository permissions.'))
    if not args.publish:
        print(json.dumps({'url':release['html_url'], 'draft':release['draft']})); return
    assets = release['assets']
    matching = [item for item in assets if item['name']==archive.name]
    if matching:
        asset=matching[0]
        if asset['size'] != len(data) or asset.get('digest') != 'sha256:'+spec['sha256']:
            raise ValueError('Existing asset does not match expected size/digest; no overwrite performed')
    else:
        print('Uploading verified archive to private release...', flush=True)
        asset=call(release['upload_url'].split('{')[0]+'?name='+urllib.parse.quote(archive.name),
                   'POST', data, binary=True)
    if asset['size'] != len(data) or asset.get('digest') != 'sha256:'+spec['sha256']:
        raise ValueError('Uploaded digest verification failed; release left in draft')
    if release['draft']:
        release=call(api+'/releases/'+str(release['id']), 'PATCH', {'draft':False})
    record=dict(repository=REPO, private=True, tag=TAG, url=release['html_url'],
                asset_id=asset['id'], asset_api_url=asset['url'], download_url=asset['browser_download_url'],
                bytes=asset['size'], sha256=spec['sha256'], server_digest=asset.get('digest'),
                status='published_private', reviewer_access='Requires existing repository read access; specific reviewer not tested')
    (ROOT/'docs/ARTIFACT_DISTRIBUTION.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(record,ensure_ascii=False))


if __name__=='__main__':
    main()
