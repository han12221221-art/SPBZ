'use strict';
const $=id=>document.getElementById(id), esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),unique=a=>[...new Set(a)],clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const icons={
 配音:'M9 5a3 3 0 0 1 6 0v7a3 3 0 1 1-6 0zM5 10v2a7 7 0 0 0 14 0v-2M12 19v3M9 22h6',
 文本:'M4 7V4h16v3M12 4v16M8 20h8',字幕:'M4 4h16q2 0 2 2v11q0 2-2 2H4q-2 0-2-2V6q0-2 2-2M6 11h3m3 0h6M6 15h7m3 0h2',
 音频:'M3 10v5M7 6v12M11 3v18M15 7v10M19 5v14M22 10v4',
 工程:'M12 2 2.5 7.2V17L12 22l9.5-5V7.2zM2.5 7.2 12 12l9.5-4.8M12 12v10M7 5l9.5 4.7v5',
 图表:'M3 3v18h18M7 16v-4m6 4V8m6 8V5',
 特效:'m11 2 2.4 7.5L21 12l-7.6 2.4L11 22l-2.4-7.6L1 12l7.6-2.5L11 2ZM19 2v5m-2.5-2.5h5M4 17v4m-2-2h4',
 转场:'M2 5h8v14H2zM14 5h8v14h-8zM6 9l3 3-3 3m12-6-3 3 3 3',
 口播:'M3 4h18v16H3zM6 16a4 3 0 0 1 8 0M10 12a2.6 2.6 0 1 0 0-5.2 2.6 2.6 0 1 0 0 5.2M16 8h2m-2 4h2m-2 4h2',
 素材:'M2 5h8l2 2h10v13H2zM2 10h20',方案:'M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5',
 全库:'M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z',
 收藏:'m12 2 3 6.5 7.3.9-5.4 5.1 1.4 7.1L12 18l-6.3 3.6L7 14.5 1.7 9.4 9 8.5z',
 放大:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',查找:'M16 16l5 5M18 10.5A7.5 7.5 0 1 1 3 10.5a7.5 7.5 0 0 1 15 0',
 指令:'m14 2-10 12h7l-1 8 10-12h-7z',播放:'M6 3.5v17l14-8.5z',暂停:'M6 4h4v16H6zm8 0h4v16h-4z',循环:'M17 2l4 4-4 4M21 6H7a4 4 0 0 0-4 4m4 12-4-4 4-4m-4 4h14a4 4 0 0 0 4-4',
 声音:'M2 9h4l6-5v16l-6-5H2zM16 8q4 4 0 8m3-11q7 7 0 14',静音:'M2 9h4l6-5v16l-6-5H2zM16 9l6 6m0-6-6 6',
 复制:'M8 8h12v13H8zM15 5V3H3v13h2',返回:'M9 4 3 10l6 6M3 10h11a6 6 0 0 1 6 6v3',完成:'m4 12 5 5L20 6'
};
function icon(n,size=18,fill=false){return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="${fill?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[n]||icons.全库}"/></svg>`}
const fx=(window.SPBZ_OVERLAY||[]).map(c=>({...c,type:'本机动效',level:'guide'})),all=[...baseCards,...fx,...(window.HORN?.cards||[])],by=Object.fromEntries(all.map(c=>[c.key,c]));
const V=['V02','V09','V10','V11','V12','V01'],voice=c=>c&&(V.includes(c.key)||/^[KA]\d{3}$/.test(c.key)),font=c=>c&&/^T\d/.test(c.key),style=c=>c&&(/^C\d/.test(c.key)||c.parent==='O01'||['F544','F545'].includes(c.key)),slot=c=>voice(c)?'配音':font(c)?'文本':style(c)?'字幕':'特效';
const categories=['配音','文本','字幕','音频','工程','图表','特效','转场','口播','素材','方案','全库'],strip=t=>String(t||'').trim().replace(/[。，、；：\s]+$/u,''),baseKeys=['V02','T01','C02'];
const schemes=scenes.map((s,i)=>({key:'M'+String(i+1).padStart(2,'0'),zh:s.name,name:s.name,group:s.group,type:'组合方案',use:s.how,input:'本期文案、素材与分镜',output:s.keys.map(k=>by[k]?.zh).filter(Boolean).join('、'),how:s.how,avoid:'展开方案按需选择，加入时不覆盖已有的配音、字体和字幕。',state:'搭配建议',level:'guide',bundle:s.keys,tags:[]}));
const cards={...by,...Object.fromEntries(schemes.map(s=>[s.key,s]))};
const picks=['V02','K058','V09','K003','V11','K025','V10','K061','V12','V01'];
const voices=[...picks.map(k=>by[k]),...all.filter(c=>voice(c)&&!picks.includes(c.key))].filter(Boolean);
const speech='水泵已经停了，管道里为什么还会响？我们把阀门打开看一看。';
const storeKey='spbz:studio:1';
let saved={};try{saved=JSON.parse(localStorage.getItem(storeKey))||{}}catch{}
let fav=new Set((saved.fav||[]).filter(k=>cards[k])),plan=(saved.plan||baseKeys).filter(k=>by[k]),undoStack=[],tab='配音',group='全部',focus=by[plan.find(k=>voice(by[k]))]||by.V02,limit=30,active=[],running=false,pos=0,duration=5.64,volumeOn=true,loop=false,ratio=saved.ratio||'16∶9',fontSize=saved.fontSize||100,custom='',audio=new Audio(),sampleKey='',token=0,toastID,frame=0,started=0,silent=false,failedAudio=false,lastLine='',oldFocus='';
function persist(){try{localStorage.setItem(storeKey,JSON.stringify({plan,fav:[...fav],fontSize,ratio}))}catch{tip('本次选择只在当前页面有效')}}
function tip(t){$('toast').textContent=t;$('toast').className='on';clearTimeout(toastID);toastID=setTimeout(()=>$('toast').className='',2750)}
let trial=true;
const $slot=n=>by[plan.find(k=>slot(by[k])===n)],get=n=>trial&&slot(focus)===n?focus:$slot(n);
const isNum=c=>/^C05$/.test(c.key),short=c=>V.includes(c.key)?c.zh.replace(/普通话[男女]声 · /,' · ').replace('离线中文女声配音','本地中文女声'):c.zh;
const colors=['#74d6f0','#b1a0ff','#ffa465','#77dfbe','#ed99b3','#94c0ff'],tint=c=>c.key==='V02'?'#4be0ca':colors[Number(c.key.slice(1))%colors.length];
function title(c){
 if(c.model&&voice(c))return c.zh.split(' · ').at(-1)+' · '+c.gender;
 return short(c)
}
function intro(c){
 if(voice(c)){
  if(c.model)return '音高'+c.pitch+'，节奏'+c.pace+'，语调'+c.variation+'。'+(c.key[0]==='A'?'8 kHz，仅作试音。':'适合'+c.zh.split(' · ').at(-1)+'。');
  if(c.key==='V01')return '文稿不离开本机，适合内部资料和长段试读。';
  if(c.key==='V02')return '讲清设备原理与操作步骤，韩工栏目默认男声。';
  return c.use
 }
 if(c.template)return strip(c.use)+'。'+(c.cues?'适合'+strip(c.cues)+'。':'');
 if(c.bundle)return c.how;
 if(font(c)||style(c))return c.use;
 return strip(c.use)+'。'+(/^(可|生成|输出|一)/.test(c.output)?'':'可得到')+strip(c.output)+'。'
}
function fact(c){
 if(voice(c))return c.key==='V01'?'离线 · 女声':c.key[0]==='V'?'在线 · '+(/女/.test(c.zh)?'女声':'男声'):(c.key[0]==='K'?'离线 · 24k':'离线 · 8k');
 if(font(c))return '字重 '+c.weight;if(style(c))return c.key[0]==='C'?'字幕样式':'动效示意';
 if(c.bundle)return c.bundle.length+' 张卡';
 if(c.template)return 'Overlay';return c.level==='source'?'需配置':c.level==='tested'?'已实测':c.type
}
for(const c of [...all,...schemes]){
 c.search=[c.key,c.zh,c.name,c.group,c.repo,c.tags,c.output,c.use,c.template,c.gender,c.pitch,c.pace,c.model,c.family,voice(c)?'配音 音色 旁白 '+fact(c):'',font(c)?'文本 字体 字形':'',style(c)?'字幕 动效':''].join(' ').toLowerCase()
}
const test=(c,re)=>re.test(c.zh+' '+c.group+' '+c.tags),inGroups=(c,groups)=>groups.includes(c.parent||c.key);
const library={
 配音:voices,
 文本:all.filter(c=>font(c)||inGroups(c,['O08','O09','O13','O14'])||(!voice(c)&&!style(c)&&!c.parent&&test(c,/花字|字体|文字排版|大标题|字效/))),
 字幕:[...all.filter(c=>/^C\d/.test(c.key)),...all.filter(c=>style(c)&&c.key[0]==='F'),...all.filter(c=>!style(c)&&!font(c)&&!voice(c)&&c.type!=='开发维护'&&(test(c,/转写|字幕|断句|对齐时间|识别语音/)&&!c.parent||c.parent==='O27'||c.key[0]==='R'))],
 音频:all.filter(c=>!voice(c)&&!c.parent&&c.type!=='开发维护'&&(c.audio||test(c,/音效|混音|节拍|配乐|人声|响度|声音处理|音乐/))),
 工程:all.filter(c=>inGroups(c,['O06','O19','O20','O22'])||(!c.parent&&c.type!=='开发维护'&&test(c,/剖切|管线|三维|爆炸图|建模|工程|机械|仿真|图纸|BIM|尺寸/))),
 图表:all.filter(c=>inGroups(c,['O05','O15','O16','O17','O21'])||(!c.parent&&c.type!=='开发维护'&&test(c,/图表|算量|计数|对比|流程图|数据图|柱状|折线/))),
 特效:[...all.filter(c=>c.key[0]==='O'),...fx,...all.filter(c=>!c.parent&&c.key[0]!=='O'&&c.type!=='开发维护'&&test(c,/特效|动效与|粒子|动画|叠加|光效/))],
 转场:all.filter(c=>c.type!=='开发维护'&&test(c,/转场|过渡|运镜|环绕|镜头推动|切镜|溶解|淡入淡出|蒙版|遮罩|推拉/)),
 口播:all.filter(c=>!voice(c)&&!c.parent&&c.type!=='开发维护'&&test(c,/口播|成片|分镜|剪辑|合成|剪映|交付|视频模板|视频导出|录屏/)),
 素材:all.filter(c=>inGroups(c,['O23','O24','O25','O28'])||(!c.parent&&c.type!=='开发维护'&&test(c,/素材|图像|封面|抠图|画质|拍摄|背景/))),
 方案:schemes,全库:all
};
library.文本.sort((a,b)=>Number(font(b))-Number(font(a)));
function facets(t){
 const map={'全部':()=>true},byRE=(name,re)=>map[name]=c=>test(c,re);
 if(t==='配音'){
  Object.assign(map,{'精选试听':c=>picks.includes(c.key),'原有音色':c=>V.includes(c.key),'男声':c=>(c.gender||fact(c)).includes('男声'),'女声':c=>(c.gender||fact(c)).includes('女声'),'K 系列':c=>c.key.startsWith('K'),'A 系列':c=>c.key.startsWith('A'),'离线配音':c=>c.key==='V01'||/^[KA]/.test(c.key),'在线配音':c=>fact(c).startsWith('在线')});
  for(const k of ['轻松问答','提问开场','知识讲解','故事引入','步骤提示','数据播报'])map[k]=c=>c.zh.includes(k);
  for(const k of ['舒缓','明快','偏低','偏高'])map[k]=c=>c.pitch===k||c.pace===k
 }else if(t==='文本'){
  map['字体']=font;map['正文字幕']=c=>/^T0[1235]$/.test(c.key);map['标题花字']=c=>/^T0[6789]$|^T10$/.test(c.key);map['手写批注']=c=>/^T04$|^T1[1-4]$/.test(c.key);map['文字动效']=c=>!font(c)
 }else if(t==='字幕'){
  map['样式预设']=c=>/^C\d/.test(c.key);map['逐字动效']=c=>c.parent==='O01';map['全程字幕']=c=>c.parent==='O27';map['识别与转换']=c=>!style(c)&&!c.parent
 }else if(t==='特效'){
  map['效果分组']=c=>c.key[0]==='O';for(const c of all.filter(c=>c.key.startsWith('O')))map[c.zh]=k=>k.parent===c.key;map['其他特效']=c=>!c.parent&&!c.key.startsWith('O')
 }else if(t==='全库'){
  for(const n of unique(all.map(c=>c.type)))map[n]=c=>c.type===n
 }else if(t==='方案'||t==='收藏'){
  for(const n of unique(source(t).map(c=>c.group)))map[n]=c=>c.group===n
 }else{
  const dict={工程:{'三维剖切':/剖切|建模|三维/,'零件拆装':/拆解|拆装|爆炸图/,'量尺标注':/标注|尺寸|量尺/,'原理演示':/原理|水流|仿真/,'施工步骤':/施工|步骤|流程/,'读图识别':/图纸|读图|CAD/},图表:{'算量计数':/算量|计数|合计|计价/,'柱图趋势':/走势|趋势|图表|柱图|曲线/,'前后对比':/对比|对照/,'流程导图':/流程|结构|导图/},音频:{'音乐配乐':/配乐|音乐|节奏/,'拟音音效':/音效|拟音/,'降噪混音':/响度|混音|降噪|人声/,'语音工具':/语音|配音/},转场:{'镜头运动':/运镜|环绕|镜头|推拉/,'遮罩过渡':/转场|过渡|蒙版|遮罩|溶解/},素材:{'画面修复':/画质|修复/,'素材整理':/查找|素材|筛选/,'封面抠图':/封面|抠图|图像/},口播:{'文案分镜':/文案|分镜/,'口播合成':/口播|合成|成片/,'剪映草稿':/剪映|草稿/,'导出质检':/交付|导出|质检/}};
  for(const [name,re] of Object.entries(dict[t]||{}))byRE(name,re)
 }
 return map
}
function source(t){return t==='收藏'?[...fav].map(k=>cards[k]).filter(Boolean):library[t]}
const sc=s=>String(s||'').toLowerCase().trim();
function wave(c,n=40){
 const d=c.waves||[];let bars='';
 for(let i=0;i<n;i++){
  const k=Math.floor(i*d.length/n),v=d.length?d[k]/100:0;const h=2+Math.floor(v*32);
  bars+=`<rect x="${i*4}" y="${18-h/2}" width="2.25" height="${h}" rx="1"/>`
 }
 return `<svg class="wave" viewBox="0 0 ${n*4} 36" preserveAspectRatio="none" fill="currentColor" aria-hidden="true">${bars}</svg>`
}
function thumb(c){
 if(voice(c))return `<div class="thumb voice"><span class="dotplay">${icon(focus.key===c.key&&running?'暂停':'播放',14,true)}</span>${wave(c,32)}<span class="secs">${c.duration?Number(c.duration).toFixed(1)+'s':''}</span></div>`;
 if(font(c))return `<div class="thumb fontText" style="font-family:Face${c.key},var(--ui)"><span>${esc((custom||'水泵停了').slice(0,5))}</span></div>`;
 if(style(c))return `<div class="thumb styleText">${caption(c.key,'管径100毫米',.51,true)}</div>`;
 let ico=c.bundle?'方案':inGroups(c,['O05','O15','O16','O17','O21'])?'图表':inGroups(c,['O06','O19','O20','O22'])?'工程':c.template?'特效':c.audio?'音频':tab==='收藏'?'全库':tab;
 return `<div class="thumb post">${icon(ico,25)}<small>${esc(strip(c.bundle?c.group:c.group.replace(/^\d+_/,'' )).slice(0,10))}</small></div>`
}
function star(c){return icon('收藏',15,fav.has(c.key))}
function card(c){
 let name=title(c),selected=plan.includes(c.key);
 return `<article class="${c.key===focus.key?'chosen':''}" style="--tone:${tint(c)}" data-id="${c.key}"><button class="mainCard" aria-label="${esc(c.key+' '+name+(voice(c)?' 试听':' 预览'))}" title="${esc(intro(c))}"><span class="meta"><code>${c.key}</code>${selected?'<i title="已加入本期"></i>':''}<span>${esc(fact(c))}</span></span>${thumb(c)}<b>${esc(name)}</b><p>${esc(intro(c))}</p></button><button aria-label="收藏 ${c.key}" class="star ${fav.has(c.key)?'saved':''}" aria-pressed="${fav.has(c.key)}">${star(c)}</button></article>`
}
function nav(){
 $('tabs').innerHTML=categories.map(k=>`<button class="${tab===k?'active':''}" data-tab="${k}" aria-pressed="${tab===k}">${icon(k,22)}${k}</button>`).join('');
 $('favs').innerHTML=icon('收藏',16,tab==='收藏')+'收藏 '+fav.size;$('favs').classList.toggle('active',tab==='收藏');
 $('stat').textContent=all.length.toLocaleString()+' 张卡片';
}
function paint(reset=false){
 const words=sc($('query').value).split(/[\s，、,]+/).filter(Boolean),level=$('level').value;
 const searching=words.length>0,items=searching?[...all,...schemes]:source(tab),filters=facets(tab);
 $('groups').innerHTML=Object.keys(filters).filter(k=>k==='全部'||source(tab).some(filters[k])).map(k=>`<button data-group="${esc(k)}" class="${k===group&&!searching?'active':''}">${esc(k)}</button>`).join('');
 const code=words.filter(w=>/^[a-z]\d+$/.test(w)),onlyKeys=!!code.length&&code.length===words.length;
 active=items.filter(c=>(searching?(onlyKeys?code.includes(sc(c.key)):words.every(w=>c.search.includes(w))):(filters[group]||filters.全部)(c))&&(!level||level===c.level||level==='installed'&&c.level==='tested'));
 if(searching)active.sort((a,b)=>Number(b.zh.includes(words[0]))-Number(a.zh.includes(words[0])));
 if(reset){limit=30;$('results').scrollTop=0}
 $('count').textContent=(searching?'全库搜索':group==='全部'?({配音:'音色库',文本:'字体与文字',字幕:'字幕样式',全库:'全库卡片',收藏:'我的收藏'}[tab]||tab):group)+' · '+active.length;
 $('miniTip').textContent=searching?'输入编号可精准查找':tab==='配音'?'点击卡片试听':tab==='方案'?'点击查看搭配':'点击卡片查看';
 $('grid').innerHTML=active.slice(0,limit).map(card).join('');$('more').hidden=active.length<=limit;
 $('nothing').hidden=!!active.length;$('nothing').innerHTML=tab==='收藏'&&!fav.size?'点卡片右上角的星标，放到这里。':'没有匹配的卡片。<button id="resetFilter">清除筛选</button>'
}
function browse(t,g='全部',keep=false){
 tab=t;group=g;$('query').value='';$('level').value='';nav();paint(true);$('groups').scrollTop=0;
 if(!keep&&active.length)choose(active[0],false);
}

function caption(key,text,t,small=false){
 const ch=Array.from(text),len=ch.length,sines=(x)=>Math.sin(Math.PI*clamp(x)),pct=clamp(t),anchor=small?.56:pct;
 let css='',markup='',inside='',cls=small?'':'line',top='',words=ch.map((letter,i)=>{
   const step=clamp((anchor*1.28-i/Math.max(1,len))/.26),pop=sines(step),d=1-step;
   let s='';
   switch(key){
    case 'F001':s=`opacity:${step};transform:scale(${1+.35*pop})`;break;
    case 'F002':s=`opacity:${step};transform:translateY(${d*.66}em)`;break;
    case 'F003':s=`transform:translateY(${(i%2?-1:1)*.11*step}em);color:${i%3===0?'#ffcd55':'#fff'}`;break;
    case 'F004':case 'C12':s=`color:#c8fffc;opacity:${i<Math.ceil(anchor*len)?1:0}`;break;
    case 'F005':case 'C02':case 'F545':s='color:'+(i<Math.ceil(anchor*len)?'#ffce4d':'#fff');break;
    case 'F007':s=`transform:translateY(${-pop*.32}em)`;break;
    case 'F008':s=`opacity:${step};transform:perspective(3em) rotateX(${d*100}deg)`;break;
    case 'F009':s=`opacity:${step};transform:scale(${1-d*.57})`;break;
    case 'F011':s=`opacity:${step};transform:translateX(${1.7*d}em) skew(${-21*d}deg)`;break;
    case 'F012':s=`opacity:${step};transform:translateY(${-1.2*d+pop*.42}em)`;break;
    case 'F016':s=`opacity:${.24+.76*step};text-shadow:0 0 .3em cyan,0 0 .5em #008cef;color:#8effef`;break;
    case 'F017':s=`color:${i<anchor*len?'#52f4cf':'transparent'};-webkit-text-stroke:.035em white`;break;
    case 'F018':s=`background:linear-gradient(0deg,#ffe040 0 82%,transparent 82%) left bottom / ${step*100}% 100% no-repeat;color:${step>.6?'#17232e':'white'};-webkit-text-stroke:0`;break;
    case 'F022':s=`transform:rotate(${d*42}deg) translateY(${d}em);opacity:${step}`;break;
    case 'F023':s=`transform:scale(${1+pop*.2},${1-pop*.32})`;break;
   }
   return `<span style="${s}">${esc(letter)}</span>`
 }).join('');
 switch(key){
  case 'C01':css+='-webkit-text-stroke:.16em #0b2035;text-shadow:0 .10em .2em #000c;';break;
  case 'C03':case 'F019':inside=`<i style="width:${100*clamp(anchor*1.45)}%"></i>`;break;
  case 'C04':css+='background:#ffe051;color:#0c233c;text-shadow:none;-webkit-text-stroke:0;padding:.02em .26em;border-radius:.05em;';break;
  case 'C05': words=esc(text).replace(/\d+(?:\.\d+)?\s*(?:毫米|米|个|秒|台|千瓦|厘|MPa|mm|°|%|㎡)?/gi,s=>`<span style="font-size:1.24em;color:#ffa444">${s}</span>`);break;
  case 'C06':css+='background:#05080ac9;padding:.14em 0;max-width:100%;width:100%;text-align:center;-webkit-text-stroke:0;';break;
  case 'C07':{
   let parts=text.split(/[，。？、|\\/\n]/).filter(Boolean),i=Math.ceil(len/2);if(parts.length<2)parts=[ch.slice(0,i).join(''),ch.slice(i).join('')];
   words=esc(parts[0])+'<br><span style="color:#54e6f3;font-size:.77em">'+esc(parts.slice(1).join('，'))+'</span>';css+='text-align:center;';break}
  case 'C08':css+='border-block:.09em solid #43e0ef;padding:.14em .25em;';top='center';break;
  case 'C09':case 'F544':css+=`transform:translateY(${1.4*(1-clamp(6*anchor))}em);opacity:${clamp(anchor*7)};`;break;
  case 'C10':css+='background:#102337e0;border-left:.16em solid #ffa343;text-align:left;align-self:flex-start;padding:.14em .36em;margin-left:4%;max-width:91%;-webkit-text-stroke:0;';break;
  case 'C11':css+=`color:#ffe354;-webkit-text-stroke:.15em #821c21;transform:scale(${1+.22*sines(4*anchor)});`;top='warning';break;
  case 'F006':css+=`clip-path:inset(0 ${100-100*clamp(anchor*1.5)}% 0 0);`;break;
  case 'F010':css+=`opacity:${clamp(anchor*8)};transform:scale(${1+1.7*(1-clamp(anchor*6))});`;break;
  case 'F013':css+=`letter-spacing:${(1-clamp(anchor*2))*.22}em;`;break;
  case 'F014':css+=`filter:blur(${(1-clamp(anchor*2.7))*.32}em);`;break;
  case 'F015':css+=`text-shadow:${Math.sin(anchor*58)*.11}em 0 #f33,${-Math.sin(anchor*58)*.11}em 0 #5ef;`;break;
  case 'F020':{let d=1-clamp(anchor*1.9);inside=`<div style="position:absolute;inset:0;clip-path:inset(50% 0 0);transform:translateX(${-d}em)">${words}</div>`;words=`<div style="clip-path:inset(0 0 50%);transform:translateX(${d}em)">${words}</div>`;break}
  case 'F021':css+=`clip-path:inset(${(1-clamp(anchor*2)) * 50}% 0);`;break
 }
 if(!small){const box=$('captions');box.style.bottom=top==='center'?'50%':top==='warning'?'22%':ratio==='9∶16'?'15%':'9%';box.style.transform=top==='center'?'translateY(50%)':''}
 return `<span class="${cls}" style="position:relative;${css}">${words}${inside}</span>`
}
function effectPreview(c,t){
 if(!c||slot(c)!=='特效')return '';
 const css='background:#0b2239dd;border:1px solid #84deeca6;box-shadow:0 .4em 1.4em #0003;padding:.45em .8em;border-radius:.35em;color:white;font-size:3cqw;line-height:1.5;',p=clamp(t*1.8);
 if(c.key==='F542')return `<div style="${css}position:absolute;top:12%;font-size:2.3cqw">01 水泵　 ━ 　02 管道　 ━ 　03 阀门<div style="height:3px;background:#56e6d0;width:${t*100}%"></div></div>`;
 if(c.key==='F543')return `<div style="${css}position:absolute;right:4%;top:21%;font-size:2.4cqw">✓ 水泵${t>.35?'<br>✓ 管道':''}${t>.7?'<br>✓ 阀门':''}</div>`;
 if(inGroups(c,['O15'])||test(c,/逐个计数|算量计数/))return `<div style="${css}font-size:5cqw">支架合计　<b style="color:#ffc259">${Math.round(12*p)}</b> 个</div>`;
 if(inGroups(c,['O05','O16'])||test(c,/图表|趋势/))return `<div style="${css}width:48%;font-size:2.7cqw">支架数量 · 示例${[6,12,9].map((n,i)=>`<div style="display:flex;align-items:center;gap:.5em;margin:.38em 0">${i+1} 区 <div style="width:${n*4.8*p}%;height:.45em;background:${i===1?'#ffa45a':'#41dcca'}"></div>${Math.round(n*p)}</div>`).join('')}</div>`;
 if(inGroups(c,['O22','O06'])||test(c,/指引线|尺寸标注/))return `<svg viewBox="0 0 100 56" width="100%" style="opacity:${clamp(t*7)}"><path d="M67 8 57 14H42" fill="none" stroke="#48efdf" stroke-width=".4" pathLength="1" stroke-dasharray="${p} 1"/><circle cx="67" cy="8" r=".9" fill="#fbd156"/><text x="42" y="12.5" fill="white" font-size="3.3" font-weight="bold">阀门手轮</text></svg>`;
 if(inGroups(c,['O19','O20']))return `<div style="${css}">${['水泵','管道','阀门'].map((k,i)=>`<span style="color:${p*3>=i?'#5cf8db':'#668297'}">${k}</span>`).join('　→　')}</div>`;
 if(inGroups(c,['O08','O09','O12','O13','O14']))return `<div style="${css}font-weight:800;font-size:4.5cqw;transform:translateY(${(1-p)*.7}em);opacity:${clamp(t*7)}">停泵了，<span style="color:#ffb55a">为什么还响？</span></div>`;
 return ''
}
const basic=['水泵已经停了，','管道里为什么还会响？','我们把阀门打开看一看。'],steps=[0,.30,.655,1];
function draw(){
 const t=pos>=1?1:pos,cc=get('字幕'),ff=get('文本'),key=cc?.key||'C01';
 const i=t<steps[1]?0:t<steps[2]?1:2;
 let words=custom||((key==='C05'&&(!running||silent))?'管径 100 毫米':key==='C07'&&(!running||silent)?'停泵以后|管道为什么还会响？':basic[i]);
 const part=running?(custom?t:(t-steps[i])/(steps[i+1]-steps[i])):pos>=.999?1:pos>0?(custom?t:(t-steps[i])/(steps[i+1]-steps[i])):.56;
 let box=$('captions');box.style.fontFamily=ff?`Face${ff.key},var(--ui)`:'var(--ui)';
 box.style.fontWeight=ff?'400':'700';
 let cw=ratio==='9∶16'?7.1:4.85;
 box.style.fontSize=Math.min(cw*fontSize/100,(ratio==='9∶16'?310:216)/Math.max(1,Array.from(words).length))+'cqw';
 box.innerHTML=caption(key,words,part);
 $('fxLayer').innerHTML=trial?effectPreview(focus,running?pos:pos||.72):'';
 $('screen').classList.toggle('portrait',ratio==='9∶16');$('ratio').textContent=ratio;
 $('synth').hidden=!get('配音')||silent;
 $('seek').value=String(Math.round(pos*1000));$('clock').textContent=time(pos*duration);$('duration').textContent=time(duration);
 $('cursor').style.left=`calc(var(--bar) + (100% - var(--bar)) * ${pos})`;
}
function time(t){return '0:'+t.toFixed(1).padStart(4,'0')}
function refreshPlay(){
 $('play').innerHTML=icon(running?'暂停':'播放',18,true);
 $('grid').querySelectorAll('.dotplay').forEach(n=>{n.innerHTML=icon(running&&!silent&&n.closest('article').dataset.id===sampleKey?'暂停':'播放',14,true)});
 $('mute').innerHTML=icon(volumeOn?'声音':'静音',17);
 $('repeat').classList.toggle('active',loop);
}
function tick(){
 if(!running)return;
 pos=clamp(silent?(performance.now()-started)/1000/duration:(audio.currentTime||0)/duration);
 if(pos>=1||(!silent&&audio.ended)){
  if(loop){pos=0;start(silent);return}
  running=false;pos=1;refreshPlay()
 }
 draw();if(running)frame=requestAnimationFrame(tick)
}
function pause(reset=false){
 stopAlt();
 token++;cancelAnimationFrame(frame);audio.pause();running=false;
 if(reset)pos=0;
 refreshPlay();draw()
}
function seriesView(c){
 const on=c.key.startsWith('N'),box=$('seriesPreview');
 $('viewer').classList.toggle('series',on);
 if(box.dataset.id===(on?c.key:''))return;
 box.replaceChildren();box.dataset.id=on?c.key:'';
 if(!on)return;
 const path=c.audition||c.demo||'',tag=/\.(mp4|webm)$/i.test(path)?'video':/\.(wav|mp3|ogg)$/i.test(path)?'audio':/\.(png|jpg|jpeg|svg|webp)$/i.test(path)?'img':'';
 if(!tag||tag==='audio'){
   const title=document.createElement('h2'),note=document.createElement('p');title.textContent=c.zh;note.textContent=c.use;box.append(title,note)
 }
 if(tag){
  const media=document.createElement(tag);
  if(tag!=='img'){media.controls=true;media.preload='metadata';media.playsInline=true}
  if(c.poster&&tag==='video')media.poster=c.poster;
  media.src=path;box.append(media)
 }
 const a=document.createElement('a');a.href='./牛角上的问号.html#'+c.key;a.textContent='进入《牛角上的问号》专区 ↗';box.append(a)
}
function updateInfo(){
 seriesView(focus);
 const v=get('配音');duration=Number(v?.duration)||5.64;
 $('ruler').innerHTML=Array.from({length:7},(_,i)=>`<span style="left:${i/6*100}%">${time(duration*i/6)}</span>`).join('');
 const effect=trial&&slot(focus)==='特效';
 $('viewKind').textContent=focus.key[0]==='N'?'牛角上的问号 · '+focus.key:effect?(effectPreview(focus,.8)?'分组示意 · 非原模板':'配音与字幕示范'):(custom?'自填试字 · 试听为固定原句':get('字幕')?.key==='C05'?'数字示例 · 试听为固定原句':'组合预览 · '+(v?.key||'静音')+' / '+(get('文本')?.key||'系统字')+' / '+(get('字幕')?.key||'白字'));
}
function start(visual=false){
 if(focus.key[0]==='N')return;
 stopAlt();
 cancelAnimationFrame(frame);audio.pause();if(pos>=.995)pos=0;
 const v=get('配音');let id=++token;silent=visual||!v;failedAudio=false;sampleKey=v?.key||'';
 if(silent){duration=Number(v?.duration)||5.64;started=performance.now()-pos*duration*1000;running=true;refreshPlay();tick();return}
 const onError=()=>{if(id!==token||failedAudio)return;failedAudio=true;pause(true);tip('缺少 '+v.key+' 试听文件，请在已安装资源的电脑上打开')};
 if(audio.getAttribute('src')!==v.demo){audio.src=v.demo}
 audio.onloadedmetadata=null;audio.onerror=onError;audio.muted=!volumeOn;
 const loaded=()=>{if(id!==token)return;if(Number.isFinite(audio.duration))duration=audio.duration;audio.currentTime=pos*duration};
 if(audio.readyState>=1)loaded();else audio.onloadedmetadata=loaded;
 running=true;refreshPlay();audio.play().then(()=>{if(id===token)tick()}).catch(onError)
}
function seek(p){pos=clamp(p);if(!silent&&Number.isFinite(audio.duration))audio.currentTime=duration*pos;started=performance.now()-pos*duration*1000;draw()}
function toggle(){if(running)pause();else{updateInfo();start(false)}}
function quiet(){pause(true);silent=false;updateInfo();draw()}
function choose(c,user=true){
 if(!c)return;
 if(user&&trial&&running&&focus.key===c.key&&voice(c)&&!silent){pause(true);return}
 stopAlt();pause(true);focus=c;trial=true;silent=false;
 for(const n of $('grid').querySelectorAll('article'))n.classList.toggle('chosen',n.dataset.id===c.key);
 updateInfo();inspect();$('details').scrollTop=0;tracks();draw();
 if(user&&voice(c))start(false);
 else if(user&&style(c))start(true);
 else if(user&&effectPreview(c,.1))start(true)
}

const special={配音:'配音',文本:'字体',字幕:'字幕',特效:'工具'};
const quality=c=>c.key[0]==='A'?'8 kHz 低采样率，仅作试音。部分字音含混，正式旁白先试 K 系列。':c.key[0]==='K'?'24 kHz 中文离线合成。音高、速度与语调依据同一段样音估算，请复听数字和术语。':c.key==='V01'?'在本机离线生成配音，适用未公开的旁白。':'试听使用本机样音。新配音需联网，仅提交允许发送的文案。';
function delta(c){
 const group=slot(c),prev=$slot(group);
 if(c.bundle)return '将加入 '+c.bundle.length+' 张备选卡，保留已选主轨';
 if(plan.includes(c.key))return '已在本期 · 可点轨道上的 × 移除';
 if(group==='特效')return c.level==='source'?'仅加入备选，使用前需配置':'点击加入后可一起生成调用指令';
 return prev?'替换'+special[group]+'　'+prev.key+'　→　'+c.key:'加入'+special[group]+'轨　'+c.key
}
function inspect(){
 const c=focus,code=c.key,m=slot(c),v=voice(c),inPlan=plan.includes(code),favOn=fav.has(code);
 $('save').innerHTML=icon('收藏',16,favOn)+(favOn?'已收藏':'收藏');$('save').classList.toggle('active',favOn);
 let note=v?quality(c):font(c)?'可输入自己的文字试字。'+(c.font_missing?'此字体缺少「㎡」，可改写为“平方米”。':'已测试常用工程中文与数字。'):style(c)?(c.demo?'播放器展示组合效果，点下方按钮查看固定字体的 ASS 实渲样片。':'播放器为网页动效示意，最终版按本机 Overlay 参数与字幕时间渲染。'):c.template?'本机 Overlay 模板。预览区仅展示配音、字幕或同类效果示意。':'';
 let controls='';
 if(font(c)||style(c))controls=`<label class="control">预览字号<input aria-label="预览字号" type="range" id="size" min="65" max="155" step="5" value="${fontSize}"><output id="sizeNum">${fontSize}%</output></label>`;
 let extra='';
 if(v){
   extra=`<button data-action="listen">${icon('播放',13,true)}试听原句</button>`;
   if($slot('配音')&&$slot('配音')!==c)extra+=`<button data-action="compare">听原选 ${esc($slot('配音').key)}</button>`
 }
 if(c.key[0]==='N')extra+='<a href="./牛角上的问号.html#'+c.key+'">在专区查看与试听 ↗</a>';
 if(c.key[0]!=='N'&&c.demo&&/\.mp4$/i.test(c.demo))extra+='<button data-action="clip">播放实渲样片 ↗</button>';
 if(c.key==='V07')extra+='<button data-action="mix">试听压低配乐</button>';
 if(c.key[0]==='O'&&fx.length)extra+='<button data-action="subgroup">查看组内动效 →</button>';
 if(style(c))extra+='<button data-action="effect">重播字幕</button>';
 if(c.bundle)extra=c.bundle.map(k=>`<button data-jump="${k}">${k} ${esc(short(by[k]))}</button>`).join('');
 const paired=voice(c)&&c.pitchHz?`<dt>听感</dt><dd>${esc(c.gender+' · '+c.pitch+' · '+c.pace+' · '+c.variation)}</dd>`:'';
 const actual=c.url&&/^https:\/\/[a-z0-9.-]+\//i.test(c.url)?`<a href="${esc(c.url)}" target="_blank" rel="noopener noreferrer">查看来源 ↗</a>`:'';
 const state=(c.level==='source'&&!/需/.test(c.state)?'需配置 · ':'' )+c.state;
 if(c.type==='开发维护')note='仅供检查或开发工具使用，不产生画面效果。';
 if(c.bundle)note='点击下方编号查看单卡。整组加入时，已有的主轨优先，重复工具只保留一份。';
 if(!fx.length&&(voice(c)||font(c)))note+=' 仓库下载版的配音与字体可按说明恢复。';
 const details=[c.name,c.template&&'kind = '+c.template,c.how,c.params,c.file,c.detail,c.license].filter(Boolean).map(x=>esc(x)).join('\n');
 const when=c.template&&c.cues?`<dt>适合</dt><dd>${esc(c.cues)}</dd>`:'';
 $('details').innerHTML=`<code class="code">${code}</code><span class="badge ${c.level==='tested'?'ok':''}">${esc(state)}</span>
 <h2>${esc(c.zh)}</h2><p>${esc(c.use)}</p>
 ${extra?'<div class="actions">'+extra+'</div>':''}${controls}
 ${note?'<div class="note">'+esc(note)+'</div>':''}
 <dl>${paired}${when}<dt>需要</dt><dd>${esc(c.input)}</dd><dt>得到</dt><dd>${esc(c.output)}</dd><dt>注意</dt><dd>${esc(c.avoid)}</dd></dl>
 <details><summary>调用方法与来源</summary><div>${details}</div>${actual}</details>`;
 $('delta').textContent=delta(c);$('put').disabled=false;
 $('put').classList.toggle('applied',inPlan);$('put').textContent=c.bundle?'加入搭配':inPlan?'从本期移除':m!=='特效'&&$slot(m)?'替换'+special[m]:'＋ 加入本期';
 if($('size'))$('size').oninput=e=>{fontSize=Number(e.target.value);$('sizeNum').textContent=fontSize+'%';persist();draw()}
}
function tracks(){
 $('tracks').innerHTML=['配音','文本','字幕','特效'].map((n,i)=>{
  const arr=plan.map(k=>by[k]).filter(c=>slot(c)===n);
  const clips=arr.map(c=>`<div class="block ${c.key===focus.key?'current':''}" style="--clip:${['#135c60','#4b4378','#265887','#754d31'][i]}"><button class="focus" data-jump="${c.key}" title="查看 ${esc(c.zh)}"><code>${c.key}</code><span>${esc(short(c))}</span></button>${voice(c)?wave(c,205):''}<button class="x" data-remove="${c.key}" title="从本期移除 ${c.key}" aria-label="移除 ${c.key}">×</button></div>`).join('');
  return `<div class="track"><button data-shelf="${n}">${icon(n,16)}${['配音','字体','字幕','备选'][i]}</button><div class="tray ${i===3?'multi':''}">${clips}${!clips||i===3?'<button class="empty" data-shelf="'+(i===3?'方案':n)+'">＋ '+(i===3?'选搭配':'选'+special[n])+'</button>':''}</div></div>`
 }).join('');
 $('undo').disabled=!undoStack.length;$('clear').disabled=!plan.length;
 $('planNote').textContent=plan.length+' 项　·　'+(trial&&!focus.bundle&&!plan.includes(focus.key)?'正在试用 '+focus.key+'，尚未加入本期':'点卡片试用，确认后加入本期');
}
function updatePlan(next,reason){
 undoStack.push([...plan]);if(undoStack.length>40)undoStack.shift();plan=unique(next);persist();renderPlan();if(reason)tip(reason)
}
function renderPlan(){stopAlt();trial=plan.includes(focus.key);quiet();inspect();tracks();paint();draw()}
function put(c){
 if(c.bundle){
  const next=[...plan];let ignored=0;
  for(const k of c.bundle){
   if(!by[k]||next.includes(k))continue;
   let s=slot(by[k]);if(s!=='特效'&&next.some(x=>slot(by[x])===s)){ignored++;continue}next.push(k)
  }
  updatePlan(next,ignored?'已加入搭配，沿用已选主轨':'已加入搭配');return
 }
 if(plan.includes(c.key)){remove(c.key);return}
 const s=slot(c),before=$slot(s);
 const next=plan.filter(k=>s==='特效'||slot(by[k])!==s);
 updatePlan([...next,c.key],s!=='特效'&&before?before.key+' 已换为 '+c.key:'已加入 '+c.key)
}
function remove(k){updatePlan(plan.filter(p=>p!==k),'已移除 '+k)}
function favorite(k){fav.has(k)?fav.delete(k):fav.add(k);persist();nav();paint();inspect()}
function jump(key){
 const c=cards[key];if(!c)return;
 const n=voice(c)?'配音':font(c)?'文本':style(c)?'字幕':c.bundle?'方案':c.template?'特效':'全库';
 browse(n,c.template&&!style(c)?by[c.parent].zh:'全部',true);
 let i=active.indexOf(c);
 if(i>=limit){$('query').value=c.key;paint(true)}
 choose(c,false);
 const el=$('grid').querySelector('[data-id="'+key+'"]');if(el)$('results').scrollTop=el.getBoundingClientRect().top-$('results').getBoundingClientRect().top+$('results').scrollTop-35;
}
let alt=null;
function stopAlt(){if(alt){alt.pause();alt=null}}
function compareAudio(c){
 pause(true);stopAlt();const a=alt=new Audio(c.demo);alt.muted=!volumeOn;alt.onended=()=>{if(a===alt)stopAlt()};
 alt.play().then(()=>tip('播放 '+c.key+' · '+c.zh)).catch(()=>{if(a===alt)tip('请检查本机声音样例')})
}
function request(items,one=false){
 if(items.some(c=>c.key[0]==='N')){
  const use=items.filter(c=>!baseKeys.includes(c.key));
  const keep=items.filter(c=>baseKeys.includes(c.key));
  return ['调用 SPBZ，《牛角上的问号》专区。按编号查本机卡片，优先核对本期分镜、人物和科学依据。',...use.map(c=>c.key+' '+c.zh+' · '+c.use),...(keep.length?['工作台另列有 '+keep.map(c=>c.key).join('、')+'，如果是默认组合，沿用本系列声音和字幕。']:[]),'只使用本机已验证的相应功能，保留分轨、AI 合成标识和来源记录。'].join('\n')
 }
 let out=['调用 SPBZ 视频包装工具库。请在本机逐项按编号检索，先核对素材、运行环境、模型和授权。'];
 const chooseVoice=items.find(voice),chooseFont=items.find(font),chooseStyle=items.find(style);
 if(one){
  const c=items[0],s=slot(c),prev=$slot(s);
  out.push(s!=='特效'&&prev&&prev!==c?'请把'+special[s]+'从 '+prev.key+' '+prev.zh+' 换成 '+c.key+' '+c.zh+'，其余选择不变。':'请使用 '+c.key+' '+c.zh+'，保留其他已定的效果。')
 }else out.push('本期所选项目如下。未选的轨道沿用原方案，没有原方案时按文案和画面需要搭配。');
 if(!items.length)out.push('请按文案检索全库，先用样例验证选定工具。');
 for(const c of items){
  const line='• '+c.key+' '+c.zh+(c.template?' · Overlay kind='+c.template:'')+(c.level==='source'?'（仅候选，需先配置）':'');
  if(font(c))out.push(line+'。使用 '+c.file+'，字族 '+c.family+'，字重 '+c.weight+'。'+(c.font_missing?'留意缺字，必要时替换为“平方米”。':''));
  else if(voice(c))out.push(line+(c.model?'。'+c.model+' 说话人 sid='+c.sid+'，用 scripts/studio_voice.py --voice '+c.key+' 合成。':'。'+c.use));
  else if(/^C\d/.test(c.key))out.push(line+'。'+c.use+' 使用 scripts/studio_subs.py --style '+c.key+(chooseFont?' --font "'+chooseFont.file+'"':'')+'，按校准的 SRT 另存 ASS。');
  else out.push(line+'。'+strip(c.use)+'。输出 '+strip(c.output)+'。'+(c.type==='开发维护'?'仅供辅助检查，不添加画面。':''))
 }
 if(chooseVoice)out.push('更换声音后重新对齐停顿、画面和字幕，复听术语与数字，保留 AI 合成配音标识。'+(fact(chooseVoice).includes('在线')?'只提交允许联网的旁白。':'使用本机离线配音。'));
 if(chooseFont||chooseStyle)out.push('字幕预览字号 '+fontSize+'%，按实际画幅校准安全区。保留可编辑字幕，避免重叠。');
 if(items.some(c=>c.template||c.key[0]==='O'))out.push('按本机 L04 和最终的 SRT 编排可导入 JSON，检查层级、遮挡和起止时间。');
 out.push('文案与画幅以本次制作要求为准。请在独立工程中保存源文件和分轨，不覆盖原工程。');
 return out.join('\n').replace(/。+/g,'。')
}
async function copyText(t){
 try{await navigator.clipboard.writeText(t);return true}catch{
 const area=$('prompt').querySelector('textarea');
 if(!$('prompt').open)return false;area.focus();area.select();try{return document.execCommand('copy')}catch{return false}
 }
}
function showPrompt(t,hint='请确认编号后复制到制作视频的聊天。'){pause();$('prompt').querySelector('p').textContent=hint;stopAlt();$('prompt').querySelector('textarea').value=t;$('copyhint').textContent='可在上方编辑';$('prompt').showModal()}
$('make').onclick=()=>showPrompt(request(plan.map(k=>by[k])),trial&&!focus.bundle&&!plan.includes(focus.key)?'试用中的 '+focus.key+' 尚未加入本期。下方只包含已选项目，如需改用这张卡，请先关闭并点击「'+$('put').textContent+'」。':'以下指令依据本期轨道生成。核对编号后，复制到制作视频的聊天。');
$('copyOne').onclick=async()=>{const t=focus.bundle?'调用 SPBZ，使用「'+focus.zh+'」方案。'+focus.how+'\n'+request(focus.bundle.map(k=>by[k])):request([focus],true);if(await copyText(t))tip('已复制 '+focus.key+' 的调用指令');else showPrompt(t)};
$('copy').onclick=async()=>{$('copyhint').textContent=await copyText($('prompt').querySelector('textarea').value)?'已复制，可粘贴到制作聊天':'已选中，请按 Ctrl+C 复制'};
$('details').onclick=e=>{
 const a=e.target.closest('button');if(!a)return;if(a.dataset.jump){jump(a.dataset.jump);return}
 stopAlt();
 switch(a.dataset.action){
 case 'listen':choose(focus,false);start(false);break;
 case 'compare':compareAudio($slot('配音'));break;
 case 'mix':compareAudio(focus);break;
 case 'effect':choose(focus,false);start(true);break;
 case 'subgroup':browse('特效',focus.zh);break;
 case 'clip':{
  pause();const v=$('clip').querySelector('video');$('clip').querySelector('h2').textContent=focus.key+' '+focus.zh+' · T01 实渲样片';
  v.src=focus.demo;v.loop=true;v.onerror=()=>{$('clip').close();tip('请先在本机生成字幕样片')};$('clip').showModal();v.play().catch(()=>{});break
 }
 }
};
$('clip').onclose=()=>$('clip').querySelector('video').pause();
document.querySelectorAll('dialog .close').forEach(n=>n.onclick=()=>n.closest('dialog').close());
$('tabs').onclick=e=>{const b=e.target.closest('button');if(b)browse(b.dataset.tab)};
$('groups').onclick=e=>{const b=e.target.closest('button');if(b)browse(tab,b.dataset.group)};
$('grid').onclick=e=>{const a=e.target.closest('article');if(!a)return;if(e.target.closest('.star'))favorite(a.dataset.id);else choose(cards[a.dataset.id])};
$('tracks').onclick=e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset;if(a.jump)jump(a.jump);if(a.remove)remove(a.remove);if(a.shelf)browse(a.shelf)};
$('favs').onclick=()=>browse(tab==='收藏'?'配音':'收藏');$('save').onclick=()=>favorite(focus.key);
$('query').oninput=()=>paint(true);$('query').onkeydown=e=>{if(e.key==='Enter'&&active.length)choose(active[0]);if(e.key==='Escape'){$('query').value='';paint(true)}};
$('level').onchange=()=>paint(true);$('more').onclick=()=>{limit+=30;paint()};
$('nothing').onclick=()=>browse('全库');
$('put').onclick=()=>put(focus);$('clear').onclick=()=>updatePlan([],'本期轨道已清空，可撤销');
$('reset').onclick=()=>{fontSize=100;custom='';$('sample').value='';updatePlan(baseKeys.filter(k=>by[k]),'已恢复默认组合');jump('V02')};
$('undo').onclick=()=>{if(undoStack.length){plan=undoStack.pop();persist();renderPlan();tip('已撤销上次选卡')}};
$('play').onclick=toggle;$('seek').oninput=e=>seek(+e.target.value/1000);
$('ruler').onclick=e=>{const r=$('ruler').getBoundingClientRect();seek((e.clientX-r.left)/r.width)};
$('mute').onclick=()=>{volumeOn=!volumeOn;audio.muted=!volumeOn;if(alt)alt.muted=!volumeOn;refreshPlay()};
$('repeat').onclick=()=>{loop=!loop;refreshPlay()};
$('ratio').onclick=()=>{ratio=ratio==='16∶9'?'9∶16':'16∶9';persist();draw()};
$('backdrop').onclick=toggle;$('expand').onclick=()=>{$('viewer').classList.toggle('big')};
$('sample').oninput=e=>{custom=e.target.value.trim();updateInfo();draw();if(tab==='文本')paint()};
$('original').onclick=()=>{custom='';$('sample').value='';quiet();paint()};
document.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]'))return;
 if(e.key==='Escape'){$('viewer').classList.remove('big');stopAlt();pause();return}
 if(e.target.closest('input,textarea,select'))return;
 if(e.key==='/'){e.preventDefault();$('query').focus()}
 if(e.code==='Space'&&focus.key[0]!=='N'&&!e.target.closest('button')){e.preventDefault();toggle()}
 if(e.ctrlKey&&e.key==='z'){e.preventDefault();$('undo').click()}
});
$('lens').innerHTML=icon('查找',15);$('expand').innerHTML=icon('放大',16);
$('make').innerHTML=icon('指令',15)+'生成调用指令';$('undo').innerHTML=icon('返回',15)+'撤销';
$('legacy').innerHTML=icon('全库',15)+'清单版';
let fontsCSS=document.createElement('style');fontsCSS.textContent=all.filter(font).map(c=>`@font-face{font-family:Face${c.key};src:url("./${encodeURI(c.file)}");font-display:swap}`).join('\n');document.head.appendChild(fontsCSS);
nav();paint(true);updateInfo();inspect();tracks();refreshPlay();draw();
if(location.hash==='#overlay')browse('特效');else if(/^#[a-z]\d+$/i.test(location.hash))jump(location.hash.slice(1).toUpperCase());
