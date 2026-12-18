const SC=[0,7.15,13.5,18.35,21.35,28.55,31.65,99];
IC.abelha='<svg viewBox="0 0 120 100"><ellipse cx="44" cy="30" rx="22" ry="14" fill="rgba(220,235,255,.75)" stroke="#fff" stroke-width="2" transform="rotate(-25 44 30)"/><ellipse cx="70" cy="28" rx="20" ry="13" fill="rgba(220,235,255,.6)" stroke="#fff" stroke-width="2" transform="rotate(20 70 28)"/><ellipse cx="60" cy="58" rx="38" ry="26" fill="#f6c431"/><path d="M42 36 q-6 22 0 44" stroke="#1b1b1f" stroke-width="9" fill="none"/><path d="M62 33 q-6 25 0 50" stroke="#1b1b1f" stroke-width="9" fill="none"/><path d="M80 38 q-5 20 0 40" stroke="#1b1b1f" stroke-width="8" fill="none"/><circle cx="24" cy="54" r="14" fill="#1b1b1f"/><circle cx="19" cy="50" r="3.5" fill="#fff"/><path d="M97 60 l18 6 -18 4z" fill="#2a2a2e"/></svg>';
IC.lupa2='<svg viewBox="0 0 24 24" fill="none" stroke="#8a909e" stroke-width="2.4" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/></svg>';
IC.estrela='<svg viewBox="0 0 24 24" fill="#f6c431"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.1l-5.7 3.2 1.2-6.4L2.8 9.5l6.4-.8z"/></svg>';
const browser=(w,h,inner,extra='')=>`<div class="card" style="width:${w}px;height:${h}px;overflow:hidden;${extra}"><div style="height:44px;background:#e6e8ed;display:flex;align-items:center;gap:9px;padding-left:18px"><i style="width:13px;height:13px;border-radius:50%;background:#ff5f57"></i><i style="width:13px;height:13px;border-radius:50%;background:#febc2e"></i><i style="width:13px;height:13px;border-radius:50%;background:#28c840"></i></div>${inner}</div>`;

// ---------- cena 1: a abelha
add({x:540,y:640,a:0,b:7.15,kind:'pop',z:5,sy:-120,bee:true,html:`<div style="width:300px;height:250px">${IC.abelha}</div>`,w:300,h:250});
add({x:540,y:640,a:1.3,b:2.75,kind:'glow',sh:false,z:2,html:`<div style="width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,rgba(255,90,90,.35),rgba(255,90,90,0) 65%)"></div>`});
add({x:540,y:900,a:1.45,b:2.75,kind:'pop',sh:false,z:6,html:`<div class="pill" style="background:#3a3f4b;font-size:32px">não é isso que dói</div>`});
add({x:540,y:690,a:3.7,b:7.15,kind:'pop',z:7,html:browser(560,380,`<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:336px;gap:14px"><div style="font-family:IDB;font-size:70px;color:#c6cad3">404</div><div style="font-size:28px;color:#8a909e">site não encontrado</div></div>`),w:560,h:380});
add({x:540,y:950,a:5.9,b:7.15,kind:'pop',sh:false,z:8,html:`<div class="pill" style="background:#ff3b30;font-size:32px">isso sim dói</div>`});

// ---------- cena 2: Instagram -> busca vazia
add({x:330,y:700,a:7.3,b:13.5,kind:'pop',sy:-60,z:3,html:`<div class="dark" style="width:300px;height:520px;border-radius:46px;padding:16px;box-sizing:border-box"><div style="width:100%;height:100%;border-radius:34px;background:#f4f5f7;padding:22px;box-sizing:border-box">
 <div style="display:flex;align-items:center;gap:12px"><div style="width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,#f6c431,#ff5a7a)"></div><div style="font-family:IDB;font-size:22px;color:#1d2230">sua empresa</div></div>
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:22px">${Array.from({length:9},(_,i)=>`<div style="aspect-ratio:1;border-radius:6px;background:${['#cfd3dc','#b9c6e0','#e3c9b9'][i%3]}"></div>`).join('')}</div></div></div>`,w:300,h:520});
T(470,520,'heart',120,9.1,13.5,{z:6});
add({x:740,y:640,a:10.25,b:13.5,kind:'pop',z:4,html:browser(400,330,`<div style="padding:26px"><div style="display:flex;align-items:center;gap:12px;border-radius:999px;background:#f1f2f5;padding:14px 20px"><div style="width:30px;height:30px">${IC.lupa2}</div><div id="busca" style="font-size:26px;color:#1d2230"></div></div><div id="nada" style="margin-top:42px;text-align:center;font-size:26px;color:#8a909e;opacity:0">Nenhum resultado</div></div>`),w:400,h:330});

// ---------- cena 3: na dúvida, fecha com quem parece mais sério
add({x:310,y:700,a:13.65,b:18.35,kind:'pop',z:3,html:card(360,300,`<div style="padding:30px"><div style="font-family:IDB;font-size:30px">Você</div><div style="font-size:24px;color:#8a909e;margin-top:8px">só Instagram</div><div style="margin-top:34px;height:16px;border-radius:8px;background:#e2e4e9;width:80%"></div><div style="margin-top:14px;height:16px;border-radius:8px;background:#e2e4e9;width:55%"></div></div>`),w:360,h:300});
add({x:770,y:700,a:13.8,b:18.35,kind:'pop',z:3,html:card(360,300,`<div style="padding:30px"><div style="font-family:IDB;font-size:30px">Concorrente</div><div style="font-size:24px;color:#1d7fe8;margin-top:8px">site profissional</div><div style="margin-top:34px;height:16px;border-radius:8px;background:#cfe3ff;width:80%"></div><div style="margin-top:14px;height:16px;border-radius:8px;background:#cfe3ff;width:55%"></div></div>`),w:360,h:300});
T(770,520,'check',120,15.55,18.35,{z:6});
T(310,520,'estrela',120,16.55,18.35,{z:6});
add({x:310,y:910,a:16.65,b:18.35,kind:'pop',sh:false,z:6,html:`<div class="lbl" style="color:#cfd3dc">trabalho melhor</div>`});

// ---------- cena 4: primeira impressão
add({x:540,y:690,a:18.45,b:21.35,kind:'pop',z:4,html:browser(640,440,`<div style="padding:40px"><div style="width:62%;height:34px;border-radius:10px;background:#1d2230"></div><div style="width:44%;height:22px;border-radius:8px;background:#c6cad3;margin-top:18px"></div><div style="width:200px;height:56px;border-radius:999px;background:#2997ff;margin-top:40px"></div><div style="display:flex;gap:14px;margin-top:40px">${'<div style="flex:1;height:70px;border-radius:14px;background:#eef0f4"></div>'.repeat(3)}</div></div>`),w:640,h:440});
add({x:540,y:690,a:19.35,b:21.35,kind:'glow',sh:false,z:2,html:`<div style="width:900px;height:620px;border-radius:50%;background:radial-gradient(ellipse,rgba(41,151,255,.35),rgba(41,151,255,0) 65%)"></div>`});

// ---------- cena 5: a IONEXT cria o site
add({x:540,y:1040,a:21.45,b:28.55,kind:'pop',z:2,html:`<div class="dark" style="width:340px;height:120px;display:flex;align-items:center;justify-content:center;gap:16px"><div style="width:50px;height:42px">${LOGO}</div><div style="font-family:IDB;font-size:36px;color:#fff;letter-spacing:1px">IONEXT</div></div>`,w:340,h:120});
add({x:540,y:620,a:22.55,b:28.55,kind:'pop',sy:-70,z:4,html:`<div class="dark" style="width:330px;height:620px;border-radius:52px;padding:16px;box-sizing:border-box"><div style="width:100%;height:100%;border-radius:38px;background:linear-gradient(180deg,#0f1a2e,#16233d);padding:34px 26px;box-sizing:border-box;position:relative;overflow:hidden">
 <div style="width:70%;height:26px;border-radius:8px;background:#fff"></div><div style="width:50%;height:18px;border-radius:6px;background:#5b6b8a;margin-top:14px"></div>
 <div style="height:200px;border-radius:20px;margin-top:28px;background:radial-gradient(circle at 60% 40%,#4aa8ff,#1d3f7a 60%,#16233d)"></div>
 <div style="display:flex;gap:10px;margin-top:22px">${'<div style="flex:1;height:60px;border-radius:12px;background:#22314f"></div>'.repeat(3)}</div>
 <div id="wbtn" style="position:absolute;left:26px;right:26px;bottom:36px;height:70px;border-radius:999px;background:#25d366;color:#fff;font-family:IDB;font-size:24px;display:flex;align-items:center;justify-content:center;gap:10px;opacity:0">${IC.chat.replace('#1d7fe8','#fff')} Falar no WhatsApp</div>
 <div id="ripple" style="position:absolute;left:50%;bottom:71px;width:30px;height:30px;margin-left:-15px;margin-bottom:-15px;border-radius:50%;border:4px solid #fff;opacity:0"></div></div></div>`,w:330,h:620});
add({x:250,y:500,a:24.55,b:28.55,kind:'pop',sh:false,z:6,html:`<div class="pill" style="background:#3a3f4b;font-size:28px">bonito no celular</div>`});
add({x:540,y:620,a:22.75,b:28.55,kind:'glow',sh:false,z:1,html:`<div style="width:700px;height:760px;border-radius:50%;background:radial-gradient(ellipse,rgba(41,151,255,.3),rgba(41,151,255,0) 65%)"></div>`});

// ---------- cena 6: confia antes de chamar
add({x:540,y:620,a:28.7,b:31.65,kind:'pop',z:4,html:card(560,170,`<div style="padding:30px 36px;display:flex;align-items:center;gap:20px"><div style="width:70px;height:70px;border-radius:50%;background:#18a058;color:#fff;font-family:IDB;font-size:34px;display:flex;align-items:center;justify-content:center">C</div><div><div style="font-family:IDB;font-size:34px">Cliente confiante</div><div style="font-size:26px;color:#5b6170">antes de te chamar</div></div></div>`),w:560,h:170});
B(560,860,'Oi! Vi seu site e quero um orçamento',29.95,31.65,{ag:true,z:6});

// ---------- cena 7: CTA
add({x:540,y:640,a:31.75,b:99,kind:'pop',sh:false,z:4,html:`<div style="width:220px;height:184px">${LOGO}</div>`});
add({x:540,y:640,a:31.75,b:99,kind:'glow',sh:false,z:1,html:`<div style="width:700px;height:500px;border-radius:50%;background:radial-gradient(ellipse,rgba(41,151,255,.35),rgba(41,151,255,0) 65%)"></div>`});
add({x:540,y:830,a:31.95,b:99,kind:'pop',sh:false,z:4,html:`<div style="font-family:IDB;font-size:56px;color:#fff;letter-spacing:4px">IONEXT</div>`});
add({x:540,y:1010,a:33.5,b:99,kind:'pop',sh:false,z:4,html:`<div class="pill" style="background:linear-gradient(160deg,#4aa8ff,#1d7fe8);font-size:44px;padding:28px 60px;box-shadow:0 18px 40px rgba(41,151,255,.35)">Chama a IONEXT</div>`});

