"""Download the official inputs. Copyright remains with COMAP."""
from pathlib import Path
import hashlib, json, urllib.request
ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/'
def main():
    dest=ROOT/'data/raw'; dest.mkdir(parents=True,exist_ok=True)
    (ROOT/'references').mkdir(exist_ok=True)
    manifest=[]
    for name in ['2026_MCM_Problem_C.pdf','2026_MCM_Problem_C_Data.csv']:
        data=urllib.request.urlopen(BASE+name,timeout=60).read()
        known=json.loads((ROOT/'input_manifest.json').read_text(encoding='utf-8'))
        expected=next(x['sha256'] for x in known['files'] if x['path']=='data/raw/'+name)
        if hashlib.sha256(data).hexdigest()!=expected:
            raise RuntimeError('Official input bytes changed; review the source manifest before proceeding: '+name)
        (dest/name).write_bytes(data)
        manifest.append(dict(file=name,url=BASE+name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)))
    (ROOT/'references/download_verification.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
if __name__=='__main__': main()
