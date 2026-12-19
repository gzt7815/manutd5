"""Fetch the open archive only. Validate each file before making it available to the edit."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import time
from urllib.parse import urlparse
import requests
from voice import ROOT, WORK

ARCHIVE=json.loads((ROOT/'media/archive.json').read_text(encoding='utf8'))
HEADERS={'User-Agent':'ManU5-archive/1.0 (https://github.com/gzt7815/manutd5)','Accept-Encoding':'identity'}
HOSTS={'cdn.freesound.org','upload.wikimedia.org','api.github.com'}
def valid(p,info):
    if not p.is_file() or p.stat().st_size!=info['bytes']:return False
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()==info['sha256']

def acquire(key,check=False):
    info=ARCHIVE[key];p=(WORK/key).resolve()
    assert WORK in p.parents
    parts=urlparse(info['url'])
    if parts.scheme!='https' or parts.hostname not in HOSTS:raise ValueError(key)
    if valid(p,info):return 'checked '+key
    if check:raise ValueError('Missing or changed: '+key)
    p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_name(p.name+'.download')
    headers=dict(HEADERS)
    if key=='general.sf2':headers['Accept']='application/vnd.github.raw+json'
    n=info['bytes']
    if temp.exists() and temp.stat().st_size>=n and not valid(temp,info):temp.write_bytes(b'')
    with requests.Session() as session:
        while not temp.exists() or temp.stat().st_size<n:
            a=temp.stat().st_size if temp.exists() else 0
            b=min(a+3*1024*1024-1,n-1)
            h=headers.copy()
            if a or n>3*1024*1024:h['Range']=f'bytes={a}-{b}'
            for retry in range(6):
                try:
                    with session.get(info['url'],headers=h,timeout=(12,80),stream=True) as r:
                        r.raise_for_status()
                        if r.status_code==206:
                            expected=f'bytes {a}-{b}/{n}'
                            if r.headers.get('Content-Range')!=expected:raise IOError(f'Wrong range for {key}')
                            piece=r.content
                            if len(piece)!=b-a+1:raise IOError(f'Truncated {key}')
                            with temp.open('ab') as dest:dest.write(piece)
                        elif r.status_code==200:
                            with temp.open('wb') as dest:
                                for data in r.iter_content(1024*64):dest.write(data)
                            if temp.stat().st_size!=n:raise IOError(f'Length changed for {key}')
                        else:raise IOError(f'Unexpected HTTP response {r.status_code}')
                    break
                except (requests.RequestException,IOError):
                    if retry==5:raise
                    time.sleep(min(35,2**retry*2))
                    if temp.exists() and temp.stat().st_size!=a:break
    if not valid(temp,info):raise ValueError(f'Different archive file for {key}. Check {info["page"]}')
    if p.exists() and not valid(p,info):
        raise FileExistsError(f'Existing file differs, kept both files at {p} and {temp}')
    temp.replace(p)
    return 'fetched '+key

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--jobs',default=2,type=int)
    args=parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for line in pool.map(lambda key:acquire(key,args.check),ARCHIVE):print(line,flush=True)
