"""Fetch a pinned upstream snapshot, rebuild, test, then stage only Taobao updates."""
from pathlib import Path
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = HERE / 'upstream.lock.json'
TARGET = ROOT / 'Stash/Override/Taobao.stoverride'
GUIDE = ROOT / 'Stash/Override/Taobao.md'
FILES = ('Taobao.sgmodule', 'Taobao.plugin', 'Taobao.js', 'TaobaoBadge.js', 'TaobaoGlobal.js')

def read_url(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Garry-Taobao-Upstream-Check', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError('Upstream file exceeds the expected 1 MiB limit; review manually')
    data.decode('utf-8')
    return data

def next_version(version):
    if not re.fullmatch(r'\d+\.\d', version):
        raise ValueError('Adapter version must use two parts, e.g. 1.9')
    a, b = map(int, version.split('.'))
    return f'{a + (b == 9)}.{(b + 1) % 10}'

def output(changed):
    value = 'true' if changed else 'false'
    print('changed=' + value)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write('changed=' + value + '\n')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-current', action='store_true')
    args = parser.parse_args()
    old = json.loads(LOCK.read_text())
    assert old['upstream_repository'] == 'xingjiu29/Taobao'
    assert old['upstream_branch'] == 'main'
    if args.verify_current:
        sha = old['upstream_sha']
    else:
        ref = json.loads(read_url('https://api.github.com/repos/xingjiu29/Taobao/commits/main'))
        sha = ref['sha']
    assert re.fullmatch(r'[0-9a-f]{40}', sha)
    with tempfile.TemporaryDirectory(prefix='taobao-build-') as directory:
        work = Path(directory)
        hashes = {}
        for name in FILES:
            content = read_url(f'https://raw.githubusercontent.com/xingjiu29/Taobao/{sha}/{name}')
            (work / name).write_bytes(content)
            hashes[name] = hashlib.sha256(content).hexdigest()
        changed = hashes != old['source_sha256']
        if args.verify_current and changed:
            raise ValueError('Pinned source bytes do not match the committed lockfile')
        state = dict(old)
        if changed:
            state.update(upstream_sha=sha, source_sha256=hashes,
                         adapter_version=next_version(old['adapter_version']),
                         published_date=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat())
        # A logo-only upstream change does not rebuild a new adapter version.
        if not changed and not args.verify_current:
            # Re-fetch the accepted snapshot so provenance in a no-change rebuild remains exact.
            sha = old['upstream_sha']
            for name in FILES:
                content = read_url(f'https://raw.githubusercontent.com/xingjiu29/Taobao/{sha}/{name}')
                assert hashlib.sha256(content).hexdigest() == old['source_sha256'][name]
                (work / name).write_bytes(content)
        (work / 'upstream-state.json').write_text(json.dumps(state))
        env = dict(os.environ, TAOBAO_WORK_DIR=str(work))
        subprocess.run([sys.executable, str(HERE / 'build.py')], env=env, check=True)
        subprocess.run([sys.executable, str(HERE / 'check.py')], env=env, check=True)
        subprocess.run(['node', str(HERE / 'test.cjs')], env=env, check=True)
        generated = work / 'deliverables' / f"Taobao-Stash-v{state['adapter_version']}.stoverride"
        if args.verify_current or not changed:
            assert generated.read_bytes() == TARGET.read_bytes(), 'Rebuilt adapter differs from committed output'
            output(False)
            return
        guide = GUIDE.read_text()
        guide = guide.replace('v' + old['adapter_version'], 'v' + state['adapter_version'], 1)
        guide = guide.replace('更新日期：' + old['published_date'], '更新日期：' + state['published_date'], 1)
        guide = guide.replace(old['upstream_sha'], state['upstream_sha'])
        guide += f"\n自动同步候选 v{state['adapter_version']} / {state['published_date']}：上游快照 {state['upstream_sha']}；结构与脚本模拟测试通过，真机效果待验证，须审核合并后才更新固定链接。\n"
        # Publish no files until the complete candidate has passed all checks.
        shutil.copyfile(generated, TARGET)
        GUIDE.write_text(guide)
        LOCK.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
        output(True)

if __name__ == '__main__':
    main()
