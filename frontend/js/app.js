const state = { language: "en", page: "dashboard" };
const copy = {
  en: {workspace:"Workspace", dashboard:"Dashboard", classical:"Classical Cryptography", modern:"Modern Cryptography",
       asymmetric:"Asymmetric Encryption", hashing:"Hashing Laboratory", signatures:"Digital Signatures",
       files:"File Encryption", ai:"AI Security Intelligence", password:"Password Analyzer",
       compare:"Algorithm Comparison", information:"Information Center", history:"Activity History", about:"About Project"},
  ar: {workspace:"مساحة العمل", dashboard:"لوحة التحكم", classical:"التشفير التقليدي", modern:"التشفير الحديث",
       asymmetric:"التشفير غير المتماثل", hashing:"مختبر التجزئة", signatures:"التوقيعات الرقمية",
       files:"تشفير الملفات", ai:"ذكاء الأمن الاصطناعي", password:"فحص قوة كلمة المرور",
       compare:"مقارنة الخوارزميات", information:"مركز المعلومات", history:"سجل النشاط", about:"عن المشروع"}
};
const nav = [
 ["dashboard","▦","dashboard"],["classical","◈","classical"],["modern","⬡","modern"],["asymmetric","◉","asymmetric"],
 ["hashing","#","hashing"],["signatures","✎","signatures"],["files","▣","files"],["ai","AI","ai"],
 ["password","⌕","password"],["compare","⇄","compare"],["information","i","information"],["history","◷","history"],["about","ⓘ","about"]
];

function renderNav(){
  document.getElementById("mainNav").innerHTML = nav.map(([key,icon,page]) =>
    `<button class="nav-link ${state.page===page?"active":""}" data-page="${page}">
      <span class="nav-icon">${icon}</span><span>${copy[state.language][key]}</span></button>`).join("");
  document.querySelectorAll(".nav-link").forEach(b=>b.onclick=()=>openPage(b.dataset.page));
}
function t(key){ return copy[state.language][key] || key; }

async function openPage(page){
  state.page=page;
  document.getElementById("pageTitle").textContent=t(page);
  renderNav();
  document.querySelector(".sidebar").classList.remove("open");
  if(page==="dashboard") await renderDashboard();
  else if(page==="classical") await renderClassical();
  else renderGeneric(page);
}
async function renderDashboard(){
  const app=document.getElementById("app");
  app.innerHTML=`<div class="page-head"><div><h1 data-i18n="dashboard">${t("dashboard")}</h1><p class="muted">Security operations overview</p></div></div>
  <div class="stats-grid" id="statsGrid"></div><div class="dashboard-grid">
  <div class="panel"><h3>Recent Activities</h3><div id="recentActivities">Loading...</div></div>
  <div class="panel"><h3>Most Used Algorithms</h3><div id="mostUsed" class="algo-list"></div></div></div>`;
  try{
    const r=await fetch("/api/dashboard/stats");const data=await r.json();const s=data.stats;
    const cards=[["encryptions","Encryption Operations"],["decryptions","Decryption Operations"],["hashings","Hashing Operations"],
      ["security_scans","Security Scans"],["files_encrypted","Files Encrypted"],["algorithms_available","Available Algorithms"]];
    document.getElementById("statsGrid").innerHTML=cards.map(([k,l],i)=>`<div class="stat-card ${i===0?"accent":""}">
      <div class="label">${l}</div><div class="value">${s[k]??0}</div></div>`).join("");
    document.getElementById("recentActivities").innerHTML=data.recent.length?data.recent.map(x=>`
      <div class="activity"><span>${x.algorithm} · ${x.operation}</span><span class="muted">${x.created_at}</span></div>`).join(""):
      `<div class="muted">No operations recorded yet</div>`;
    document.getElementById("mostUsed").innerHTML=data.most_used.length?data.most_used.map(x=>`
      <div class="algo-row"><span>${x.algorithm}</span><b>${x.count}</b></div>`).join(""):`<span class="muted">No usage data</span>`;
  }catch(e){document.getElementById("statsGrid").innerHTML='<div class="panel">Unable to load dashboard</div>'}
}
async function renderClassical(){
  const r=await fetch("/api/classical/algorithms");const d=await r.json();
  const cards=[...d.substitution.map(x=>["Substitution",x]),...d.transposition.map(x=>["Transposition",x])]
  document.getElementById("app").innerHTML=`<div class="page-head"><div><h1>${t("classical")}</h1><p class="muted">15 classical cryptography algorithms</p></div></div>
  <div class="lab-grid">${cards.map(([cat,x])=>`<article class="lab-card" data-algo="${x}"><small class="muted">${cat}</small><h3>${x}</h3><p>Encrypt, decrypt, validate, and inspect execution steps.</p></article>`).join("")}</div>
  <div class="panel crypto-form" style="margin-top:14px"><h3>Classical Operation</h3>
  <label>Plaintext or ciphertext</label><textarea id="classicalText" rows="4"></textarea>
  <div class="form-row"><div><label>Key</label><input id="classicalKey" placeholder="Key or matrix"></div>
  <div><label>Algorithm</label><select id="classicalAlgo">${cards.map(([,x])=>`<option>${x}</option>`).join("")}</select></div></div>
  <div class="button-row"><button id="classicalEncrypt">Encrypt</button><button id="classicalDecrypt">Decrypt</button><button id="classicalClear" class="secondary">Clear</button></div>
  <pre id="classicalOutput" class="output"></pre></div>`;
  document.querySelectorAll(".lab-card").forEach(card=>card.onclick=()=>{document.getElementById("classicalAlgo").value=card.dataset.algo});
  document.getElementById("classicalClear").onclick=()=>{document.getElementById("classicalText").value="";document.getElementById("classicalKey").value="";document.getElementById("classicalOutput").textContent=""};
  for(const op of ["Encrypt","Decrypt"]) document.getElementById("classical"+op).onclick=async()=>{
    const algorithm=document.getElementById("classicalAlgo").value;
    const payload={text:document.getElementById("classicalText").value,key:document.getElementById("classicalKey").value};
    const response=await fetch(`/api/classical/${algorithm}/${op.toLowerCase()}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    document.getElementById("classicalOutput").textContent=JSON.stringify(await response.json(),null,2);
  };
}
function renderGeneric(page){
  const isPassword=page==="password";
  const isAi=page==="ai";
  const isHash=page==="hashing";
  const isModern=["modern","asymmetric","signatures","files","compare","information"].includes(page);
  const title=t(page);
  document.getElementById("app").innerHTML=`<div class="page-head"><div><h1>${title}</h1><p class="muted">SecureShield module</p></div></div>
  <div class="panel crypto-form"><h3>${title}</h3>
  ${isPassword?`<label>Password (kept local)</label><input id="genericInput" type="password">`:
    isHash?`<label>Text to hash</label><textarea id="genericInput" rows="4"></textarea><label>Algorithm</label><select id="genericAlgorithm"><option>sha256</option><option>sha512</option><option>blake2b</option><option>md5</option></select>`:
    isAi?`<label>URL or message to analyze</label><textarea id="genericInput" rows="4"></textarea><label>Analysis type</label><select id="genericAlgorithm"><option value="phishing">Phishing URL</option><option value="message">Suspicious Message</option></select>`:
    isModern?`<label>Input</label><textarea id="genericInput" rows="4"></textarea><label>Operation</label><select id="genericAlgorithm">${page==="modern"?`<option>AES-256-GCM</option><option>ChaCha20</option>`:page==="asymmetric"?`<option>RSA-2048-OAEP</option><option>X25519-Exchange</option>`:page==="signatures"?`<option>Ed25519</option><option>ECDSA</option><option>RSA-PSS</option>`:"<option>Compare</option><option>Information</option>"}</select>`:
    `<p class="muted">This section provides project information and recorded operations.</p>`}
  ${isPassword||isHash||isAi||isModern?`<div class="button-row"><button id="genericRun">Run Analysis</button><button id="genericClear" class="secondary">Clear</button></div><pre id="genericOutput" class="output"></pre>`:""}</div>`;
  if(!document.getElementById("genericRun")) return;
  document.getElementById("genericClear").onclick=()=>{document.getElementById("genericInput").value="";document.getElementById("genericOutput").textContent=""};
  document.getElementById("genericRun").onclick=async()=>{
    const input=document.getElementById("genericInput").value;
    let endpoint,body;
    if(isPassword){endpoint="/api/ai/password";body={password:input}}
    else if(isHash){endpoint="/api/hashing/"+document.getElementById("genericAlgorithm").value;body={text:input}}
    else if(isAi){const kind=document.getElementById("genericAlgorithm").value;endpoint="/api/ai/"+kind;body=kind==="phishing"?{url:input}:{text:input}}
    else if(page==="modern"){endpoint="/api/symmetric/generate-key";body={bits:256}}
    else if(page==="asymmetric"){endpoint="/api/asymmetric/x25519/exchange";body={}}
    else if(page==="signatures"){endpoint="/api/signatures/generate-key";body={algorithm:"ed25519"}}
    else {endpoint="/api/dashboard/stats";body={}}
    const response=await fetch(endpoint,{method: endpoint.includes("stats")?"GET":"POST",headers:{"Content-Type":"application/json"},body: endpoint.includes("stats")?null:JSON.stringify(body)});
    document.getElementById("genericOutput").textContent=JSON.stringify(await response.json(),null,2);
  };
}
document.getElementById("langToggle").onclick=()=>{
  state.language=state.language==="en"?"ar":"en";
  document.documentElement.lang=state.language;document.documentElement.dir=state.language==="ar"?"rtl":"ltr";
  document.getElementById("langToggle").textContent=state.language==="en"?"العربية":"English";
  renderNav();openPage(state.page);
};
document.getElementById("menuToggle").onclick=()=>document.querySelector(".sidebar").classList.toggle("open");
renderNav();openPage("dashboard");
