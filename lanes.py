from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 for v in sys.argv[1:] or ['.']:
  p=b.new_page()
  p.goto(Path(v+'/app/src/main/assets/index.html').resolve().as_uri())
  print(v,p.evaluate("""()=>{
    dismissGuide();startMatch();for(let i=0;i<120;i++)update(1/60);
    let results=[];
    for(let speed of [580,950]){
      let n=0;
      for(let y=154;y<=246;y+=2){
        resetPositions(true);setState(STATES.PLAYING);freeze=0;awaitingDraw=false;
        const g=players[5];Object.assign(g,{x:736,y:200,angle:Math.PI,vx:0,vy:0});
        for(const p of players)if(p.role==='skater'){p.x=150+p.id*40;p.y=80}
        let seed=y;Math.random=()=>((seed=seed*16807%2147483647)/2147483647);
        Object.assign(puck,{owner:null,x:586,y,vx:speed,vy:0,lock:0,state:'SHOT_IN_TRANSIT',lastShooter:players[0],transferredThisTick:false});
        GOALIE.notifyShotReleased(players[0],puck,players,1);
        for(let i=0;i<48&&isLive()&&!puck.owner&&puck.vx>0;i++)update(1/60);
        if(state===STATES.GOAL_CELEBRATION)n++;
      }
      results.push([speed,n]);
    }
    return results}"""))
  p.close()
