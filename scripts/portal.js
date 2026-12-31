'use strict';
const $=id=>document.getElementById(id),esc=x=>String(x??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const fx=(window.SPBZ_OVERLAY||[]).map(r=>({...r,type:'效果',level:'guide',state:'本机模板'})),all=[...data,...fx];
const by=Object.fromEntries(all.map(x=>[x.key,x])),picked=new Set(),active=new Set(),unique=a=>[...new Set(a)];
const hot='L01 L04 V02 L05 O16 V01 S028 S001 S029 O22 V04 V07 P13 P15 P42 L02 S020 P49'.split(' ');
const tabs={'场景选用':hot.map(k=>by[k]),'全部项目':data.filter(a=>a.type==='项目'),'制作技能':data.filter(a=>a.type==='制作技能'),'Overlay 动效':data.filter(a=>a.type==='动效组'),'配音与声音':data.filter(a=>a.audio).sort((a,b)=>+b.key.startsWith('V')-+a.key.startsWith('V')),'本机工具':data.filter(a=>a.type==='本机工具'),'开发维护':data.filter(a=>a.type==='开发维护')};
const voices=['V02','V09','V10','V01','V11','V12'];
const families=unique(mixes.map(v=>v.group));
tabs['配音与声音'].sort((a,b)=>(voices.includes(a.key)?voices.indexOf(a.key):20)-(voices.includes(b.key)?voices.indexOf(b.key):20));
let tab='场景选用',family=families[0],fpage='',limit=24;
const cat=()=>$( 'category').value,query=()=>$('q').value.trim().toLowerCase(),ready=()=>$('ready').value;
const groupOf=r=>r.group.replace(/^\d+_/,'');
for(const a of all)a.lookup=[a.key,a.zh,a.name,a.use,a.tags,a.repo,a.template,a.group,a.input,a.output,a.how,a.audio?'声音 配音 音频':''].join(' ').toLowerCase();
$('headline').textContent=tabs['全部项目'].length+' 个项目　·　'+tabs['制作技能'].length+' 项制作技能　·　'+(fx.length?fx.length+' 款本机动效':tabs['Overlay 动效'].length+' 组动效')+'　·　'+tabs['配音与声音'].length+' 项配音与声音';
function go(n,keep=false){
 tab=n;limit=24;fpage='';if(!keep)$('q').value='';$('ready').value='';
 $('nav').innerHTML=Object.entries(tabs).map(([k,arr])=>'<button data-tab="'+k+'" aria-pressed="'+(k===tab)+'">'+k+(k==='场景选用'?'':'<em>'+(k==='Overlay 动效'&&fx.length?fx.length:arr.length)+'</em>')+'</button>').join('');
 const opts=tab==='Overlay 动效'&&fx.length?tabs[tab].map(a=>[a.key,a.zh]):unique((tab==='场景选用'?all.filter(a=>a.type!=='开发维护'):tabs[tab]).map(groupOf)).sort((a,b)=>a.localeCompare(b,'zh')).map(k=>[k,k]);
 $('category').innerHTML='<option value="">'+(tab==='Overlay 动效'&&fx.length?'全部动效分组':'全部分类')+'</option>'+opts.map(([k,v])=>'<option value="'+esc(k)+'">'+esc(v)+'</option>').join('');
 if(tab==='配音与声音')family=tab;
 if(tab==='场景选用'&&family==='配音与声音')family=families[0];
 $('cases').hidden=!['场景选用','配音与声音'].includes(tab);
 kits();paint()
}
function kits(){
 $('families').innerHTML=tab==='配音与声音'?'<strong>快速选用声音方案</strong>':'<strong>按场景选用</strong>'+families.map(g=>'<button data-family="'+g+'" aria-pressed="'+(family===g)+'">'+g+'</button>').join('');
 $('kits').innerHTML=mixes.filter(m=>m.group===family).map(m=>'<button data-mix="'+m.name+'" title="'+esc(m.how)+'" aria-pressed="'+active.has(m.name)+'"><b>'+(active.has(m.name)?'✓':'＋')+'</b>'+m.name+'</button>').join('');
 $('help').textContent=[...active].map(n=>mixes.find(m=>m.name===n)).filter(m=>m.group===family).at(-1)?.how||'点一下加入整组，再点一次移除。也可以在下方逐项增减。'
}
const link=(url,label)=>'<a href="'+esc(url)+'" rel="noreferrer noopener" target="_blank">'+label+'</a>';
function card(a){
 const k=a.key,on=picked.has(k),group=a.type==='动效组',f=a.type==='效果',test=a.level==='tested';
 const run=a.runtime&&a.runtime.startsWith('运行环境/便携工具/')?link(encodeURI(a.runtime.slice(0,a.runtime.lastIndexOf('/')+1)),'便携版目录'):'';
 const local=a.file?link(encodeURI(a.file).replaceAll('#','%23'),a.type==='项目'?'源码':'技能原文'):'';
 const near=a.url?link(a.url,'上游 ↗'):'';
 const more=group&&fx.length?'<button class="quiet" data-parent="'+k+'">查看 '+fx.filter(x=>x.parent===k).length+' 款效果 →</button>':(f?'<button class="quiet" data-parent="'+a.parent+'">同组效果 →</button>':'');
 const sample=fx.length&&a.key==='L04'?link('本机配置/Overlay助手/调用指南.md','示例与指南'):'';
 const demo=a.demo&&fx.length?'<button class="quiet" data-audio="'+k+'">试听样音 ▶</button>':'';
 const detail=[['用法',a.how],['限制',a.avoid],['运行',a.detail],['调用',a.command],['执行位置',a.runtime],['参数',a.params],['来源',a.origin],['许可',a.license],['位置',a.file]].filter(([n,v])=>v&&v!==a.use&&!(n==='入口'&&v===a.how)).map(([n,v])=>'<div><b>'+n+'　</b>'+esc(v)+'</div>').join('');
 return '<article class="'+(on?'on':'')+'" id="item'+k+'"><div class="row"><span><code>'+k+'</code>'+esc(groupOf(a))+'</span><span class="state '+(test?'ok':a.level==='guide'?'info':'')+'">'+esc(a.state)+'</span></div><h2>'+esc(a.zh)+'</h2><div class="en">'+esc((a.type==='制作技能'||a.type==='开发维护'?a.project+' · ':'')+a.name)+'</div><p>'+esc(a.use)+'</p><dl><dt>输入</dt><dd>'+esc(a.input)+'</dd><dt>输出</dt><dd>'+esc(a.output)+'</dd></dl><details><summary>用法、限制与来源</summary>'+detail+'</details><div class="actions"><div>'+more+demo+sample+run+local+near+'</div><button class="pick" data-pick="'+k+'">'+(on?'已选 ✓':'＋ 备选')+'</button></div></article>'
}
function paint(){
 if(sound){sound.pause();sound=null;playing=null}
 const words=query().split(/[\s，,、]+/).filter(Boolean),g=cat(),mode=ready(),home=tab==='场景选用',ov=tab==='Overlay 动效';
 let cur=tabs[tab],title=home?'常用工具':tab;
 if(home&&(words.length||g||mode)){cur=all.filter(a=>a.type!=='开发维护'||words.includes(a.key.toLowerCase()));title='全库检索'}
 else if(home&&active.size){cur=unique([...picked,...hot]).map(k=>by[k]);title='已选方案与常用工具'}
 if(ov&&fx.length){if(g){cur=fx.filter(x=>x.parent===g);title=by[g].zh}else if(words.length)cur=[...cur,...fx];else title='动效分组'}
 let list=cur.filter(a=>(!g||(ov&&fx.length)||groupOf(a)===g)&&(!mode||mode===a.level||mode==='installed'&&a.level==='tested')&&words.every(w=>a.lookup.includes(w)));
 if(words.length){
  const score=a=>(words.includes(a.key.toLowerCase())?200:0)+(a.zh.toLowerCase().includes(query())?75:0)+(a.name.toLowerCase().includes(query())?50:0)+(a.tags.some(t=>String(t).toLowerCase()===query())?25:0)+(a.level==='tested'?10:0)+(a.type==='效果'?0:3);
  list.sort((a,b)=>score(b)-score(a))
 }
 $('grid').innerHTML=list.slice(0,limit).map(card).join('');
 $('total').textContent=title+' · '+list.length+' 项';$('none').hidden=!!list.length;
 $('more').hidden=limit>=list.length;$('more').textContent='再显示 '+Math.min(24,Math.max(0,list.length-limit))+' 项';
 $('hint').textContent=ov?'选分组看单款，按编号或效果名搜索。':tab==='开发维护'?'仅用于维护与测试，不自动加入成片。':'展开卡片可看具体用法。仅源码的项目需先配置环境。';
 $('localnote').hidden=!ov&&tab!=='配音与声音';
 if(ov)$('localnote').innerHTML=fx.length?(g?'<button class="quiet" id="backgroups">← 全部动效分组</button>　':'')+'授权版含 '+fx.length+' 款本机效果。'+link('本机配置/Overlay助手/调用指南.md','调用指南')+'　'+link('本机配置/Overlay助手/示例.json','示例 JSON')+'　'+link('本机配置/Overlay助手/示例.srt','示例字幕'):'这里提供自写的选用说明。单款模板和授权工作台只在已配置的电脑上提供。';
 if(tab==='配音与声音')$('localnote').textContent=(fx.length?'前六张卡可试听同一句 AI 合成旁白。':'')+'栏目默认云希男声，五种在线音色需要联网生成。私有稿件可选离线女声。';
 summary()
}
function summary(){
 $('count').textContent='本期备选 · '+picked.size;
 $('selected').innerHTML=[...picked].map(k=>'<button data-del="'+k+'" title="移除 '+esc(by[k].zh)+'">'+k+' '+esc(by[k].zh)+' ×</button>').join('')||'<span>选择场景或卡片，生成带步骤的调用指令。</span>';
 $('clear').disabled=!picked.size;
}
const manual=new Set();
function rebuild(){
 picked.clear();for(const n of active)mixes.find(m=>m.name===n).keys.forEach(k=>picked.add(k));manual.forEach(k=>picked.add(k));kits();paint()
}
function toggle(k){
 if(picked.has(k)){manual.delete(k);picked.delete(k);
 for(const n of [...active]){const a=mixes.find(m=>m.name===n);if(a.keys.includes(k)){active.delete(n);a.keys.filter(j=>j!==k).forEach(j=>manual.add(j))}}}
 else{manual.add(k);picked.add(k)}
 const b=$('item'+k);if(b){b.classList.toggle('on',picked.has(k));b.querySelector('.pick').textContent=picked.has(k)?'已选 ✓':'＋ 备选'}
 kits();summary()
}
$('nav').onclick=e=>{const b=e.target.closest('[data-tab]');if(b)go(b.dataset.tab)};
$('families').onclick=e=>{const b=e.target.closest('[data-family]');if(b){family=b.dataset.family;kits()}};
$('kits').onclick=e=>{const b=e.target.closest('[data-mix]');if(!b)return;const name=b.dataset.mix;if(active.has(name))active.delete(name);else active.add(name);$('q').value='';$('category').value='';$('ready').value='';limit=24;rebuild()};
let sound,playing;
$('grid').onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.pick)toggle(b.dataset.pick);
 if(b.dataset.parent){go('Overlay 动效');$('category').value=b.dataset.parent;paint();$('nav').scrollIntoView({block:'start'})}
 if(b.dataset.audio){
  if(sound){sound.pause();playing.textContent='试听样音 ▶';if(playing===b){sound=null;return}}
  sound=new Audio(by[b.dataset.audio].demo);playing=b;b.textContent='停止试听 ■';sound.onended=()=>{b.textContent='试听样音 ▶';sound=null};sound.play().catch(()=>{b.textContent='请检查样音文件';sound=null})
 }
};
$('localnote').onclick=e=>{if(e.target.id==='backgroups')go('Overlay 动效')};
$('selected').onclick=e=>{const k=e.target.dataset.del;if(k)toggle(k)};
$('more').onclick=()=>{limit+=24;paint()};
$('clear').onclick=()=>{active.clear();manual.clear();rebuild()};$('reset').onclick=()=>go(tab);
$('allsearch').onclick=()=>go('场景选用',true);
$('q').oninput=$('category').onchange=$('ready').onchange=()=>{limit=24;paint()};
$('build').onclick=()=>{
 let lines=['请调用 $spbz 视频包装工具库。','选题与素材：','时长与画幅：'];
 if(active.size)lines.push('场景要求',...[...active].map(n=>n+'　'+mixes.find(m=>m.name===n).how));
 if(picked.size){
 lines.push('按以下编号检索本机清单，在独立工程中按镜头选用。');
 for(const k of picked){const a=by[k];lines.push('• '+k+' '+a.zh+'（'+a.name+'，'+a.state+'）'+(a.template?' kind='+a.template:'')+'\n  '+a.use+'。输入 '+a.input+'。输出 '+a.output+'。\n  '+a.how+' '+a.avoid)}
 }else lines.push('请先查全库，按镜头需要选择可运行的工具。');
 if([...picked].some(k=>/^[OF]/.test(k)))lines.push('用本机 L04 读取授权模板，按最终 SRT 生成可导入 JSON。逐句检查时间和遮挡。');
 if(picked.has('V01'))lines.push('离线中文女声使用本机模型。私有文案与原声保留在本机，不提交给在线服务。');
 if(voices.filter(k=>picked.has(k)).length>1)lines.push('多种音色按角色分配或先分别试读，确认音色后再制作全稿。');
 lines.push('先核对素材、参数、模型和运行环境。只下载了源码的工具不能当作已安装。优先实测可用项，需额外付费、上传私有素材或补模型时说明。保留可编辑源文件和分轨，检查数字、口播、字幕、音画同步与导出结果，合成配音保留标识。');
 $('prompt').value=lines.join('\n').replace(/。+/g,'。');$('status').textContent='';$('dlg').showModal()
};
$('close').onclick=()=>$('dlg').close();$('copy').onclick=async()=>{const area=$('prompt');area.select();try{await navigator.clipboard.writeText(area.value);$('status').textContent='已复制'}catch{try{$('status').textContent=document.execCommand('copy')?'已复制':'请按 Ctrl + C'}catch{$('status').textContent='请按 Ctrl + C'}}};
go(location.hash==='#voice'?'配音与声音':location.hash==='#overlay'?'Overlay 动效':tab);
