"use strict";
/* ---------- utilidades ---------- */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const azar = (a, b) => a + Math.random() * (b - a);
const espera = ms => new Promise(r => setTimeout(r, datos.rapido ? ms * .4 : ms));
const barajar = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
const igual = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);

const CLAVES = new Set("False True None and or not if elif else for in while def return break import match case".split(" "));
function colorear(linea) {
  return linea.replace(/(#.*)|("[^"]*"?|'[^']*'?)|(\b\d+(?:\.\d+)?\b)|([A-Za-zÁ-ú_]\w*)|([&<>])/g, (t, com, txt, num, pal, raro, pos, todo) => {
    if (com) return `<span class="cm">${esc(t)}</span>`;
    if (txt) return `<span class="st">${esc(t)}</span>`;
    if (num) return `<span class="nu">${t}</span>`;
    if (raro) return esc(t);
    if (CLAVES.has(t)) return `<span class="kw">${t}</span>`;
    return todo[pos + t.length] === "(" ? `<span class="fn">${t}</span>` : t;
  });
}

/* ---------- pixel art ---------- */
const cacheSpr = {};
function sprite(clave, escala = 5) {
  if (!cacheSpr[clave]) {
    let filas = ARTE.dibujos[clave];
    if (filas[0].length === 8) filas = filas.map(f => f + [...f].reverse().join(""));
    const c = document.createElement("canvas"); c.width = c.height = 18;
    const g = c.getContext("2d");
    const lleno = (x, y) => filas[y] && filas[y][x] && filas[y][x] !== ".";
    for (let y = -1; y <= 16; y++) for (let x = -1; x <= 16; x++) {
      let col = null;
      if (lleno(x, y)) {
        const k = filas[y][x]; col = ARTE.colores[k];
        if (y > 10 && k !== "k" && k !== "w") col = col.map(v => v * .85);
      } else if (lleno(x + 1, y) || lleno(x - 1, y) || lleno(x, y + 1) || lleno(x, y - 1)) col = ARTE.colores.k;
      if (col) { g.fillStyle = `rgb(${col})`; g.fillRect(x + 1, y + 1, 1, 1); }
    }
    cacheSpr[clave] = c.toDataURL();
  }
  return `<img class="spr" alt="" src="${cacheSpr[clave]}" width="${18 * escala}" height="${18 * escala}">`;
}

/* ---------- guardado ---------- */
let datos = { hechas: [], record: 0, sonido: true, musica: true, efectos: true, crt: true, vibra: true, rapido: false, sabidas: [], falladas: [], partida: null, tutorial: false };
try { Object.assign(datos, JSON.parse(localStorage.getItem("pyker") || "{}")); } catch (e) { /* sin almacenamiento */ }
const guardar = () => { try { localStorage.setItem("pyker", JSON.stringify(datos)); } catch (e) { /* igual se juega */ } };

/* ---------- sonido (todo sintetizado) ---------- */
let audio = null, maestro = null, pulso = 0, proximo = 0;
function despertarAudio() {
  if (audio) { if (audio.state === "suspended") audio.resume(); return; }
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  audio = new AC(); maestro = audio.createGain(); maestro.gain.value = datos.sonido ? 1 : 0; maestro.connect(audio.destination);
  proximo = audio.currentTime + .1;
  setInterval(musica, 100);
}
function nota(midi, cuando, dur, tipo = "square", vol = .08) {
  const o = audio.createOscillator(), g = audio.createGain();
  o.type = tipo; o.frequency.value = 440 * 2 ** ((midi - 69) / 12);
  g.gain.setValueAtTime(0, cuando); g.gain.linearRampToValueAtTime(vol, cuando + .01); g.gain.exponentialRampToValueAtTime(.001, cuando + dur);
  o.connect(g); g.connect(maestro); o.start(cuando); o.stop(cuando + dur + .02);
}
const FX = { carta: [[84], 0, .07, "triangle", .2], quitar: [[72], 0, .07, "triangle", .16], boton: [[67, 74], .04, .08], ficha: [[88, 95], .03, .12, "sine", .18],
  multi: [[76, 83, 88], .035, .12], bien: [[72, 76, 79, 84], .07, .3, "triangle", .2], mal: [[55, 51, 46], .11, .3, "sawtooth"], moneda: [[83, 88], .07, .2],
  ganar: [[72, 72, 72, 76, 79, 76, 79, 84], .11, .3] };
function suena(n, tono) {
  if (!audio || !datos.sonido || !datos.efectos) return;
  const [notas, paso, dur, tipo, vol] = FX[n];
  notas.forEach((m, i) => nota(m + (tono || 0), audio.currentTime + i * paso, dur, tipo, vol));
}
const ACORDES = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 59, 64], [55, 59, 62, 65]];
function musica() {
  if (!audio || audio.state !== "running" || !datos.musica) return;
  if (proximo < audio.currentTime) proximo = audio.currentTime + .05;
  while (proximo < audio.currentTime + .3) {
    const a = ACORDES[(pulso >> 3) % 4], i = pulso % 8;
    nota(a[[0, 1, 2, 3, 2, 1, 2, 1][i]] + 12, proximo, .5, "sine", .045);
    if (i % 3 === 0) nota(a[0] - 12, proximo, .6, "triangle", .09);
    pulso++; proximo += .24;
  }
}
function alternarSonido() { datos.sonido = !datos.sonido; guardar(); if (maestro) maestro.gain.value = datos.sonido ? 1 : 0; }

/* ---------- escala, fondo y partículas ---------- */
let K = 1;
function ajustar() {
  const v = innerHeight > innerWidth * 1.05;
  document.body.classList.toggle("vertical", v);
  K = Math.min(innerWidth / (v ? 720 : 1280), innerHeight / (v ? 1280 : 720));
  $("#mesa").style.setProperty("--k", K);
  document.documentElement.style.setProperty("--zm", Math.min(1, innerWidth / 940 > innerHeight / 740 ? innerHeight / 740 : Math.max(innerWidth / 940, Math.min(innerWidth / 620, innerHeight / 960))));
  chispas.width = innerWidth; chispas.height = innerHeight;
}
const chispas = $("#chispas"), gc = chispas.getContext("2d");
let particulas = [];
function estallido(el, color, n = 24, fuerza = 260) {
  const r = el.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2;
  for (let i = 0; i < n; i++) {
    const a = azar(0, 6.28), v = azar(.3, 1) * fuerza * K, vida = azar(.4, 1);
    particulas.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 80 * K, vida, total: vida, color, t: azar(4, 9) * K });
  }
}
function confeti() {
  for (let i = 0; i < 220; i++) { const vida = azar(2, 4); particulas.push({ x: azar(0, innerWidth), y: azar(-300, 0), vx: azar(-40, 40), vy: azar(20, 120), vida, total: vida, color: ["#ffc442", "#ff82b4", "#2e94f0", "#4ec484", "#a46ee8"][i % 5], t: 8 * K }); }
}
function flotante(el, txt, color, tam = 40, dy = -50) {
  const r = el.getBoundingClientRect(), m = $("#mesa").getBoundingClientRect(), f = document.createElement("div");
  f.className = "flotante"; f.textContent = txt;
  f.style.cssText = `left:${(r.x + r.width / 2 - m.x) / K}px;top:${(r.y + r.height / 2 - m.y) / K + dy}px;color:${color};font-size:${tam}px`;
  $("#temblor").append(f); setTimeout(() => f.remove(), 1150);
}
function temblar() { if (!datos.vibra) return; const t = $("#temblor"); t.classList.remove("tiembla"); void t.offsetWidth; t.classList.add("tiembla"); }

const PALETAS = { menu: ["#34183f", "#962e5c", "#28648c"], tienda: ["#321c1e", "#924c28", "#60283e"], 0: ["#123434", "#206a56", "#144656"], 1: ["#1c224e", "#34569a", "#462e7a"],
  2: ["#2e1846", "#70388e", "#32286e"], 3: ["#3c2218", "#965c2c", "#603228"], 4: ["#0e2844", "#1e7088", "#184070"], 5: ["#421630", "#9c3460", "#5c265a"],
  6: ["#280e16", "#8a222c", "#341834"], 7: ["#16161e", "#6a5418", "#3a1c4c"] };
const rgb = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255);
let colorMeta = PALETAS.menu.map(rgb), colorActual = colorMeta.map(c => [...c]);
const ambiente = c => { colorMeta = PALETAS[c].map(rgb); };
const fondo = $("#fondo"), gl = fondo.getContext("webgl");
let uT, uC;
if (gl) {
  const shader = (tipo, src) => { const s = gl.createShader(tipo); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, shader(gl.VERTEX_SHADER, "attribute vec2 p;void main(){gl_Position=vec4(p,0,1);}"));
  gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, `precision mediump float;uniform float t;uniform vec3 c[3];uniform vec2 r;
void main(){vec2 p=(floor(gl_FragCoord.xy)-r*.5)/r.y;float d=length(p),a=atan(p.y,p.x)+d*4.-t*.12;vec2 u=vec2(cos(a),sin(a))*d*7.;
for(int i=1;i<4;i++){float f=float(i);u+=vec2(sin(u.y*1.3+t*.35+f),cos(u.x*1.1-t*.27+f*2.))*.8;}
float n=sin(u.x)+cos(u.y);vec3 col=n<-.45?c[0]:(n<.55?c[1]:c[2]);gl_FragColor=vec4(col*(1.08-d*.45),1);}`));
  gl.linkProgram(prog); gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const p = gl.getAttribLocation(prog, "p"); gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
  uT = gl.getUniformLocation(prog, "t"); uC = gl.getUniformLocation(prog, "c");
  fondo.width = 320; fondo.height = 200;
  gl.viewport(0, 0, 320, 200); gl.uniform2f(gl.getUniformLocation(prog, "r"), 320, 200);
}
const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
let antes = 0;
function cuadro(ms) {
  const dt = Math.min(.05, (ms - antes) / 1000); antes = ms;
  if (gl) {
    colorActual.forEach((c, i) => c.forEach((v, j) => c[j] = v + (colorMeta[i][j] - v) * .04));
    gl.uniform1f(uT, quieto ? 4 : ms / 1000); gl.uniform3fv(uC, colorActual.flat()); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gc.clearRect(0, 0, chispas.width, chispas.height);
  if (!quieto) {
    gc.font = `${Math.round(30 * K)}px pix, monospace`; gc.fillStyle = "rgba(255,255,255,.09)";
    ["if", "()", "[ ]", "for", ":", "==", "def", "while", "#", "print", '" "', "+"].forEach((s, i) => {
      const y = innerHeight - ((ms / (38 + i * 5) + i * 137) % (innerHeight + 80)) + 40;
      gc.fillText(s, (i * .0837 + .03) * innerWidth + Math.sin(ms / 1700 + i) * 18, y);
    });
  }
  particulas = particulas.filter(p => (p.vida -= dt) > 0 && p.y < innerHeight + 20);
  for (const p of particulas) {
    p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 420 * K * dt;
    const l = Math.max(2, p.t * Math.min(1, p.vida / p.total * 2));
    gc.fillStyle = p.color; gc.fillRect(p.x - l / 2, p.y - l / 2, l, l);
  }
  requestAnimationFrame(cuadro);
}

/* ---------- reglas ---------- */
const COMODINES = {
  print: ["Loro print()", "+4 multi en «¿Qué sale?»", 4], upper: ["Don upper()", "+40 fichas al completar", 4], pow: ["Rayo pow()", "x2 multi al ordenar", 6],
  len: ["Regla len()", "+12 fichas por carta jugada", 4], math: ["Búho math", "+3 multi siempre", 6], max: ["Corona max()", "x1.5 con racha de 3 o más", 6],
  abs: ["Imán abs()", "x3 en tu última mano", 5], while: ["Uróboros", "+1 multi fijo por cada acierto", 7], def: ["Robot def", "x2 contra jefes", 5],
  round: ["Bola round()", "Redondea a la centena de arriba", 4], int: ["Hucha int()", "+2 monedas por acierto", 5], break: ["Martillo break", "+1 mano por ciega", 5],
  split: ["Tijeras split()", "+2 descartes por ciega", 4], else: ["Escudo else", "El 1er fallo de la ciega no gasta mano", 6],
};
const JEFES = [
  { nombre: "Sintax, el Gremlin", regla: "Sin descartes", descartes: 0 },
  { nombre: "Condesa Elif", regla: "Sin pistas", sinPista: true },
  { nombre: "El Bucle Eterno", regla: "75 segundos por pregunta", tiempo: 75 },
  { nombre: "Gólem Range", regla: "Solo 3 manos", manos: 3 },
  { nombre: "Profesor Módulo", regla: "60 segundos por pregunta", tiempo: 60 },
  { nombre: "La Censora", regla: "Cartas tapadas hasta señalarlas", tapadas: true },
  { nombre: "Doña Def", regla: "Sin descartes y 75 s", descartes: 0, tiempo: 75 },
  { nombre: "Gran Depurador", regla: "Sin pistas. 150 s por ejercicio", tiempo: 150, sinPista: true },
];
const CIEGAS = ["Ciega pequeña", "Ciega grande", "Jefe"], PREMIOS = [3, 4, 5], COLOR_CIEGA = ["var(--azul)", "var(--naranja)", "var(--rojo)"];

function validas(q) {
  let lista = [q.solucion];
  for (const [i, j] of q.libres || []) lista = lista.concat(lista.map(b => { const o = [...b]; [o[i], o[j]] = [o[j], o[i]]; return o; }));
  return lista;
}

function repartoDe(q) {
  const sol = q.solucion, cartas = [...sol, ...q.trampas.slice(0, Math.max(0, 8 - sol.length))];
  for (let i = 0; i < 20; i++) { barajar(cartas); if (!igual(cartas.slice(0, sol.length), sol)) break; }
  return cartas;
}

class Partida {
  constructor(mesa) {
    Object.assign(this, { mesa, ciega: 0, monedas: 4, comodines: [], crece: 0, aciertos: 0, fallos: 0, mejor: 0, mazos: {}, q: null });
  }
  get jefe() { return this.ciega === 2 ? JEFES[this.mesa] : null; }
  objetivo(c = this.ciega) { return Math.round([200, 320, 450][c] * (1 + .15 * this.mesa) / 10) * 10; }
  tiene(k) { return this.comodines.includes(k); }
  empezar() {
    const j = this.jefe || {};
    this.puntos = 0; this.racha = 0;
    this.manos = (j.manos ?? 4) + (this.tiene("break") ? 1 : 0);
    this.descartes = (j.descartes ?? 3) + (this.tiene("split") ? 2 : 0);
    this.escudo = this.tiene("else");
    this.nueva();
  }
  nueva() {
    if (this.estudio) { this.q = this.cola.shift(); this.mano = repartoDe(this.q); return; }
    let mazo = this.mazos[this.mesa];
    if (!mazo || !mazo.length) {
      mazo = this.mazos[this.mesa] = barajar([...MESAS[this.mesa].preguntas]);
      if (mazo.length > 1 && mazo[mazo.length - 1] === this.q) mazo.unshift(mazo.pop());
    }
    this.q = mazo.pop();
    this.mano = repartoDe(this.q);
  }
  jugar(jugada) {
    anotar(this.q, validas(this.q).some(v => igual(v, jugada)));
    if (this.estudio) {
      const ok = validas(this.q).some(v => igual(v, jugada));
      if (ok) this.aciertos++; else this.fallos++;
      return { ok, estudio: true };
    }
    if (!validas(this.q).some(v => igual(v, jugada))) {
      this.fallos++; this.racha = 0;
      if (this.escudo) { this.escudo = false; return { ok: false, escudo: true }; }
      this.manos--; return { ok: false };
    }
    const ultima = this.manos === 1, tipo = this.q.tipo, n = jugada.length;
    this.manos--; this.racha++; this.aciertos++;
    let f = { imprime: 40, teoria: 35, completa: 40 + 10 * n, ordena: 30 + 12 * n }[tipo], m = 2 + Math.min(this.racha - 1, 4);
    const pasos = [], base = { f, m };
    for (const k of this.comodines) {
      let t = null;
      if (k === "print" && tipo === "imprime") { m += 4; t = "+4 multi"; }
      else if (k === "upper" && tipo === "completa") { f += 40; t = "+40 fichas"; }
      else if (k === "pow" && tipo === "ordena") { m *= 2; t = "x2"; }
      else if (k === "len") { f += 12 * n; t = `+${12 * n} fichas`; }
      else if (k === "math") { m += 3; t = "+3 multi"; }
      else if (k === "max" && this.racha >= 3) { m *= 1.5; t = "x1.5"; }
      else if (k === "abs" && ultima) { m *= 3; t = "x3"; }
      else if (k === "while") { this.crece++; m += this.crece; t = `+${this.crece} multi`; }
      else if (k === "def" && this.jefe) { m *= 2; t = "x2"; }
      else if (k === "int") { this.monedas += 2; t = "+2 monedas"; }
      if (t) pasos.push({ k, t, f, m });
    }
    let puntos = Math.floor(f * m);
    if (this.tiene("round")) { puntos = Math.ceil(puntos / 100) * 100; pasos.push({ k: "round", t: "redondeo", f, m }); }
    this.puntos += puntos; this.mejor = Math.max(this.mejor, puntos);
    return { ok: true, base, pasos, f, m, puntos };
  }
  get superada() { return this.puntos >= this.objetivo(); }
  get derrota() { return this.manos <= 0 && !this.superada; }
  cobrar() {
    const d = [["Premio de la ciega", PREMIOS[this.ciega]], ["Manos sin gastar", this.manos], ["Interés (1 por cada 5)", Math.min(Math.floor(this.monedas / 5), 3)]];
    this.monedas += d.reduce((s, x) => s + x[1], 0); return d;
  }
  avanzar() {
    if (this.ciega < 2) { this.ciega++; return true; }
    if (!datos.hechas.includes(this.mesa)) { datos.hechas.push(this.mesa); guardar(); }
    if (this.mesa >= MESAS.length - 1) return false;
    this.mesa++; this.ciega = 0; return true;
  }
  oferta() { return barajar(Object.keys(COMODINES).filter(k => !this.tiene(k))).slice(0, 3); }
}

/* ---------- pantallas ---------- */
let P = null, vista = null, turno = 0, avisoSalir = 0;
const pantalla = $("#pantalla");

function mostrar(nombre, html, fondoDe = "menu") {
  turno++; vista = nombre; ambiente(fondoDe);
  $("#globo").hidden = true;
  pantalla.innerHTML = html;
  const c = $("#cortina"); c.style.setProperty("--w", "10%"); c.classList.remove("on"); void c.offsetWidth; c.classList.add("on");
}
const boton = (accion, texto, color = "var(--azul)", extra = "") => `<button data-a="${accion}" style="--c:${color}" ${extra}>${texto}</button>`;

function palo(v) {
  if (/^["']/.test(v)) return ["#28965a", "♥"];
  if (/^-?[\d. ]+$/.test(v)) return ["#e07e14", "★"];
  if (CLAVES.has(v)) return ["#ce3278", "♦"];
  if (/^[A-Za-z_]\w*$/.test(v)) return ["#246cd6", "●"];
  return ["#8850c8", "▲"];
}
function carta(v, i, larga, extra = "") {
  const [color, s] = palo(v.trim());
  if (larga) {
    const sangria = v.length - v.trimStart().length;
    return `<button class="carta larga ${extra}" data-c="${i}" style="--i:${i};--palo:${color}"><span class="cara"><span><span class="cm">${"·".repeat(sangria)}</span>${colorear(v.trimStart())}</span></span></button>`;
  }
  const largo = v.length, tam = largo <= 3 ? 52 : largo <= 5 ? 40 : largo <= 7 ? 32 : 26;
  return `<button class="carta alta ${extra}" data-c="${i}" style="--i:${i};--palo:${color}"><span class="cara" data-s="${s}"><i>${s}</i><b style="font-size:${tam}px">${esc(v)}</b><i>${s}</i></span></button>`;
}
function comodin(k, i, accion = "info") {
  const [nombre] = COMODINES[k];
  return `<button class="comodin" data-a="${accion}" data-k="${k}" style="--i:${i};--c:rgb(${ARTE.fondos[k]})" aria-label="${esc(nombre)}: ${esc(COMODINES[k][1])}"><span class="arte">${sprite(k, 4)}</span><span style="font-size:${nombre.length > 12 ? 17 : 20}px">${nombre}</span></button>`;
}

function menu() {
  P = null;
  const adornos = ["print", "if", "while", "for", "def", "len", "42", '"uwu"', "==", "math"].map((v, i) => {
    const izq = i < 5, k = i % 5, x = (izq ? 30 : 1130) + (izq ? 1 : -1) * (k % 2 * 120 + k * 8);
    return `<div class="adorno flota" style="left:${x}px;top:${30 + k * 130}px;animation-delay:${-i * .4}s">${carta(v, i, false)}</div>`;
  }).join("");
  const guardada = datos.partida;
  mostrar("menu", `${adornos}<div class="centro menu">
    <h1 class="logo" aria-label="Pyker">${[..."PYKER"].map((l, i) => `<span style="--i:${i}">${l}</span>`).join("")}</h1>
    <p class="rosa" style="font-size:34px">aprende Python jugando cartas</p>
    <div class="flota">${sprite("pipa", 4)}</div>
    <div class="menu-botones">
      ${guardada ? boton("continuar", `CONTINUAR · mesa ${guardada.mesa + 1}`, "var(--naranja)", 'class="ancho"') : ""}
      ${boton("mesas", guardada ? "PARTIDA NUEVA" : "JUGAR", "var(--rojo)", 'class="ancho grande-b"')}
      ${boton("estudiar", "ESTUDIAR", "var(--verde)")}
      ${boton("fallos", `MIS FALLOS (${datos.falladas.length})`, "var(--morado)", datos.falladas.length ? "" : "disabled")}
      ${boton("apuntes", "APUNTES")}
      ${boton("ayuda", "CÓMO JUGAR")}
      ${boton("ajustes", "AJUSTES", "var(--borde)", 'class="ancho"')}
    </div>
    <p class="gris" style="font-size:22px">Aprendidas ${sabidas()} de ${total()} preguntas · Récord ${datos.record}</p>
  </div>`);
}
function ayuda() {
  const pasos = [["1. Lee el código", "Cada jugada es un reto: adivinar la salida, rellenar huecos u ordenar líneas."],
    ["2. Elige cartas en orden", "Toca las cartas. El número rojo marca el orden; toca otra vez para quitarla."],
    ["3. Pulsa JUGAR", "Si aciertas ganas FICHAS x MULTI. La racha de aciertos sube el multi."],
    ["4. Supera la ciega", "Llega a la puntuación antes de quedarte sin manos."],
    ["5. Compra comodines", "Con las monedas compras comodines que multiplican tus puntos. Máximo 5."]];
  mostrar("ayuda", `<div class="centro"><h2>CÓMO JUGAR</h2><div class="pasos">${pasos.map(p => `<div class="panel"><h3>${p[0]}</h3>${p[1]}</div>`).join("")}</div>
    <p class="gris" style="font-size:24px">Teclado: 1-9 elegir · Enter jugar · D descartar · H pista · M sonido · Esc salir</p>${boton("menu", "VOLVER", "var(--rojo)")}</div>`);
}
let volverDeApuntes = "menu";
function apuntes(m = 0, volver = volverDeApuntes) {
  volverDeApuntes = volver;
  mostrar("apuntes", `<nav class="pestanas">${MESAS.map((x, i) => `<button class="${i === m ? "act" : ""}" data-a="hoja" data-n="${i}">${x.nombre}</button>`).join("")}</nav>
    <div class="panel hoja">${APUNTES[m].map(([t, c]) => `<section><h3>${esc(t)}</h3><pre>${c.split("\n").map(colorear).join("\n")}</pre></section>`).join("")}</div>
    <div class="fila">${boton("volver", "VOLVER", "var(--rojo)")}</div>`);
}
function mesas(estudio = false) {
  mostrar("mesas", `<div class="centro"><h2>${estudio ? "¿QUÉ QUIERES ESTUDIAR?" : "ELIGE TU MESA"}</h2><div class="mesas">${MESAS.map((m, i) => `
    <button class="panel tema" data-a="${estudio ? "estudiarMesa" : "elegir"}" data-n="${i}"><span class="gris">Mesa ${i + 1}</span>${datos.hechas.includes(i) ? '<span class="hecha">★</span>' : ""}
    <span class="flota" style="animation-delay:${-i * .3}s">${sprite("jefe" + i, 6)}</span><span class="nombre">${m.nombre}</span>
    <span class="avance"><i style="width:${sabidas(i) / m.preguntas.length * 100}%"></i><b>${sabidas(i)}/${m.preguntas.length} aprendidas</b></span></button>`).join("")}</div>
    ${boton("menu", "VOLVER", "var(--morado)")}</div>`);
}
function ciegas() {
  salvar("ciegas");
  mostrar("ciegas", `<div class="centro"><h2>Mesa ${P.mesa + 1}: ${MESAS[P.mesa].nombre}</h2><p class="oro tit" style="font-size:44px"><span class="moneda"></span>${P.monedas}</p>
    <div class="fila ciegas">${[0, 1, 2].map(i => `<div class="panel ciega ${i === P.ciega ? "actual" : ""}" style="--c:${COLOR_CIEGA[i]}">
      <div class="placa">${CIEGAS[i]}</div>
      ${i < 2 ? `<div class="ficha-ciega ${i === P.ciega ? "flota" : ""}">${"SL"[i]}</div>` : `<div class="flota">${sprite("jefe" + P.mesa, 7)}</div><p class="rosa tit" style="font-size:28px;line-height:1">${JEFES[P.mesa].nombre}</p><p style="font-size:22px;line-height:1">${JEFES[P.mesa].regla}</p>`}
      <div style="margin-top:auto" class="gris">Consigue</div><div class="grande">${P.objetivo(i)}</div>
      <p class="${i < P.ciega ? "verde" : "oro"}" style="font-size:23px">${i < P.ciega ? "SUPERADA" : `Premio: ${PREMIOS[i]} monedas`}</p>
      ${i === P.ciega ? boton("jugarCiega", "¡A JUGAR!", "var(--rojo)") : ""}</div>`).join("")}</div>
    <div class="fila">${boton("apuntesCiega", "APUNTES")}${boton("menu", "MENÚ", "var(--morado)")}</div></div>`, P.mesa);
}

/* ----- partida ----- */
let J = null;
function empezarCiega() {
  P.empezar();
  montarJuego();
  J.puntos = 0; repartir();
  const j = P.jefe;
  anunciar(j ? j.nombre : CIEGAS[P.ciega], j ? j.regla : `Consigue ${P.objetivo()} puntos`, j ? "jefe" + P.mesa : "pipa", j ? "var(--rojo)" : COLOR_CIEGA[P.ciega]);
}
function montarJuego() {
  const j = P.jefe, col = COLOR_CIEGA[P.ciega];
  mostrar("juego", `<div class="partida ${P.estudio ? "estudio" : ""}">
    <aside class="lado">
      <div class="panel objetivo" style="--c:${col}"><div class="placa" style="font-size:29px">${j ? j.nombre : CIEGAS[P.ciega]}</div>
        ${j ? sprite("jefe" + P.mesa, 5) : `<div class="ficha-ciega" style="width:76px;height:76px;font-size:44px">${"SL"[P.ciega]}</div>`}
        <div><span class="gris">Consigue</span><div class="grande">${P.objetivo()}</div><span class="${j ? "rosa" : "oro"}">${j ? j.regla : `Premio ${PREMIOS[P.ciega]} monedas`}</span></div></div>
      <div class="panel marcador"><div>Puntos<strong id="puntos">0</strong></div><div class="barra"><i id="barra"></i></div><small id="faltan"></small></div>
      <div class="panel cuenta"><b class="f" id="fichas">0</b><span class="rojo">x</span><b class="m" id="multi">0</b><small>fichas x multi</small></div>
      <div class="datos"><div class="panel">Manos<b id="manos" style="color:var(--azul)"></b></div><div class="panel">Descartes<b id="descartes" class="rojo"></b></div><div class="panel">Racha<b id="racha" class="verde"></b></div></div>
      <div class="panel pie-lado"><span class="oro"><span class="moneda"></span><span id="monedas"></span></span><span>${P.mesa + 1}-${P.ciega + 1}</span></div>
      <div class="pipa" id="pipa"><div class="bocadillo" id="frase"></div>${sprite("pipa", 5)}</div>
    </aside>
    <section class="zona">
      <div class="comodines">${[0, 1, 2, 3, 4].map(i => P.comodines[i] ? comodin(P.comodines[i], i) : '<div class="hueco"></div>').join("")}
        <div class="ayuda"><b>Comodines ${P.comodines.length}/5</b>${boton("pausa", "PAUSA", "var(--morado)", 'style="font-size:30px;min-height:40px"')}</div></div>
      <div class="panel editor"><header><i></i><i></i><i></i><span id="enunciado"></span><span id="guia"></span></header><div class="codigo" id="codigo"></div><footer id="pie"></footer></div>
      <div id="abajo"></div>
      <div class="botones" id="botones"></div>
    </section>
    <div class="panel reloj" id="reloj" hidden></div></div>`, P.mesa);
  J = { puntos: P.puntos || 0, frase: "¡Tú puedes! Lee con calma." };
}
function decir(frase, animo = "") { J.frase = frase; $("#frase").textContent = frase; $("#pipa").className = "pipa " + animo; }
function marcadores() {
  $("#manos").textContent = P.manos; $("#descartes").textContent = P.descartes; $("#racha").textContent = P.racha; $("#monedas").textContent = P.monedas;
}
function poner(id, v, salta) {
  const e = $("#" + id); e.textContent = v;
  if (id === "multi") e.classList.toggle("arde", v >= 8);
  if (salta) { e.classList.remove("salta"); void e.offsetWidth; e.classList.add("salta"); }
}
function repartir() {
  const q = P.q, jefe = P.jefe || {};
  Object.assign(J, { elegidas: [], estado: "elegir", pista: null, res: null, reloj: jefe.tiempo || 0, larga: q.tipo === "ordena" || P.mano.some(v => v.length > 10) });
  $("#enunciado").textContent = q.tipo === "teoria" ? "Pregunta de teoría" : q.enunciado;
  const pie = [];
  if (q.entradas.length) pie.push(`El usuario escribe: ${q.entradas.map(e => esc(e.includes(" ") ? `"${e}"` : e)).join(", ")}`);
  if (q.tipo === "completa" || q.tipo === "ordena") pie.push(`<span class="verde">Debe salir: ${esc(q.salida)}</span>`);
  $("#pie").innerHTML = pie.map(t => `<span>${t}</span>`).join(""); $("#pie").hidden = !pie.length;
  const tapada = jefe.tapadas ? "tapada" : "";
  $("#abajo").innerHTML = `<div class="mano ${J.larga ? "largas" : ""}">${P.mano.map((v, i) => carta(v, i, J.larga, tapada)).join("")}</div>`;
  if (!J.larga) $$(".carta", $("#abajo")).forEach((c, i) => { const d = i - (P.mano.length - 1) / 2; c.style.setProperty("--giro", d * 2.4 + "deg"); c.style.setProperty("--arco", d * d * 2.2 + "px"); });
  $("#reloj").hidden = !J.reloj; $("#reloj").textContent = J.reloj;
  poner("fichas", 0); poner("multi", 0); marcadores(); decir(J.frase);
  actualizarCartas(); pintarCodigo();
  if (!P.estudio) { ponerPuntos(); salvar("juego"); }
  suena("carta");
}
function pintarCodigo() {
  const q = P.q, caja = $("#codigo"), puestas = J.elegidas.map(i => P.mano[i]);
  if (q.tipo === "teoria") {
    caja.style.setProperty("--tam", "28px");
    caja.innerHTML = `<p class="pregunta">${esc(q.enunciado)}<br><br>${puestas.length ? `<span class="puesto" data-q="0">${esc(puestas[0])}</span>` : '<span class="hueco-c"></span>'}</p>`;
    caja.style.display = "flex"; return;
  }
  caja.style.display = "";
  let lineas;
  if (q.tipo === "ordena") {
    lineas = q.solucion.map((_, i) => i < puestas.length ? `<span class="linea-puesta" data-q="${i}" title="Toca para quitar">${colorear(puestas[i])}</span>` : `<span class="hueco-c ${i === puestas.length ? "siguiente" : ""}"></span>`);
  } else {
    let n = 0;
    lineas = q.codigo.split("\n").map(l => l.split("___").map(colorear).reduce((a, b) => {
      const k = n++, v = puestas[k];
      return a + (v === undefined ? `<span class="hueco-c ${k === puestas.length ? "siguiente" : ""}"></span>` : `<span class="puesto" data-q="${k}" title="Toca para quitar">${colorear(v)}</span>`) + b;
    }));
  }
  caja.style.setProperty("--tam", lineas.length > 8 ? "21px" : lineas.length > 6 ? "24px" : lineas.length > 4 ? "30px" : "36px");
  caja.innerHTML = lineas.map((l, i) => `<div><em>${i + 1}</em><span class="l">${l}</span></div>`).join("");
  // si el programa es largo, se achica la letra hasta que quepa entero
  for (let t = parseInt(caja.style.getPropertyValue("--tam")); t > 15 && caja.scrollHeight > caja.clientHeight; ) caja.style.setProperty("--tam", --t + "px");
}
function actualizarCartas() {
  $$("[data-c]", $("#abajo")).forEach(e => {
    const i = +e.dataset.c, n = J.elegidas.indexOf(i);
    e.classList.toggle("sel", n >= 0); e.classList.toggle("pista", J.pista === i); e.setAttribute("aria-pressed", n >= 0);
    let m = $(".orden", e);
    if (n < 0) { if (m) m.remove(); return; }
    if (!m) { m = document.createElement("span"); m.className = "orden"; e.append(m); }
    m.textContent = n + 1;
  });
  if (J.estado === "elegir") {
    guiar();
    const hay = J.elegidas.length > 0;
    const lleno = J.elegidas.length === P.q.solucion.length;
    $("#botones").innerHTML = boton("jugar", P.estudio ? "COMPROBAR" : "JUGAR", "var(--azul)", (hay ? "" : "disabled") + (lleno ? ' class="listo"' : ""))
      + boton("borrar", "BORRAR", "var(--morado)", hay ? "" : "disabled")
      + (P.estudio ? boton("pista", "PISTA", "var(--naranja)", puedePista() ? "" : "disabled") + boton("saltar", "SALTAR", "var(--rojo)")
        : boton("descartar", "CAMBIAR RETO", "var(--rojo)", P.descartes > 0 ? "" : "disabled") + boton("pista", "PISTA $1", "var(--naranja)", puedePista() ? "" : "disabled"));
  }
}
const puedePista = () => J.pista === null && (P.estudio || (P.monedas >= 1 && !(P.jefe && P.jefe.sinPista)));
function pulsar(i) {
  if (J.estado !== "elegir" || i >= P.mano.length) return;
  const n = J.elegidas.indexOf(i), tope = P.q.solucion.length;
  if (n >= 0) { J.elegidas.splice(n, 1); suena("quitar"); }
  else if (J.elegidas.length < tope) { J.elegidas.push(i); suena("carta"); }
  else if (tope === 1) { J.elegidas = [i]; suena("carta"); }
  else return;
  J.pista = null; pintarCodigo(); actualizarCartas();
}
function pedirPista() {
  if (J.estado !== "elegir" || !puedePista()) return;
  const sol = P.q.solucion; let n = 0;
  while (n < J.elegidas.length && P.mano[J.elegidas[n]] === sol[n]) n++;
  J.elegidas.length = n; if (!P.estudio) P.monedas--;
  J.pista = P.mano.findIndex((v, i) => v === sol[n] && !J.elegidas.includes(i));
  decir("Psst... mira la carta que brilla."); marcadores(); pintarCodigo(); actualizarCartas();
}
async function jugar(porTiempo = false) {
  if (J.estado !== "elegir" || (!porTiempo && !J.elegidas.length)) return;
  J.estado = "animando"; J.pista = null;
  const mio = turno, sigue = () => turno === mio;
  const res = P.jugar(porTiempo ? [] : J.elegidas.map(i => P.mano[i]));
  res.jugada = J.elegidas.map(i => P.mano[i]);
  J.res = res; actualizarCartas(); $("#botones").innerHTML = ""; marcadores(); $("#guia").textContent = "";
  J.elegidas.forEach(i => $(`[data-c="${i}"]`)?.classList.add(res.ok ? "bien" : "mal"));
  if (!P.estudio) salvar("juego", true);
  if (res.estudio) {
    suena(res.ok ? "bien" : "mal"); flotante($("#codigo"), res.ok ? "¡Bien!" : "¡Casi!", res.ok ? "var(--verde)" : "var(--rojo)", 100, 0);
    if (res.ok) J.elegidas.forEach(i => estallido($(`[data-c="${i}"]`), "#4ec484", 18, 220)); else temblar();
    decir(res.ok ? "¡Genial! Mira cómo funciona." : "Mira el paso a paso, ya verás.", res.ok ? "feliz" : "triste");
    await espera(600); if (sigue()) repaso();
    return;
  }
  if (!res.ok) {
    await espera(250); if (!sigue()) return;
    temblar(); suena("mal"); flotante($("#codigo"), res.escudo ? "¡ESCUDO!" : porTiempo ? "¡Tiempo!" : "¡Casi!", "var(--rojo)", 100, 0);
    decir("No pasa nada, fallar también es aprender.", "triste");
    await espera(650); if (sigue()) repaso();
    return;
  }
  const porCarta = res.base.f / J.elegidas.length;
  for (let n = 0; n < J.elegidas.length; n++) {
    await espera(230); if (!sigue()) return;
    const e = $(`[data-c="${J.elegidas[n]}"]`);
    e.classList.remove("golpe"); e.style.animation = "none"; void e.offsetWidth; e.style.animation = ""; e.classList.add("golpe");
    poner("fichas", Math.round(porCarta * (n + 1)), true); suena("ficha", n * 2); estallido(e, "#2e94f0", 12, 160); flotante(e, `+${Math.round(porCarta)}`, "var(--azul)");
  }
  await espera(300); if (!sigue()) return;
  poner("multi", res.base.m, true); suena("multi"); estallido($("#multi"), "#f05254", 16, 170);
  for (const p of res.pasos) {
    await espera(450); if (!sigue()) return;
    const c = $(`.comodin[data-k="${p.k}"]`);
    c.classList.remove("salta"); c.style.animation = "none"; void c.offsetWidth; c.style.animation = ""; c.classList.add("salta");
    poner("fichas", p.f, true); poner("multi", p.m, true); suena(p.t.includes("moneda") ? "moneda" : "multi"); estallido(c, "#ffc442", 16, 190);
    flotante(c, p.t, p.t.includes("moneda") ? "var(--oro)" : "var(--rojo)", 40, 75); marcadores();
  }
  await espera(500); if (!sigue()) return;
  suena("bien"); flotante($("#puntos"), `+${res.puntos}`, "var(--oro)", 76, 40); estallido($("#puntos"), "#ffc442", 40, 300); temblar();
  contar($("#puntos"), J.puntos, P.puntos); J.puntos = P.puntos;
  $("#barra").style.width = Math.min(100, P.puntos / P.objetivo() * 100) + "%";
  ponerPuntos(true);
  decir(["¡Siii! ¡Eso es!", "¡Qué máquina!", "¡Bien leído!", "¡Toma ya!"][P.aciertos % 4], "feliz");
  if (P.racha >= 3) { await espera(200); if (!sigue()) return; flotante($("#codigo"), `¡RACHA x${P.racha}!`, "var(--rosa)", 90, 0); suena("ganar"); }
  if (P.superada) { confeti(); anunciar("¡CIEGA SUPERADA!", `${P.puntos} puntos`, "pipa", "var(--verde)"); }
  await espera(500); if (sigue()) repaso();
}
function contar(el, de, a) {
  const t0 = performance.now();
  (function paso(t) { const k = Math.min(1, (t - t0) / 600); el.textContent = Math.round(de + (a - de) * k); if (k < 1) requestAnimationFrame(paso); })(t0);
}
function repaso() {
  const res = J.res, q = P.q;
  J.estado = "revisar";
  const titulo = res.ok ? (res.estudio ? "¡Correcto!" : `¡Correcto!  ${res.f} fichas x ${res.m} = ${res.puntos}`) : res.escudo ? "Tu escudo te salvó la mano" : "Esta vez no";
  const lista = (t, l, marca) => `<div><h4>${t}</h4>${l.length ? l.map((v, i) => `<pre class="${marca ? (v === q.solucion[i] ? "si" : "no") : "si"}">${marca ? (v === q.solucion[i] ? "✓" : "✗") : q.tipo === "ordena" ? i + 1 : "✓"} ${colorear(v)}</pre>`).join("") : '<pre class="no">(sin respuesta)</pre>'}</div>`;
  const cuerpo = res.ok ? "" : `<div class="comparar">${lista("Tu respuesta", res.jugada, true)}${lista("La correcta", q.solucion, false)}</div>`;
  $("#abajo").innerHTML = `<div class="panel repaso" style="--c:var(${res.ok ? "--verde" : "--rojo"})"><h3>${titulo}</h3><p>${esc(q.explica)}</p>${cuerpo}</div>`;
  $("#reloj").hidden = true;
  const [t, c] = P.estudio ? [P.cola.length ? "SIGUIENTE" : "TERMINAR", "var(--verde)"] : P.superada ? ["COBRAR", "var(--oro)"] : P.derrota ? ["VER FINAL", "var(--rojo)"] : ["SIGUIENTE", "var(--verde)"];
  $("#botones").innerHTML = (q.traza ? boton("traza", "▶ VER PASO A PASO", "var(--morado)") : "") + boton("seguir", t, c, 'class="listo" style="min-width:230px"');
}
function seguir() {
  if (J.estado !== "revisar") return;
  if (P.estudio) return siguienteEstudio();
  if (P.superada) { suena("ganar"); tienda(P.cobrar()); }
  else if (P.derrota) final(false);
  else { P.nueva(); J.frase = "Siguiente reto. ¡Vamos!"; repartir(); }
}
setInterval(() => {
  if (vista !== "juego" || J.estado !== "elegir" || !J.reloj || hayModal()) return;
  J.reloj--; const r = $("#reloj"); r.textContent = J.reloj; r.classList.toggle("rojo", J.reloj <= 10);
  if (!J.reloj) jugar(true);
}, 1000);

/* ----- tienda y final ----- */
let T = null;
function tienda(cobro) { T = { cobro, oferta: P.oferta(), cambio: 3 }; pintarTienda(); }
function pintarTienda() {
  salvar("tienda");
  mostrar("tienda", `<div class="tienda">
    <div><div class="panel cobro"><h3 class="verde" style="font-size:40px">¡Ciega superada!</h3>${T.cobro.map(([n, v]) => `<p><span class="gris">${n}</span><b>+${v}</b></p>`).join("")}<p>Total<b style="font-size:54px">+${T.cobro.reduce((s, x) => s + x[1], 0)}</b></p></div>
      <div class="flota" style="margin:30px auto;width:max-content">${sprite("pipa", 7)}</div></div>
    <div style="display:flex;flex-direction:column;gap:10px">
      <div class="fila" style="justify-content:space-between"><h2 style="font-size:88px">TIENDA</h2><p class="oro tit" style="font-size:60px"><span class="moneda"></span>${P.monedas}</p></div>
      <div class="panel oferta">${T.oferta.map((k, i) => `<div class="venta">${k ? `${comodin(k, i, "comprar")}<span class="precio" style="${P.monedas < COMODINES[k][2] ? "background:var(--gris)" : ""}">$${COMODINES[k][2]}</span>` : '<span class="gris" style="font-size:30px;margin-top:70px">vendido</span>'}</div>`).join("")}</div>
      <p style="font-size:26px">Tus comodines (toca para vender por la mitad)</p>
      <div class="comodines" style="min-height:150px">${P.comodines.map((k, i) => comodin(k, i, "vender")).join("") || '<span class="gris" style="font-size:28px">Todavía no tienes ninguno.</span>'}</div>
      <div class="fila">${boton("cambiar", `CAMBIAR $${T.cambio}`, "var(--verde)", P.monedas >= T.cambio ? "" : "disabled")}${boton("siguiente", "SIGUIENTE", "var(--rojo)")}</div>
    </div></div>`, "tienda");
  $("#cortina").classList.remove("on");
}
function comprar(el) {
  const k = el.dataset.k, precio = COMODINES[k][2];
  if (P.comodines.length >= 5 || P.monedas < precio) { suena("mal"); flotante(el, P.comodines.length >= 5 ? "Vende uno antes" : "No te llega", "var(--rojo)"); return; }
  P.monedas -= precio; P.comodines.push(k); T.oferta[T.oferta.indexOf(k)] = null; suena("moneda"); estallido(el, "#ffc442", 40); pintarTienda();
}
function vender(k) { P.comodines.splice(P.comodines.indexOf(k), 1); P.monedas += Math.max(1, COMODINES[k][2] >> 1); suena("moneda"); pintarTienda(); }
function siguiente() { if (P.avanzar()) ciegas(); else final(true); }
function final(victoria) {
  datos.partida = null;
  datos.record = Math.max(datos.record, P.mejor); guardar();
  const filas = [["Mesa alcanzada", `${P.mesa + 1} - ${MESAS[P.mesa].nombre}`], ["Aciertos", P.aciertos], ["Fallos", P.fallos], ["Mejor mano", P.mejor], ["Récord", datos.record]];
  mostrar("final", `<div class="centro"><h2 style="font-size:104px;color:var(${victoria ? "--oro" : "--rojo"})">${victoria ? "¡HAS GANADO!" : "FIN DE LA PARTIDA"}</h2>
    <div class="flota">${sprite(victoria ? "pipa" : "jefe" + P.mesa, 10)}</div>
    <div class="panel resumen">${filas.map(([a, b]) => `<p><span class="gris">${a}</span><span class="oro">${b}</span></p>`).join("")}</div>
    <div class="fila">${boton("reintentar", "REINTENTAR", "var(--rojo)")}${boton("menu", "MENÚ")}</div></div>`, P.mesa);
  if (victoria) { confeti(); suena("ganar"); }
}

/* ---------- entrada ---------- */
const ACCIONES = {
  menu, mesas: () => mesas(), ayuda, jugar: () => jugar(), seguir, siguiente, comprar, pista: pedirPista,
  apuntes: () => apuntes(0, "menu"), apuntesCiega: () => apuntes(P.mesa, "ciegas"), hoja: e => apuntes(+e.dataset.n),
  volver: () => volverDeApuntes === "ciegas" ? ciegas() : menu(),
  sonido: e => { alternarSonido(); e.textContent = `SONIDO: ${datos.sonido ? "SÍ" : "NO"}`; },
  elegir: e => { P = new Partida(+e.dataset.n); ciegas(); },
  jugarCiega: empezarCiega,
  borrar: () => { J.elegidas = []; J.pista = null; pintarCodigo(); actualizarCartas(); },
  descartar: () => { if (J.estado === "elegir" && P.descartes > 0) { P.descartes--; P.nueva(); J.frase = "¡Fuera! Vienen cartas nuevas."; repartir(); } },
  info: e => globo(e), vender: e => vender(e.dataset.k),
  cambiar: () => { P.monedas -= T.cambio++; T.oferta = P.oferta(); suena("moneda"); pintarTienda(); },
  reintentar: () => { P = new Partida(vista === "final" && datos.hechas.length === MESAS.length ? 0 : P.mesa); ciegas(); },
};
function globo(el) {
  const g = $("#globo"), [n, t] = COMODINES[el.dataset.k], r = el.getBoundingClientRect();
  g.innerHTML = `<b>${n}</b>${t}`; g.hidden = false;
  g.style.zoom = Math.max(K, .6);
  const z = +g.style.zoom, w = g.offsetWidth * z, h = g.offsetHeight * z;
  g.style.left = Math.max(4, Math.min(innerWidth - w - 4, r.x + r.width / 2 - w / 2)) / z + "px";
  g.style.top = (r.bottom + h + 10 < innerHeight ? r.bottom + 10 : r.top - h - 10) / z + "px";
}
document.addEventListener("click", ev => {
  despertarAudio();
  const c = ev.target.closest("[data-c]");
  if (hayModal()) { const m = ev.target.closest("[data-a]"); if (m && !m.disabled) { suena("boton"); ACCIONES[m.dataset.a](m); } return; }
  const puesta = ev.target.closest("[data-q]");
  if (puesta && vista === "juego" && J.estado === "elegir") return pulsar(J.elegidas[+puesta.dataset.q]);
  if (c && vista === "juego") return pulsar(+c.dataset.c);
  if (c) { c.style.animation = "none"; void c.offsetWidth; c.style.animation = "golpe .35s"; suena("carta"); return; }
  const b = ev.target.closest("[data-a]");
  if (!b || b.disabled) return;
  if (b.dataset.a !== "info") suena("boton");
  ACCIONES[b.dataset.a](b);
});
document.addEventListener("contextmenu", ev => { if (vista === "juego" && J.estado === "elegir") { ev.preventDefault(); ACCIONES.borrar(); } });
document.addEventListener("pointermove", ev => {
  const e = ev.target.closest(".carta.alta, .comodin");
  if (e) { const r = e.getBoundingClientRect(); e.style.setProperty("--ry", ((ev.clientX - r.x) / r.width - .5) * 30 + "deg"); e.style.setProperty("--rx", (.5 - (ev.clientY - r.y) / r.height) * 24 + "deg"); }
});
document.addEventListener("pointerout", ev => {
  const e = ev.target.closest(".carta.alta, .comodin");
  if (e && !e.contains(ev.relatedTarget)) { e.style.removeProperty("--rx"); e.style.removeProperty("--ry"); $("#globo").hidden = true; }
});
document.addEventListener("pointerover", ev => { const e = ev.target.closest(".comodin"); if (e && ev.pointerType === "mouse") globo(e); });
document.addEventListener("keydown", ev => {
  if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
  despertarAudio();
  const k = ev.key.toLowerCase();
  if (k === "m") return alternarSonido();
  if (hayModal()) return teclaModal(k);
  if (k === "escape") return vista === "juego" ? pausa() : vista === "apuntes" ? ACCIONES.volver() : menu();
  if (vista === "juego") {
    if (k === "enter" || k === " ") { ev.preventDefault(); if (J.estado === "revisar") seguir(); else jugar(); }
    else if (J.estado !== "elegir") return;
    else if (k >= "1" && k <= "9") pulsar(+k - 1);
    else if (k === "0") pulsar(9);
    else if (k === "backspace" && J.elegidas.length) pulsar(J.elegidas[J.elegidas.length - 1]);
    else if (k === "d") ACCIONES.descartar();
    else if (k === "h") pedirPista();
  }
});
