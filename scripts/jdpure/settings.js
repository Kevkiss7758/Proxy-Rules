// JDPure Stash settings adapter v1.3 / 2026-12-12
// Original interface and setting keys: Hey-sayiwanna. Independent Stash implementation.
// Local responses only; no network requests, account data or console logging.
(function () {
  const key = 'JDPure_settings';
  const fields = [
    ['top_keep_tejia', '首页顶栏保留「特价」', 1],
    ['top_keep_new', '首页顶栏保留「新品」', 0],
    ['keep_wallet', '「我的」页保留钱包', 0]
  ];
  const reply = (status, type, body) => $done({response: {status, headers: {
    'Content-Type': type + '; charset=utf-8', 'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff'
  }, body}});
  function pairs(text) {
    const out = {};
    for (const pair of String(text || '').split('&')) {
      const i = pair.indexOf('=');
      if (i < 0) continue;
      try { out[decodeURIComponent(pair.slice(0, i))] = decodeURIComponent(pair.slice(i + 1)); } catch (_) {}
    }
    return out;
  }
  function flag(v) {
    if ([true, 1, '1', 'true'].includes(v)) return 1;
    if ([false, 0, '0', 'false'].includes(v)) return 0;
    return undefined;
  }
  try {
    const url = $request.url;
    const path = url.split('?')[0];
    if (!/^https?:\/\/pro\.m\.jd\.com\/jdpure\//.test(url)) return $done({});
    const defaults = Object.fromEntries(fields.map(f => [f[0], f[2]]));
    let arg = {};
    try { arg = JSON.parse(typeof $argument === 'string' ? $argument : '{}'); } catch (_) {}
    for (const [k] of fields) { const v = flag(arg[k]); if (v !== undefined) defaults[k] = v; }
    let saved = null;
    try { saved = JSON.parse($persistentStore.read(key) || 'null'); } catch (_) {}
    const cur = {...defaults};
    if (saved && typeof saved === 'object') for (const [k] of fields) {
      const v = flag(saved[k]); if (v !== undefined) cur[k] = v;
    }
    if (path.endsWith('/save')) {
      let input = {};
      try { input = JSON.parse($request.body || '{}'); } catch (_) {}
      input = Object.assign({}, input, pairs(url.split('?')[1]));
      const clean = {};
      for (const [k] of fields) { const v = flag(input[k]); if (v !== undefined) clean[k] = v; }
      if (Object.keys(clean).length !== fields.length) return reply(400, 'application/json', '{"ok":false}');
      const text = JSON.stringify(clean);
      const ok = $persistentStore.write(text, key) === true && $persistentStore.read(key) === text;
      return reply(ok ? 200 : 400, 'application/json', JSON.stringify({ok, cur: clean}));
    }
    if (path.endsWith('/reset')) {
      // Stash documents string values; empty string makes the original core use its argument defaults.
      const ok = $persistentStore.write('', key) === true && !$persistentStore.read(key);
      return reply(ok ? 200 : 400, 'application/json', JSON.stringify({ok, cur: defaults}));
    }
    if (!/\/(?:settings)?$/.test(path)) return reply(404, 'application/json', '{"ok":false}');
    const data = JSON.stringify({fields, cur, saved: !!saved}).replace(/</g, '\\u003c');
    const html = `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>京东去广告设置</title>
<style>:root{color-scheme:light dark}body{font:17px -apple-system,sans-serif;max-width:600px;margin:24px auto;padding:0 18px}h1{font-size:24px}label{display:flex;justify-content:space-between;align-items:center;padding:20px 0;border-bottom:1px solid #8885}input{width:24px;height:24px}button{font:inherit;padding:12px 18px;border:0;border-radius:10px;margin:20px 8px 0 0}#save{background:#d70018;color:white}p{font-size:14px;line-height:1.6}</style>
<h1>京东去广告设置</h1><p id="status"></p><form id="form"></form><button id="save">保存设置</button><button id="reset">恢复默认</button><p id="result" role="status"></p>
<script>const D=${data};const form=document.getElementById('form');const status=document.getElementById('status');const result=document.getElementById('result');status.textContent=D.saved?'当前使用此页面保存的设置':'当前使用 Stash 覆写参数';D.fields.forEach(function(f){const label=document.createElement('label');label.textContent=f[1];const input=document.createElement('input');input.type='checkbox';input.name=f[0];input.checked=!!D.cur[f[0]];label.append(input);form.append(label)});async function action(reset){const values={};D.fields.forEach(function(f){values[f[0]]=form.elements[f[0]].checked?1:0});const qs=D.fields.map(function(f){return f[0]+'='+values[f[0]]}).join('&');try{const response=await fetch('/jdpure/'+(reset?'reset':'save')+'?_t='+Date.now()+(reset?'':'&'+qs),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(values),cache:'no-store'});const data=await response.json();if(!response.ok||!data.ok)throw Error();if(reset){location.replace('/jdpure/settings?_t='+Date.now());return}status.textContent='当前使用此页面保存的设置';result.textContent='已保存，请彻底退出并重新打开京东查看效果。'}catch(e){result.textContent='保存失败，请确认 Stash 已连接且本覆写与 MitM 已启用。'}}document.getElementById('save').onclick=function(){action(false)};document.getElementById('reset').onclick=function(){if(confirm('恢复为 Stash 覆写参数中的设置？'))action(true)};</script></html>`;
    return reply(200, 'text/html', html);
  } catch (_) { return reply(500, 'application/json', '{"ok":false}'); }
})();
