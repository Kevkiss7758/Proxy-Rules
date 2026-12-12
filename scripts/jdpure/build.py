"""Rebuild the Stash adapter from a reviewed, immutable upstream snapshot."""
from pathlib import Path
import argparse, hashlib, json, re, yaml

class Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)

def represent_string(dumper, value):
    return dumper.represent_scalar('tag:yaml.org,2002:str', value, style='|' if '\n' in value else None)

Dumper.add_representer(str, represent_string)

FILES = ['JDPure.sgmodule', 'JDPure.plugin', 'JD/JDPure.v18.js']

def sections(text):
    result = {}; name = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith('#'): continue
        if line.startswith('[') and line.endswith(']'):
            name = line[1:-1]; result[name] = []
        else:
            if name is None: raise ValueError('unexpected preamble')
            result[name].append(line)
    return result

def generate(source, sha, version, date):
    if not re.fullmatch('[a-f0-9]{40}', sha): raise ValueError('use an immutable commit SHA')
    if not re.fullmatch(r'\d+\.[0-9]', version): raise ValueError('use a two-part version')
    sg = sections((source / FILES[0]).read_text())
    loon = sections((source / FILES[1]).read_text())
    rules = [x.replace(',extended-matching', '').replace('DEST-PORT,', 'DST-PORT,').replace('NOT,((PROTOCOL,HTTPS))', 'NOT,((OR,((PROTOCOL,TLS),(PROTOCOL,HTTP))))') for x in sg['Rule']]
    assert all('PROTOCOL,' not in x or 'pre-matching' not in x for x in rules)
    assert len(rules) == 38, 'upstream rule structure changed: review required'
    args = {}
    expected = {'top_keep_tejia': True, 'top_keep_new': False, 'keep_wallet': False}
    for line in loon['Argument']:
        k, rest = line.split(' = ', 1)
        assert k in expected
        title = re.search(r'tag=([^,]+)', rest).group(1)
        default = rest.split(',')[1] == 'true'
        assert default == expected[k]
        args[k] = {'type': 'switch', 'title': title, 'description': '京东内设置页保存的值优先；恢复默认后跟随本参数。', 'default': default}
    assert list(args) == list(expected)
    argument = '{' + ','.join('"'+k+'":${args.'+k+'|json}' for k in args) + '}'
    mocks = []
    for row in sg['Map Local']:
        pattern, rest = row.split(' ', 1)
        attrs = dict(re.findall(r'(data-type|data|status-code|header)=("(?:\\.|[^"\\])*"|\S+)', rest))
        def val(k):
            s = attrs[k]
            return json.loads(s) if s.startswith('"') else s
        ctype = val('header').split(':', 1)[1]
        mocks.append({'match': pattern, 'status-code': int(val('status-code')), 'headers': {'Content-Type': ctype}, 'base64' if val('data-type') == 'base64' else 'text': val('data')})
    assert len(mocks) == 13
    headers = []
    for row in sg['Header Rewrite']:
        pattern, action, key = row.split(' ')
        assert action == 'header-del'
        headers.append(pattern+' request-del '+key)
    assert len(headers) == 6
    trigger = []
    for row in sg['Script']:
        tag, rest = row.split(' = ', 1)
        phase = re.search(r'type=http-(request|response)', rest).group(1)
        pattern = re.search(r'pattern=(.*?),requires-body=', rest).group(1)
        path = re.search(r'script-path=([^,]+)', rest).group(1)
        assert path.endswith('/main/JD/JDPure.v18.js')
        trigger.append({'match': pattern, 'name': 'JDPure-Settings' if phase == 'request' else 'JDPure', 'type': phase, 'require-body': True, 'binary-mode': False, 'max-size': int(re.search(r'max-size=(\d+)', rest).group(1)), 'timeout': int(re.search(r'timeout=(\d+)', rest).group(1)), 'engine': 'jsc', 'argument': argument})
    assert [x['type'] for x in trigger] == ['response', 'request', 'response']
    mitm = [h.strip() for h in sg['MITM'][0].split('%APPEND% ', 1)[1].split(',')]
    assert len(mitm) == 25 and mitm == [h.strip() for h in loon['Mitm'][0].split(' = ',1)[1].split(',')]
    assert sg['Host'] == ['*.jddebug.com = 0.0.0.0']
    cfg = {
        'name': '京东去广告 · Stash 适配 v'+version,
        'desc': '京东 / 京东外卖；原作 v19。保留京东内设置页，兼容 Stash 参数。先停用其他京东覆写。结构及模拟检查通过，真机待验证。',
        'author': 'Hey-sayiwanna（原作）；ChatGPT（Stash 适配与独立设置页）',
        'homepage': 'https://github.com/Kevkiss7758/Proxy-Rules/blob/main/Stash/Override/JDPure.md',
        'category': '去广告', 'date': date, 'version': version,
        'arguments-version': 1, 'arguments': args,
        'rules': rules,
        'hosts': {'*.jddebug.com': '0.0.0.0'},
        'http': {'mitm': mitm, 'force-http-engine': [h+':80' for h in mitm], 'header-rewrite': headers, 'mock': mocks, 'script': trigger},
        'script-providers': {
            'JDPure': {'url': 'https://raw.githubusercontent.com/Hey-sayiwanna/Surge-Modules/'+sha+'/JD/JDPure.v18.js', 'interval': 604800},
            'JDPure-Settings': {'payload': Path(__file__).with_name('settings.js').read_text()}
        }
    }
    text = '# 京东 Stash 原生适配 v'+version+' / '+date+'\n# 固定上游快照：'+sha+'\n# 仅引用作者原脚本，不在此仓库复制发布其脚本；更新需人工审核。\n# 核心网关非 TLS/HTTP 限制仅 api.m.jd.com、beta-api.m.jd.com；不扩大到 api-ai 或整个 jd.com。\n# 安装与真机验证说明见同目录 JDPure.md。\n\n'+yaml.dump(cfg, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=120)
    lock = {'adapter_version': version, 'published_date': date, 'upstream_repository': 'Hey-sayiwanna/Surge-Modules', 'upstream_sha': sha, 'source_sha256': {f: hashlib.sha256((source/f).read_bytes()).hexdigest() for f in FILES}, 'settings_sha256': hashlib.sha256(Path(__file__).with_name('settings.js').read_bytes()).hexdigest()}
    return text, lock

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--source-dir', type=Path, required=True);p.add_argument('--upstream-sha', required=True);p.add_argument('--version', required=True);p.add_argument('--date', required=True);p.add_argument('--output-dir', type=Path, required=True)
    a=p.parse_args();text,lock=generate(a.source_dir,a.upstream_sha,a.version,a.date)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    (a.output_dir/'JDPure.stoverride').write_text(text)
    (a.output_dir/'upstream.lock.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
