/* Flight line: Théo's 12 Dec 2026 acro run (Gaggle sensor data) drawn from the name's underline down the home page on scroll.
   Preview only. Loaded by the home pages; data in flight-line.json. */
(function(){
function start(D){
const R=D.rows.map(r=>({t:r[0],alt:r[1],g:r[2],rot:r[3],phi:r[4]}));
const HL=D.hl, NS='http://www.w3.org/2000/svg', site=document.getElementById('site');
const RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
const ov=document.createElementNS(NS,'svg');ov.id='fl';ov.setAttribute('aria-hidden','true');
ov.innerHTML='<path class="ghost"/><path class="ln under"/><path class="ln" id="fl-ln"/><g class="pk"></g><g class="tip"><circle r="3.6" fill="#EAF0FF"/></g>';
document.body.appendChild(ov);
const ghost=ov.querySelector('.ghost'),ln=ov.querySelector('#fl-ln'),under=ov.querySelector('.under'),pk=ov.querySelector('.pk'),tip=ov.querySelector('.tip');
const hud=document.createElement('div');hud.className='fl-hud';hud.setAttribute('aria-hidden','true');
hud.innerHTML='<div class="clk">09:20:43</div><dl>'+
 
 '<div><dt>G</dt><dd class="g"></dd></div>'+
 '<div><dt><span class="l-en">Rotations</span><span class="l-fr">Rotations</span></dt><dd class="rot"></dd></div></dl>'+
 '<div class="gbar"><i></i></div><div class="tr"></div>';
site.appendChild(hud);
const $=s=>hud.querySelector(s);
const fr=()=>site.classList.contains('lang-fr');
const num=(x,d)=>{const s=x.toFixed(d);return fr()?s.replace('.',','):s;};
const clock=t=>{let s=Math.floor(9*3600+18*60+44+t);const p=n=>String(n).padStart(2,'0');return p(Math.floor(s/3600))+':'+p(Math.floor(s/60)%60)+':'+p(s%60);};
const r00=(R.find(r=>r.t>=D.acro[0]-4)||R[0]),rot0=r00.rot,phi0=(R.find(r=>r.t>=D.acro[0])||R[0]).phi;
let pts=[],cum=[],maxY=[],total=0,acroIdx=0,endIdx=0;

function obstacles(){
  const out=[],sx=scrollX,sy=scrollY;
  for(const el of site.querySelectorAll('section *')){
    if(el.closest('[aria-hidden="true"]'))continue;
    const tg=el.tagName.toUpperCase(),st=el.getAttribute('style')||'';
    let leaf=/^(IMG|VIDEO|IFRAME|INPUT|TEXTAREA|SELECT|BUTTON|CANVAS|A|FIGURE|FORM|BLOCKQUOTE|LABEL)$/.test(tg)||/border|background/.test(st);
    if(!leaf)for(const n of el.childNodes)if(n.nodeType===3&&n.textContent.trim()){leaf=true;break;}
    if(!leaf)continue;
    const r=el.getBoundingClientRect();if(r.width<1||r.height<1)continue;
    out.push([r.left+sx,r.top+sy,r.right+sx,r.bottom+sy]);
  }
  return out;
}

function layout(){
  const W=document.documentElement.clientWidth,mob=W<761,m=mob?8:14;
  const OB=obstacles();
  const secs=[...site.querySelectorAll('section')].filter(s=>s.offsetHeight>0).map(s=>{
    const r=s.getBoundingClientRect(),top=r.top+scrollY,bot=r.bottom+scrollY;
    let L=W,Rt=0,T=bot,B=top;
    for(const o of OB)if(o[1]>=top-1&&o[3]<=bot+1){L=Math.min(L,o[0]);Rt=Math.max(Rt,o[2]);T=Math.min(T,o[1]);B=Math.max(B,o[3]);}
    if(T>B){T=top;B=bot;L=W/2;Rt=W/2;}
    return{el:s,top,bot,L,R:Rt,T,B};
  });
  const h1=site.querySelector('#top h1'),hr=h1.getBoundingClientRect(),fs=parseFloat(getComputedStyle(h1).fontSize);
  const ux0=hr.left+scrollX-0.16*fs,uy=hr.top+scrollY+0.9*fs,ux1=hr.left+scrollX+(mob?5.27:4.32)*fs;
  // waypoints: from the underline's end, down the roomier side of the hero and Achievements, landing along the foot of Achievements
  const hero=secs[0],ach=secs.find((s,i)=>i>0&&s.el.id==='achievements')||secs[1];
  const col=(s,pref)=>{const rlo=s.R+18,rhi=W-m,llo=m,lhi=s.L-14,rr=rhi-rlo,lr=lhi-llo;
    const side=pref||(rr>=lr?1:-1);return side>0?(rr>=28?(rlo+rhi)/2:W-m):(lr>=14?(llo+lhi)/2:m);};
  const rS0=Math.max(30,Math.min(50,W*.045)),fx=col(hero,1),fw=W-m-(hero.R+18);
  const x0=fw>=2*rS0+16?Math.min(fx,W-m-rS0-4):W-m-rS0-4,yG=(hero.B+ach.T)/2,x1=col(ach,-1),yE=(ach.B+ach.bot)/2;
  const landX=mob?W*.82:Math.min(W*.7,x0-80);
  const WP=[[ux1,uy],[x0,uy],[x0,yG],[x1,yG],[x1,yE],[landX,yE]];
  under.setAttribute('d','M'+ux0.toFixed(1)+' '+uy.toFixed(1)+'L'+ux1.toFixed(1)+' '+uy.toFixed(1));
  // round the corners and resample every 3px
  const raw=[],wpAt=[];const rc=mob?36:64;
  const push=p=>raw.push(p);
  for(let i=0;i<WP.length;i++){
    const B=WP[i];
    if(i===0||i===WP.length-1){wpAt[i]=raw.length;push(B);continue;}
    const A=WP[i-1],C=WP[i+1],dA=Math.hypot(A[0]-B[0],A[1]-B[1])||1,dC=Math.hypot(C[0]-B[0],C[1]-B[1])||1;
    const fa=Math.min(rc/dA,.5),fc=Math.min(rc/dC,.5);
    const p1=[B[0]+(A[0]-B[0])*fa,B[1]+(A[1]-B[1])*fa],p2=[B[0]+(C[0]-B[0])*fc,B[1]+(C[1]-B[1])*fc];
    for(let k=0;k<=8;k++){const u=k/8,a=(1-u)*(1-u),b=2*u*(1-u),c=u*u;if(k===4)wpAt[i]=raw.length;push([a*p1[0]+b*B[0]+c*p2[0],a*p1[1]+b*B[1]+c*p2[1]]);}
  }
  const sp=[],sl=[];let acc=0,wpS=[];
  for(let i=0;i<raw.length;i++){
    if(i){const a=raw[i-1],b=raw[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]);const n=Math.max(1,Math.ceil(d/3));
      for(let k=1;k<=n;k++){acc+=d/n;sp.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]);sl.push(acc);}}
    else{sp.push(raw[0]);sl.push(0);}
    wpAt.forEach((ri,w)=>{if(ri===i)wpS[w]=sp.length-1;});
  }
  const NS_=sp.length,rmax=mob?26:56;
  // room around each spine sample: distance to nearest content box or page edge
  let room=sp.map(([x,y])=>{let d=Math.min(x,W-x);for(const o of OB){if(o[1]-y>d||y-o[3]>d)continue;const dx=Math.max(o[0]-x,0,x-o[2]),dy=Math.max(o[1]-y,0,y-o[3]);d=Math.min(d,Math.hypot(dx,dy));}return Math.max(0,Math.min(rmax,(d-10)*.85));});
  const win=(a,w,f)=>a.map((_,i)=>f(a.slice(Math.max(0,i-w),i+w+1)));
  const raw0=room.slice();room=win(room,24,s=>Math.min(...s));room=win(room,24,s=>s.reduce((p,c)=>p+c,0)/s.length).map((v,i)=>Math.min(v,raw0[i]));
  const tan=sp.map((p,i)=>{const a=sp[Math.max(0,i-2)],b=sp[Math.min(NS_-1,i+2)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return[dx/l,dy/l];});
  // the track, cut into clips and placed on route segments (seg k runs from waypoint k to k+1)
  const cl=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
  const rS=cl(W*.045,30,50),rT=cl(W*.05,26,64),rR=cl(W*.026,14,30);
  const CL=[{a:119.6,b:262,seg:0,f0:0,f1:1,r:0},          // glide: underline end to the corner
    {a:289.0,b:300.95,seg:1,f0:mob?.42:0,f1:1,r:rS,tk:3},         // Heli to SAT left, falling past the hero
    {a:264.8,b:274.6,seg:2,f0:0,f1:1,r:rT,tk:0},           // Full twisted flat stall to infinite, across the screen
    {a:341.6,b:352,seg:3,f0:0,f1:1,r:0},                   // calm descent down the side
    {a:321.8,b:330.1,seg:4,f0:0,f1:.6,r:rR,tk:6},          // Mactwist to heli reverse left
    {a:352,b:370.05,seg:4,f0:.6,f1:1,r:0}];               // final approach and touchdown
  const gS=R.map((_,i)=>{let s=0,n=0;for(let k=Math.max(0,i-8);k<=Math.min(R.length-1,i+8);k++){s+=R[k].g;n++;}return s/n;});
  const base=s=>{s=Math.max(0,Math.min(NS_-1,s));const s0=Math.floor(s),f=s-s0,s1=Math.min(NS_-1,s0+1);return[sp[s0][0]+(sp[s1][0]-sp[s0][0])*f,sp[s0][1]+(sp[s1][1]-sp[s0][1])*f,s0];};
  const out=[];let prevS=0,prevOff=[0,0],vr=0;vrot=[];
  CL.forEach((c,ci)=>{
    const sA=wpS[c.seg],sB=wpS[c.seg+1];
    const idx=[];R.forEach((r,i)=>{if(r.t>=c.a&&r.t<=c.b)idx.push(i);});
    if(!idx.length)return;
    const ph0=R[idx[0]].phi,rot0c=R[idx[0]].rot;
    idx.forEach(i=>{
      const r=R[i],u=(r.t-c.a)/(c.b-c.a),s=sA+(sB-sA)*(c.f0+(c.f1-c.f0)*u);
      const [bx,by,s0]=base(s),T=tan[s0],N=[T[1],-T[0]];
      const ramp=c.r?Math.max(0,Math.min(1,(r.t-c.a)/.6,(c.b-r.t)/.6)):0;
      const rr=c.r*ramp*(.82+.18*Math.min(1,gS[i]/3)),ph=r.phi-ph0;
      // pen circles the spine: one loop per real rotation
      const ox=rr*(Math.cos(ph)-1),oy=rr*Math.sin(ph),off=[ox*T[0]+oy*N[0],ox*T[1]+oy*N[1]];
      const v=vr+(c.r?r.rot-rot0c:0);
      if(s-prevS>4){for(let q=Math.ceil(prevS)+3;q<s;q+=3){const w=(q-prevS)/(s-prevS),b=base(q);out.push([b[0]+prevOff[0]+(off[0]-prevOff[0])*w,b[1]+prevOff[1]+(off[1]-prevOff[1])*w,i,v,ci]);}}
      out.push([bx+off[0],by+off[1],i,v,ci]);prevS=s;prevOff=off;
    });
    if(c.r)vr+=R[idx[idx.length-1]].rot-rot0c;
  });
  pts=out.map(p=>[p[0],p[1]]);rowOf=out.map(p=>p[2]);vrot=out.map(p=>p[3]);clipOf=out.map(p=>p[4]);
  // underline lead-in: start the path at the underline's left end
  {const P=pts,Q=[],RO=[],VR=[],CO=[];for(let i=0;i<P.length-1;i++){const p0=P[Math.max(0,i-1)],p1=P[i],p2=P[i+1],p3=P[Math.min(P.length-1,i+2)];
    const n=Math.min(8,Math.max(1,Math.ceil(Math.hypot(p2[0]-p1[0],p2[1]-p1[1])/3)));
    for(let k=0;k<n;k++){const u=k/n,u2=u*u,u3=u2*u;Q.push([0,1].map(c=>.5*(2*p1[c]+(-p0[c]+p2[c])*u+(2*p0[c]-5*p1[c]+4*p2[c]-p3[c])*u2+(-p0[c]+3*p1[c]-3*p2[c]+p3[c])*u3)));RO.push(rowOf[i]);VR.push(vrot[i]);CO.push(clipOf[i]);}}
   Q.push(P[P.length-1]);RO.push(rowOf[P.length-1]);VR.push(vrot[P.length-1]);CO.push(clipOf[P.length-1]);pts=Q;rowOf=RO;vrot=VR;clipOf=CO;}
  cum=[0];maxY=[pts[0][1]];
  for(let i=1;i<pts.length;i++){cum[i]=cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);maxY[i]=Math.max(maxY[i-1],pts[i][1]);}
  total=cum[cum.length-1];
  const d='M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
  ln.setAttribute('d',d);ghost.setAttribute('d',d);
  ln.style.strokeDasharray=total;
  const H=document.documentElement.scrollHeight;ov.setAttribute('width',W);ov.setAttribute('height',H);ov.style.width=W+'px';ov.style.height=H+'px';
  endIdx=pts.length-1;
  pk.innerHTML=HL.map(h=>{const ri=R.findIndex(r=>r.t>=h.tg),i=rowOf.indexOf(ri);if(i<0)return '';const p=pts[i],rad=2.5+h.g*.6;
    const left=p[0]>W-70,lx=p[0]+(left?-(rad+6):rad+6),ly=p[1]-rad-4,bx0=left?lx-42:lx,bx1=left?lx:lx+42;
    const clash=OB.some(o=>o[0]<bx1&&o[2]>bx0&&o[1]<ly+3&&o[3]>ly-13);
    return '<g data-i="'+i+'"><circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="'+rad.toFixed(1)+'"/>'+(clash?'':'<text x="'+lx.toFixed(1)+'" y="'+ly.toFixed(1)+'" text-anchor="'+(left?'end':'start')+'">'+h.g.toFixed(1)+' g</text>')+'</g>';}).join('');
  calls.forEach(c=>c.el.remove());calls=[];
  CL.forEach((c,ci)=>{if(c.tk==null)return;const k=D.tricks[c.tk];let i0=clipOf.indexOf(ci),i1=clipOf.lastIndexOf(ci);if(i0<0)return;
    let x0b=1e9,y0b=1e9,x1b=-1e9,y1b=-1e9;for(let k=i0;k<=i1;k++){const p=pts[k];x0b=Math.min(x0b,p[0]);y0b=Math.min(y0b,p[1]);x1b=Math.max(x1b,p[0]);y1b=Math.max(y1b,p[1]);}
    const el=document.createElement('div');el.className='fl-call';el.setAttribute('aria-hidden','true');
    const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
    el.innerHTML='<small>'+clock(k.a)+'</small><b>'+esc(k.name)+'</b>'+num(k.rot,1)+' <span class="l-en">rotations</span><span class="l-fr">rotations</span> · '+num(k.g,1)+' g · '+k.dps+'°/s';
    site.appendChild(el);const w=el.offsetWidth,hh=el.offsetHeight,g8=12;
    const cand=[[x0b-w-g8,y0b],[x1b+g8,y0b],[x0b,y0b-hh-g8],[x1b-w,y0b-hh-g8],[x0b,y1b+g8],[x1b-w,y1b+g8],[x0b-w-g8,(y0b+y1b)/2-hh/2]];
    const fits=([x,y])=>x>=m&&x+w<=W-m&&!OB.some(o=>o[0]<x+w+6&&o[2]>x-6&&o[1]<y+hh+6&&o[3]>y-6);
    const pos=cand.find(fits)||cand.find(([x,y])=>x>=m&&x+w<=W-m)||[m,y0b-hh-g8];
    el.style.left=pos[0]+'px';el.style.top=pos[1]+'px';calls.push({el,i:i0});});
  update();
}
let ticking=false,rowOf=[],vrot=[],clipOf=[],calls=[];
function idxFor(y){let lo=0,hi=maxY.length-1;while(lo<hi){const mid=(lo+hi+1)>>1;if(maxY[mid]<=y)lo=mid;else hi=mid-1;}return lo;}
function trickLabel(h){
  const n=num(h.n,1),g=num(h.g,1);
  if(h.kind==='flip')return '<span class="l-en">'+n+' flips · '+g+' g</span><span class="l-fr">'+n+' flips · '+g+' g</span>';
  const en=h.dir==='L'?'left':'right',frd=h.dir==='L'?'à gauche':'à droite';
  return '<span class="l-en">'+n+' turns '+en+' · '+h.dps+'°/s</span><span class="l-fr">'+n+' tours '+frd+' · '+h.dps+'°/s</span>';
}
let lastTr=null;
function update(){
  ticking=false;if(!pts.length)return;
  const vh=innerHeight,mob=innerWidth<761;
  let i=RM?pts.length-1:idxFor(scrollY+vh*(mob?.5:.6));
  i=Math.max(i,1);
  ln.style.strokeDashoffset=total-cum[i];
  const p=pts[i];tip.setAttribute('transform','translate('+p[0].toFixed(1)+' '+p[1].toFixed(1)+')');
  tip.style.display=(RM||i>=pts.length-1)?'none':'';
  pk.querySelectorAll('g').forEach(g=>g.classList.toggle('on',+g.dataset.i<=i));
  calls.forEach(c=>c.el.classList.toggle('on',RM||c.i+20<=i));
  const r=R[rowOf[i]];
  const live=!RM&&i>1&&i<pts.length-1&&scrollY>40;
  hud.classList.toggle('on',live);
  if(!live)return;
  $('.clk').textContent=clock(r.t);
  $('.g').textContent=num(r.g,1);
  $('.rot').textContent=num(vrot[i]/360,1);
  $('.gbar i').style.width=Math.min(100,r.g/8*100)+'%';
  const h=D.tricks.find(k=>r.t>=k.a&&r.t<=k.b+1)||null;
  if(h!==lastTr){lastTr=h;$('.tr').textContent='';if(h)$('.tr').textContent=h.name;else $('.tr').innerHTML=(r.t<D.acro[0]?'<span class="l-en">Glide from Planpraz</span><span class="l-fr">Plané depuis Planpraz</span>':r.t>D.touchdown-12?'<span class="l-en">Final approach</span><span class="l-fr">Approche finale</span>':'');}
}
addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(update);}},{passive:true});
let to;const relayout=()=>{clearTimeout(to);to=setTimeout(()=>{try{layout();}catch(e){console.error(e);}},120);};
addEventListener('resize',relayout);
try{new ResizeObserver(relayout).observe(site);}catch(e){}
addEventListener('load',relayout);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(relayout);
relayout();
}
if(!document.getElementById('site'))return;
fetch('/assets/flight-line.json?v=1').then(r=>r.json()).then(start).catch(e=>console.error('flight line',e));
})();
