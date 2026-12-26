"""Run with Python Playwright and Chromium. Set CHROME_BIN for a local executable."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 p=b.new_page(viewport={'width':568,'height':320},has_touch=True)
 p.set_default_timeout(8000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.add_init_script("""(()=>{
 const mirror=JSON.parse(sessionStorage.getItem('mirror')||'{}');
 const flush=()=>sessionStorage.setItem('mirror',JSON.stringify(mirror));
 window.PocketPuckStorage={getAllJson:()=>JSON.stringify(mirror),getItem:k=>mirror[k]??null,
 setItem:(k,v)=>{if(k===window.failKey)throw Error('Simulated write failure');mirror[k]=v;flush()},
 removeItem:k=>{delete mirror[k];flush()}};
 if(!sessionStorage.seeded){
 sessionStorage.seeded='yes';
 localStorage.setItem('pocketpuck.welcome','1');
 localStorage.setItem('pocketpuck.music','24');
 localStorage.setItem('pocketpuck.air','63');
 localStorage.setItem('slapshot.v4.stats',JSON.stringify({mvpCount:4,otWins:1,badges:{hattrick:true}}));
 localStorage.setItem('slapshot.v43.data',JSON.stringify({graphicsMode:'low',gauntlet:{wins:1}}));
 localStorage.setItem('pocketpuck.locker.v1','[5,5,5,5]');
 }
 })()""")
 p.goto((Path(__file__).parent/'app/src/main/assets/index.html').resolve().as_uri())
 ev=p.evaluate
 def tap(id):p.locator('#'+id).tap();p.wait_for_timeout(160)
 def restore(data):ev('data=>SlapshotBackup.onNativeImport(JSON.stringify(data))',data)
 assert ev('Locker.getWorn()')==[5]*4,ev('Locker.getWorn()')
 backup=ev('SlapshotBackup.buildBackupEnvelope()')
 assert backup['saves']['pocketpuck.music']=='24' and backup['saves']['pocketpuck.air']=='63'
 ev("localStorage.setItem('pocketpuck.music','9')")
 restore(backup)
 tap('restoreCancel')
 assert ev("localStorage.getItem('pocketpuck.music')")=='9'
 restore(backup)
 ev('handleAndroidBack()')
 assert not ev('restoreBox.open')
 restore(dict(backup,saves={'pocketpuck.locker.v1':'[99]'}))
 assert not ev('restoreBox.open')
 ev("window.failKey='pocketpuck.air'")
 restore(dict(backup,saves={'pocketpuck.music':'33','pocketpuck.sfx':'42','pocketpuck.air':'5'}))
 tap('restoreApply')
 for store in ('localStorage','PocketPuckStorage'):
  assert ev(f"{store}.getItem('pocketpuck.music')")=='9'
  assert ev(f"{store}.getItem('pocketpuck.air')")=='63'
  assert ev(f"{store}.getItem('pocketpuck.sfx')")==None
 ev("window.failKey=null")
 restore(backup)
 with p.expect_navigation():tap('restoreApply')
 assert ev("localStorage.getItem('pocketpuck.music')")=='24'
 ev("Storage.prototype.clear.call(localStorage)")
 p.reload()
 assert ev('Locker.getWorn()')==[5]*4
 print('Restore, cancel, Back, rollback, mirror hydration, Locker passed')
 tap('lockerBtn');tap('gearBack');tap('v42MoreModesBtn');ev('handleAndroidBack()')
 tap('menuPlayBtn');tap('setupStartBtn')
 p.wait_for_function("state==='PLAYING'")
 ev("""()=>{const orig=REND.renderFrame;window.frames=0;REND.renderFrame=(...args)=>{frames++;return orig(...args)};window.startTime=performance.now()}""")
 p.wait_for_timeout(1400)
 rate=ev('frames*1000/(performance.now()-startTime)')
 assert 0<rate<32,rate
 ev('handleAppPause()')
 p.wait_for_timeout(280)
 n=ev('frames')
 p.wait_for_timeout(510)
 assert ev("state==='PAUSED' && frames")==n
 tap('pauseResumeBtn')
 p.wait_for_function('frames>'+str(n))
 ev('score[0]=1;finishMatch()')
 assert ev("state==='MATCH_RESULTS'")
 assert ev("!document.getElementById('earned').hidden && document.getElementById('earned').textContent.includes('Heritage hoops')")
 assert ev('SlapshotBackup.validateEnvelope(JSON.stringify(SlapshotBackup.buildBackupEnvelope())).ok')
 assert not errors,errors
 print('Match, pause freeze, resume, simulated result and backup passed. Saver draws/sec',round(rate,1))
 b.close()
