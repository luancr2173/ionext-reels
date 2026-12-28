// Motion 28/12/2026: "Seu cliente manda foto. Seu atendimento entende?"
import {filme,P,obj3,mat,cursor,balao,logo,botao,textura,COR,T,mix,sai,vaivem,cl,entra} from './kit.js';
const {Group,Mesh}=T;
const cil=(r,h,m,r2=r,seg=64)=>new Mesh(new T.CylinderGeometry(r2,r,h,seg),m);

// ---------- objeto principal: torneira de parede, com gota e vista explodida
function torneira(gota=true){
  const g=new Group(),M=mat.metal(),pt=[];const add=(m,x,y,z,ex,ey)=>{m.position.set(x,y,z);g.add(m);pt.push([m,x,y,ex,ey]);return m;};
  const deita=m=>{m.rotation.z=Math.PI/2;return m;};
  add(deita(cil(.82,.2,M)),-2.3,0,0,-1.1,0);
  add(deita(cil(.62,.42,M,.62,6)),-1.78,0,0,-.65,0);
  add(deita(cil(.42,1.5,M)),-.95,0,0,-.2,0);
  add(new Mesh(new T.SphereGeometry(.68,48,32),M),0,0,0,0,0);
  const c=new Group();c.add(cil(.44,.7,M));const n=cil(.56,.3,M,.56,6);n.position.y=.38;c.add(n);add(c,0,.8,0,0,.55);
  add(cil(.16,.55,mat.branco()),0,1.6,0,0,.95);
  const h=new Group();for(const a of [0,Math.PI/2]){const b=new Mesh(new T.CapsuleGeometry(.17,1.75,12,24),M);b.rotation.set(Math.PI/2,0,a,'ZXY');b.rotation.set(0,a,Math.PI/2,'YXZ');h.add(b);for(const s of [1,-1]){const e=new Mesh(new T.SphereGeometry(.25,24,18),M);e.position.set(Math.cos(a)*.9*s,0,-Math.sin(a)*.9*s);h.add(e);}}
  const k=cil(.36,.26,mat.azul());k.position.y=.12;h.add(k);add(h,0,1.92,0,0,1.55);g.userData.volante=h;
  const cv=new T.CatmullRomCurve3([[.3,.05],[.95,.32],[1.6,.2],[1.98,-.3],[2.05,-1]].map(([x,y])=>new T.Vector3(x,y,0)));
  const b=new Group();b.add(new Mesh(new T.TubeGeometry(cv,80,.34,32),M));const l=new Mesh(new T.TorusGeometry(.33,.085,20,48),M);l.rotation.x=Math.PI/2;l.position.set(2.05,-1,0);b.add(l);add(b,0,0,0,.95,-.25);
  const pr=[];for(let i=0;i<=24;i++){const q=i/24*Math.PI;pr.push(new T.Vector2(Math.sin(q)*.24*Math.pow(Math.sin(q/2),1.1),-Math.cos(q)*-.4));}
  const d=new Mesh(new T.LatheGeometry(pr,32),new T.MeshPhysicalMaterial({color:0x2997ff,roughness:.08,clearcoat:1,side:T.DoubleSide}));g.add(d);d.visible=gota;
  g.userData.pinga=t=>{const p=((t%.85)+.85)%.85/.85;const c=cl(p/.45),f=cl((p-.45)/.55);d.visible=true;d.scale.setScalar(.35+.65*sai(c));d.position.set(2.05,-1.2-.16*c-f*f*6.2,0);if(f>.93)d.visible=false;};
  g.userData.explode=q=>pt.forEach(([m,x,y,ex,ey])=>m.position.set(x+ex*q,y+ey*q,0));
  return g;}

// ---------- a "foto do cliente": a mesma torneira fotografada numa parede de azulejo
const FW=800,FH=1000;const foto=(()=>{
  const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(FW,FH,false);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=.95;
  const s=new T.Scene();const e=new T.Scene();e.background=new T.Color(0x55555a);
  for(const [x,y,z,w,h,i] of [[0,9,4,12,5,6],[-9,2,4,3,9,4],[9,0,5,2,9,3]]){const m=new Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(i,i,i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m);}
  s.environment=new T.PMREMGenerator(r).fromScene(e,.03).texture;
  const az=textura(1024,1024,(x,w)=>{x.fillStyle='#8e8e93';x.fillRect(0,0,w,w);for(let i=0;i<4;i++)for(let j=0;j<4;j++){const v=214+((i*5+j*3)%4)*7;x.fillStyle=`rgb(${v},${v},${v+3})`;x.beginPath();x.roundRect(i*256+5,j*256+5,246,246,10);x.fill();}});
  const p=new Mesh(new T.PlaneGeometry(14,14),new T.MeshStandardMaterial({map:az,roughness:.35}));p.position.z=-1.6;s.add(p);
  const g=torneira(false);g.rotation.set(.12,-.5,0);g.position.set(-.1,-.1,0);s.add(g);
  const k=new T.DirectionalLight(0xffffff,1.8);k.position.set(-4,7,8);k.castShadow=true;k.shadow.mapSize.set(2048,2048);k.shadow.radius=6;Object.assign(k.shadow.camera,{left:-6,right:6,top:6,bottom:-6});s.add(k);
  r.shadowMap.enabled=true;g.traverse(o=>{if(o.isMesh)o.castShadow=true;});p.receiveShadow=true;
  const cam=new T.PerspectiveCamera(34,FW/FH,.1,100);cam.position.set(.5,.5,13);cam.rotation.z=.05;r.render(s,cam);
  const c=document.createElement('canvas');c.width=FW;c.height=FH;const x=c.getContext('2d');x.drawImage(r.domElement,0,0);
  const v=x.createRadialGradient(FW/2,FH/2,300,FW/2,FH/2,760);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.35)');x.fillStyle=v;x.fillRect(0,0,FW,FH);r.dispose();return c;})();
const URL_=foto.toDataURL('image/jpeg',.92);
const capa=(x,a,b,w,h)=>{const k=Math.max(w/FW,h/FH);x.drawImage(foto,(FW-w/k)/2,(FH-h/k)/2,w/k,h/k,a,b,w,h);};
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect(a,b,w,h,r);};
const imgF=(w,h,r=30)=>`<div style="width:${w}px;height:${h}px;border-radius:${r}px;background:url(${URL_}) center/cover"></div>`;
const bolhaFoto=({w=440,h=520,...r})=>({de:'esq',...r,html:`<div style="padding:14px;border-radius:46px;border-bottom-left-radius:12px;background:#26262a">${imgF(w,h,34)}</div>`});
// foto impressa 3D
function foto3(){const g=new Group();g.add(new Mesh(new T.BoxGeometry(4,5,.12),mat.branco()));
  const p=new Mesh(new T.PlaneGeometry(3.68,4.6),new T.MeshBasicMaterial({map:textura(FW,FH,x=>x.drawImage(foto,0,0)),toneMapped:false}));p.position.z=.065;g.add(p);
  const v=new Mesh(new T.PlaneGeometry(3.68,4.6),new T.MeshBasicMaterial({color:0xe9e9ee}));v.position.z=-.065;v.rotation.y=Math.PI;g.add(v);return g;}
// celular com tela viva: desenha(x,w,h,t)
const celVivo=(desenha)=>()=>{const g=obj3.celular({tela:(x,w,h)=>desenha(x,w,h,0)});const tx=g.children[2].material.map;
  g.userData.tela=t=>{const x=tx._x;x.fillStyle='#fff';x.fillRect(0,0,632,1368);desenha(x,632,1368,t);x.fillStyle='#000';rr(x,632/2-88,24,176,50,25);x.fill();tx.needsUpdate=true;};return g;};
const topo=(x,w,nome,sub)=>{x.fillStyle='#f5f5f7';x.fillRect(0,0,w,218);x.fillStyle='#1d1d1f';x.beginPath();x.arc(92,152,42,0,7);x.fill();x.fillStyle='#fff';x.font='40px IDB';x.textAlign='center';x.textBaseline='alphabetic';x.fillText(nome[0],92,166);x.textAlign='left';x.fillStyle='#1d1d1f';x.font='42px IDB';x.fillText(nome,156,150);x.fillStyle='#86868b';x.font='28px IM';x.fillText(sub,156,190);};
const msg=(x,w,y,txt,meu,p,f=1)=>{if(p<=0)return;x.save();x.globalAlpha=cl(p*2);x.font=40*f+'px IDS';x.textAlign='left';x.textBaseline='alphabetic';const L=txt.split('\n'),tw=Math.max(...L.map(l=>x.measureText(l).width))+60*f,h=36*f+L.length*50*f;const a=meu?w-28-tw:28;x.translate(0,(1-sai(p))*40);x.fillStyle=meu?COR.azul:'#e9e9ee';rr(x,a,y,tw,h,32);x.fill();x.fillStyle=meu?'#fff':'#1d1d1f';L.forEach((l,i)=>x.fillText(l,a+30*f,y+(56+i*50)*f));x.restore();};
const fotoMsg=(x,y,w,h,p)=>{if(p<=0)return;const s=mix(.6,1,sai(p));x.save();x.globalAlpha=cl(p*2);x.translate(28,y+h);x.scale(s,s);x.fillStyle='#e9e9ee';rr(x,0,-h,w,h,34);x.fill();rr(x,12,-h+12,w-24,h-24,24);x.clip();capa(x,12,-h+12,w-24,h-24);x.restore();};

// cena 1: a câmera do cliente, o disparo e a foto indo para a conversa
const tF=P('foto')+.06;
const camera=celVivo((x,w,h,t)=>{
  if(t<tF+.12){x.fillStyle='#000';x.fillRect(0,0,w,h);const z=1+.05*Math.sin(t*1.7);x.save();rr(x,0,130,w,930,0);x.clip();x.translate(w/2,595);x.scale(z,z);capa(x,-w/2-20,-490,w+40,980);x.restore();
    const f=sai((t-.5)/.5),m=mix(250,190,f);x.strokeStyle='#fff';x.lineWidth=8;for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){x.beginPath();x.moveTo(w/2+a*m,595+b*(m-60));x.lineTo(w/2+a*m,595+b*m);x.lineTo(w/2+a*(m-60),595+b*m);x.stroke();}
    const ap=t>tF-.1?.82:1;x.strokeStyle='#fff';x.lineWidth=9;x.beginPath();x.arc(w/2,1210,72,0,7);x.stroke();x.fillStyle='#fff';x.beginPath();x.arc(w/2,1210,56*ap,0,7);x.fill();}
  else{topo(x,w,'Sua loja','online');fotoMsg(x,300,500,620,(t-tF-.1)/.3);}
  const b=t<tF?0:1-cl((t-tF-.08)/.22);if(b>0){x.fillStyle=`rgba(255,255,255,${b})`;x.fillRect(0,0,w,h);}});

// cena 3: gôndola enchendo
function gondola(){const g=new Group(),M=mat.metal();for(const x of [-3.05,3.05]){const u=new Mesh(new T.BoxGeometry(.16,6.9,1.5),M);u.position.set(x,0,0);g.add(u);}
  for(const y of [-3.3,-1.1,1.1]){const b=new Mesh(new T.BoxGeometry(6.1,.14,1.6),M);b.position.y=y;g.add(b);}
  const it=[];const bota=(m,x,y,z=0)=>{const q=new Group();q.add(m);q.position.set(x,y,z);g.add(q);it.push([q,y]);};
  const lata=(m)=>{const q=new Group();q.add(cil(.62,1.3,M));const r=cil(.635,.8,m);q.add(r);for(const s of [.65,-.65]){const a=new Mesh(new T.TorusGeometry(.6,.05,12,48),M);a.rotation.x=Math.PI/2;a.position.y=s;q.add(a);}return q;};
  const tij=()=>{const q=new Group();for(let i=0;i<3;i++){const b=new Mesh(new T.BoxGeometry(1.55,.46,.9),mat[i%2?'branco':'grafite']());b.position.y=-.5+i*.5;b.rotation.y=(i-1)*.06;q.add(b);for(const s of [-.45,0,.45]){const f=cil(.13,.01,mat[i%2?'grafite':'metal'](),.13,24);f.rotation.x=Math.PI/2;f.position.set(s,b.position.y,.47);q.add(f);}}return q;};
  const tubo=()=>{const q=new Group();for(const [a,b] of [[-.4,-.35],[.4,-.35],[0,.32]]){const t=new Mesh(new T.TorusGeometry(.32,.075,16,48),mat.branco());t.position.set(a,b,.7);q.add(t);const c=new Mesh(new T.CylinderGeometry(.39,.39,1.4,48,1,true),mat.branco());c.rotation.x=Math.PI/2;c.position.set(a,b,0);q.add(c);const f=new Mesh(new T.CircleGeometry(.32,32),new T.MeshBasicMaterial({color:0x050506}));f.position.set(a,b,.66);q.add(f);}return q;};
  bota(lata(mat.branco()),-2.2,-2.52);bota(lata(mat.azul()),-.75,-2.52);bota(tij(),.77,-2.45);bota(lata(mat.branco()),2.35,-2.52);
  bota(tubo(),-2.2,-.3);bota(tij(),-.6,-.26);bota(lata(mat.grafite()),.72,-.34);bota(tubo(),2.15,-.3);
  bota(tij(),-2.12,1.94);bota(lata(mat.branco()),-.6,1.86);bota(lata(mat.branco()),.75,1.86);bota(tubo(),2.25,1.9);
  g.userData.enche=(t,a,b)=>it.forEach(([q,y],i)=>{const p=(t-a-(b-a)*i/it.length)/.28;q.visible=p>0;q.position.y=y+(1-sai(p))*2.4;q.scale.setScalar(Math.max(.01,sai(p*1.5)));});return g;}

// cena 6: campainha de balcão
function campainha(){const g=new Group();const b=cil(2.3,.4,mat.grafite(),2.15,96);b.position.y=-1.1;g.add(b);
  const d=new Mesh(new T.SphereGeometry(1.95,72,40,0,Math.PI*2,0,Math.PI/2),mat.metal());d.position.y=-.85;g.add(d);const a=new Mesh(new T.TorusGeometry(1.95,.09,18,96),mat.metal());a.rotation.x=Math.PI/2;a.position.y=-.85;g.add(a);
  const p=new Group();p.add(cil(.13,.6,mat.metal()));const c=new Mesh(new T.SphereGeometry(.34,32,24),mat.grafite());c.scale.y=.6;c.position.y=.32;p.add(c);g.add(p);
  g.userData.toca=(t,ts)=>{let q=0,s=0;for(const k of ts){const u=t-k;if(u>-.08&&u<.14)q=1-Math.abs(u-.03)/.11;if(u>0)s=Math.max(s,Math.exp(-u*7)*(u<.6?1:0)*Math.sin(u*70));}p.position.y=1.28-.2*Math.max(0,q);d.rotation.z=a.rotation.y=s*.03;};return g;}

// cena da loja: fachada, caminho e pino
function fachada(){const g=new Group();const box=(w,h,d,m,x,y,z)=>{const b=new Mesh(new T.BoxGeometry(w,h,d),m);b.position.set(x,y,z);g.add(b);return b;};
  box(5.6,3.6,2.2,mat.branco(),0,.2,-.6);box(5.9,.22,2.5,mat.metal(),0,2.1,-.6);box(6.6,.16,6.4,mat.metal(),0,-1.68,1.2);
  box(1.25,2.3,.1,mat.grafite(),1.6,-.45,.55);box(.08,.5,.14,mat.metal(),1.15,-.45,.62);box(2.9,1.55,.1,mat.grafite(),-1,-.25,.55);box(3.1,.1,.2,mat.metal(),-1,-1.08,.56);
  for(let i=0;i<8;i++){const a=box(.7,.1,1.25,i%2?mat.branco():mat.grafite(),-2.45+i*.7,.95,1.05);a.rotation.x=.55;}
  const s=new Mesh(new T.PlaneGeometry(3.4,.62),new T.MeshBasicMaterial({map:textura(1024,187,(x,w,h)=>{x.fillStyle='#1d1d1f';x.textAlign='center';x.textBaseline='middle';x.font='150px IDB';x.fillText('sua loja',w/2,h/2);}),transparent:true,toneMapped:false}));s.position.set(0,1.62,.52);g.add(s);
  const pts=[];for(let i=0;i<9;i++){const q=i/8;const b=cil(.15,.08,mat.azul(),.15,32);b.position.set(mix(-2.6,1.6,vaivem(q)),-1.55,mix(4.1,1.35,q));g.add(b);pts.push(b);}
  const pino=new Group();const e=new Mesh(new T.SphereGeometry(.62,48,32),mat.azul());e.position.y=1.5;pino.add(e);const c=new Mesh(new T.ConeGeometry(.52,1.3,48),mat.azul());c.rotation.x=Math.PI;c.position.y=.65;pino.add(c);const o=new Mesh(new T.SphereGeometry(.27,32,24),mat.branco());o.position.set(0,1.5,.45);pino.add(o);g.add(pino);
  g.userData.anda=(t,a,b)=>{pts.forEach((p,i)=>{const q=sai((t-a-(b-a)*i/9)/.25);p.visible=q>0;p.scale.setScalar(Math.max(.01,q));});const q=vaivem((t-a)/(b-a));const k=cl(q);pino.position.set(mix(-2.6,1.6,vaivem(k)),-1.5+Math.abs(Math.sin(k*Math.PI*3))*.7,mix(4.1,1.35,k));};return g;}

// cantos de foco em volta de algo
const foco=({w,h,cor='#2997ff',...r})=>({de:'fundo',...r,html:`<div style="position:relative;width:${w}px;height:${h}px">${['left:0;top:0;border-width:10px 0 0 10px;border-radius:26px 0 0 0','right:0;top:0;border-width:10px 10px 0 0;border-radius:0 26px 0 0','right:0;bottom:0;border-width:0 10px 10px 0;border-radius:0 0 26px 0','left:0;bottom:0;border-width:0 0 10px 10px;border-radius:0 0 0 26px'].map(s=>`<i style="position:absolute;box-sizing:border-box;width:90px;height:90px;border:0 solid ${cor};${s}"></i>`).join('')}</div>`});
const pilula=({t,...r})=>({de:'baixo',...r,html:`<div style="padding:22px 42px;border-radius:999px;background:#1d1d1f;color:#fff;font:46px IDS;letter-spacing:-.02em;white-space:nowrap">${t}</div>`});
// campo de formulário vazio com cursor piscando
const campo=({t,risca,...r})=>({de:'dir',x:540,...r,html:`<div style="position:relative;width:820px;height:136px;box-sizing:border-box;border-radius:36px;background:#fff;border:3px solid #d2d2d7;display:flex;align-items:center;padding:0 46px;font:56px IDS;letter-spacing:-.03em;color:#1d1d1f">${t}<span class="c" style="width:5px;height:64px;background:#2997ff;margin-left:26px"></span><b class="r" style="position:absolute;left:30px;top:64px;height:8px;border-radius:4px;background:#1d1d1f;width:0"></b></div>`,
  anima(d,t){d.querySelector('.c').style.opacity=t%.6<.36&&t<risca?1:0;d.querySelector('.r').style.width=760*vaivem((t-risca)/.28)+'px';d.firstChild.style.color=t>risca+.1?'#a1a1a6':'#1d1d1f';}});
// catálogo que rola até o item
const itens=['Registro de pressão','Sifão sanfonado','Joelho 90°','Torneira de bancada','Veda-rosca','Chuveiro elétrico','Torneira de parede','Mangueira','Caixa de descarga','Luva de correr'];
const catalogo=({gira,acha,...r})=>({...r,html:`<div style="width:860px;height:690px;border-radius:52px;background:#141416;border:2px solid #2c2c2e;box-sizing:border-box;overflow:hidden;position:relative"><div class="l" style="position:absolute;left:28px;right:28px;top:0">${itens.map((n,i)=>`<div class="i" style="height:136px;margin-bottom:14px;border-radius:32px;background:#1f1f22;display:flex;align-items:center;justify-content:space-between;padding:0 40px;font:50px IDS;letter-spacing:-.03em;color:#f5f5f7">${n}${i===6?'<span class="e" style="font:36px IDB;background:#fff;color:#1478e6;border-radius:999px;padding:12px 26px;letter-spacing:-.02em">em estoque</span>':''}</div>`).join('')}</div><div style="position:absolute;inset:0;background:linear-gradient(#141416,transparent 22%,transparent 78%,#141416)"></div></div>`,
  anima(d,t){const q=vaivem((t-gira)/(acha-gira));d.querySelector('.l').style.transform=`translateY(${mix(28,-(6*150)+277,q)}px)`;const k=sai((t-acha)/.25);d.querySelectorAll('.i').forEach((e,i)=>{if(i===6){e.style.background=k>.3?COR.azul:'#1f1f22';}else e.style.opacity=1-.6*k;});const s=d.querySelector('.e');s.style.opacity=k;s.style.transform=`scale(${mix(.5,1,k)})`;}});
// relógio digital que corre enquanto a foto espera
const hora=({a,b,...r})=>({de:'cima',...r,html:`<div class="h" style="width:560px;text-align:center;font:150px IDB;letter-spacing:-.04em;color:#f5f5f7;font-variant-numeric:tabular-nums">9:12</div>`,anima(d,t){const m=Math.floor(mix(552,707,vaivem((t-a)/(b-a))));d.querySelector('.h').textContent=`${Math.floor(m/60)}:${String(m%60).padStart(2,'0')}`;}});
// conversa que é entregue à equipe
const conversa=({...r})=>({...r,html:`<div style="width:620px;box-sizing:border-box;padding:26px;border-radius:44px;background:#fff;border:2px solid #d2d2d7;box-shadow:0 26px 60px rgba(0,0,0,.2);display:flex;gap:26px;align-items:center">${imgF(170,200,26)}<div style="display:flex;flex-direction:column;gap:16px"><div style="background:#e9e9ee;color:#1d1d1f;border-radius:26px;padding:16px 26px;font:36px IDS;width:max-content">Tem essa aí?</div><div style="background:#2997ff;color:#fff;border-radius:26px;padding:16px 26px;font:36px IDS;width:max-content">Vou te ajudar!</div></div></div>`});
const equipe=({acende,...r})=>({...r,html:`<div class="q" style="width:780px;height:420px;box-sizing:border-box;padding:38px 46px;border-radius:52px;background:#f0f0f3;border:4px dashed #b8b8bf"><div style="display:flex;align-items:center;gap:22px;font:52px IDB;letter-spacing:-.03em;color:#1d1d1f"><div style="display:flex">${['#1d1d1f','#6e6e73','#a1a1a6'].map((c,i)=>`<svg width="76" height="76" viewBox="0 0 76 76" style="margin-left:${i?-22:0}px"><circle cx="38" cy="38" r="36" fill="${c}" stroke="#f0f0f3" stroke-width="4"/><circle cx="38" cy="30" r="11" fill="#fff"/><path d="M17 60a21 18 0 0 1 42 0z" fill="#fff"/></svg>`).join('')}</div>Sua equipe</div></div>`,anima(d,t){const k=t>acende;d.querySelector('.q').style.borderColor=k?COR.azul:'#b8b8bf';d.querySelector('.q').style.borderStyle=k?'solid':'dashed';}});

const fim=P('ionext',2);
filme({dur:48,
 sons:[{t:tF,som:'clique',vol:1},{t:P('loja')+.1,som:'pop',vol:.5},{t:P('whatsapp'),som:'aviso',vol:.6},{t:P('quem')+.45,som:'pop',vol:.5},{t:P('esse')-.05,som:'whoosh',vol:.5},{t:P('outra')+.05,som:'whoosh',vol:.7},{t:P('loja',2)+.12,som:'impacto',vol:.6},
  {t:P('agente')-.1,som:'pop',vol:.6},{t:P('pergunta'),som:'pop',vol:.5},{t:P('estoque')+.05,som:'clique',vol:.8},{t:P('responde',2),som:'aviso',vol:.5},{t:P('complicado')-.1,som:'whoosh',vol:.6},{t:P('equipe')+.1,som:'pop',vol:.6},{t:P('entender')-.02,som:'impacto',vol:.5},{t:fim+.12,som:'clique',vol:1}],
 cenas:[
 // GANCHO
 {de:0,fundo:'preto',y:1310,obj:[{faz:camera,x:540,y:700,em:-.3,esc:1.28,giro:[.06,-.42],gira:.16,anima:(g,t)=>g.userData.tela(t)}],
  texto:[{t:'Sabe aquela hora',em:.07,peso:'leve',sai:P('que')+.2},{t:'que o seu cliente',em:P('que')+.2,peso:'leve',livre:true},{t:'manda foto?',em:P('manda'),tam:150}]},
 {de:P('seu',2)-.06,fundo:'branco',entra:'iris',y:900,texto:[{t:'Seu atendimento',em:P('seu',2),peso:'leve',tam:96},{t:'entende?',em:P('entende'),tam:200,bloco:P('entende')+.12}]},
 // PROBLEMA
 {de:P('sábado')-.05,fundo:'preto',y:1330,obj:[{faz:gondola,x:540,y:680,em:P('sábado')-.03,de:'baixo',esc:1.12,giro:[.12,-.38],gira:.13,anima:(g,t)=>g.userData.enche(t,P('manhã'),P('cheia')+.1)}],
  texto:[{t:'Sábado de manhã,',em:P('sábado'),sai:P('loja')-.02,tam:110},{t:'loja de material',em:P('loja'),peso:'leve'},{t:'de construção',em:P('construção')-.12,peso:'leve',livre:true},{t:'cheia.',em:P('cheia'),tam:170}]},
 {de:P('chega')-.05,fundo:'preto',y:1130,ui:[{html:`<div style="width:900px;box-sizing:border-box;padding:34px 38px;border-radius:52px;background:#1f1f22;border:2px solid #38383c;display:flex;gap:30px;align-items:center;color:#f5f5f7"><div style="width:120px;height:120px;border-radius:32px;background:#25d366;display:flex;align-items:center;justify-content:center"><svg width="70" height="70" viewBox="0 0 24 24" fill="#fff"><path d="M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4.500V17a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/></svg></div><div style="flex:1"><div style="display:flex;justify-content:space-between;font:50px IDB;letter-spacing:-.03em">Cliente novo<span style="font:36px IM;color:#a1a1a6">9:12</span></div><div style="font:44px IM;color:#d2d2d7;margin-top:8px">enviou uma foto</div></div></div>`,x:540,y:720,em:P('whatsapp')-.1,de:'cima'}],
  texto:[{t:'Chega no WhatsApp',em:P('chega'),peso:'leve',tam:90},{t:'a foto',em:P('foto',2)-.2,tam:170,livre:true}]},
 {de:P('de',4)+.1,fundo:'preto',y:1330,obj:[{faz:torneira,x:500,y:700,em:P('de',4)+.1,de:'dir',esc:1.42,giro:[.14,-.5],gira:.16,anima:(g,t)=>g.userData.pinga(t-P('pingando')+.38)}],
  texto:[{t:'de uma torneira',em:P('de',4)+.12,peso:'leve',livre:true},{t:'pingando:',em:P('pingando'),tam:150}]},
 {de:P('tem')-.06,fundo:'preto',ui:[bolhaFoto({x:470,y:690,w:560,h:680,em:P('tem')-.05}),balao({t:'Tem essa aí?',tam:96,x:470,y:1170,em:P('tem')+.02})]},
 {de:P('quem')-.06,fundo:'branco',y:1290,obj:[{faz:campainha,x:540,y:720,em:P('quem')-.05,de:'baixo',esc:1.35,giro:[.42,-.2],gira:.1,anima:(g,t)=>g.userData.toca(t,[.45,.75,1.05,1.35,1.6].map(k=>P('quem')+k))}],
  texto:[{t:'Quem podia responder',em:P('quem'),peso:'leve'},{t:'tá no balcão.',em:P('tá'),tam:140}]},
 {de:P('fica')-.35,fundo:'preto',y:1330,ui:[bolhaFoto({x:540,y:800,w:380,h:470,em:P('fica')-.33,de:'baixo'}),hora({x:540,y:400,em:P('fica')-.2,a:P('fica'),b:P('esperando')+.8})],
  texto:[{t:'A foto fica lá,',em:P('fica')-.28,peso:'leve',livre:true},{t:'esperando.',em:P('esperando'),tam:150,cor:'#a1a1a6'}]},
 // VIRADA
 {de:P('esse')-.06,fundo:'branco',entra:'iris',y:520,ui:[campo({t:'Marca',y:830,em:P('marca')-.05,risca:P('medida')+.3}),campo({t:'Modelo',y:990,em:P('modelo')-.05,risca:P('medida')+.35}),campo({t:'Medida',y:1150,em:P('medida')-.05,risca:P('medida')+.4})],
  texto:[{t:'Esse cliente',em:P('esse'),peso:'leve'},{t:'não vai digitar',em:P('não'),tam:138}]},
 {de:P('ele')-.06,fundo:'branco',y:1300,obj:[{faz:foto3,x:540,y:650,em:P('ele')-.05,de:'esq',esc:1.25,giro:[.08,-.45],gira:.3}],
  texto:[{t:'Ele manda a foto',em:P('ele'),peso:'leve'},{t:'porque é mais',em:P('porque'),peso:'leve'},{t:'fácil.',em:P('fácil'),tam:170}]},
 {de:P('ninguém')-.2,fundo:'preto',y:900,texto:[{t:'E se ninguém',em:P('ninguém')-.17,peso:'leve',tam:100,livre:true},{t:'responde,',em:P('responde'),tam:190}]},
 {de:P('ele',2)-.06,fundo:'preto',y:1300,
  obj:[{faz:celVivo((x,w,h,t)=>{topo(x,w,'Sua loja','sem resposta');fotoMsg(x,280,440,540,1);msg(x,w,850,'Tem essa aí?',false,1,1.6);}),x:290,y:720,em:P('ele',2)-.05,de:'esq',esc:.98,giro:[.04,.3],gira:0,anima:(g,t)=>{g.userData.feito||(g.userData.tela(0),g.userData.feito=1);}},
       {faz:celVivo((x,w,h,t)=>{const c=P('loja',2)-.04;topo(x,w,'Outra loja','online');fotoMsg(x,280,440,540,(t-c)/.2);msg(x,w,850,'Tem essa aí?',false,(t-c-.12)/.25,1.6);msg(x,w,1020,'Tem, sim!',true,(t-c-.42)/.25,1.9);}),x:790,y:720,em:P('ele',2)+.05,de:'dir',esc:.98,giro:[.04,-.3],gira:0,anima:(g,t)=>g.userData.tela(t)},
       {faz:foto3,x:300,y:640,em:P('ele',2)-.05,de:'fundo',esc:.5,giro:[0,.2],gira:0,sombra:false,move:[[P('pra')-.05,770,640,.5]],anima:(g,t)=>{const q=cl((t-P('pra')+.05)/.6);const e=sai((t-P('foto',5)+.1)/.3);g.visible=e>0&&t<P('loja',2)+.05;g.scale.setScalar(Math.max(.001,.5*e));g.position.z=1.6;g.position.y+=Math.sin(q*Math.PI)*2;g.rotation.z=Math.sin(q*Math.PI)*-.4;}}],
  texto:[{t:'ele manda a mesma foto',em:P('ele',2),peso:'leve'},{t:'pra outra loja.',em:P('pra'),tam:132}]},
 // A IONEXT
 {de:P('agente')-.14,fundo:'branco',entra:'iris',y:1290,obj:[{faz:()=>obj3.bloco({lado:4.4}),x:540,y:700,em:P('agente')-.12,de:'fundo',esc:1.15,giro:[.16,-.5],gira:.3}],
  texto:[{t:'O agente de IA',em:P('agente')-.1,peso:'leve',livre:true},{t:'da IONEXT',em:P('ionext')-.22,tam:150,livre:true}]},
 {de:P('entende',2)-.05,fundo:'branco',y:1330,ui:[{html:`<div style="position:relative;width:600px;height:750px">${imgF(600,750,44)}<div class="s" style="position:absolute;left:0;right:0;height:150px;background:linear-gradient(rgba(41,151,255,0),rgba(41,151,255,.5));border-bottom:7px solid #2997ff"></div></div>`,x:540,y:680,em:P('entende',2)-.05,de:'baixo',anima(d,t){const q=vaivem((t-P('entende',2)-.3)/1.0);const s=d.querySelector('.s');s.style.top=mix(-150,593,q)+'px';s.style.opacity=q>0&&q<1?1:0;d.firstChild.style.overflow='hidden';d.firstChild.style.borderRadius='44px';}}],
  texto:[{t:'entende a foto',em:P('entende',2),tam:132},{t:'que o cliente manda.',em:P('manda',4)-.6,peso:'leve',livre:true}]},
 {de:P('ele',3)-.05,fundo:'branco',y:1360,obj:[{faz:torneira,x:500,y:640,em:P('ele',3)-.04,de:'fundo',esc:1.2,giro:[.14,-.55],gira:.3,sombra:false,anima:g=>{g.children.at(-1).visible=false;}}],
  ui:[foco({w:760,h:640,x:540,y:640,em:P('vê')}),pilula({t:'torneira de parede',x:540,y:1040,em:P('é',2)-.08})],
  texto:[{t:'Ele vê',em:P('ele',3),peso:'leve'},{t:'o que é,',em:P('vê')+.12,tam:150,livre:true}]},
 {de:P('pergunta')-.05,fundo:'branco',y:1290,ui:[bolhaFoto({x:250,y:500,w:270,h:330,em:P('pergunta')-.05}),balao({t:'A rosca é de 1/2<br>ou de 3/4?',lado:'agente',tam:66,x:700,y:800,em:P('pergunta')+.08}),balao({t:'1/2',tam:66,x:190,y:1010,em:P('certeza')-.02})],
  texto:[{t:'pergunta o que falta',em:P('pergunta'),peso:'leve'},{t:'pra ter certeza,',em:P('pra',2),tam:122}]},
 {de:P('consulta')-.05,fundo:'preto',y:1300,ui:[catalogo({x:540,y:680,em:P('consulta')-.05,gira:P('consulta')+.2,acha:P('estoque')})],
  texto:[{t:'consulta o catálogo',em:P('consulta'),peso:'leve'},{t:'e o estoque',em:P('estoque')-.25,tam:150,livre:true}]},
 {de:P('responde',2)-.18,fundo:'preto',y:1180,ui:[balao({t:'Tem, sim! Posso<br>separar pra você?',lado:'agente',tam:78,x:600,y:780,em:P('responde',2)-.1})],
  texto:[{t:'e responde',em:P('responde',2)-.15,peso:'leve',livre:true},{t:'se tem.',em:P('se',2)-.05,tam:170}]},
 {de:P('tiver')-.2,fundo:'branco',entra:'iris',y:1330,obj:[{faz:fachada,x:575,y:680,em:P('tiver')-.18,de:'baixo',esc:1.04,giro:[.38,-.42],gira:.1,sombra:false,anima:(g,t)=>g.userData.anda(t,P('já'),P('loja',3)+.12)}],
  texto:[{t:'Se tiver,',em:P('tiver')-.13,peso:'leve',sai:P('já')+.02,livre:true},{t:'já leva o cliente',em:P('já'),peso:'leve'},{t:'até a loja.',em:P('até'),tam:150}]},
 {de:P('caso')-.26,fundo:'preto',y:1310,obj:[{faz:torneira,x:520,y:740,em:P('caso')-.25,de:'esq',esc:1.12,giro:[.14,-.45],gira:.3,anima:(g,t)=>{g.children.at(-1).visible=false;g.userData.explode(vaivem((t-P('mais',2)+.05)/.6));}}],
  texto:[{t:'E se o caso for mais',em:P('caso')-.2,peso:'leve',livre:true},{t:'complicado,',em:P('complicado'),tam:160}]},
 {de:P('passa')-.06,fundo:'branco',y:1310,ui:[equipe({x:540,y:860,em:P('passa')-.05,acende:P('equipe')+.1}),conversa({x:540,y:390,em:P('passa')-.02,de:'cima',move:[[P('sua')-.1,540,925,1]]})],
  texto:[{t:'passa a conversa',em:P('passa'),peso:'leve'},{t:'pra sua equipe',em:P('pra',3),tam:132}]},
 {de:P('com')-.06,fundo:'branco',y:1330,obj:[{faz:celVivo((x,w,h,t)=>{topo(x,w,'Cliente novo','com a sua equipe');fotoMsg(x,250,340,400,(t-P('foto',7)+.05)/.3);const d=P('tudo');msg(x,w,670,'Tem essa aí?',false,(t-d)/.25);msg(x,w,780,'A rosca é de 1/2\nou de 3/4?',true,(t-d-.16)/.25);msg(x,w,940,'Não sei… e o cano\ntá vazando',false,(t-d-.32)/.25);msg(x,w,1100,'Vou chamar a\nequipe pra você',true,(t-d-.48)/.25);}),x:540,y:670,sombra:false,em:P('com')-.05,de:'baixo',esc:1.2,giro:[.05,.36],gira:-.12,anima:(g,t)=>g.userData.tela(t)}],
  texto:[{t:'com a foto',em:P('com'),tam:120,apaga:P('tudo')},{t:'e tudo o que foi falado.',em:P('tudo')-.1,peso:'leve',livre:true}]},
 // FECHAMENTO
 {de:P('fala')-.42,fundo:'preto',y:1310,obj:[{faz:foto3,x:540,y:720,em:P('fala')-.41,de:'dir',esc:1.25,giro:[.06,.45],gira:-.35}],
  texto:[{t:'O cliente fala',em:P('fala')-.35,peso:'leve',livre:true},{t:'por foto.',em:P('por'),tam:170}]},
 {de:P('seu',3)-.06,fundo:'branco',entra:'iris',y:900,texto:[{t:'Seu atendimento',em:P('seu',3),peso:'leve',tam:96},{t:'precisa',em:P('precisa'),peso:'leve',tam:96},{t:'entender.',em:P('entender'),tam:190,bloco:P('entender')+.1}]},
 {de:P('quer')-.06,fundo:'preto',segura:true,y:860,ui:[logo({x:540,y:480,w:300,em:P('quer')-.05}),botao({t:'Chama a IONEXT',x:540,y:1190,em:P('chama')-.05,clica:fim+.12}),cursor({em:P('chama')+.02,caminho:[[P('chama')+.02,980,1560],[fim+.06,700,1215]],clica:[fim+.12]})],
  texto:[{t:'Quer isso no seu',em:P('quer'),peso:'leve'},{t:'atendimento?',em:P('atendimento',3),tam:140}]},
]});
