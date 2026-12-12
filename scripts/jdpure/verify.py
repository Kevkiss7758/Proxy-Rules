"""Read-only verification of the published, pinned adapter. No upstream auto-sync."""
from pathlib import Path
import argparse, hashlib, json, subprocess, tempfile, urllib.request, yaml
from build import FILES, generate

ROOT = Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser();p.add_argument('--source-dir',type=Path);a=p.parse_args()
    lock=json.loads(Path(__file__).with_name('upstream.lock.json').read_text())
    with tempfile.TemporaryDirectory(prefix='jdpure-check-') as tmp:
        temp=Path(tmp);src=a.source_dir or temp/'upstream'
        if a.source_dir is None:
            for f in FILES:
                request=urllib.request.Request('https://raw.githubusercontent.com/'+lock['upstream_repository']+'/'+lock['upstream_sha']+'/'+f,headers={'User-Agent':'JDPure-Stash-Verification'})
                with urllib.request.urlopen(request,timeout=30) as response: data=response.read()
                dest=src/f;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        assert set(lock['source_sha256'])==set(FILES)
        for f in FILES:
            assert hashlib.sha256((src/f).read_bytes()).hexdigest()==lock['source_sha256'][f], 'source hash mismatch: '+f
        assert hashlib.sha256(Path(__file__).with_name('settings.js').read_bytes()).hexdigest()==lock['settings_sha256']
        generated,expected_lock=generate(src,lock['upstream_sha'],lock['adapter_version'],lock['published_date'])
        target=ROOT/'Stash/Override/JDPure.stoverride'
        assert target.read_text()==generated,'published file differs from exact reviewed rebuild'
        assert lock==expected_lock
        cfg=yaml.safe_load(target.read_text())
        assert set(cfg)=={'name','desc','author','homepage','category','date','version','arguments-version','arguments','rules','hosts','http','script-providers'}
        assert len(cfg['http']['script'])==3
        assert list(cfg['arguments'])==['top_keep_tejia','top_keep_new','keep_wallet']
        assert cfg['script-providers']['JDPure']['url'].endswith('/'+lock['upstream_sha']+'/JD/JDPure.v18.js')
        assert 'url' not in cfg['script-providers']['JDPure-Settings']
        assert all(r['name'] in cfg['script-providers'] for r in cfg['http']['script'])
        assert not any(x in target.read_text() for x in ['PROTOCOL,HTTPS','DEST-PORT,','extended-matching','surge:///','loon://'])
        # Each early block must be identifiable before any protocol sniffing or HTTP processing.
        for r in cfg['rules']:
            if r.endswith('pre-matching'): assert r.startswith(('DOMAIN,','DOMAIN-SUFFIX,','IP-CIDR,','IP-CIDR6,'))
        data=temp/'config.json';data.write_text(json.dumps(cfg,ensure_ascii=False))
        subprocess.run(['node',str(Path(__file__).with_name('test.cjs')),str(data),str(src/'JD/JDPure.v18.js')],check=True)
    print('PASS pinned-source hashes, exact rebuild, structure and scope checks')

if __name__=='__main__': main()
