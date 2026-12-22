/* ---------- progreso ---------- */
function claveDe(q) { return [q.enunciado, q.codigo, q.solucion.join("|")].join("§"); }
const todas = () => MESAS.flatMap(m => m.preguntas);
const total = () => todas().length;
function sabidas(mesa) { const s = new Set(datos.sabidas); return (mesa === undefined ? todas() : MESAS[mesa].preguntas).filter(q => s.has(claveDe(q))).length; }
function anotar(q, ok) {
  const k = claveDe(q);
  datos.falladas = datos.falladas.filter(x => x !== k);
  if (!ok) datos.falladas.push(k); else if (!datos.sabidas.includes(k)) datos.sabidas.push(k);
  guardar();
}

/* ---------- continuar partida ---------- */
function salvar(donde, respondida = false) {
  if (!P || P.estudio) return;
  const { mazos, q, ...resto } = P;
  datos.partida = { ...resto, donde, respondida, pregunta: q ? claveDe(q) : null, tienda: donde === "tienda" ? T : null };
  guardar();
}
function continuar() {
  const g = datos.partida;
  if (!g) return menu();
  const { donde, respondida, pregunta, tienda: t, ...resto } = g;
  P = Object.assign(new Partida(g.mesa), resto);
  P.q = pregunta ? MESAS[P.mesa].preguntas.find(q => claveDe(q) === pregunta) || null : null;
  if (donde === "tienda" && t) { T = t; return pintarTienda(); }
  if (donde !== "juego" || !P.q) return ciegas();
  if (respondida && P.superada) return tienda(P.cobrar());
  if (respondida && P.derrota) return final(false);
  montarJuego();
  J.puntos = P.puntos;
  if (respondida) P.nueva();
  repartir();
}

/* ---------- ayudas en pantalla ---------- */
function ponerPuntos(animando) {
  if (!animando) $("#puntos").textContent = P.puntos;
  $("#barra").style.width = Math.min(100, P.puntos / P.objetivo() * 100) + "%";
  $("#barra").style.background = P.superada ? "var(--verde)" : "";
  $("#faltan").textContent = P.superada ? "¡Objetivo conseguido!" : `Te faltan ${P.objetivo() - P.puntos} puntos`;
}
function guiar() {
  const q = P.q, hay = J.elegidas.length, n = q.solucion.length;
  const texto = { imprime: "Elige lo que sale", teoria: "Elige la respuesta", completa: n > 1 ? `Rellena los huecos ${hay}/${n}` : "Rellena el hueco", ordena: `Ordena las líneas ${hay}/${n}` }[q.tipo];
  const g = $("#guia");
  g.textContent = hay === n ? "¡Listo! Pulsa el botón azul" : texto;
  g.className = hay === n ? "listo" : "";
}

/* ---------- ventanas emergentes ---------- */
const modal = $("#modal");
const hayModal = () => !modal.hidden;
let reproductor = 0, traza = null;
function abrir(html, clase = "") {
  modal.innerHTML = `<div class="panel ventana ${clase}" role="dialog" aria-modal="true">${html}</div>`;
  modal.hidden = false; $("#globo").hidden = true;
}
function cerrar() { clearInterval(reproductor); modal.hidden = true; modal.innerHTML = ""; }
function teclaModal(k) {
  if (k === "escape") return cerrar();
  if (modal.querySelector(".traza")) {
    if (k === "arrowright" || k === "enter" || k === " ") irPaso(traza.i + 1);
    else if (k === "arrowleft") irPaso(traza.i - 1);
  }
}

function pausa() {
  if (vista !== "juego") return;
  abrir(`<h2>PAUSA</h2>${boton("cerrar", "SEGUIR JUGANDO", "var(--verde)")}${boton("apuntesModal", "VER APUNTES DEL TEMA")}
    ${boton("ajustes", "AJUSTES", "var(--borde)")}${boton("menu", "SALIR AL MENÚ", "var(--rojo)")}
    <p class="gris">${P.estudio ? "Tus aciertos ya están guardados." : "La partida se guarda: podrás continuarla."}</p>`);
}
function ajustes() {
  const fila = (clave, nombre) => boton("alternar", `${nombre}: ${datos[clave] ? "SÍ" : "NO"}`, datos[clave] ? "var(--verde)" : "var(--borde)", `data-k="${clave}"`);
  abrir(`<h2>AJUSTES</h2>${fila("sonido", "SONIDO")}${fila("musica", "MÚSICA")}${fila("efectos", "EFECTOS")}${fila("vibra", "TEMBLOR")}
    ${fila("crt", "PANTALLA ANTIGUA")}${fila("rapido", "ANIMACIÓN RÁPIDA")}${boton("cerrar", "LISTO", "var(--azul)")}`);
}
function aplicarAjustes() {
  $("#crt").hidden = !datos.crt;
  if (maestro) maestro.gain.value = datos.sonido ? 1 : 0;
}

/* ---------- ejecución paso a paso ---------- */
function codigoDe(q) {
  if (q.tipo === "ordena") return q.solucion.join("\n");
  let n = 0;
  return q.tipo === "completa" ? q.codigo.replace(/___/g, () => q.solucion[n++]) : q.codigo;
}
function verTraza() {
  const q = P.q;
  traza = { i: 0, q };
  abrir(`<h3>Así lo ejecuta Python</h3>
    <div class="traza">
      <div class="t-codigo">${codigoDe(q).split("\n").map((l, i) => `<div data-l="${i + 1}"><em>${i + 1}</em><span>${colorear(l) || " "}</span></div>`).join("")}</div>
      <div class="t-lado"><h4>Variables</h4><div id="t-vars"></div><h4>Pantalla</h4><pre id="t-salida"></pre></div>
    </div>
    <p id="t-info"></p>
    <div class="fila">${boton("pasoAntes", "◀ ATRÁS", "var(--borde)")}${boton("pasoAuto", "▶ AUTO", "var(--morado)")}${boton("pasoSiguiente", "SIGUIENTE ▶")}${boton("cerrar", "CERRAR", "var(--rojo)")}</div>`, "ancha");
  irPaso(0);
}
function irPaso(i) {
  const pasos = traza.q.traza;
  traza.i = Math.max(0, Math.min(pasos.length - 1, i));
  const [linea, vars, salida, dentro] = pasos[traza.i], antes = traza.i ? pasos[traza.i - 1] : [0, {}, "", ""];
  $$(".t-codigo>div", modal).forEach(d => d.classList.toggle("aqui", +d.dataset.l === linea));
  $(".t-codigo .aqui", modal)?.scrollIntoView({ block: "nearest" });
  $("#t-vars").innerHTML = Object.entries(vars).map(([k, v]) => `<span class="var ${antes[1][k] !== v ? "nueva" : ""}">${k} <b>${esc(v)}</b></span>`).join("") || '<span class="gris">todavía ninguna</span>';
  $("#t-salida").textContent = salida;
  const cambios = [];
  for (const k in vars) if (antes[1][k] !== vars[k]) cambios.push(`${k} vale ${vars[k]}`);
  if (salida !== antes[2]) cambios.push("se escribe en pantalla");
  $("#t-info").textContent = `Paso ${traza.i + 1} de ${pasos.length}, línea ${linea}${dentro ? ` (dentro de ${dentro})` : ""}${cambios.length ? ": " + cambios.join(", ") : ""}`;
  $('[data-a="pasoAntes"]', modal).disabled = traza.i === 0;
  $('[data-a="pasoSiguiente"]', modal).disabled = traza.i === pasos.length - 1;
  suena("carta", Math.min(traza.i, 14));
}
function autoPaso() {
  clearInterval(reproductor);
  if (traza.i >= traza.q.traza.length - 1) irPaso(0);
  reproductor = setInterval(() => { if (traza.i >= traza.q.traza.length - 1) clearInterval(reproductor); else irPaso(traza.i + 1); }, 750);
}

/* ---------- modo estudio ---------- */
function estudiar(cola, mesa, titulo) {
  P = new Partida(mesa);
  Object.assign(P, { estudio: true, cola, titulo, cuantas: cola.length, puntos: 0, racha: 0, manos: 0, descartes: 0, aciertos: 0, fallos: 0 });
  P.nueva();
  montarJuego();
  $(".lado").insertAdjacentHTML("afterbegin", `<div class="panel estudio-info"><div class="placa" style="--c:var(--verde)">${titulo}</div>
    <p>Sin prisa, sin vidas y con pistas gratis.</p><p class="grande" id="e-num"></p><div class="barra"><i id="e-barra" style="background:var(--verde)"></i></div></div>`);
  marcarEstudio();
  repartir();
}
function marcarEstudio() {
  const hechas = P.cuantas - P.cola.length;
  $("#e-num").textContent = `${hechas} / ${P.cuantas}`;
  $("#e-barra").style.width = hechas / P.cuantas * 100 + "%";
}
function siguienteEstudio() {
  if (P.cola.length) { P.nueva(); marcarEstudio(); J.frase = "Siguiente. Tú puedes."; return repartir(); }
  const { aciertos, fallos, titulo } = P;
  confeti(); suena("ganar");
  mostrar("finEstudio", `<div class="centro"><h2>${esc(titulo)}: ¡terminado!</h2><div class="flota">${sprite("pipa", 9)}</div>
    <div class="panel resumen"><p><span class="gris">Aciertos</span><span class="verde">${aciertos}</span></p><p><span class="gris">Fallos</span><span class="rojo">${fallos}</span></p></div>
    <div class="fila">${boton("fallos", "REPASAR FALLOS", "var(--morado)", datos.falladas.length ? "" : "disabled")}${boton("menu", "MENÚ")}</div></div>`);
}
function repasarFallos() {
  const cola = todas().filter(q => datos.falladas.includes(claveDe(q)));
  if (cola.length) estudiar(barajar(cola), 0, "Mis fallos");
}

/* ---------- anuncios a pantalla completa ---------- */
let relojAnuncio = 0;
function anunciar(titulo, texto, dibujo, color) {
  const a = $("#anuncio");
  a.innerHTML = `<div style="--c:${color}">${sprite(dibujo, 8)}<h2>${titulo}</h2><p>${texto}</p></div>`;
  a.hidden = false; a.style.animation = "none"; void a.offsetWidth; a.style.animation = "";
  clearTimeout(relojAnuncio);
  relojAnuncio = setTimeout(() => a.hidden = true, datos.rapido ? 800 : 1500);
}

Object.assign(ACCIONES, {
  menu: () => { cerrar(); menu(); }, pausa, cerrar, ajustes, traza: verTraza, continuar, fallos: () => { cerrar(); repasarFallos(); },
  estudiar: () => mesas(true), estudiarMesa: e => { const n = +e.dataset.n; estudiar(barajar([...MESAS[n].preguntas]), n, MESAS[n].nombre); },
  saltar: () => { if (J.estado !== "elegir") return; if (P.cola.length) { P.nueva(); marcarEstudio(); repartir(); } else siguienteEstudio(); },
  pasoAntes: () => { clearInterval(reproductor); irPaso(traza.i - 1); }, pasoSiguiente: () => { clearInterval(reproductor); irPaso(traza.i + 1); }, pasoAuto: autoPaso,
  alternar: e => { datos[e.dataset.k] = !datos[e.dataset.k]; guardar(); aplicarAjustes(); ajustes(); },
  apuntesModal: () => abrir(`<h3>${MESAS[P.mesa].nombre}</h3><div class="hoja-modal">${APUNTES[P.mesa].map(([t, c]) => `<h4>${esc(t)}</h4><pre>${c.split("\n").map(colorear).join("\n")}</pre>`).join("")}</div>${boton("cerrar", "VOLVER", "var(--rojo)")}`, "ancha"),
});

/* primera visita: tres frases y a jugar */
function bienvenida() {
  if (datos.tutorial) return;
  datos.tutorial = true; guardar();
  abrir(`<div class="flota">${sprite("pipa", 6)}</div><h2>¡Hola! Soy Pipa</h2>
    <p>1. Lee el código de la pantalla.<br>2. Toca las cartas en orden.<br>3. Pulsa el botón azul.</p>
    <p class="gris">Si fallas, te enseño paso a paso lo que hace Python.</p>${boton("cerrar", "¡VAMOS!", "var(--verde)")}`);
}
document.addEventListener("pointerdown", ev => {
  if (!ev.target.closest("button")) return;
  const r = { x: ev.clientX, y: ev.clientY };
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28; particulas.push({ x: r.x, y: r.y, vx: Math.cos(a) * 130, vy: Math.sin(a) * 130 - 40, vida: .35, total: .35, color: "#fff2c0", t: 6 * K }); }
});
addEventListener("resize", ajustar);
ajustar(); aplicarAjustes(); menu(); bienvenida(); requestAnimationFrame(cuadro);
