"""Deterministic input timing against the actual match and training loops."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
 page=b.new_page(viewport={'width':780,'height':360},has_touch=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((Path(__file__).parent/'app/src/main/assets/index.html').resolve().as_uri())
 ev=page.evaluate
 ev("""()=>{dismissGuide();document.getElementById('schoolBtn').click();document.querySelectorAll('#drills button')[3].click()}""")
 result=ev("""()=>{const ticks=n=>{while(n--)update(1/60)};
 const pass=()=>{beginSecondaryAction('key',null);releaseSecondaryAction('key',null)};
 let rows=[];
 for(let i=0;i<5;i++){
 ticks(7);pass();ticks(9);pass();ticks(67);
 rows.push([puck.owner?.id,puck.state,document.querySelector('#drillCount').textContent]);
 for(let j=0;j<115 && Training.active() && (Training.waiting()||!puck.owner);j++)ticks(1)
 }
 return rows}""")
 print(result,errors,flush=True)
 assert result[-1][2]=="5 / 5"
 ev("""()=>{if(Training.active())returnToMainMenu();document.getElementById('schoolBtn').click();document.querySelectorAll('#drills button')[2].click()}""")
 print(ev("""()=>{beginPrimaryAction('key',null);releasePrimaryAction('key',null);for(let j=0;j<75;j++)update(1/60);return [document.querySelector('#drillCount').textContent,passStats.teams[0].oneTimersAttempted]}"""))
 print(ev("""()=>{returnToMainMenu();Training.close();startMatch();for(let j=0;j<130;j++)update(1/60);
 const [p,m]=players;const powers=[0,.02,.5,1].map(t=>PASSING.buildHumanPassPlan(p,players,[0,0],{passAssist:'assisted'},t).speed);
 const tactics=SlapshotV44.getClubTactics('Balanced',0);
 for(let i=0;i<1000;i++){update(1/60);if(!players.every(p=>Number.isFinite(p.x+p.y))||selected.team!==0)throw Error('invalid match')}
 return [state,powers,tactics.posture,score]}"""))
 print(ev("""()=>{
 const [a,b,g,x,y]=players;
 const set=(p,xx,yy)=>Object.assign(p,{x:xx,y:yy,status:'normal',vx:0,vy:0});
 set(g,25,200);set(a,190,110);set(b,190,290);set(x,108,155);set(y,108,245);
 let action='';
 const ctx={players,difficulty:1,puck:{owner:g},executePassFn:()=>action='outlet',executeClearFn:()=>action='clear'};
 function test(expected){
  GOALIE.initGoalieState(g);action='';
  for(let i=0;!action&&i<130;i++)GOALIE.decideAndSteer(g,ctx,1/60);
  if(action!==expected)throw Error(expected+' got '+action)
 }
 test('clear');set(y,505,210);test('outlet');
 return 'Covered outlets and open outlet passed'
 }"""))
 assert not errors,errors
 b.close()
