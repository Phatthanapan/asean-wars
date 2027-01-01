// ภาพโมเดลของโชซอน โมกุล มะตะรัม โปรตุเกส: node test/newfac2.mjs joseon a|b|c
import {open} from './shot.mjs';
const H={joseon:['h_jo2','h_jo','h_jo2'],mughal:['h_mu','h_mu2','h_mu'],mataram:['h_ma2','h_ma','h_ma'],portu:['h_po','h_po','h_po']},HG={portu:'h_po2',joseon:'h_jo',mughal:'h_mu',mataram:'h_ma2'},HB={portu:'h_po2',joseon:'h_jo',mughal:'h_mu',mataram:'h_ma'};
const [f,only]=process.argv.slice(2),[a,b,e]=H[f],P=(n,h,an,c=0,fr=0,y=.45)=>[[f+'_'+n,h],'human:'+an,c,fr,y];
const el=f==='mughal'?null:f==='joseon'?'bow':'melee';
const A=[P('sword',a,'melee'),P('spear',b,'spear'),P('bow',HB[f],f==='portu'?'gun':'bow',2,12,1.2),P('gun',HG[f],'gun',2,9,1.2),el?P('elite',e,el,0,0,.3):P('spear',b,'spear',2,11,1.5),f==='portu'?P('mont',a,'melee',0,0,.3):el?P('elite',e,el,2,10,1.2):P('sword',a,'melee',2,10,1.2)];
const ho=(n,c=0,y=.9)=>[['horse_b',n],'horse',c,5,y],g=f==='joseon'||f==='portu';
const B={joseon:[ho('gh_joseon'),ho('hr_joseon',1),ho('hv_joseon'),[['joseon_hwacha'],'cannon',0,0,.7],[['ca_joseon'],'cannon',0,0,.7]],
mughal:[[['ele_b','ge_mughal','ea_mughal'],'elephant',0,0,.8],[['ele_b','er_mughal','ea_mughal'],'elephant',0,0,.2],ho('hr_mughal'),ho('hv_mughal'),[['mughal_camel'],'horse',0,0,.8]],
mataram:[[['ele_b','ge_mataram'],'elephant',0,0,.8],[['ele_b','er_mataram'],'elephant',0,0,.2],ho('hr_mataram'),[['mataram_lgun'],'cannon',0,0,.7]],
portu:[ho('gh_portu'),ho('hr_portu',1),[['portu_lgun'],'cannon',0,0,.7],[['ca_portu'],'cannon',0,0,.7]]}[f];
const C=[[['wb_'+f],'boat:6',0,0,.9],[['gb_'+f],'boat:4',0,0,.9]];
for(const [k,d,h,z,r] of [['a',1.5,1.8,7.6,A],['b',g?3.6:5,g?2.6:4.6,g?13:19,B],['c',7,3.5,17,C]]){if(only&&k!==only)continue;const o=await open(1300,600);await o.p.goto(o.url+`viewer.html?pk=m_${f}&d=${d}&h=${h}&z=${z}&r=`+encodeURIComponent(JSON.stringify(r)));await o.p.waitForFunction(()=>document.title=='ok',null,{timeout:60000}).catch(()=>console.log(f,k,'timeout'));await o.p.screenshot({path:`/tmp/n_${f}_${k}.png`});await o.close()}
process.exit(0)
