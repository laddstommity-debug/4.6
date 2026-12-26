from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 p=b.new_page(viewport={'width':840,'height':360})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('**/renderer.js',lambda route:route.fulfill(content_type='application/javascript',body=Path(__file__).parent.joinpath('app/src/main/assets/renderer.js').read_text().replace('model={team:p.team','model={gk:p.gk,team:p.team')))
 p.goto((Path(__file__).parent/'app/src/main/assets/index.html').resolve().as_uri())
 print(p.evaluate("""()=>{
 dismissGuide(); startMatch(); for(let i=0;i<125;i++)update(1/60);
 const box=document.createElement('div');box.style='position:fixed;inset:0;display:grid;grid-template-columns:repeat(4,210px);background:#bad6e6;z-index:99999';document.body.append(box);
 const samples=[];
 for(const team of [0,1])for(const offset of [null,-46,0,46]){
 const g=players[team*3+2],sign=team?-1:1;
 g.x=team?736:24;g.y=200;GOALIE.initGoalieState(g);
 if(offset!==null)for(let i=0;i<14;i++){
 const test={...puck,state:'SHOT_IN_TRANSIT',owner:null,x:g.x+sign*(144-10*i),y:200+offset,vx:-sign*600,vy:0};
 g.gk.reactTimer=2;GOALIE.decideAndSteer(g,{puck:test,players,difficulty:1},1/60);
 }
 const c=document.createElement('canvas');c.width=210;c.height=180;box.append(c);
 const base=JSON.stringify(g.gk.pose),regions=JSON.stringify(GOALIE.getEquipmentRegions(g));
 REND.preview(c,g,1);
 if(JSON.stringify(g.gk.pose)!==base)throw Error('pose mutation');
 samples.push([team,offset,g.gk.reach,g.gk.brace]);
 if(offset!==null && (g.gk.brace<.8||Math.sign(g.gk.reach)!==Math.sign(offset)))throw Error('direction');
 g.gk.reach=g.gk.brace=0;
 if(offset!==null&&JSON.stringify(GOALIE.getEquipmentRegions(g))===regions)throw Error('missing dynamic reach');
 }
 puck.y=245;goal(0);phaseLeft=CFG.match.goalFreezeSec-.16;
 const r=celebrate().players[5];if(r.gk.reach<.8)throw Error('no late reach');
 phaseLeft=replayTail-.32;if(playback().players[5].gk.reach<.8)throw Error('replay');
 return samples;
 }"""))
 p.screenshot(path='/tmp/reach455.png')
 assert not errors,errors
