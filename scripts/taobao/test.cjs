const fs=require('fs'),vm=require('vm'),assert=require('assert');
const path=require('path');process.chdir(process.env.TAOBAO_WORK_DIR || __dirname);
const cfg=JSON.parse(fs.readFileSync('config-test.json','utf8'));
const code=Object.values(cfg['script-providers'])[0].payload;
new vm.Script(code);
const routes=JSON.parse(code.match(/const routes = (.*);/)[1]);
const gateway='https://guide-acs.m.taobao.com/gw/';
function run(url,body,phase='response',args={}){
  let calls=[],logs=[];
  const sandbox={$request:{url,method:'POST',headers:{'x-region-channel':'CN'},body:phase==='request'?body:''},$argument:Object.entries({...Object.fromEntries(Object.entries(cfg.arguments).map(([k,v])=>[k,v.default])),...args}).map(([k,v])=>k+'='+v).join('&'),$done:v=>calls.push(v),console:{log:x=>logs.push(x)}};
  if(phase==='response')sandbox.$response={status:200,headers:{'Content-Type':'application/json'},body:typeof body==='string'?body:JSON.stringify(body)};
  vm.runInNewContext(code,sandbox,{timeout:1000});
  assert.equal(calls.length,1,'one final $done per request');
  return {out:JSON.parse(JSON.stringify(calls[0])),logs,inputBody:phase==='response'?sandbox.$response.body:body};
}
const parsed=r=>JSON.parse(r.out.body===undefined?r.inputBody:r.out.body);
let count=0;function test(name,f){f();count++;console.log('PASS '+name)}
const home='mtop.taobao.wireless.home.newface.awesome.get/1.0/';
const mine='mtop.taobao.reborn.mclaren/1.0/';
const badge='mtop.guge.guangguang.redpoint/1.0/';
function homeData(){return {data:{containers:{recommend:{base:{sections:[{sectionBizCode:'ad_banner'},{sectionBizCode:'icon_and_miniapp'},{sectionBizCode:'categorytab',content:{tabs:{'0':{tabId:'recommend',text:'推荐'},'1':{tabId:'eleme',text:'闪购'}}}},{sectionBizCode:'product',name:'保留商品'}]}}}}}}
test('all native URL patterns compile',()=>{for(const x of cfg.http.mock)new RegExp(x.match);for(const x of cfg.http.script)new RegExp(x.match);for(const x of cfg.http['header-rewrite'])new RegExp(x.split(' ')[0]);});
test('original route coverage including alternate gateways',()=>{for(const host of ['acs.m.taobao.com','guide-acs.m.taobao.com','trade-acs.m.taobao.com','guide-acs.m.taobao.com.gds.alibabadns.com'])for(const api of [home,mine,'mtop.trade.query.bag/1.0/','mtop.taobao.detail.data.get/1.0/','mtop.taobao.newbuy.data.build/1.0/','mtop.taobao.alimp.bentley.msg.deliver/1.0/'])assert(new RegExp(cfg.http.script[1].match).test('https://'+host+'/gw/'+api),host+api);});
test('home cleanup retains product',()=>{const r=parsed(run(gateway+home,homeData()));const s=r.data.containers.recommend.base.sections;assert.equal(s.length,2);assert.equal(s[1].name,'保留商品');assert.equal(Object.keys(s[0].content.tabs).length,1)});
test('hidden switches false restore icon and channel',()=>{const s=parsed(run(gateway+home,homeData(),'response',{hide_home_icon_bar:false,tab_hide_shangou:false})).data.containers.recommend.base.sections;assert(s.some(x=>x.sectionBizCode==='icon_and_miniapp'));assert.equal(Object.keys(s.find(x=>x.sectionBizCode==='categorytab').content.tabs).length,2)});
test('mine coupon on removes, off retains',()=>{const d={data:{hierarchyData:{couponCard:{title:'领券中心'},orderModule:{title:'我的订单'}}}};assert(!parsed(run(gateway+mine,d)).data.hierarchyData.couponCard);assert(parsed(run(gateway+mine,d,'response',{mine_hide_coupon_card:false})).data.hierarchyData.couponCard);assert(parsed(run(gateway+mine,d)).data.hierarchyData.orderModule)});
test('cart removes marketing and keeps item/checkout',()=>{const d={data:{global:{controlParas:{recomm:{num:8},itemRecommendUrl:'ad'}},data:{item_1:{price:100},submit:{text:'结算'},couponBanner:{text:'券待领取'}}}};const r=parsed(run(gateway+'mtop.trade.query.bag/1.0/',d));assert.equal(r.data.global.controlParas.recomm.num,0);assert(r.data.data.item_1);assert(r.data.data.submit);assert(!r.data.data.couponBanner)});
test('detail strips floating overlay while keeping product',()=>{const d={data:{global:{data:{detail3FloatView:{},title:'商品'}}}};const r=parsed(run(gateway+'mtop.taobao.detail.data.get/1.0/',d));assert(!r.data.global.data.detail3FloatView);assert.equal(r.data.global.data.title,'商品')});
test('checkout keeps item/address/payment and removes upsell',()=>{const d={data:{data:{item_1:{price:123},address:{id:1},payment:{amount:123},conditionsalecard:{type:'tie_sale'}},hierarchy:{structure:{root:['item_1','conditionsalecard','address','payment']}}}};const r=parsed(run(gateway+'mtop.taobao.newbuy.data.build/1.0/',d));assert(r.data.data.item_1&&r.data.data.address&&r.data.data.payment);assert(!r.data.data.conditionsalecard);assert(!r.data.hierarchy.structure.root.includes('conditionsalecard'))});
test('message removes AI assistant only',()=>{const d={data:{model:[{name:'AI购物助手'},{name:'卖家客服'}]}};const r=parsed(run(gateway+'mtop.taobao.alimp.bentley.msg.deliver/1.0/',d));assert.equal(r.data.model.length,1);assert.equal(r.data.model[0].name,'卖家客服')});
test('nonhome request synthetic response',()=>{const r=run(gateway+'mtop.relationrecommend.newfacerecommend.recommend/1.0/',encodeURIComponent('recommend_orderlist_1'),'request');assert.equal(r.out.response.status,200);assert.equal(JSON.parse(r.out.response.body).data.containers.recommend_orderlist_1.base.sections.length,0)});
test('home request passes through',()=>assert.deepEqual(run(gateway+'mtop.relationrecommend.newfacerecommend.recommend/1.0/','recommend_home','request').out,{}));
test('video badge runs correct stage',()=>{const r=parsed(run(gateway+badge,{data:{bottomTabType:'video',displayVideoIcon:'true',picUrl:'ad'}}));assert.equal(r.data.displayVideoIcon,'false');assert(!r.data.picUrl)});
test('home main and global cleanup both execute',()=>{const d=homeData();d.data.extra=[{title:'神店榜'},{title:'保留'}];const r=parsed(run(gateway+home,d));assert.equal(r.data.extra.length,1);assert.equal(r.data.containers.recommend.base.sections.length,2)});
test('base64 global cleanup retains encoding',()=>{const d=Buffer.from(JSON.stringify({data:{extra:[{title:'神店榜'},{title:'保留'}]}})).toString('base64');const r=run(gateway+home,d);assert.equal(JSON.parse(Buffer.from(r.out.body,'base64').toString()).data.extra.length,1)});
test('SSE cleanup and byte-length trailer',()=>{const d='id: 1\nevent: message\ndata: '+JSON.stringify(homeData())+'\n\nevent: trailer\ndata: {"x-bin-length":"0"}\n\n';const r=run(gateway+home,d).out.body;assert(r.includes('event: trailer'));assert(!r.includes('ad_banner'));const split=r.indexOf('event: trailer');const len=JSON.parse(r.slice(split).split('\n')[1].slice(5))['x-bin-length'];assert.equal(Number(len),Buffer.byteLength(r.slice(0,split)))});
test('flashbuy retains normal shop and removes popup',()=>{const d={data:{data:{frontend_float_template:{text:'红包'},shop_list:{fields:{list:[{name:'正常店铺'}]}}}}};const r=parsed(run('https://waimai-guide.ele.me/gw/mtop.alsc.eleme.miniapp.homepagev1/1.0/',d));assert(!r.data.data.frontend_float_template);assert(r.data.data.shop_list)});
test('malformed and unrelated responses pass through',()=>{for(const u of [gateway+home,gateway+badge,'https://unrelated.example/'])assert.deepEqual(run(u,'not-json').out,{})});
test('each request stage output matches unmodified original',()=>{const url=gateway+'mtop.relationrecommend.newfacerecommend.recommend/1.0/';const body='recommend_orderdetail_1';let reference;vm.runInNewContext(fs.readFileSync('Taobao.js','utf8'),{$request:{url,body},$done:x=>{reference=x}});assert.deepEqual(run(url,body,'request').out,JSON.parse(JSON.stringify(reference)))});
console.log(JSON.stringify({result:'PASS',tests:count,native_stash_runtime:false,real_taobao_network:false}));
