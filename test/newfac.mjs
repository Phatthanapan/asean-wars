import {open} from './shot.mjs';
const H={viet:['h_viet','h_viet2','h_viet'],lanna:['h_lanna','h_lanna2','h_lanna'],aceh:['h_aceh','h_aceh2','h_bork'],ming:['h_ming','h_ming2','h_ming'],japan:['h_kabuto','h_jingasa','h_kabuto']};
const only=process.argv.slice(2);
for(const f in H){if(only.length&&!only.includes(f))continue;const [a,b,e]=H[f],P=(n,h,an,c=0,fr=0,y=.45)=>[[f+'_'+n,h],'human:'+an,c,fr,y];
const A=[P('sword',a,'melee'),P('spear',b,'spear'),P('bow',b,'bow',2,12,1.2),P('gun',b,'gun',2,9,1.2),P('elite',e,f==='ming'?'spear':f==='lanna'||f==='japan'?'melee':'gun',0,0,.3),f==='japan'?P('oz',a,'gun',2,9,1.2):P('elite',e,f==='ming'?'spear':f==='lanna'?'melee':'gun',2,10,3.4)];
const g=f==='ming'||f==='japan';const B=[g?[['horse_b','gh_'+f],'horse',0,0,.8]:[['ele_b','ge_'+f],'elephant',0,0,.8],[['horse_b','hr_'+f],'horse',1,5,1],g?[[f==='ming'?'ming_wagon':'japan_turtle'],f==='ming'?'cannon':'turtle',0,0,.7]:[['ele_b','er_'+f],'elephant',2,7,-.7],g?(f==='ming'?[['ming_rocket'],'cannon',0,0,.7]:[['ca_japan'],'cannon',0,0,.7]):[['eleg_b','eg_'+f],'elegun',0,0,.8]];
const C=f==='lanna'?null:[[['wb_'+f],'boat:6',0,0,.9],[['gb_'+f],'boat:4',0,0,.9]];
for(const [k,d,h,z,r] of [['a',1.5,1.8,7.6,A],['b',5,g?3.2:4.6,g?16:19,B],['c',7,3.5,17,C]]){if(!r)continue;const o=await open(1300,600);await o.p.goto(o.url+`viewer.html?d=${d}&h=${h}&z=${z}&r=`+encodeURIComponent(JSON.stringify(r)));await o.p.waitForFunction(()=>document.title=='ok',null,{timeout:60000}).catch(()=>console.log(f,k,'timeout'));await o.p.screenshot({path:`/tmp/n_${f}_${k}.png`});await o.close()}}
process.exit(0)
