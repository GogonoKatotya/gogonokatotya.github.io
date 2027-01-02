# 公開版「リンデンブルク戦記」を実際のタップで動かす確認。d は js/tap/goto/shot/reload を持つ操作役。
import json,time,random
URL='https://gogonokatotya.github.io/lindenburg/'
class Stop(Exception):pass
HOOK="""if(!window.__E){window.__E=[];addEventListener('error',e=>__E.push(e.message?('js: '+e.message+' @'+(e.filename||'').split('/').pop()+':'+e.lineno):('読込失敗: '+((e.target&&(e.target.src||e.target.href))||'?').slice(0,160))),true);addEventListener('unhandledrejection',e=>__E.push('promise: '+String(e.reason).slice(0,200)));}
const f=document.getElementById('battle');if(f&&f.contentWindow&&!f.contentWindow.__E){const w=f.contentWindow;w.__E=window.__E;w.addEventListener('error',e=>w.__E.push('戦闘 '+(e.message?e.message+':'+e.lineno:'読込失敗 '+((e.target&&(e.target.src||e.target.href))||'?').slice(0,120))),true);w.addEventListener('unhandledrejection',e=>w.__E.push('戦闘 promise: '+String(e.reason).slice(0,200)));}"""
LAYOUT="""const out=[];const chk=(doc,ox,oy,tag,k=1)=>{const W=innerWidth,H=innerHeight;for(const e of doc.querySelectorAll('button,#msg,#dialog,h1,h2,.card')){
 const s=doc.defaultView.getComputedStyle(e);let op=1;for(let p=e;p;p=p.parentElement)op*=+doc.defaultView.getComputedStyle(p).opacity;if(s.visibility!=='visible'||op<.05||!e.getClientRects().length)continue;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
 const x=r.left*k+ox,y=r.top*k+oy,rw=r.width*k,rh=r.height*k,cx=x+rw/2,cy=y+rh/2;
 const top=doc.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(cx>0&&cx<W&&cy>0&&cy<H&&!(top&&(e.contains(top)||top.contains(e))))continue;
 let sc=false;for(let p=e.parentElement;p;p=p.parentElement){const ps=doc.defaultView.getComputedStyle(p);if(/(auto|scroll)/.test(ps.overflowY+ps.overflowX)&&(p.scrollHeight>p.clientHeight+2||p.scrollWidth>p.clientWidth+2)){sc=true;break;}}if(sc)continue;
 const nm=tag+(e.id?'#'+e.id:'')+' 「'+(e.textContent||'').trim().replace(/\\s+/g,' ').slice(0,16)+'」';
 if(x<-2||x+rw>W+2||y<-2||y+rh>H+2)out.push('画面外 '+nm+' '+[x,y,x+rw,y+rh].map(Math.round)+' / '+[W,H]);
 if(e.tagName==='BUTTON'&&(e.scrollWidth>e.clientWidth+3||e.scrollHeight>e.clientHeight+6)&&s.overflow!=='visible')out.push('文字あふれ '+nm);}};
 chk(document,0,0,'');const f=document.getElementById('battle');if(f&&f.contentDocument&&f.contentDocument.body){const r=f.getBoundingClientRect();chk(f.contentDocument,r.left,r.top,'戦闘 ',r.width/f.contentWindow.innerWidth);}return [...new Set(out)];"""
BW="const w=document.getElementById('battle')&&document.getElementById('battle').contentWindow;"
class T:
  def __init__(s,d,name,log):s.d=d;s.name=name;s.out=log;s.n=0;s.t0=time.time();s.errs=[];s.lay={};s.res={}
  def log(s,*a):m='[%5.0fs %s] '%(time.time()-s.t0,s.name)+' '.join(str(x) for x in a);print(m,flush=True);s.out.append(m)
  def js(s,c,*a):return s.d.js(c,*a)
  def drain(s):
    try:
      for e in s.js(HOOK+"const r=window.__E.splice(0);return r;") or []:
        if e not in s.errs:s.errs.append(e);s.log('★エラー',e)
    except Stop:raise
    except Exception as x:s.log('状態を読めない:',str(x)[:200]);raise
  def shot(s,tag,lay=True):
    s.n+=1;s.d.shot('%s_%02d_%s'%(s.name,s.n,tag))
    if lay:
      for m in s.js(LAYOUT) or []:
        if m not in s.lay:s.lay[m]=tag;s.log('▲配置',tag,m)
    s.drain()
  def rect(s,sel):return s.js("const e=[...document.querySelectorAll(arguments[0])].find(e=>{const r=e.getBoundingClientRect();if(!(r.width>1&&r.height>1&&getComputedStyle(e).visibility==='visible'))return false;const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return t&&(e.contains(t)||t.contains(e)&&t.tagName!=='BODY')});if(!e)return null;const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]",sel)
  def tap(s,sel,to=15,pause=.5,quiet=0):
    e=time.time()+to
    while True:
      r=s.rect(sel)
      if r:
        time.sleep(.15);r2=s.rect(sel)
        if r2 and abs(r[0]-r2[0])<1 and abs(r[1]-r2[1])<1:break
      if time.time()>e:
        if not quiet:s.shot('見つからない',False)
        raise Stop('ボタンが出てこない: '+sel)
      time.sleep(.3)
    s.d.tap(*r);time.sleep(pause)
  def wait(s,cond,to=30,what=''):
    e=time.time()+to
    while time.time()<e:
      if s.js('return !!('+cond+')'):return True
      time.sleep(.3)
    s.shot('待ち切れ',False);raise Stop('待っても変わらない: '+(what or cond))
  def step(s,name,fn):
    s.log('==',name)
    try:r=fn();s.res[name]='OK'+(' '+str(r) if r else '')
    except Stop as x:s.res[name]='NG '+str(x)
    except Exception as x:s.res[name]='NG(操作側) '+type(x).__name__+' '+str(x)[:300]
    s.log('--',name,s.res[name]);return s.res[name].startswith('OK')
  def soft(s,sel,pause):
    try:s.tap(sel,to=1,pause=pause,quiet=1)
    except Stop:pass
  # 会話を進める。止める条件 until（JS）になるまで
  def talk(s,until,to=120,shots=()):
    e=time.time()+to;seen=0;last=None;same=0
    while time.time()<e:
      st=s.js("const q=x=>document.querySelector(x);const vis=e=>e&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible';if("+until+")return {u:1};const c=[...document.querySelectorAll('#choices button,#choices>*')].find(vis);const m=q('#msg');return {c:!!c,tut:!!q('#tut.on'),ask:!!q('#ask.on'),f:q('#fade').classList.contains('on'),m:vis(m)?m.querySelector('.txt').textContent:null,menu:!!q('#menu.on'),nar:m.classList.contains('nar')}")
      if st.get('u'):return seen
      if st['c']:
        if 'choice' in shots:s.shot('選択肢');shots=[x for x in shots if x!='choice']
        s.tap('#choices button,#choices>*',pause=.8)
      elif st['ask']:s.tap('#ask button[data-v="1"]')
      elif st['menu']:s.tap('#mclose')
      elif st['tut']:s.tap('#tut .card')
      elif st['m'] is not None and not st['f']:
        if st['m']!=last:seen+=1;last=st['m']
        if not st['nar'] and 'talk' in shots and len(st['m'])>6:s.shot('会話');shots=[x for x in shots if x!='talk']
        s.soft('#msg .txt',.12)
      else:time.sleep(.4)
    s.shot('会話が進まない',False);raise Stop('会話が進まない（最後の台詞：%s）'%last)
  def boot(s):
    s.wait("document.readyState==='complete'&&document.querySelector('#tap')",90,'ページの読み込み');s.drain();time.sleep(4.5)
  def start(s):
    for k in range(4):
      if s.rect('#tap'):s.tap('#tap',pause=2)
      if s.js("return document.querySelector('#start').classList.contains('menu')"):
        if k:s.log('%d回目のタップで始まった'%(k+1))
        time.sleep(1.5);return
    s.shot('始まらない',False);raise Stop('タップしても始まらない')
  # ---- 4か所
  def title(s):
    s.d.goto(URL);s.boot()
    s.log('環境',json.dumps(s.js("const v=visualViewport;return {ua:navigator.userAgent,inner:[innerWidth,innerHeight],vv:[v.width,v.height],dpr:devicePixelRatio,screen:[screen.width,screen.height],coarse:matchMedia('(pointer:coarse)').matches}"),ensure_ascii=False))
    s.shot('起動');s.start();s.shot('タイトル')
    s.log('音の状態',s.js("try{return 'AudioContext='+AC.state}catch(e){return '読めない '+e.message}"))
    s.tap('#m-top [data-go="m-gal"]');s.shot('ギャラリー');s.log('イベントCGの項目',s.js("return document.querySelector('#bCG').getClientRects().length?'あり':'なし（未解放）'"));s.tap('#bBoss',pause=1);s.shot('ボスチャレンジ');s.tap('#bsv .gback')
    s.tap('#m-gal .t-back');s.tap('#tsys',pause=.8);s.shot('システム');s.tap('#optx')
  def prologue(s):
    s.tap('#go',pause=1)
    if s.js("return !!document.querySelector('#htip.on')"):
      s.shot('ホーム画面の案内');s.tap('#htip .skip');s.shot('ブラウザのまま遊ぶ前');s.tap('#htip .start')
    else:s.log('ホーム画面の案内は出なかった')
    s.log('案内のあと')
    s.wait("document.querySelector('#pro').classList.contains('on')&&!document.querySelector('#tfade.on')",15,'プロローグ');time.sleep(3.5);s.shot('プロローグ')
    g="return parseFloat((document.querySelector('#pscroll').style.transform.match(/-?[\\d.]+px/)||['0'])[0])";e=time.time()+90;y0=None
    while time.time()<e:
      y=s.js(g)
      if y0 is None and y<-1:y0=y;ty=time.time()
      if y0 is not None and y<y0-120:break
      time.sleep(1)
    else:s.shot('文章が流れない',False);raise Stop('文章が流れない（位置 %s→%s）'%(y0,s.js(g)))
    s.log('文章の流れる速さ 毎秒%.0fpx'%((y0-y)/(time.time()-ty)));s.shot('プロローグ2')
    s.soft('#pskip',1.2);s.shot('章の題',False)
    s.wait("document.querySelector('#ext').classList.contains('on')",15,'宿舎の外観')
    n=s.talk("q('#map').classList.contains('on')",90);time.sleep(1.5);s.shot('宿舎マップ')
    s.wait("document.querySelector('#adv').classList.contains('on')",60,'マップから玄関へ')
    s.talk("q('#stage .st')&&vis(m=q('#msg'))&&!m.classList.contains('nar')".replace('m=',''). replace('&&!m.','&&!q("#msg").'),90);time.sleep(1.2);s.shot('玄関の会話');return '台詞%d'%n
  def line(s):
    e=time.time()+20
    while time.time()<e:
      if s.js("return document.querySelector('#msg .nx').style.visibility!=='hidden'&&document.querySelector('#msg .txt').textContent.length>0"):break
      time.sleep(.5)
    return s.js("return document.querySelector('#msg .txt').textContent")
  def save(s):
    for _ in range(3):s.tap('#msg .txt',pause=.5)
    if s.js("return !!document.querySelector('#choices').children.length"):s.tap('#choices button,#choices>*',pause=1)
    a=s.line();s.tap('#sl');s.shot('セーブ画面');s.tap('#slots .slot[data-k="1"]');s.shot('セーブの確認');s.tap('#cfyes',pause=.6);s.shot('セーブ後');s.tap('#mclose')
    s.d.goto('https://gogonokatotya.github.io/');time.sleep(2);s.d.goto(URL);s.boot();s.start();s.tap('#loadstart',pause=.8);s.shot('ロード画面')
    s.tap('#slots .slot[data-k="1"]');s.tap('#cfyes',pause=3)
    s.wait("document.querySelector('#adv').classList.contains('on')&&!document.querySelector('#fade').classList.contains('on')&&document.querySelector('#msg .txt').textContent",20,'ロード後の画面');time.sleep(1);b=s.line();s.shot('ロード後')
    if a!=b:raise Stop('台詞が違う：セーブ時「%s」→ロード後「%s」'%(a,b))
    return '同じ台詞に戻った「%s」'%a[:20]
  def bs(s):
    return s.js(BW+"if(!w||!w.document.getElementById('board'))return null;try{return JSON.parse(w.eval(`JSON.stringify((()=>{const n=tutNeed(),d=dialogOpen();const u=S.units.map(v=>({id:v.id,side:v.side,x:v.x,y:v.y,hp:v.hp,max:v.max,acted:!!v.acted}));return {turn:S.turn,phase:S.phase,mode:S.mode,sel:S.sel,busy:!!S.busy,stage:STAGE,dlg:d,line:d?S.dlg[0][1]:'',tut:n,units:u,over:!document.getElementById('over').classList.contains('hidden'),hud:document.getElementById('bar').classList.contains('hidden')}})())`))}catch(e){return {bad:String(e)}}")
  def btap(s,sel,txt=None,pause=.5):
    r=s.js(BW+"""const fr=document.getElementById('battle').getBoundingClientRect();const e=[...w.document.querySelectorAll(arguments[0])].find(e=>(!arguments[1]||e.textContent.trim().startsWith(arguments[1]))&&!e.disabled&&e.getClientRects().length);if(!e)return null;if(e.closest('.hs'))e.scrollIntoView({inline:'center',block:'nearest'});let r=e.getBoundingClientRect();let sc=0;if(r.top+r.height/2>w.innerHeight-6||r.top<0){e.scrollIntoView({block:'center'});r=e.getBoundingClientRect();sc=1;};const k=fr.width/w.innerWidth;return [fr.left+(r.left+r.width/2)*k,fr.top+(r.top+r.height/2)*k,sc,e.textContent.trim().slice(0,14)]""",sel,txt)
    if not r:return False
    if r[2]:
      m='スクロールしないと押せない 戦闘「%s」'%r[3]
      if m not in s.lay:s.lay[m]='戦闘';s.log('▲配置',m);s.shot('スクロール後',False)
      time.sleep(.3)
    s.d.tap(r[0],r[1]);time.sleep(pause);return True
  def tile(s,x,y,pause=.5):
    r=s.js(BW+"const fr=document.getElementById('battle').getBoundingClientRect(),k=fr.width/w.innerWidth,bd=w.document.getElementById('board');const [a,b]=w.eval('[W,H]');let q=bd.getBoundingClientRect();const ty=q.top+(arguments[1]+.5)*q.height/b;if(ty<8||ty>w.innerHeight-8){w.scrollBy(0,ty-w.innerHeight/2);q=bd.getBoundingClientRect();}return [fr.left+(q.left+(arguments[0]+.5)*q.width/a)*k,fr.top+(q.top+(arguments[1]+.5)*q.height/b)*k]",x,y)
    s.d.tap(*r);time.sleep(pause)
  def battle(s,limit=780,resume_at=2):
    s.js("const K='v7-ch1-save',a=JSON.parse(localStorage.getItem(K)||'{}');const ver=(a['1']||a.a||{}).ver;a.a={ver,scene:'sortie',step:0,log:[],aff0:{nasha:3,harold:0,celes:3,mina:0},when:Date.now(),label:'出撃',line:''};localStorage.setItem(K,JSON.stringify(a));return ver")
    s.d.goto(URL);s.boot();s.start();s.tap('#loadstart',pause=.8);s.tap('#slots .slot[data-k="a"]');s.tap('#cfyes',pause=5);s.shot('街道')
    s.talk("q('#prep.on')",120);time.sleep(1.5);s.shot('出撃準備');s.tap('#plist .prow',pause=1);s.shot('隊員の詳細');s.tap('#pdx');s.tap('#pgo',pause=1)
    t=time.time()+60
    while time.time()<t:
      b=s.bs()
      if b and 'bad' not in b and not s.js("return document.querySelector('#fade').classList.contains('on')"):break
      time.sleep(.5)
    else:s.shot('戦闘が始まらない',False);raise Stop('戦闘が始まらない %s'%b)
    s.drain();time.sleep(1.5);s.shot('戦闘');return s.play(limit,resume_at)
  def play(s,limit,resume_at):
    end=time.time()+limit;turn=0;seen=set();resumed=False;stuck=0;prev=None;hpx={}
    while time.time()<end:
      if s.js("return !!document.querySelector('#bres')"):s.shot('戦闘の結果');return '勝利（ターン%d、途中再開%s）'%(turn,'OK' if resumed else '未確認')
      b=s.bs()
      if b is None:
        if s.js("return document.querySelector('#adv').classList.contains('on')"):return '勝利'
        time.sleep(.5);continue
      if 'bad' in b:time.sleep(.5);continue
      key=json.dumps([b['turn'],b['phase'],b['mode'],b['sel'],b['line'],b['units']])
      if key==prev:stuck+=1
      else:stuck=0;prev=key
      if stuck>40:s.shot('戦闘が止まった',False);s.log('下の画面',s.js(BW+"return [...w.document.querySelectorAll('html,body,#app,#lower,#sheet,#actions,#actions button')].map(e=>{const r=e.getBoundingClientRect();return (e.id||e.tagName)+' y'+Math.round(r.top)+'-'+Math.round(r.bottom)+' 高'+e.clientHeight+'/'+e.scrollHeight+' '+w.getComputedStyle(e).overflowY}).join(' | ')+' 枠'+w.innerHeight"));raise Stop('戦闘が止まった %s'%key[:300])
      if b['turn']!=turn or b['stage'] not in seen:
        turn=b['turn'];s.log('戦闘%d ターン%d'%(b['stage'],turn),' '.join('%s:%d/%d'%(u['id'],u['hp'],u['max']) for u in b['units'] if u['hp']>0));s.drain()
        if b['stage'] not in seen and len(seen):seen.add(b['stage']);s.shot('戦闘%d'%b['stage'])
        seen.add(b['stage'])
      if b['over']:
        s.shot('敗北');s.log('負けたので再挑戦');s.btap('#againBtn',pause=2);continue
      if b['dlg']:
        if 'dlg' not in seen:seen.add('dlg');s.shot('戦闘の会話')
        s.btap('#dialog .line',pause=.15) or s.btap('#dialog');continue
      if b['phase']!='player' or b['busy'] or b['mode']=='anim':
        time.sleep(.4);continue
      n=b['tut'];al=[u for u in b['units'] if u['side']=='A' and u['hp']>0];en=[u for u in b['units'] if u['side']=='E' and u['hp']>0]
      by={u['id']:u for u in b['units']}
      if n:
        k=n['t']
        if k in('sel','target'):s.tile(by[n['id']]['x'],by[n['id']]['y'])
        elif k=='move':s.tile(n['x'],n['y'],pause=1)
        elif k=='btn':
          if 'act' not in seen:seen.add('act');s.shot('行動の選択')
          s.btap('#actions button',n['l'])
        elif k=='end':s.btap('#endBtn',pause=1) or s.btap('#earlyEnd')
        else:raise Stop('知らない案内 %s'%n)
        continue
      if not resumed and turn>resume_at and not b['sel'] and not any(u['acted'] for u in al):
        resumed=True;before=(turn,[(u['id'],u['hp']) for u in b['units']])
        s.log('途中で開き直す');s.d.goto('https://gogonokatotya.github.io/');time.sleep(2);s.d.goto(URL);s.boot();s.start();s.shot('途中再開のボタン');s.tap('#brsm',pause=5)
        t=time.time()+40
        while time.time()<t:
          b=s.bs()
          if b and 'bad' not in b:break
          time.sleep(.5)
        time.sleep(1.5);s.shot('途中から再開');after=(b['turn'],[(u['id'],u['hp']) for u in b['units']])
        if before!=after:s.errs.append('途中再開で状態が違う');s.log('★途中再開で状態が違う',before,after)
        continue
      todo=[u for u in al if not u['acted']]
      if not b['sel']:
        if not todo:
          if not s.btap('#endBtn',pause=1):time.sleep(.5)
          continue
        u=sorted(todo,key=lambda u:['celestia','nasha','noa'].index(u['id']) if u['id'] in('celestia','nasha','noa') else 9)[0];s.tile(u['x'],u['y']);continue
      u=by[b['sel']]
      if b['mode']=='move':
        # 攻撃が届くマス、なければ敵に近いマス
        g=s.js(BW+"return JSON.parse(w.eval(`JSON.stringify((()=>{const u=selU(),E=S.units.filter(v=>v.side==='E'&&v.hp>0);let b=null,bs=1e9;for(const kk of [...reach(u,S).keys(),u.x+','+u.y]){const [x,y]=kk.split(',').map(Number);const o=at(S,x,y);if(o&&o!==u)continue;const bad=S.tele&&S.tele.tiles&&S.tele.tiles.some(t=>t[0]===x&&t[1]===y)?50:0;const d=Math.min(...E.map(e=>Math.abs(e.x-x)+Math.abs(e.y-y)));const s=(d>=u.rmin&&d<=u.rmax?0:d>u.rmax?d:9)+bad-(d<=u.rmax?d*.1:0);if(s<bs){bs=s;b=[x,y]}}return b})())`))")
        if g==[u['x'],u['y']]:
          if not s.btap('#actions button','その場で行動'):s.tile(*g)
        else:s.tile(*g,pause=1)
        continue
      if b['mode']=='act':
        low=[a for a in al if a['hp']<a['max']*.55]
        if u['id']=='nasha' and low and s.btap('#actions button','癒しの祈り'):continue
        if u['id']=='celestia' and s.btap('#actions button','薙ぎ払い'):continue
        if s.btap('#actions button','光の矢' if u['id']=='nasha' else '攻撃'):continue
        s.btap('#actions button','待機');continue
      if b['mode']=='sweep':s.btap('#actions button','この向き',pause=1);continue
      if b['mode'] in('target','skill'):
        g=s.js(BW+"return JSON.parse(w.eval(`JSON.stringify((()=>{const l=targetsFor(selU(),S.mode==='target'?'attack':S.skill).sort((a,b)=>a.hp/a.max-b.hp/b.max)[0];return l?[l.x,l.y]:null})())`))")
        if g:s.tile(*g,pause=1)
        else:s.btap('#actions button','キャンセル')
        continue
      if b['mode']=='confirm':s.btap('#actions button','使う');continue
      time.sleep(.3)
    s.shot('時間切れ');return '最後までは未完（ターン%dまで問題なし、途中再開%s）'%(turn,'OK' if resumed else '未確認')
  # ---- 会話の文字送りと折り返し（2026-12-21 追加）。玄関でナーシャに会ってから、執務室（ハロルド）の手前まで
  MON="""if(!window.__M){window.__M={lines:[],moved:0};let key=null,prev=null,cur=null;setInterval(()=>{const el=document.querySelector('#msg .txt');if(!el)return;const t=el.textContent;
   if(!t||!el.classList.contains('phr'))return;const sp=[...el.querySelectorAll('span span')];if(t!==key){key=t;prev=null;
    const m=document.querySelector('#msg').getBoundingClientRect();const L=[];let ly=null,c='';for(const e of sp){const y=Math.round(e.getBoundingClientRect().top);if(ly!==null&&Math.abs(y-ly)>5){L.push(c);c='';}ly=y;c+=e.textContent;}L.push(c);
    cur={t,L,moved:0,wide:el.scrollWidth>el.clientWidth+1,out:m.bottom>innerHeight+1||m.top<0,box:[Math.round(m.top),Math.round(m.bottom),innerHeight]};__M.lines.push(cur);}
   const r=sp.map(e=>e.classList.contains('un')?null:(b=>[b.left,b.top])(e.getBoundingClientRect()));
   if(prev&&cur&&!cur.moved)for(let i=0;i<r.length;i++)if(r[i]&&prev[i]&&(Math.abs(r[i][0]-prev[i][0])>1||Math.abs(r[i][1]-prev[i][1])>1)){cur.moved=1;__M.moved++;break;}prev=r;},16);}return [typeof PHR,typeof PHR=='object'&&PHR.phrases('まずは、ハロルド団長にご挨拶なさってください。').join('|')]"""
  def greet(s):
    s.log('折り返しの部品',s.js(s.MON));e=time.time()+300;last=None;n=0;mid=0
    while time.time()<e:
      st=s.js("const q=x=>document.querySelector(x);return {map:!!q('#map.on'),loc:(q('#loc')||{}).textContent||'',c:!!q('#choices').children.length,f:q('#fade').classList.contains('on'),t:q('#msg .txt').textContent,typing:q('#msg .nx').style.visibility==='hidden',vis:getComputedStyle(q('#msg')).visibility==='visible'}")
      if st['map'] or '執務室' in st['loc']:break
      if st['c']:
        try:s.tap('#choices button',to=3,pause=1,quiet=1);s.log('選択肢を選んだ')
        except Stop:s.log('選択肢は時間切れ')
        continue
      if st['f'] or not st['vis'] or not st['t']:time.sleep(.3);continue
      if st['t']!=last:
        last=st['t'];n+=1
        if st['typing'] and len(st['t'])>=18 and mid<3:mid+=1;s.shot('文字送りの途中',False)
      if st['typing']:time.sleep(.15);continue
      if n<=12:s.shot('台詞%02d'%n)
      time.sleep(.4);s.tap('#msg .txt',pause=.3)
    else:s.shot('止まった',False);s.log('ハロルドの手前まで進まない（最後の台詞：%s）'%last)
    time.sleep(1.5);s.shot('執務室へのマップ');s.drain()
    M=s.js("return window.__M")
    for l in M['lines']:s.log('台詞','／'.join(l['L']),'【動いた】' if l['moved'] else '','【横にはみ出し】' if l['wide'] else '','【画面外】%s'%l['box'] if l['out'] else '')
    bad=[l['t'] for l in M['lines'] if l['moved'] or l['wide'] or l['out']]
    if bad:raise Stop('問題のある台詞 %d：%s'%(len(bad),' / '.join(x[:20] for x in bad)))
    return '台詞%d、文字が動いた台詞0、はみ出し0'%len(M['lines'])
  def run(s,limit=780):
    s.d.goto(URL);s.boot();s.log('環境',json.dumps(s.js("return {ua:navigator.userAgent,inner:[innerWidth,innerHeight],dpr:devicePixelRatio}"),ensure_ascii=False));s.start()
    if s.step('プロローグ',s.prologue):s.step('玄関〜ハロルドの手前',s.greet)
    s.log('まとめ',json.dumps({'結果':s.res,'エラー':s.errs,'配置':s.lay},ensure_ascii=False,indent=1))
  def run_full(s,limit=780):
    s.step('タイトル',s.title) 
    if s.step('プロローグ',s.prologue):s.step('セーブとロード',s.save)
    s.step('第一章の戦闘',lambda:s.battle(limit))
    s.log('まとめ',json.dumps({'結果':s.res,'エラー':s.errs,'配置':s.lay},ensure_ascii=False,indent=1))
