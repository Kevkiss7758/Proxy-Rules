from pathlib import Path
import yaml,json,re,hashlib,os
p=Path(os.environ['TAOBAO_WORK_DIR']).resolve()
state=json.loads((p/'upstream-state.json').read_text())
version=state['adapter_version']
d=yaml.safe_load((p/f'deliverables/Taobao-Stash-v{version}.stoverride').read_text())
assert set(d)-{'name','desc','author','homepage','icon','version','date','category','arguments-version','arguments','rules','http','script-providers'}==set()
assert len(d['arguments'])==20
assert len(d['rules'])==21 and len(d['http']['mock'])==15
assert len(d['http']['header-rewrite'])==10 and len(d['http']['script'])==2
assert len(d['http']['mitm'])==8
assert all('HTTPS' not in x and 'DEST-PORT' not in x for x in d['rules'])
assert sum(x.endswith('REJECT-NO-DROP') for x in d['rules'])==12
assert all(x.count('(')==x.count(')') for x in d['rules'])
assert set(re.findall(r'PROTOCOL,([A-Z]+)',str(d['rules'])))=={'TLS','HTTP','QUIC'}
assert all(x['text']=='{}' and x['status-code']==200 for x in d['http']['mock'])
payload=d['script-providers']['Garry-Taobao-v'+version]['payload']
assert payload==(p/f'deliverables/Taobao-Stash-v{version}.js').read_text()
for fn,file in [('runMain','Taobao.js'),('runBadge','TaobaoBadge.js'),('runGlobal','TaobaoGlobal.js')]:
    needle='function '+fn+'($request, $response, $argument, $done) {\n'+(p/file).read_text()+'\n}\n'
    assert needle in payload,file
for row in d['http']['script']:
    refs=set(re.findall(r'\$\{args\.(\w+)\|json\}',row['argument']))
    assert refs==set(d['arguments'])
    assert row['require-body'] is True and row['binary-mode'] is False
    assert row['name'] in d['script-providers']
assert not any(x in d for x in ['dns','proxy-providers','proxies','proxy-groups','ipv6','tun'])
assert not any(x in d['http'] for x in ['ca','ca-passphrase'])
assert all('url' not in x and 'path' not in x for x in d['script-providers'].values())
# Compare every source rule with its intended native rewrite.
src=(p/'Taobao.plugin').read_text().split('[Rule]\n')[1].split('[Rewrite]')[0]
expected=[]
for line in src.splitlines():
    if not line.strip():continue
    x=line.replace('DEST-PORT,','DST-PORT,').replace('NOT,((PROTOCOL,HTTPS))','NOT,((OR,((PROTOCOL,TLS),(PROTOCOL,HTTP))))')
    if 'PROTOCOL,' in x and x.endswith('REJECT'):x=x[:-6]+'REJECT-NO-DROP'
    expected.append(x)
assert expected==d['rules']
(p/'config-test.json').write_text(json.dumps(d,ensure_ascii=False))
print('PASS YAML structure, full rule comparison, exact embedded source bodies, parameter references, native protocol fields, no private configuration')
