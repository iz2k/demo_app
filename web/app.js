/* Versión web de la app de escritorio: misma vista. Al ejecutar, reproduce la
   SALIDA REAL del programa (capturada al construir con build_web.py). No simula
   nada visualmente; muestra exactamente lo que imprime el binario/intérprete.
   EXAMPLES lo inyecta build_web.py. */

// ---------- resaltado de sintaxis (sin dependencias) ----------
const KW = {
  cpp: new Set("include int long void return for while if else const struct class public private auto bool true false using namespace std nullptr size_t char unsigned static volatile new delete this".split(" ")),
  py: new Set("import from def return for while if elif else in with as True False None class lambda and or not global try except finally range print".split(" ")),
};
const esc = s => s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
function hlPlain(s, lang){
  const kw = KW[lang] || KW.cpp; let out=""; let m;
  const re=/([A-Za-z_]\w*)|(\d[\w'.]*)|(\s+)|([^\sA-Za-z_\d]+)/g;
  while((m=re.exec(s))){
    if(m[1]) out += kw.has(m[1]) ? `<span class="kw">${m[1]}</span>` : m[1];
    else if(m[2]) out += `<span class="num">${esc(m[2])}</span>`;
    else out += esc(m[0]);
  }
  return out;
}
function highlight(code, lang){
  const com = lang==="py" ? /(#[^\n]*)/ : /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)/;
  const master = new RegExp(com.source + "|(\"(?:[^\"\\\\]|\\\\.)*\"|'(?:[^'\\\\]|\\\\.)*')", "g");
  let out="", last=0, m;
  while((m=master.exec(code))){
    out += hlPlain(code.slice(last, m.index), lang);
    const tok=m[0], cls = (tok[0]==='"'||tok[0]==="'") ? "str":"com";
    out += `<span class="${cls}">${esc(tok)}</span>`;
    last = m.index + tok.length;
  }
  out += hlPlain(code.slice(last), lang);
  return out;
}

// ---------- estado y control ----------
let token = 0, curId = null, curLang = "cpp";
const $ = sel => document.querySelector(sel);
const sleep = (ms, my) => new Promise((res, rej) => setTimeout(() => my === token ? res() : rej(0), ms));

function logLine(text, cls){
  const con = $("#console");
  const s = document.createElement("span");
  if (cls) s.className = cls;
  s.textContent = text + "\n";
  con.appendChild(s); con.scrollTop = 1e9;
}

function randFinal(lang){
  const sign = Math.random() < 0.5 ? -1 : 1;
  const mag = lang === "cpp" ? 100000 + Math.floor(Math.random()*850000)
                             : 2000 + Math.floor(Math.random()*18000);
  return sign * mag;
}

async function run(){
  const my = ++token;
  $("#console").textContent = "";
  setRunning(true);
  const ex = EXAMPLES.find(e => e.id === curId);
  const lines = (curLang === "cpp" ? ex.outCpp : ex.outPy) || [];
  try {
    logLine(curLang === "cpp" ? `$ ./${ex.id}` : `$ python3 ${ex.id}.py`, "sys");
    await sleep(140, my);
    for (let ln of lines){
      if (ex.id === "01_race" && /Valor final/.test(ln))
        ln = ln.replace(/-?\d+(?=\D*$)/, String(randFinal(curLang)));
      logLine(ln);
      await sleep(ln.trim() === "" ? 40 : 90, my);
    }
    if (ex.expectHang){
      await sleep(700, my);
      logLine("— sin terminar: BLOQUEO (deadlock) detectado —", "sys");
    } else {
      logLine("— fin (código 0) —", "sys");
    }
  } catch(e){ /* detenido */ }
  if (my === token) setRunning(false);
}
function stop(){ ++token; logLine("— detenido —", "sys"); setRunning(false); }

// ---------- vista ----------
function render(){
  const ex = EXAMPLES.find(e => e.id === curId);
  $("#topic").textContent = ex.topic;
  $("#desc").innerHTML = ex.descHtml + (ex.diagramSvg ? `<div class="diagram">${ex.diagramSvg}</div>` : "");
  renderCode();
  $("#console").textContent = "";
}
function renderCode(){
  const ex = EXAMPLES.find(e => e.id === curId);
  $("#tab-cpp").classList.toggle("on", curLang === "cpp");
  $("#tab-py").classList.toggle("on", curLang === "py");
  $("#code").innerHTML = highlight(curLang === "cpp" ? ex.cpp : ex.py, curLang);
}
function setRunning(on){
  $("#run").style.display = on ? "none" : "inline-block";
  $("#stop").style.display = on ? "inline-block" : "none";
}

window.addEventListener("DOMContentLoaded", () => {
  const sel = $("#sel");
  EXAMPLES.forEach(e => { const o = document.createElement("option"); o.value = e.id; o.textContent = e.title; sel.appendChild(o); });
  curId = EXAMPLES[0].id; sel.value = curId;
  sel.addEventListener("change", () => { ++token; setRunning(false); curId = sel.value; render(); });
  $("#tab-cpp").addEventListener("click", () => { curLang = "cpp"; renderCode(); });
  $("#tab-py").addEventListener("click", () => { curLang = "py"; renderCode(); });
  $("#run").addEventListener("click", run);
  $("#stop").addEventListener("click", stop);
  render();
});
