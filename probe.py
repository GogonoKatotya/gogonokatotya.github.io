# 仮想iPhoneへのタップの届き方を方法ごとに比べる
import time,json,subprocess as sp
PAGE="""document.body.innerHTML='<div id=a style="position:fixed;inset:0;background:#245;touch-action:manipulation;-webkit-user-select:none;user-select:none"><button id=b style="position:absolute;left:100px;top:300px;width:160px;height:80px">test</button></div>';
window.L=[];const t0=performance.now();for(const k of ['pointerdown','pointerup','pointercancel','touchstart','touchend','mousedown','click','contextmenu'])document.addEventListener(k,e=>{const p=e.touches&&e.touches[0]||e.changedTouches&&e.changedTouches[0]||e;L.push(k+'@'+Math.round(performance.now()-t0)+'('+Math.round(p.clientX)+','+Math.round(p.clientY)+')')},true);"""
def run(D,rq,ud,sh):
  S=D.s
  def act(seq,typ='touch',pid='f1',rel=False):
    rq('POST',S+'/actions',{'actions':[{'type':'pointer','id':pid,'parameters':{'pointerType':typ},'actions':seq}]})
    if rel:rq('DELETE',S+'/actions')
  mv=lambda x,y:{'type':'pointerMove','duration':0,'x':x,'y':y,'origin':'viewport'}
  dn={'type':'pointerDown','button':0};up={'type':'pointerUp','button':0};ps={'type':'pause','duration':60}
  def el():
    v=rq('POST',S+'/element',{'using':'css selector','value':'#b'});return list(v.values())[0]
  def xy():
    for i,(x,y) in enumerate([(180,340),(60,200),(200,500)]):yield i,x,y
  W=D.js('return [screen.width,screen.height,innerWidth,innerHeight]');print('画面',W,flush=True)
  def idb(x,y):
    r=sp.run(['idb','ui','tap','--udid',ud,str(x),str(y)],capture_output=True,text=True,timeout=90);
    if r.returncode:raise RuntimeError(r.stderr[-300:])
  ways={
   'pause後にDELETE':lambda x,y:act([mv(x,y),dn,ps,up],rel=True),
   'pauseなし':lambda x,y:act([mv(x,y),dn,up]),
   'pauseなしDELETE':lambda x,y:act([mv(x,y),dn,up],rel=True),
   'mouse':lambda x,y:act([mv(x,y),dn,up],'mouse','m1'),
   'mouse DELETE':lambda x,y:act([mv(x,y),dn,ps,up],'mouse','m1',True),
   '要素クリック':lambda x,y:rq('POST',S+'/element/'+el()+'/click',{}),
   'idb':lambda x,y:idb(x,y+59),
  }
  for n,f in ways.items():
    try:
      D.goto('https://gogonokatotya.github.io/');time.sleep(2);D.js(PAGE);time.sleep(.5)
      for i,x,y in xy():
        t=time.time();f(x,y);d=time.time()-t;time.sleep(1);print('方法[%s] %d (%d,%d) %.1f秒'%(n,i,x,y,d),' '.join(D.js('return L.splice(0)')),flush=True)
    except Exception as e:print('方法[%s] 失敗 %s'%(n,str(e)[:300]),flush=True)
    try:rq('DELETE',S+'/actions')
    except Exception:pass
