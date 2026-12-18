# GitHub の Mac の中の仮想 iPhone（シミュレータ）を safaridriver で動かす
import json,subprocess as sp,sys,time,os,base64,urllib.request,urllib.error
import scenario
OUT='out';os.makedirs(OUT,exist_ok=True);LOG=[]
def sh(*a,**k):
  r=sp.run(a,capture_output=True,text=True,timeout=k.get('t',300))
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
    rq('POST',s.s+'/actions',{'actions':[{'type':'pointer','id':'f1','parameters':{'pointerType':'touch'},'actions':[{'type':'pointerMove','duration':0,'x':round(x),'y':round(y),'origin':'viewport'},{'type':'pointerDown','button':0},{'type':'pause','duration':60},{'type':'pointerUp','button':0}]}]})
  def shot(s,n):
    f='%s/%s.png'%(OUT,n);sh('xcrun','simctl','io',s.ud,'screenshot',f)
    sh('sips','-Z','1100','-s','format','jpeg','-s','formatOptions','60',f,'--out',f[:-3]+'jpg',ok=1)
    if os.path.exists(f[:-3]+'jpg'):os.remove(f)
which=sys.argv[1];limit=int(sys.argv[2])
d=json.loads(sh('xcrun','simctl','list','-j'));rts=[r for r in d['runtimes'] if r.get('isAvailable') and 'iOS' in r['name']]
print('使えるiOS',[r['name'] for r in rts]);rt=max(rts,key=lambda r:[int(x) for x in r['version'].split('.')])
types=[t for t in rt.get('supportedDeviceTypes',[]) if 'iPhone' in t['name']];names=[t['name'] for t in types];print('使える機種',names,flush=True)
pref={'small':['iPhone SE (3rd generation)','iPhone 13 mini','iPhone 12 mini','iPhone 17e','iPhone 16e'],'normal':['iPhone 18','iPhone 17','iPhone 16','iPhone 15'],'large':['iPhone 18 Pro Max','iPhone 17 Pro Max','iPhone 16 Pro Max']}[which]
nm=next((n for n in pref if n in names),names[-1]);ty=next(t for t in types if t['name']==nm)
ud=sh('xcrun','simctl','create','test-'+which,ty['identifier'],rt['identifier']).strip()
LOG.append('機種 %s / %s (%s)'%(nm,rt['name'],rt.get('buildversion')));print(LOG[-1],ud,flush=True)
sh('xcrun','simctl','boot',ud);sh('xcrun','simctl','bootstatus',ud,'-b',t=900);time.sleep(20)
drv=sp.Popen(['safaridriver','-p',str(P),'--diagnose']);time.sleep(4);rec=None;code=1
try:
  for k in range(3):
    try:D1=D(ud,rt['version'],nm);break
    except Exception as e:print('接続に失敗',k+1,str(e)[:600],flush=True);time.sleep(20)
  else:raise SystemExit('仮想iPhoneに接続できない')
  rec=sp.Popen(['xcrun','simctl','io',ud,'recordVideo','--codec=h264','--force',OUT+'/'+which+'.mov'])
  t=scenario.T(D1,which,LOG);t.run(limit);code=0
finally:
  if rec:
    rec.send_signal(2)
    try:rec.wait(60)
    except Exception:rec.kill()
  drv.terminate();open(OUT+'/'+which+'_log.txt','w').write('\n'.join(LOG)+'\n')
sys.exit(code)
