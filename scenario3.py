# 第三章（2027-01-02 公開）を実際のタップで進める確認。MODE a=会話（会議〜夜）、b=魔獣戦→ラウム戦→章の終わり
import json,time,random
import scenario
from scenario import Stop,URL,BW
T0=scenario.T
MARKS=[[120, 760], [120, 960], [122, 150], [125, 375], [180, 1080], [330, 375], [500, 720], [595, 125], [660, 390], [665, 1055], [880, 1145], [880, 390], [880, 720], [880, 860]]
ST="""const q=x=>document.querySelector(x),on=x=>!!q(x+'.on'),vis=e=>e&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible';const cb=q('#choices .cbox');
const sv=(()=>{try{return JSON.parse(localStorage.getItem('v7-ch1-save')).a||{}}catch(e){return {}}})();return {sc:sv.scene,st:sv.step,loc:q('#loc').textContent,end:!!q('#nextready'),conf:on('#confirm')?q('#cft').textContent:null,sup:!!q('#supw'),let3:!!q('.letter3'),tut:on('#tut'),ask:on('#ask'),bres:!!q('#bres'),bat:!!q('#battle'),prep:on('#prep'),
 ch:cb&&!cb.classList.contains('ready')&&vis(cb)?[...cb.querySelectorAll('.copt')].map(x=>x.textContent):null,map:on('#map')&&!on('#fade')&&!on('#banner'),tod:q('#tod').textContent,
 fade:on('#fade'),adv:on('#adv'),t:vis(q('#msg'))?q('#msg .txt').textContent:'',typing:q('#msg .nx').style.visibility==='hidden'}"""
LABEL={'nasha':['癒しの祈り'],'celestia':['薙ぎ払い'],'ada':['高圧縮カノン砲'],'theo':[],'noa':[]}
class T(T0):
  def load3(s,scene,aff):
    s.d.goto(URL);s.boot()
    s.js("localStorage.clear();const a={a:{ver:'ch2-36',scene:arguments[0],step:0,log:[],aff0:arguments[1],when:Date.now(),label:'確認用',line:''}};localStorage.setItem('v7-ch1-save',JSON.stringify(a));",scene,aff)
    s.enter("s.tap('#loadstart',pause=.8);s.tap('#slots .slot[data-k=\"a\"]');s.tap('#cfyes',pause=3)")
  def enter(s,act):
    s.d.goto('https://gogonokatotya.github.io/');time.sleep(1);s.d.goto(URL);s.boot();s.start();exec(act);s.js(s.MON)
  def mon(s):
    for l in s.js("return window.__M?window.__M.lines.splice(0,Math.max(0,window.__M.lines.length-1)):[]") or []:
      s.nl+=1
      if l['moved'] or l['wide'] or l['out']:s.badl.append(l);s.log('▲台詞','／'.join(l['L']),'動いた' if l['moved'] else '','横はみ出し' if l['wide'] else '','画面外%s'%l['box'] if l['out'] else '')
  def maptap(s,st):
    s.shot('マップ');seen=[]
    for final in (0,1):
      for mx,my in MARKS:
        r=s.js("const c=document.querySelector('#mapcv'),r=c.getBoundingClientRect(),w=document.querySelector('#watch').getBoundingClientRect();let T=Math.max(0,w.bottom-r.top)+6;if(T>r.height*.4)T=0;const sc=Math.min(r.width/MW,(r.height-T)/MH);return [r.left+(r.width-MW*sc)/2+arguments[0]*sc,r.top+T+Math.max(0,(r.height-T-MH*sc)/2)+arguments[1]*sc]".replace('MW','1024').replace('MH','1535'),mx,my)
        s.d.tap(*r);time.sleep(.35);a=s.js("return document.querySelector('#ask.on')?document.querySelector('#ask .ai').innerText.replace(/\\s+/g,' '):null")
        if not a:continue
        if a not in seen:seen.append(a)
        if not final and (a in s.been or '隊長室' in a):s.soft('#ask button[data-v="0"]',.4);continue
        s.been.add(a);s.log('マップ 行き先',seen,'→',a);s.shot('行き先の確認');s.soft('#ask button[data-v="1"]',1)
        e=time.time()+25
        while time.time()<e and s.js("return document.querySelector('#map').classList.contains('on')&&!document.querySelector('#fade').classList.contains('on')"):time.sleep(.3)
        time.sleep(1);return
    raise Stop('マップの行き先を押せない')
  def go3(s,stop,limit):
    end=time.time()+limit;last=None;same=time.time();lc=None;lm=0;s.nl=getattr(s,'nl',0);s.badl=getattr(s,'badl',[]);s.been=getattr(s,'been',set());n=0;cs=0
    while time.time()<end:
      st=s.js(ST)
      if stop(st):s.mon();return st
      key=json.dumps([st['sc'],st['st'],st['t'],st['ch'],st['map'],st['bat']],ensure_ascii=False)
      if key!=last:last=key;same=time.time()
      elif time.time()-same>15 and st['t'].startswith('顔じゅうを煤で'):
        s.pv=getattr(s,'pv',0)+1;s.log('予告の間 %d秒'%(time.time()-same));s.shot('予告%d'%s.pv,False);time.sleep(9)
        if time.time()-same>300:raise Stop('予告のあと進まない')
      elif time.time()-same>75:s.shot('止まった',False);raise Stop('75秒進まない '+key[:300])
      k=(st['sc'],st['loc'])
      if k!=lc and st['adv'] and not st['fade'] and st['t'] and not st['typing']:
        lc=k;s.mon();s.drain();s.log('場面',*k);s.shot('%s_%s'%(st['sc'],st['loc'].split('　')[-1]))
      if st['conf']:
        s.shot('確認');s.tap('#cfno',pause=.8)
      elif st['sup'] or st['let3']:time.sleep(1);s.shot('手紙など');s.soft('#supw,.letter3',1)
      elif st['tut']:s.soft('#tut .card',.5)
      elif st['ask']:s.soft('#ask button[data-v="1"]',1)
      elif st['bres']:time.sleep(.7);s.soft('#bresok',.8)
      elif st['prep']:time.sleep(1);s.shot('出撃準備');s.soft('#pgo',1)
      elif st['ch']:
        cs+=1
        if cs<=6:s.shot('選択肢')
        try:s.tap('#choices .copt',to=3,pause=.8,quiet=1)
        except Stop:s.log('選択肢は時間切れ',st['ch'])
      elif st['map']:time.sleep(.8);s.maptap(st)
      elif st['adv'] and st['t'] and not st['fade'] and not st['bat']:s.soft('#msg .txt',.1)
      else:time.sleep(.3)
    s.shot('時間切れ',False);raise Stop('時間切れ '+key[:200])
  # ---- 戦闘
  def bs(s):
    b=super().bs()
    if b and 'bad' not in b and s.js(BW+"return !!w.document.getElementById('gcov')"):
      s.shot('目標の帯',False);s.btap('#gcov',pause=.8);return {'bad':'帯'}
    if b and b.get('over') and s.js(BW+"return !/敗北/.test(w.document.getElementById('over').innerText)"):b['over']=False
    if b and b.get('over'):s.lost=getattr(s,'lost',0)+1;s.log('敗北の画面',s.js(BW+"return w.document.getElementById('over').innerText.replace(/\\s+/g,' ')"))
    if b is None and not s.js("return !!document.querySelector('#bres')") and s.js("return !!document.querySelector('#battle')"):return {'bad':'読み込み中'}
    if b and 'bad' not in b and getattr(s,'lost',0)>=s.easy and b['phase']=='player':s.js(BW+"w.eval('S.units.filter(u=>u.side===\"A\").forEach(u=>u.hp=u.max);S.units.filter(u=>u.feather&&u.hp>20).forEach(u=>u.hp=20)')")
    return b
  def btap(s,sel,txt=None,pause=.5):
    if sel=='#actions button' and txt in('攻撃','光の矢') and not s.js(BW+"return w.eval('targetsFor(selU(),\"attack\").some(v=>v.side===\"E\"&&v.hp>0)')"):return False
    elif sel=='#actions button' and txt=='攻撃':
      for t in ('弓','砲撃'):
        if super().btap(sel,t,pause):return True
    return super().btap(sel,txt,pause)
  def tile(s,x,y,pause=.5):
    for _ in range(6):
      c=s.js(BW+"try{return w.eval('[CAM,VIS,W]')}catch(e){return null}")
      if not c or c[0]<=x<=c[0]+c[1]-1:break
      r=s.js("const r=document.getElementById('battle').getBoundingClientRect(),q=document.getElementById('battle').contentWindow.document.getElementById('boardWrap').getBoundingClientRect();return [r.left+q.left,r.top+q.top,q.width,q.height]")
      a,z=(.3,.7) if x<c[0] else (.7,.3)
      if hasattr(s.d,'swipe') and getattr(s,'swbad',0)<3:
        s.d.swipe(r[0]+r[2]*a,r[1]+r[3]*.5,r[0]+r[2]*z);time.sleep(.8);c2=s.js(BW+"return w.eval('CAM')")
        if c2!=c[0]:
          if not getattr(s,'swok',0):s.swok=1;s.log('盤面の横スワイプ OK',c[0],'→',c2);s.shot('横スワイプ後',False)
          continue
        s.swbad=getattr(s,'swbad',0)+1;s.log('★横スワイプが効かない',s.swbad)
      s.js(BW+"w.eval('camSet(%d)')"%max(0,x-3));time.sleep(.6)
    super().tile(x,y,pause)
  def fight(s,name,limit):
    st=s.go3(lambda z:z['bat'],700);t=time.time()+60;s.lost=0;s.easy=0
    while time.time()<t:
      b=s.bs()
      if b and 'bad' not in b and not s.js("return document.querySelector('#fade').classList.contains('on')"):break
      time.sleep(.5)
    else:raise Stop('戦闘が始まらない %s'%b)
    s.drain();time.sleep(1);s.shot(name)
    r=s.play(limit,2);s.js(s.MON);r+='、敗北%d回'%s.lost
    if not r.startswith('勝利'):raise Stop(r)
    return r
  def story(s):
    s.load3('c3a',{'nasha':6,'celes':6,'theo':6,'harold':2,'mina':2,'_trN':1});s.go3(lambda z:z['sc']=='c3m',3000);return '台詞%d、表示の乱れ%d'%(s.nl,len(s.badl))
  def finish(s):
    st=s.go3(lambda z:z['end'],900);time.sleep(7);s.shot('章の終わり',False);s.tap('#nextready',pause=3);s.shot('タイトルへ戻った');return '台詞%d、表示の乱れ%d'%(s.nl,len(s.badl))
  def run3(s,mode):
    s.step('起動',lambda:(s.d.goto(URL),s.boot(),s.log('環境',json.dumps(s.js("return {ua:navigator.userAgent,inner:[innerWidth,innerHeight],dpr:devicePixelRatio}"),ensure_ascii=False)),None)[-1])
    if mode=='c':s.step('第三章の最後の場面〜章の終わり',lambda:(s.load3('c3q',{'nasha':9,'celes':9,'theo':4,'ada':3,'_trN':1}),s.finish())[1])
    elif mode=='a':s.step('第三章の会話（会議〜夜）',s.story)
    else:
      A={'nasha':9,'celes':9,'theo':4,'ada':3,'_trN':1}
      s.step('魔獣戦',lambda:(s.load3('c3m',A),s.fight('魔獣戦',1800))[1])
      if s.step('魔獣戦のあと〜ラウム戦',lambda:s.fight('ラウム戦',2200)) or s.step('ラウム戦（出撃から）',lambda:(s.load3('c3p',A),s.fight('ラウム戦',900))[1]):s.step('章の終わりまで',s.finish)
    s.log('まとめ',json.dumps({'結果':s.res,'エラー':s.errs,'配置':s.lay},ensure_ascii=False,indent=1))
