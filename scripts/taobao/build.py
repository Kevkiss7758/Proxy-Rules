from pathlib import Path
import re,json,yaml,hashlib,os

BASE=Path(os.environ['TAOBAO_WORK_DIR']).resolve()
STATE=json.loads((BASE/'upstream-state.json').read_text())
VERSION=STATE['adapter_version']
DATE=STATE['published_date']
OUT=BASE/'deliverables'
OUT.mkdir(exist_ok=True)
SHA=STATE['upstream_sha']
source=(BASE/'Taobao.plugin').read_text()
sections={};section=None
for raw in source.splitlines():
    line=raw.strip()
    if not line or line.startswith('#'):continue
    if line.startswith('['):section=line[1:-1];sections[section]=[]
    else:sections[section].append(line)

args={}
for line in sections['Argument']:
    key,rest=line.split(' = ',1)
    title=re.search(r'tag=([^,]+)',rest).group(1)
    desc=re.search(r'desc=(.*)',rest).group(1)
    args[key]={'type':'switch','title':title,'description':desc,'default':True}
assert len(args)==19
args['debug_logging']={'type':'switch','title':'记录适配诊断日志','description':'只记录处理阶段与正文是否改变，不记录账号、请求参数或正文。排查时开启。','default':False}
argstr='{' + ','.join('"'+k+'":${args.'+k+'|json}' for k in args) + '}'

scriptrows=[]
for line in sections['Script']:
    m=re.match(r'http-(request|response) (\S+) script-path=(\S+), requires-body=true, (.*)',line)
    assert m,line
    phase,pattern,path,rest=m.groups()
    scriptrows.append({'phase':phase,'pattern':pattern,'file':path.rsplit('/',1)[1],'timeout':int(re.search(r'timeout=(\d+)',rest).group(1))})

assert [r['file'] for r in scriptrows]==['Taobao.js']*5+['TaobaoBadge.js','TaobaoGlobal.js','TaobaoGlobal.js'], '上游脚本顺序或数量变化，需要重新审核分派逻辑'
assert [r['phase'] for r in scriptrows]==['request']+['response']*7

shim=r'''// 淘宝去广告 Stash 适配候选 v1.0 / 2026-12-12
// 原作者：杏九 xingjiu29/Taobao；三个原始脚本完整嵌入独立函数作用域。
// 来源快照：SOURCE_SHA
// 适配：统一入口，捕获阶段结果后按 main -> global 顺序处理同一正文，最后仅调用一次 Stash $done。
(function () {
  const request = $request;
  const response = typeof $response === "undefined" ? undefined : $response;
  const rawArgument = typeof $argument === "undefined" ? "" : $argument;
  let argument = rawArgument;
  // Stash arguments are strings; pass a parsed object to the upstream's native object parser.
  if (typeof rawArgument === "string" && rawArgument.trim().startsWith("{")) {
    try { argument = JSON.parse(rawArgument); } catch (_) { argument = rawArgument; }
  }
  const debug = argument && typeof argument === "object"
    ? argument.debug_logging === true
    : /(?:^|&)debug_logging=true(?:&|$)/.test(String(argument));
  const url = request && request.url || "";
  const routes = ROUTES_JSON;
  const isResponse = !!response;
  let body = isResponse ? response.body : request.body;
  if (debug) {
    const kind = typeof body !== "string" ? typeof body : /^\s*\{/.test(body) ? "json" : /(?:^|\n)event:/.test(body) ? "sse" : "other";
    const home = /mtop\.taobao\.wireless\.home\./.test(url);
    const hide = argument && typeof argument === "object" ? String(argument.tab_hide_shangou) : /(?:^|&)tab_hide_shangou=([^&]*)/.exec(String(argument));
    console.log("[Taobao Stash v1.0] phase=" + (isResponse ? "response" : "request") + " home=" + home + " body_type=" + kind + " body_length=" + (typeof body === "string" ? body.length : 0) + " hide_shangou=" + (Array.isArray(hide) ? hide[1] : hide));
  }
  let changed = false;
  let requestResult = {};
  function stage(fn, label) {
    let called = false;
    let result = {};
    const finish = value => {
      if (called) return;
      called = true;
      result = value && typeof value === "object" ? value : {};
    };
    try {
      fn(request, isResponse ? Object.assign({}, response, {body:body}) : undefined, argument, finish);
    } catch (error) {
      // 部分上游脚本解析失败时会先 $done({}) 再抛错；本阶段保留输入。
      if (debug) console.log("[Taobao Stash v1.0] stage=" + label + " parse_or_runtime_error");
      result = {};
    }
    if (isResponse && typeof result.body === "string") {
      if (body !== result.body) changed = true;
      body = result.body;
    } else if (!isResponse) {
      requestResult = result;
    }
    if (debug) console.log("[Taobao Stash v1.0] stage=" + label + " completed=" + called);
  }
  if (!isResponse) {
    if (new RegExp(routes[0].pattern).test(url)) stage(runMain, "request-main");
    $done(requestResult);
    return;
  }
  if (routes.slice(1,5).some(row => new RegExp(row.pattern).test(url))) stage(runMain, "response-main");
  if (new RegExp(routes[5].pattern).test(url)) stage(runBadge, "response-badge");
  if (routes.slice(6).some(row => new RegExp(row.pattern).test(url))) stage(runGlobal, "response-global");
  if (debug) console.log("[Taobao Stash v1.0] body_changed=" + changed);
  $done(changed ? {body:body} : {});
})();
'''.replace('SOURCE_SHA',SHA).replace('ROUTES_JSON',json.dumps(scriptrows,ensure_ascii=False))
shim=shim.replace('v1.0','v'+VERSION).replace('2026-12-12',DATE)
# Function declarations are hoisted. Source bodies themselves remain byte-identical.
for name,file in [('runMain','Taobao.js'),('runBadge','TaobaoBadge.js'),('runGlobal','TaobaoGlobal.js')]:
    shim+='\nfunction '+name+'($request, $response, $argument, $done) {\n'+(BASE/file).read_text()+'\n}\n'
(OUT/f'Taobao-Stash-v{VERSION}.js').write_text(shim)

rules=[line.replace('DEST-PORT,','DST-PORT,').replace('NOT,((PROTOCOL,HTTPS))','NOT,((OR,((PROTOCOL,TLS),(PROTOCOL,HTTP))))') for line in sections['Rule']]
rules=[line[:-6]+'REJECT-NO-DROP' if 'PROTOCOL,' in line and line.endswith('REJECT') else line for line in rules]
rewrite=[];headers=[];mocks=[]
for line in sections['Rewrite']:
    pattern,action,*rest=line.split(' ')
    if action=='reject':rewrite.append(pattern+' - reject')
    elif action=='reject-dict':mocks.append({'match':pattern,'text':'{}','status-code':200,'headers':{'Content-Type':'application/json'}})
    elif action=='header-replace':headers.append(pattern+' request-replace '+' '.join(rest))
    elif action=='header-del':
        for key in rest:headers.append(pattern+' request-del '+key)
    else:raise ValueError(action)
mitm=[x.strip()+':443' for x in sections['Mitm'][0].split(' = ',1)[1].split(',')]
# Loon's all-gds wildcard is narrowed to the three explicit gateways in its rules.
mitm=[x for x in mitm if not x.startswith('*.gds.')]
mitm += [x+':443' for x in ['guide-acs.m.taobao.com.gds.alibabadns.com','trade-acs.m.taobao.com.gds.alibabadns.com','acs.m.taobao.com.gds.alibabadns.com']]

class Literal(str):pass
class Dumper(yaml.SafeDumper):pass
Dumper.add_representer(Literal,lambda d,v:d.represent_scalar('tag:yaml.org,2002:str',v,style='|'))
provider='Garry-Taobao-v'+VERSION
doc={
 'name':f'淘宝去广告｜Stash 原生适配 v{VERSION}（候选）',
 'desc':'故障修正候选。保留原作全部处理和19个隐藏开关；协议规则同时排除TLS与HTTP，避免将可处理的HTTP流量拒绝。参数以JSON传递，显式设置JSC及正文上限；实际隐藏效果待真机复测。请先停用其他淘宝覆写。需要Stash 5.1.0+及已信任的MitM证书。',
 'author':'杏九（原作）；Garry（Stash 适配）',
 'homepage':'https://github.com/xingjiu29/Taobao',
 'icon':'https://raw.githubusercontent.com/xingjiu29/Taobao/'+SHA+'/IMG_1502.png',
 'version':VERSION,'date':DATE,'category':'去广告',
 'arguments-version':1,'arguments':args,
 'rules':rules,
 'http':{
   'mitm':mitm,
   'force-http-engine':['*:80'],
   'url-rewrite':rewrite,'header-rewrite':headers,'mock':mocks,
   'script':[
      {'match':scriptrows[0]['pattern'],'name':provider,'type':'request','require-body':True,'binary-mode':False,'max-size':1048576,'engine':'jsc','timeout':5,'argument':argstr},
      {'match':'(?:'+'|'.join(dict.fromkeys(row['pattern'] for row in scriptrows[1:]))+')','name':provider,'type':'response','require-body':True,'binary-mode':False,'max-size':8388608,'engine':'jsc','timeout':30,'argument':argstr},
   ],
 },
 'script-providers':{provider:{'interval':86400,'payload':Literal(shim)}}
}
intro='# 淘宝去广告 Stash 原生适配候选 v1.0\n# 上游快照：'+SHA+'\n# 对应上游介绍的淘宝 V10.70.0；实际新版本及服务端差异须真机验证。\n# 原脚本完整内置；不从远程更新覆盖本适配入口。\n# 请勿同时启用其他淘宝去广告覆写；不包含个人证书、订阅和账户数据。\n'
intro=intro.replace('v1.0','v'+VERSION)
target=OUT/f'Taobao-Stash-v{VERSION}.stoverride'
target.write_text(intro+yaml.dump(doc,Dumper=Dumper,allow_unicode=True,sort_keys=False,width=100000))
manifest={name:hashlib.sha256((BASE/name).read_bytes()).hexdigest() for name in ['Taobao.sgmodule','Taobao.plugin','Taobao.js','TaobaoBadge.js','TaobaoGlobal.js']}
(OUT/'source-manifest.json').write_text(json.dumps({'upstream':SHA,'sha256':manifest,'route_count':len(scriptrows),'rules':len(rules),'mocks':len(mocks),'headers':len(headers)},indent=2)+'\n')
print(json.dumps({'file':str(target),'bytes':target.stat().st_size,'script_routes':len(scriptrows),'rules':len(rules),'mocks':len(mocks),'header_actions':len(headers),'switches':len(args)},ensure_ascii=False))
