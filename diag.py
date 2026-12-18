import time,json
from scenario import URL
ST="""const o=e=>{if(!e)return null;const c=getComputedStyle(e);return [e.className,c.opacity,c.display]};const q=x=>document.querySelector(x);const t=document.elementFromPoint(innerWidth/2,innerHeight/2);
return {tfade:o(q('#tfade')),fade:o(q('#fade')),pro:o(q('#pro')),pbg:o(q('#pbg')),ctitle:o(q('#ctitle')),start:o(q('#start')),ext:o(q('#ext')),htip:o(q('#htip')),top:t&&(t.id||t.tagName),y:q('#pscroll').style.transform,mask:getComputedStyle(q('#pwin')).webkitMaskImage.slice(0,20)}"""
def run(t,no):
  for k in range(2):
    tag='%s%d'%('なし' if no else 'あり',k+1)
    try:
      t.d.goto(URL+'?d=%d'%k);t.boot();t.start()
      t.js("try{localStorage.removeItem('v7-hometip-added')}catch(e){}"+("const p=document.querySelector('#pwin');p.style.webkitMaskImage='none';p.style.maskImage='none';" if no else ''))
      t.tap('#go',pause=1)
      if t.js("return !!document.querySelector('#htip.on')"):t.tap('#htip .skip',pause=1);t.tap('#htip .start')
      for i in range(6):
        time.sleep(6);t0=time.time();st=t.js(ST);t.log('状態',tag,i,json.dumps(st,ensure_ascii=False),'%.1f秒'%(time.time()-t0));t.shot('%s_%d'%(tag,i),False)
      fr=t.js("window.__f=0;const g=()=>{__f++;requestAnimationFrame(g)};g();return 1");time.sleep(5);t.log('5秒のコマ数',tag,t.js('return __f'))
      t.soft('#pskip',1)
      for i in range(3):time.sleep(6);t.log('章の題のあと',tag,i,json.dumps(t.js(ST),ensure_ascii=False));t.shot('%s_後%d'%(tag,i),False)
    except Exception as e:t.log('失敗',tag,type(e).__name__,str(e)[:200])
