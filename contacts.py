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
 print(p.evaluate("""()=>{
 dismissGuide();startMatch();for(let i=0;i<130;i++)update(1/60);
 const cases=[];
 function check(ok,name){if(!ok)throw Error(name);cases.push(name)}
 function region(x,y,r=5.8,id='padL'){return {id,equip:'pad',x,y,r}}
 const reg=[region(0,0)];
 const hit=GOALIE.sweep(reg,reg,-3.7,9.8,7.4,0,0,1);
 check(hit&&hit.t<.5,'grazing arc between samples');
 check(!GOALIE.sweep(reg,reg,-3.7,10.1,7.4,0,0,1),'clean miss');
 check(GOALIE.sweep([region(0,25)],[region(0,-25)],0,0,0,0,0,1).t===.3,'moving equipment');
 check(Math.abs(GOALIE.entry(-20,0,10,0,5,10)-.75)<.00001,'expanding footprint');
 const g=players[5];
 function shot(x,y,v=900){
   Object.assign(puck,{owner:null,state:'SHOT_IN_TRANSIT',lastShooter:null,x,y,vx:v,vy:0,lock:0,brushed:null,transferredThisTick:false});
   GOALIE.initGoalieState(g);Object.assign(g,{x:736,y:200,angle:Math.PI});
 }
 function go(regions,dt){return sweepCrease({g,start:regions,end:regions},0,1,dt)}
 shot(675,200);
 let normal=GOALIE.getEquipmentRegions(g);
 g.gk.brace=1;g.gk.reach=-1;
 let stretched=GOALIE.getEquipmentRegions(g);
 check(!GOALIE.sweep(normal,normal,675,172,85,0,0,1)&&GOALIE.sweep(stretched,stretched,675,172,85,0,0,1),'animated reach');
 check(!GOALIE.sweep(stretched,stretched,675,200,85,0,0,1),'open five-hole');
 check(GOALIE.sweep(normal,normal,675,200,85,0,0,1),'closed centre');
 shot(730,209.8);go([region(740,200)],.016);
 check(puck.brushed && puck.vx>0 && puck.vx<900 && puck.vy>0,'glance carries through');
 shot(746,200);go([region(768,200)],.02);
 check(isLive() && puck.vx<0,'equipment before line');
 shot(745,144);go([region(767,144)],.02);
 check(isLive()&&puck.vx<0,'post first');
 shot(750,200);tapeTime+=.05;recordPlay();tapeTime+=.02;go([region(772,200)],.02);
 check(state===STATES.GOAL_CELEBRATION,'line first');
 setState(STATES.GOAL_REPLAY);phaseLeft=.6;
 document.querySelector('#traceBtn').click();
 check(playback().diagnostics.regions.length===6,'overlay');
 return cases
 }"""))
 p.wait_for_timeout(150)
 p.screenshot(path='/tmp/overlay456.png')
 assert not errors,errors
