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
 const L=LivingRink;
 check(new Set([0,1,2].map(club=>L.keeper({person:{club}}).name)).size===3,'keeper styles');
 check(players.every(p=>p.person?.role),'squad assignments');
 for(let i=0;i<8;i++)check(SlapshotV4.rivalFor(SlapshotV4.rivalFor(i))===i,'rival '+i);
 const a=players[0],b=players[3];
 Object.assign(a,{x:280,y:14,vx:100,vy:0,fx:1,fy:0,cool:0});
 Object.assign(b,{x:320,y:14,vx:0,vy:0,fx:-1,fy:0,cool:0});
 Object.assign(puck,{x:300,y:14,state:'LOOSE',owner:null,transferredThisTick:false,vx:0,vy:0,lock:0});
 resolvePossessionConflict(1/60);
 check(!puck.owner&&a.scrum>0&&b.scrum>0,'contested boards');
 for(let i=0;i<13&&!puck.owner;i++)resolvePossessionConflict(1/60);
 check(puck.owner===a,'closing skater wins');
 puck.transferredThisTick=false;
 for(let i=0;i<3;i++)releasePuck(a,450,170,490,players[1],'pass');
 check(L.lanes===1&&L.wing===-1,'pass and wing adaptation');
 resetPositions(false);
 check(L.lanes===1,'faceoff retains tendencies');
 startMatch();setState(STATES.PLAYING);
 check(L.lanes===0&&L.wing===0,'new match reset');
 const shooter=players[0],g=players[5];
 Object.assign(puck,{x:W-1,y:H/2+GW/2+19,owner:null,shotActor:shooter,vx:650,vy:0,lock:0,state:'SHOT_IN_TRANSIT'});
 updatePuckSwept(1/60,null);
 check(L.crowd.event==='wide'&&shooter.gesture==='miss','near miss');
 puck.shotActor=shooter;goalieHooks.onCatch(g,'glove',710,true,false);
 check(L.crowd.event==='save'&&g.gesture==='pump'&&puck.owner===g,'save response');
 L.tick(.05,true,20,0,players);check(L.crowd.heat===1,'overtime');
 L.tick(.05,false,5,1,players);check(L.crowd.heat>.6,'late pressure');
 const def={...players[3],x:300,y:200,angle:0,fx:1,fy:0,vx:0,vy:0,cool:0};
 function steals(y){
  const pass={owner:null,passTeam:0,state:'PASS_IN_TRANSIT',passElapsedSec:.5,x:331,y,vx:500,vy:0};
  return !!PASSING.trySweptPassInterception(pass,322,y,[def],()=>true);
 }
 check(steals(212)&&!steals(178),'blade and clean miss');
 return cases;
 }"""))
 p.wait_for_timeout(300)
 assert not errors,errors[:2]
 print(p.evaluate("""()=>{
 const sims=[];
 for(let hz of [30,60]){
  startMatch();let n=0;
  for(let i=0;i<hz*45;i++){
   update(1/hz);
   if(puck.owner)n++;
   if(players.some(p=>!Number.isFinite(p.x+p.y+p.vx+p.vy))||!Number.isFinite(puck.x+puck.y)||
     (puck.owner&&!players.includes(puck.owner))||selected?.team===1)throw Error('match invariant');
  }
  if(!n)throw Error('no possession');
  sims.push([hz,n,score.slice()]);
 }
 return sims;
 }"""))
 assert not errors,errors[:2]
