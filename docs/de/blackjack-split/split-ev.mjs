// EV of split vs best alternative for every pair and upcard.
// node split-ev.mjs > splits.json
import { Calculator } from './blackjack.js';
const ups=[2,3,4,5,6,7,8,9,10,1], pairs=[1,10,9,8,7,6,5,4,3,2];
const out={};
for (const decks of [6,8]) for (const h17 of [false,true]) for (const das of [true,false]) {
  const key=`${decks}d-${h17?'H17':'S17'}-${das?'DAS':'noDAS'}`;
  const c=new Calculator({decks,hitSoft17:h17,doubleAfterSplit:das});
  out[key]={};
  for (const p of pairs){ out[key][p]={};
    for (const u of ups){ const e=c.evaluate([p,p],u); const a=e.actions;
      const alt=Object.entries(a).filter(([k])=>k!=='split').sort((x,y)=>y[1]-x[1])[0];
      out[key][p][u]={split:+a.split.toFixed(4),alt:alt[0],altEV:+alt[1].toFixed(4),
        stand:+a.stand.toFixed(4),hit:+a.hit.toFixed(4),double:a.double!==undefined?+a.double.toFixed(4):null};
    }}
}
console.log(JSON.stringify(out));
