from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 p=b.new_page(viewport={'width':800,'height':360},has_touch=True)
 root=Path(__file__).parent/'app/src'
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((root/'main/assets/index.html').resolve().as_uri())
 assert p.locator('#traceBtn').count()==0
 p.route('**/qa.js',lambda r:r.fulfill(content_type='application/javascript',body=(root/'debug/assets/qa.js').read_text()))
 p.reload()
 p.evaluate("""()=>{
 dismissGuide();startMatch();for(let i=0;i<130;i++)update(1/60);
 for(let team of [0,1]){
 setState(STATES.PLAYING);tape.length=0;tapeTime=0;
 for(let i=0;i<=50;i++){
 puck.owner=null;puck.x=team?W*(50-i)/100:W*(50+i)/100;puck.y=H/2+(team?-25:25);puck.vx=team?-W/4:W/4;
 tapeTime+=.04;recordPlay()}
 goal(team)}
 finishMatch();document.querySelector('[data-report=highlights]').click();document.querySelector('[data-hl="0"]').click();
 window.reelAPI=SlapshotV4;
 }""")
 p.wait_for_timeout(400)
 print(errors[:2],p.evaluate("reelAPI.getHighlightState()"))
 p.screenshot(path='/tmp/hl457.png')
 assert [20,20,20]==(p.evaluate("""()=>{let results=[];
 for(let speed of [.25,.5,1]){
 reelAPI.setHighlightSpeed(speed);reelAPI.seekHighlight(.1);let now=performance.now();
 let xs=Array.from({length:20},(_,i)=>reelAPI.getHighlightFrame(now+i*16).puck.x);
 results.push(new Set(xs).size)}
 return results}"""))
 p.locator('#v43Seek').tap(timeout=2000)
 assert p.evaluate("reelAPI.getHighlightState().paused")
 p.locator('#traceBtn').tap(timeout=2000)
 for i in range(2):
  assert [1-i,True]==(p.evaluate("""()=>{reelAPI.seekHighlight(.95);let f=reelAPI.getHighlightFrame();return [f.impact.side,!!f.diagnostics]}"""))
  p.locator('#v43NextHl').tap(timeout=2000)
 p.locator('#v43ExitHl').tap(timeout=2000)
 assert p.locator('#finishedOverlay').is_visible()
 assert not errors,errors[:2]
