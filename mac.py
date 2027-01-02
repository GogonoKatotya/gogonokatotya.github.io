# GitHub の Mac の中の仮想 iPhone（シミュレータ）を safaridriver で動かす
import json,subprocess as sp,sys,time,os,base64,urllib.request,urllib.error
import scenario,scenario3
OUT='out';os.makedirs(OUT,exist_ok=True);LOG=[]
def sh(*a,**k):
  try:r=sp.run(a,capture_output=True,text=True,timeout=k.get('t',300))
  except sp.TimeoutExpired:
    if k.get('strict'):raise
    print('時間切れ',' '.join(a)[:120],flush=True);return ''
  if r.returncode and not k.get('ok'):print('×',' '.join(a),r.stderr[-400:],flush=True)
  return r.stdout
P=4555
def rq(m,p,b=None,t=240):
  q=urllib.request.Request('http://localhost:%d%s'%(P,p),method=m,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'})
  try:return json.load(urllib.request.urlopen(q,timeout=t))['value']
  except urllib.error.HTTPError as e:raise RuntimeError('%s %s: %s'%(m,p.split('/')[-1],e.read().decode()[:500]))
class D:
  def __init__(s,ud,ver,name):
    s.ud=ud;c={'browserName':'Safari','platformName':'iOS','safari:useSimulator':True,'safari:platformVersion':ver,'safari:deviceType':'iPhone','safari:deviceUDID':ud}
    v=rq('POST','/session',{'capabilities':{'alwaysMatch':c}},600);print('接続',json.dumps(v['capabilities'],ensure_ascii=False),flush=True);s.s='/session/'+v['sessionId']
    rq('POST',s.s+'/timeouts',{'script':30000,'pageLoad':120000})
  def js(s,c,*a):return rq('POST',s.s+'/execute/sync',{'script':c,'args':list(a)})
  def goto(s,u):rq('POST',s.s+'/url',{'url':u})
  def tap(s,x,y):
    # 押したあと DELETE で指を離す（まとめて送ると離す動きが届かず、長押しになる）
    rq('POST',s.s+'/actions',{'actions':[{'type':'pointer','id':'f1','parameters':{'pointerType':'touch'},'actions':[{'type':'pointerMove','duration':0,'x':round(x),'y':round(y),'origin':'viewport'},{'type':'pointerDown','button':0},{'type':'pointerUp','button':0}]}]})
    rq('DELETE',s.s+'/actions')
  def swipe(s,x0,y,x1):
    P=lambda x,d:{'type':'pointerMove','duration':d,'x':round(x),'y':round(y),'origin':'viewport'}
    rq('POST',s.s+'/actions',{'actions':[{'type':'pointer','id':'f1','parameters':{'pointerType':'touch'},'actions':[P(x0,0),{'type':'pointerDown','button':0}]+[P(x0+(x1-x0)*k/5,60) for k in range(1,6)]+[{'type':'pointerUp','button':0}]}]})
    rq('DELETE',s.s+'/actions')
  def shot(s,n):
    f='%s/%s.png'%(OUT,n)
    try:sh('xcrun','simctl','io',s.ud,'screenshot',f,t=60,strict=1)
    except sp.TimeoutExpired:
      print('画面写真が遅いので別の方法で撮る',n,flush=True);open(f,'wb').write(base64.b64decode(rq('GET',s.s+'/screenshot')))
    sh('sips','-Z','1100','-s','format','jpeg','-s','formatOptions','60',f,'--out',f[:-3]+'jpg',ok=1)
    if os.path.exists(f[:-3]+'jpg'):os.remove(f)
which=sys.argv[1];limit=int(sys.argv[2])
d=json.loads(sh('xcrun','simctl','list','-j'));rts=[r for r in d['runtimes'] if r.get('isAvailable') and 'iOS' in r['name']]
print('使えるiOS',[r['name'] for r in rts]);want=sys.argv[3] if len(sys.argv)>3 else '';c=[r for r in rts if r['version'].startswith(want)] or rts;rt=max(c,key=lambda r:[int(x) for x in r['version'].split('.')])
types=[t for t in rt.get('supportedDeviceTypes',[]) if 'iPhone' in t['name']];names=[t['name'] for t in types];print('使える機種',names,flush=True)
pref={'se':['iPhone SE (3rd generation)'],'small':['iPhone SE (3rd generation)','iPhone 13 mini','iPhone 12 mini','iPhone 17e','iPhone 16e'],'normal':['iPhone 18','iPhone 17','iPhone 16','iPhone 15'],'large':['iPhone 18 Pro Max','iPhone 17 Pro Max','iPhone 16 Pro Max']}[which]
nm=next((n for n in pref if n in names),names[-1]);ty=next(t for t in types if t['name']==nm)
ud=sh('xcrun','simctl','create','test-'+which,ty['identifier'],rt['identifier']).strip()
LOG.append('機種 %s / %s (%s)'%(nm,rt['name'],rt.get('buildversion')));print(LOG[-1],ud,flush=True)
sh('xcrun','simctl','boot',ud);sh('xcrun','simctl','bootstatus',ud,'-b',t=900);time.sleep(30)
# Safari の初回案内を先に出し切っておく
for _ in range(2):
  sh('xcrun','simctl','openurl',ud,'https://gogonokatotya.github.io/',t=120);time.sleep(25)
  sh('xcrun','simctl','terminate',ud,'com.apple.mobilesafari',ok=1);time.sleep(4)
drv=sp.Popen(['safaridriver','-p',str(P),'--diagnose']);time.sleep(4);rec=None;code=1
try:
  for k in range(6):
    try:D1=D(ud,rt['version'],nm);break
    except Exception as e:print('接続に失敗',k+1,str(e)[:200],flush=True);sh('xcrun','simctl','terminate',ud,'com.apple.mobilesafari',ok=1);time.sleep(40)
  else:raise SystemExit('仮想iPhoneに接続できない')
  # 案内の吹き出しが残っていたら、タップが届くまで閉じるボタンの辺りと余白を押す
  D1.goto('https://gogonokatotya.github.io/');time.sleep(6)
  D1.js("window.__n=0;addEventListener('pointerdown',()=>window.__n++,true);addEventListener('click',e=>e.preventDefault(),true);document.querySelectorAll('a').forEach(a=>a.removeAttribute('href'))")
  W,H=D1.js('return [innerWidth,innerHeight]');t0=time.time()
  for k,(x,y) in enumerate([(W/2,H*.6),(W-38,H-155),(W-38,H-157),(W-36,H-150),(W-40,H-160),(W/2,H*.5),(W/2,H*.3)]):
    D1.tap(x,y);time.sleep(1);n=D1.js('return window.__n||0');print('タップの確認',k,(round(x),round(y)),'届いた回数',n,'%.1f秒'%(time.time()-t0),flush=True)
    if n>=2:break
  D1.shot(which+'_00_タップの確認')
  if 'probe' in sys.argv:
    import probe;probe.run(D1,rq,ud,sh);code=0
  elif os.environ.get('CH3'):
    scenario3.T(D1,which,LOG).run3(os.environ['CH3']);code=0
  else:
    t=scenario.T(D1,which,LOG)
    if 'mask' in sys.argv or 'nomask' in sys.argv:
      import diag;diag.run(t,'nomask' in sys.argv);code=0
    else:t.run(limit);code=0
finally:
  if rec:
    rec.send_signal(2)
    try:rec.wait(60)
    except Exception:rec.kill()
  import glob
  for f in glob.glob(os.path.expanduser('~/Library/Logs/DiagnosticReports/*')):
    print('落ちた記録',os.path.basename(f),flush=True)
    if 'Safari' in f or 'WebContent' in f or 'WebKit' in f:LOG.append('落ちた記録 '+os.path.basename(f)+' '+open(f,errors='replace').read()[:400].replace('\n',' '));tx=open(f,errors='replace').read();import re;LOG.append('  理由 '+' '.join(re.findall(r'"(?:exception|termination|asi)" *: *\{[^}]*\}',tx))[:900]+' 時刻 '+' '.join(re.findall(r'"(?:captureTime|procLaunch)" *: *"[^"]*"',tx)))
  drv.terminate();open(OUT+'/'+which+'_log.txt','w').write('\n'.join(LOG)+'\n')
sys.exit(code)
