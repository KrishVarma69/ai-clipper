// shots/lib.js: parametric shot templates. Every shot in story/shots.json is registered here and
// drawn by the template named in params.type, so the shot list alone drives the whole film.
import { E, V, S, registerShot, mood, layer, blurLayer, veil, backdrop, ease, prog, clamp, lerp, key, rng, noise,
         talkAmount, seg, circle, ring, rr, poly, glow, alpha, shade, mix, linGrad, text, measure, FONTS } from '/engine/core.js';
import { drawFigure, POSES, posesAt, breathe, walkPose, bigFace, headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';
import { home, classroom, studio, street, bridge, bedroom, bus, desk, audience, GROUND } from '../sets/world.js';
import { CAST } from '../cast.js';
import { fullery, insula, rooftop, circus, romeExtras, accessory, dayCard, nameCard16 } from '../sets/rome16.js';
import { ocean, deck, cabin, crowsnest, radio, corridor, plan, titanicExtras, accessoryT } from '../sets/titanic16.js';
import { harbour, gate, farm, study, plagueExtras, accessoryP } from '../sets/plague16.js';
import { vista, bakery, slope, forum, villa, road, pompeiiExtras, accessoryPo } from '../sets/pompeii16.js';
import { icefield, camp, sea, island, ridge, station, hold, shackExtras, accessoryS } from '../sets/shack16.js';
import { moscow, winter, warcamp, dunes } from '../sets/hist16.js';

const SETS = { home, classroom, studio, street, bridge, bedroom, bus, fullery, insula, rooftop, circus, ocean, deck, cabin, crowsnest, radio, corridor, plan, harbour, gate, farm, study, vista, bakery, slope, forum, villa, road, icefield, camp, sea, island, ridge, station, hold, moscow, winter, warcamp, dunes };
const ui = () => S().ui;
const SAFE9 = () => E.W * V(0.9, 0.64), SAFEX = () => E.W * V(0.5, 0.47);   // 9:16: phone crop + Shorts buttons
const step = (t, v) => (Array.isArray(v) ? v.reduce((acc, [tt, x]) => (t >= tt ? x : acc), v[0][1]) : v);
const poseOf = (t, p) => (Array.isArray(p) ? posesAt(t, p) : POSES[p || 'stand']);

// ---------- camera
function camFor(t, info, focusX) {
  const c = info.cam || {}, v = info.v ?? 0, d = info.dur;
  const presets = [{ z0: 1.0, z1: 1.06, k: 0.0 }, { z0: 1.24, z1: 1.3, k: 0.7 }, { z0: 1.45, z1: 1.52, k: 0.85 }];
  const p = { ...presets[v % 3], ...c };
  const u = ease.inOut(t / d), z = lerp(p.z0, p.z1, u);
  const fx = (focusX ?? E.W / 2) - E.W / 2;
  const x = (p.x0 ?? fx * p.k) + ((p.x1 ?? (p.x0 ?? fx * p.k) + (v % 2 ? -30 : 30)) - (p.x0 ?? fx * p.k)) * u;
  const y = lerp(p.y0 ?? (v ? 40 : 0), p.y1 ?? (v ? 40 : 0), u);
  return { z, x, y };
}

// ---------- characters
function drawChars(g, t, info, GY, M, chars, rimDir) {
  for (const [i, c] of chars.entries()) {
    const of = { ...(CAST[c.w] || CAST.plain), ...(c.of || {}) };
    let x = E.W * (c.x ?? 0.5), pose = poseOf(t, c.pose), y = GY + (c.dy || 0);
    if (c.walk) { const sp = c.walk.run ? 1.6 : 0.9, dur = c.walk.dur ?? info.dur;
      x = E.W * lerp(c.walk.from, c.walk.to, clamp(t / dur)); pose = walkPose(t * Math.PI * 2 * sp, { run: !!c.walk.run }); }
    else pose = breathe(pose, t, 1, i * 3 + 1);
    const talk = c.talk ? talkAmount(info.globalT, info.shot.start, info.shot.end) : 0;
    const s = (c.s ?? 1.5);
    drawFigure(g, { x, y, s, facing: c.f ?? 1, outfit: of, pose, rot: c.rot, expr: step(t, c.expr || 'neutral'), talk, look: c.look,
      blink: (t % (2.7 + i * 0.6)) > (2.6 + i * 0.6), prop: c.prop, rim: { color: M.rim, dir: rimDir || [0, -1], w: 4 }, trail: c.trail });
    if (c.acc) for (const k of [].concat(c.acc)) { accessory(g, k, { x, y, s, facing: c.f ?? 1, pose, outfit: of, rot: c.rot }); accessoryT(g, k, { x, y, s, facing: c.f ?? 1, pose, outfit: of, rot: c.rot }); accessoryP(g, k, { x, y, s, facing: c.f ?? 1, pose, outfit: of, rot: c.rot }); accessoryPo(g, k, { x, y, s, facing: c.f ?? 1, pose, outfit: of, rot: c.rot }); accessoryS(g, k, { x, y, s, facing: c.f ?? 1, pose, outfit: of, rot: c.rot }); }
    if (c.talk && talk > 0.05) { const [hx, hy] = headPos({ x, y, s, facing: c.f ?? 1, pose, outfit: of }); FX.rings(g, hx, hy, t, { count: 2, r0: 40 * s, r1: 90 * s, color: alpha(M.rim, 0.5), a: 0.4 }); }
  }
}
const focusOf = (chars, info) => (info.focus != null ? E.W * info.focus : chars.length ? E.W * (chars[info.v % 2 ? chars.length - 1 : 0].x ?? 0.5) : E.W / 2);

// ---------- extras drawn in the character plane
function extras(g, t, info, GY, M) {
  for (const ex of info.extras || []) {
    if (poleExtras(g, t, ex, GY, M) || romeExtras(g, t, ex, GY, M) || titanicExtras(g, t, ex, GY, M) || plagueExtras(g, t, ex, GY, M) || pompeiiExtras(g, t, ex, GY, M) || shackExtras(g, t, ex, GY, M)) continue;
    const [name, a = 0.5, b = 0] = Array.isArray(ex) ? ex : [ex];
    const x = E.W * a;
    if (name === 'desks') for (const dx of [-0.32, -0.12, 0.12, 0.32]) desk(g, E.W * (0.5 + dx), GY + 30, 0.9);
    if (name === 'cushionPhone') { rr(g, x - 26, GY - 92, 52, 22, 6); g.fillStyle = '#0c0c12'; g.fill(); g.fillStyle = '#9fd8ff'; g.fillRect(x - 20, GY - 88, 40, 14); glow(g, x, GY - 80, 90, '#9fd8ff', 0.6 + 0.3 * Math.sin(t * 6)); }
    if (name === 'cards') { const n = 13, p = ease.out(prog(t, b, b + 1.0)); for (let k = 0; k < n; k++) { const ang = lerp(-0.9, 0.9, k / (n - 1)) * p; g.save(); g.translate(x, GY - 170); g.rotate(ang);
        rr(g, -28, -150, 56, 84, 6); g.fillStyle = '#f2efe8'; g.fill(); g.fillStyle = k % 2 ? '#d64a33' : '#1a1622'; g.font = '700 26px Nunito'; g.textAlign = 'center'; g.fillText('A23456789TJQK'[k], 0, -116); g.restore(); } }
    if (name === 'glove') { const y = GY - 150; g.save(); g.translate(x, y); g.rotate(-0.3); rr(g, -18, -10, 36, 44, 12); g.fillStyle = '#d6303a'; g.fill(); for (let k = 0; k < 4; k++) { rr(g, -16 + k * 9, -34, 8, 28, 4); g.fill(); } g.restore(); glow(g, x, y, 70, '#ff5a5a', 0.25); }
    if (name === 'podium') { rr(g, x - 90, GY - 150, 180, 150, 10); g.fillStyle = '#16122a'; g.fill(); g.fillStyle = alpha('#ffd47e', 0.8); g.fillRect(x - 90, GY - 150, 180, 8); }
    if (name === 'trophy') { const y = GY - 160; poly(g, [[x - 40, y - 90], [x + 40, y - 90], [x + 22, y - 30], [x - 22, y - 30]], '#e9b949'); seg(g, [[x, y - 30], [x, y - 8]], 10, '#e9b949'); rr(g, x - 30, y - 10, 60, 14, 4); g.fillStyle = '#c9952a'; g.fill(); glow(g, x, y - 60, 120, '#ffd47e', 0.5 + 0.2 * Math.sin(t * 3)); FX.sparkle(g, x + 26, y - 80, 16, '#fff'); }
    if (name === 'buzz') { const hx = x, hy = GY - b; for (let k = 0; k < 3; k++) seg(g, [[hx - 30 - k * 10, hy - 12 + k * 12], [hx - 44 - k * 10, hy - 12 + k * 12]], 4, alpha('#9fd8ff', 0.8)); glow(g, hx, hy, 80, '#9fd8ff', 0.5 + 0.4 * Math.abs(Math.sin(t * 25))); }
    if (name === 'notes') { for (let k = 0; k < 5; k++) { const ph = (t * 0.45 + k / 5) % 1, nx = x + Math.sin(ph * 6 + k) * 40 + ph * 120, ny = GY - b - ph * 220; const a2 = Math.sin(ph * Math.PI);
        g.save(); g.globalAlpha = a2; circle(g, nx, ny, 9, '#ffe7b0'); seg(g, [[nx + 8, ny], [nx + 8, ny - 34], [nx + 22, ny - 28]], 4, '#ffe7b0'); glow(g, nx, ny, 40, '#ffd28a', 0.4); g.restore(); } }
    if (name === 'spoon') { const y = GY - 140; seg(g, [[x, y], [x + 40, y - 30]], 5, '#cfd2dc'); g.fillStyle = '#cfd2dc'; g.beginPath(); g.ellipse(x + 46, y - 36, 12, 8, -0.6, 0, 7); g.fill(); }
    if (name === 'envelope') { const y = GY + 10 - lerp(0, 0, 1), sx = lerp(E.W * 0.15, x, ease.out(prog(t, b, b + 1.2))); g.save(); g.translate(sx, y); rr(g, -70, -46, 140, 92, 6); g.fillStyle = '#efe6d2'; g.fill(); poly(g, [[-70, -46], [70, -46], [0, 6]], '#d9cdb4'); g.restore(); glow(g, sx, y, 120, '#ffe7b0', 0.2); }
    if (name === 'book') { const y = GY - b; rr(g, x - 60, y - 40, 120, 70, 6); g.fillStyle = '#efe6d2'; g.fill(); seg(g, [[x, y - 40], [x, y + 30]], 3, '#9a8f7a'); for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(60,50,40,.35)'; g.fillRect(x - 50, y - 26 + k * 13, 40, 3); g.fillRect(x + 10, y - 26 + k * 13, 40, 3); } glow(g, x, y, 140, '#ffe7b0', 0.35 + 0.15 * Math.sin(t * 4)); }
  }
}

// ---------- overlays (screen space)
function overlay(g, t, info) {
  if (info.badge) UI.badge(g, { str: info.badge, a: ease.out(prog(t, 0.2, 0.6)) });
  if (info.readout) { const r = info.readout; UI.readout(g, { label: r.label, value: r.value, x: E.W * (r.x ?? 0.08), y: E.H * (r.y ?? 0.16), a: ease.out(prog(t, r.at ?? 0.3, (r.at ?? 0.3) + 0.4)), align: r.align || 'left' }); }
  if (info.lineText) UI.bigLine(g, t, { str: info.lineText, dur: info.dur, y: E.H * (info.lineY ?? 0.18), size: info.lineSize ?? 64 });
  if (info.freeze) { veil(g, '#0a1030', 0.18); FX.drops(g, t, { count: 60 }); }
  if (info.day) dayCard(g, t, info.day);
  if (info.nameCard) nameCard16(g, t, info.nameCard);
  if (info.pill) pill(g, t, info.pill, info.pillY ?? 0.2, info.pillColor);
}
function pill(g, t, str, yf, col) {
  const a = ease.out(prog(t, 0.05, 0.3)), sc = 0.85 + 0.15 * ease.outBack(prog(t, 0.05, 0.35)), size = V(52, 62);
  const w = Math.min(E.W * 0.86, measure(g, str, size, FONTS.ui, 900) + str.length * 4 + 90), h = size * 1.7, x = E.W / 2, y = E.H * yf;
  g.save(); g.globalAlpha *= a; g.translate(x, y); g.scale(sc, sc);
  rr(g, -w / 2, -h / 2, w, h, h / 2); g.fillStyle = 'rgba(38,44,56,.92)'; g.fill(); if (col) { g.strokeStyle = alpha(col, 0.8); g.lineWidth = 3; g.stroke(); }
  text(g, str, 0, 2, { size: Math.min(size, (w - 70) / Math.max(1, (measure(g, str, 100, FONTS.ui, 900) + str.length * 4) / 100)), color: '#ffffff', font: FONTS.ui, weight: 900, spacing: 4 });
  g.restore();
}
function brand(g) {
  const x = E.W / 2, y = E.H * 0.105, w = 470, h = 92; rr(g, x - w / 2, y - h / 2, w, h, h / 2); g.fillStyle = 'rgba(10,30,36,.82)'; g.fill(); g.strokeStyle = alpha('#3fd0c8', 0.9); g.lineWidth = 3; g.stroke();
  circle(g, x - w / 2 + 46, y, 30, '#3fd0c8'); text(g, 'P', x - w / 2 + 46, y + 2, { size: 34, color: '#0a1e24', font: FONTS.ui, weight: 900 });
  text(g, 'Power Through Time', x + 30, y - 14, { size: 34, color: '#ffffff', font: FONTS.ui, weight: 900 });
  text(g, 'HISTORY EXPLAINED', x + 30, y + 22, { size: 20, color: alpha('#bfeee9', 0.9), font: FONTS.ui, weight: 900, spacing: 4 });
}
// props for the pole race
function poleExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'pony') { const s = b || 1, sink = c; g.save(); g.translate(x, GY + sink * 60 * s); g.scale(s, s); const bob = Math.sin(t * 3) * 3;
    g.fillStyle = '#6a4a30'; g.beginPath(); g.ellipse(0, -110 + bob, 80, 38, 0, 0, 7); g.fill(); seg(g, [[60, -130 + bob], [100, -190 + bob]], 26, '#6a4a30'); g.beginPath(); g.ellipse(112, -196 + bob, 30, 16, 0.4, 0, 7); g.fill();
    for (const lx of [-55, -30, 35, 58]) seg(g, [[lx, -90], [lx + Math.sin(t * 3 + lx) * 4, -10]], 12, '#5a3e28'); seg(g, [[-78, -120 + bob], [-100, -70 + bob]], 8, '#3a2a1a');
    if (sink) { g.fillStyle = '#eef4fa'; g.beginPath(); g.ellipse(0, -10, 170, 70, 0, Math.PI, 0); g.fill(); g.fillRect(-170, -10, 340, 60); } g.restore(); return true; }
  if (name === 'motor') { const s = b || 1, broke = c; g.save(); g.translate(x, GY); g.scale(s, s);
    rr(g, -110, -120, 220, 80, 10); g.fillStyle = '#4a4a52'; g.fill(); rr(g, -130, -45, 260, 45, 22); g.fillStyle = '#22222a'; g.fill(); for (let k = 0; k < 6; k++) circle(g, -100 + k * 40, -22, 12, '#5a5a62');
    rr(g, -40, -160, 70, 40, 6); g.fillStyle = '#3a3a42'; g.fill(); seg(g, [[50, -120], [50, -170]], 10, '#2a2a30');
    if (broke) { for (let k = 0; k < 5; k++) { const ph = (t * 0.6 + k / 5) % 1; circle(g, 50 + ph * 40, -180 - ph * 200, 20 + ph * 50, alpha('#2a2a30', 0.55 * (1 - ph))); }
      text(g, '✕', 0, -210, { size: 90, color: '#ff6f61', font: FONTS.ui, weight: 900, alpha: ease.out(prog(t, 0.6, 1.0)) }); }
    else { for (let k = 0; k < 3; k++) { const ph = (t * 1.2 + k / 3) % 1; circle(g, 50, -180 - ph * 80, 10 + ph * 20, alpha('#c8c8d0', 0.4 * (1 - ph))); } }
    g.restore(); return true; }
  if (name === 'sledge') { const s = b || 1; g.save(); g.translate(x, GY); g.scale(s, s); seg(g, [[-120, -6], [130, -6], [150, -30]], 6, '#5a3e28'); rr(g, -110, -60, 220, 46, 6); g.fillStyle = '#c8b088'; g.fill(); g.strokeStyle = '#8a6a44'; g.lineWidth = 3; g.stroke();
    if (c) { g.strokeStyle = '#3a2a1a'; g.lineWidth = 4; g.beginPath(); g.moveTo(130, -40); g.lineTo(130 + c * 300, -120); g.stroke(); } g.restore(); return true; }
  if (name === 'flag' || name === 'depot') { const nor = (b === 'nor'); const y0 = GY; const up = ease.outBack(prog(t, c, c + 0.5));
    if (name === 'depot') { poly(g, [[x - 70, y0], [x - 40, y0 - 70], [x + 40, y0 - 70], [x + 70, y0]], '#e8eef6'); poly(g, [[x - 40, y0 - 70], [x, y0 - 110], [x + 40, y0 - 70]], '#d8e2ec'); }
    const fy = y0 - (name === 'depot' ? 100 : 0); seg(g, [[x, fy], [x, fy - 220 * up]], 6, '#2a2a30');
    if (up > 0.6) { const w = 110, h = 74, fx = x + 3, top = fy - 220 * up, wv = Math.sin(t * 4) * 6; g.save(); g.translate(fx, top);
      if (nor) { g.fillStyle = '#ba0c2f'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(28, 0, 22, h); g.fillRect(0, 26, w, 22); g.fillStyle = '#00205b'; g.fillRect(34, 0, 10, h); g.fillRect(0, 32, w, 10); }
      else { g.fillStyle = '#012169'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(44, 0, 22, h); g.fillRect(0, 26, w, 22); g.fillStyle = '#c8102e'; g.fillRect(49, 0, 12, h); g.fillRect(0, 31, w, 12); }
      g.restore(); glow(g, fx + 55, top + 37 + wv * 0, 90, nor ? '#ff6a6a' : '#6a8aff', 0.18); }
    return true; }
  if (name === 'ntent') { const s = b || 1; poly(g, [[x - 110 * s, GY], [x, GY - 170 * s], [x + 110 * s, GY]], '#2a2a32'); poly(g, [[x, GY - 170 * s], [x + 110 * s, GY], [x + 30 * s, GY]], '#1a1a20');
    poleExtras(g, t, ['flag', a + 0.0, 'nor', -1], GY - 170 * s, M); return true; }
  if (name === 'pole') { seg(g, [[x, GY], [x, GY - 260]], 10, '#b8b8c0'); circle(g, x, GY - 270, 22, '#e9b949'); glow(g, x, GY - 270, 120, '#ffd47e', 0.5 + 0.2 * Math.sin(t * 3)); return true; }
  return false;
}


// ================= templates
const T = {};
T.scene = (g, t, info) => {
  const chars = info.chars || [], cam = camFor(t, info, focusOf(chars, info));
  const set = SETS[info.set || 'home'];
  const { GY, M } = set(g, t, cam, info.setOpts || {});
  layer(g, cam, 1, (g) => { if (info.extrasBack) extras(g, t, { ...info, extras: info.extrasBack }, GY, M); drawChars(g, t, info, GY, M, chars, info.rim); extras(g, t, info, GY, M); });
  if (info.set === 'studio') audience(g, t, cam, info.cheer || 0);
  if (info.fg) blurLayer(g, 10, (g) => { for (const x of [E.W * 0.08, E.W * 0.95]) { circle(g, x, E.H * 0.95, 160, '#0a0810'); } }, cam, 1.6);
  overlay(g, t, info);
};

T.face = (g, t, info) => {
  const set = SETS[info.set || 'home'];
  blurLayer(g, 14, (g) => set(g, t, { z: 1.5, x: info.bgx ?? -120, y: -80 }, info.setOpts || {}));
  veil(g, '#120a14', 0.35);
  const M = set === studio || set === street || set === bridge || set === bedroom ? mood('night') : mood('interiorWarm');
  const of = { ...(CAST[info.who || 'max']), ...(info.of || {}) };
  const r = V(300, 330) * (1 + 0.05 * t / info.dur), cx = E.W * (info.fx ?? 0.5), cy = E.H * V(0.62, 0.55);
  if (info.fxType === 'memories' || info.fxType === 'flick') memoryFrames(g, t, info, cx, cy - r * 0.2, r * 2.1, info.fxType === 'flick' ? 6 : 1);
  const talk = info.talk ? talkAmount(info.globalT, info.shot.start, info.shot.end) : 0;
  bigFace(g, cx, cy + Math.sin(t * 1.3) * 4, r, { outfit: of, expr: step(t, info.expr || 'neutral'), talk, blink: (t % 3.1) > 3.0, look: info.look || [0, 0], rimColor: M.rim, rimSide: info.rimSide ?? -1, tilt: info.tilt || 0 });
  if (info.fxType === 'pulse') { const p = 0.5 + 0.5 * Math.sin(t * 7); for (const sx of [-1, 1]) glow(g, cx + sx * r * 0.85, cy - r * 0.35, r * 0.6, '#ff3a3a', 0.25 + 0.35 * p); }
  if (info.fxType === 'tear') { const ty = cy + ((t * 60) % (r * 0.9)); circle(g, cx + r * 0.32, ty, 10, '#9fd8ff'); }
  if (info.fxType === 'notes') extras(g, t, { ...info, extras: [['notes', (info.fx ?? 0.5) + 0.18, E.H * 0.1]] }, E.H * 0.7, M);
  FX.dust(g, t, { count: 30, color: '#ffe2bd', a: 0.3 });
  overlay(g, t, info);
};

function memoryFrames(g, t, info, cx, cy, R, speed = 1) {
  const n = info.n || 14, r = rng(info.seed || 3), icons = ['house', 'cake', 'book', 'face', 'tree', 'bus', 'star', 'cup'];
  for (let k = 0; k < n; k++) {
    const a0 = r() * Math.PI * 2, rad = R * (0.55 + r() * 0.5), sp = (0.08 + r() * 0.1) * speed * (k % 2 ? 1 : -1);
    const a = a0 + t * sp, x = cx + Math.cos(a) * rad, y = cy + Math.sin(a) * rad * 0.55, w = 120 + r() * 70, h = w * 0.72;
    const fade = clamp(Math.sin(t * 0.9 * speed + k) * 0.5 + 0.6);
    g.save(); g.globalAlpha = 0.35 + 0.5 * fade; g.translate(x, y); g.rotate((r() - 0.5) * 0.3);
    rr(g, -w / 2, -h / 2, w, h, 8); g.fillStyle = 'rgba(255,236,200,.12)'; g.fill(); g.strokeStyle = alpha(ui().gold, 0.8); g.lineWidth = 3; g.stroke();
    icon(g, icons[k % icons.length], 0, 4, h * 0.32, alpha(ui().cream, 0.85)); g.restore();
    glow(g, x, y, w * 0.7, ui().gold, 0.08);
  }
}
function icon(g, k, x, y, s, c) {
  if (k === 'house') { poly(g, [[x - s, y], [x, y - s], [x + s, y]], c); g.fillStyle = c; g.fillRect(x - s * 0.7, y, s * 1.4, s * 0.8); }
  else if (k === 'cake') { g.fillStyle = c; g.fillRect(x - s, y - s * 0.2, s * 2, s * 0.9); seg(g, [[x, y - s * 0.2], [x, y - s * 0.7]], 4, c); circle(g, x, y - s * 0.85, 5, '#ffd28a'); }
  else if (k === 'book') { g.fillStyle = c; g.fillRect(x - s, y - s * 0.6, s * 0.92, s * 1.2); g.fillRect(x + s * 0.08, y - s * 0.6, s * 0.92, s * 1.2); }
  else if (k === 'face') { ring(g, x, y, s * 0.8, 4, c); circle(g, x - s * 0.3, y - s * 0.15, 4, c); circle(g, x + s * 0.3, y - s * 0.15, 4, c); }
  else if (k === 'tree') { seg(g, [[x, y + s * 0.8], [x, y]], 6, c); circle(g, x, y - s * 0.3, s * 0.6, c); }
  else if (k === 'bus') { rr(g, x - s, y - s * 0.5, s * 2, s, 6); g.fillStyle = c; g.fill(); }
  else if (k === 'star') FX.sparkle(g, x, y, s, c, 0.9);
  else { rr(g, x - s * 0.5, y - s * 0.5, s, s, 4); g.fillStyle = c; g.fill(); }
}

T.memwall = (g, t, info) => {
  const M = mood('void'); backdrop(g, M.sky); FX.stars(g, t, { count: 80, color: '#8fb8e8' });
  const cam = { z: 1 + 0.08 * ease.inOut(t / info.dur) };
  layer(g, cam, 0.6, (g) => memoryFrames(g, t, info, E.W / 2, E.H * 0.42, E.W * 0.33, info.speed || 1));
  layer(g, cam, 1, (g) => { const GY = E.H * 0.82; FX.pool(g, E.W / 2, GY + 10, 260, 40, ui().gold, 0.3);
    drawFigure(g, { x: E.W / 2, y: GY, s: 1.25, outfit: CAST.max, pose: breathe(poseOf(t, info.pose || 'stand'), t), expr: step(t, info.expr || 'awe'), look: [0, -0.6], rim: { color: ui().gold, dir: [0, -1], w: 5 } }); });
  if (info.counter) { const c = info.counter, v = Math.round(lerp(c.from, c.to, ease.out(prog(t, 0.2, info.dur * 0.8)))); UI.readout(g, { label: c.label, value: String(v), x: E.W / 2, y: E.H * 0.12, align: 'center', size: 70 }); }
  overlay(g, t, info);
};

T.num = (g, t, info) => {
  if (info.bg === 'void') { backdrop(g, mood('void').sky); FX.stars(g, t, { count: 60, color: '#8fb8e8' }); } else UI.blueprint(g);
  const a = ease.out(prog(t, 0.1, 0.5)), sc = 0.9 + 0.1 * ease.outBack(prog(t, 0.05, 0.5)) + 0.02 * t / info.dur;
  let big = info.big;
  if (info.count) { const c = info.count; big = (c.pre || '') + Math.round(lerp(c.from, c.to, ease.out(prog(t, 0.2, c.dur ?? 1.6)))).toLocaleString('en-US') + (c.post || ''); }
  g.save(); g.translate(SAFEX(), E.H * V(0.47, 0.44)); g.scale(sc, sc);
  text(g, big, 0, 0, { size: Math.min(info.size || V(200, 170), SAFE9() / Math.max(1, measure(g, big, 100, FONTS.ui, 900) / 100)), color: info.color || ui().gold, glow: 40, glowColor: alpha(info.color || ui().gold, 0.7), font: FONTS.ui, weight: 900, alpha: a });
  g.restore();
  if (info.sub) text(g, info.sub, SAFEX(), E.H * V(0.7, 0.56), { size: Math.min(V(40, 46), SAFE9() / Math.max(1, (measure(g, info.sub, 100, FONTS.ui, 900) + info.sub.length * 4) / 100)), color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4, alpha: ease.out(prog(t, 0.4, 0.8)) });
  if (info.top) text(g, info.top, SAFEX(), E.H * V(0.24, 0.3), { size: Math.min(V(34, 44), SAFE9() / Math.max(1, (measure(g, info.top, 100, FONTS.ui, 900) + info.top.length * 6) / 100)), color: alpha(ui().blueprint, 0.9), font: FONTS.ui, weight: 900, spacing: 6, alpha: ease.out(prog(t, 0.2, 0.6)) });
  if (info.figure && !E.vertical) UI.lineFigure(g, { x: E.W * 0.16, y: E.H * 0.8, s: 1.3, pose: POSES[info.figure] || POSES.stand, color: alpha(ui().blueprint, 0.8) });
};

T.curve = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), x0 = 300, x1 = E.W - 220, y0 = E.H * 0.8, y1 = E.H * 0.25;
  seg(g, [[x0, y1 - 20], [x0, y0], [x1, y0]], 3, alpha(bp, 0.7));
  text(g, 'REMEMBERED', x0 - 30, y1 - 50, { size: 28, color: alpha(bp, 0.9), font: FONTS.ui, weight: 900, align: 'left', spacing: 3 });
  ['NOW', '1 HOUR', '1 DAY', '1 WEEK'].forEach((s, i) => text(g, s, lerp(x0, x1, [0, 0.12, 0.42, 0.95][i]), y0 + 40, { size: 26, color: alpha(bp, 0.8), font: FONTS.ui, weight: 800 }));
  const pN = ease.inOut(prog(t, 0.3, 2.4));
  // Ebbinghaus-style decay (illustrative): steep drop, then flattening below half within a day
  const f = (u) => 0.22 + 0.78 * Math.exp(-u * 6.5);
  g.strokeStyle = bp; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath();
  for (let i = 0; i <= 120 * pN; i++) { const u = i / 120, x = lerp(x0, x1, u), y = lerp(y0, y1, f(u)); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
  text(g, 'NORMAL BRAIN', lerp(x0, x1, 0.55), lerp(y0, y1, f(0.55)) - 44, { size: 34, color: bp, font: FONTS.ui, weight: 900, alpha: pN });
  const half = lerp(y0, y1, 0.5); g.setLineDash([12, 12]); seg(g, [[x0, half], [x1, half]], 2, alpha(ui().cream, 0.4)); g.setLineDash([]);
  text(g, '50%', x0 - 50, half, { size: 26, color: alpha(ui().cream, 0.7), font: FONTS.ui, weight: 900 });
  if (info.you) { const pY = ease.inOut(prog(t, info.youAt ?? 0.4, (info.youAt ?? 0.4) + 1.2)); const yy = y1;
    seg(g, [[x0, yy], [lerp(x0, x1, pY), yy]], 9, ui().gold); glow(g, lerp(x0, x1, pY), yy, 70, ui().gold, 0.7);
    text(g, 'YOU', lerp(x0, x1, pY) - 10, yy - 46, { size: 46, color: ui().gold, font: FONTS.ui, weight: 900, alpha: pY, glow: 16, glowColor: alpha(ui().gold, 0.6) }); }
  if (info.top) text(g, info.top, E.W / 2, 90, { size: 36, color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4 });
};

T.bars = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), x0 = V(520, 110), x1 = E.W - V(260, 90);
  (info.rows || []).forEach((r, i) => {
    const y = E.H * (0.38 + i * 0.26), c = r.you ? ui().gold : bp, at = r.at ?? 0.3 + i * 0.6, p = ease.out(prog(t, at, at + 0.9));
    if (!E.vertical) UI.lineFigure(g, { x: 300, y: y + 110, s: 1.0, pose: r.you ? POSES.cheer : POSES.stand, color: alpha(c, 0.9) });
    text(g, r.label, x0, y - 62, { size: 40, color: c, font: FONTS.ui, weight: 900, align: 'left', spacing: 2 });
    rr(g, x0, y - 26, x1 - x0, 52, 26); g.fillStyle = alpha(c, 0.1); g.fill();
    const w = Math.max(52, (x1 - x0) * r.frac * p); rr(g, x0, y - 26, w, 52, 26); g.fillStyle = c; g.fill(); glow(g, x0 + w, y, 60, c, 0.5);
    text(g, r.value, Math.min(x0 + w + 28, x1 - 10), y + 2, { size: 56, color: c, font: FONTS.ui, weight: 900, align: x0 + w + 28 > x1 - 200 ? 'right' : 'left', glow: 14, glowColor: alpha(c, 0.6), alpha: p });
  });
  if (info.top) text(g, info.top, E.W / 2, 110, { size: 36, color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4 });
};

T.title = (g, t, info) => {
  const M = mood('dusk'), cam = { z: 1.06 - 0.06 * ease.inOut(t / info.dur), y: -10 * t };
  layer(g, cam, 0.2, (g) => { backdrop(g, M.sky); FX.sun(g, E.W / 2, E.H * 0.62, 100, '#fff3dc', M.key, 5); FX.godRays(g, E.W / 2, E.H * 0.62, { count: 14, angle: -Math.PI / 2, spread: Math.PI * 0.9, color: M.key, a: 0.1 }); });
  layer(g, cam, 0.5, (g) => FX.skyline(g, { x: -E.W, y: E.H * 0.86, w: E.W * 3, minH: 120, maxH: 380, color: '#1a1226', windowColor: alpha(M.practical, 0.6), lit: 0.25, seed: 9 }));
  memoryFrames(g, t, { n: 10, seed: 8 }, E.W / 2, E.H * 0.45, E.W * 0.36, 0.6);
  UI.titleCard(g, t, { lines: info.lines || ['WHAT IF YOUR MEMORY', 'WAS 100x SHARPER?'], dur: info.dur, y: E.H * 0.42 });
};

T.line = (g, t, info) => {
  backdrop(g, mood('void').sky); FX.stars(g, t, { count: 90, color: '#8fb8e8' });
  UI.bigLine(g, t, { str: info.str, dur: info.dur, y: E.H * 0.48, size: info.size || 92 });
  if (info.sub) text(g, info.sub, E.W / 2, E.H * 0.62, { size: 40, color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4, alpha: ease.out(prog(t, 0.5, 0.9)) * clamp((info.dur - t) / 0.4) });
};

T.map = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), r = rng(5);
  for (let i = 0; i < 9; i++) { seg(g, [[100 + i * 220, 60], [60 + i * 230, E.H - 60]], 3, alpha(bp, 0.18)); seg(g, [[60, 100 + i * 110], [E.W - 60, 70 + i * 120]], 3, alpha(bp, 0.18)); }
  const A = [E.W * 0.2, E.H * 0.7], B = [E.W * 0.78, E.H * 0.32];
  const path = [A, [E.W * 0.32, E.H * 0.7], [E.W * 0.36, E.H * 0.5], [E.W * 0.55, E.H * 0.52], [E.W * 0.6, E.H * 0.34], B];
  const n = info.walks || 0;
  for (let k = 0; k < n; k++) { const p = clamp((t * 1.6 - k * 0.04)); if (p <= 0) continue; const off = (r() - 0.5) * 120; g.strokeStyle = alpha(ui().gold, 0.12); g.lineWidth = 3; g.beginPath(); g.moveTo(A[0], A[1]); g.quadraticCurveTo(E.W * 0.5 + off, E.H * 0.5 + off, A[0] + (B[0] - A[0]) * p + off * 0.3, A[1] + (B[1] - A[1]) * p); g.stroke(); }
  const p = ease.inOut(prog(t, info.routeAt ?? 0.3, (info.routeAt ?? 0.3) + 1.6));
  if (info.route) { g.strokeStyle = ui().accent; g.lineWidth = 9; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
    const L = path.length - 1, upto = p * L; g.moveTo(...path[0]); for (let i = 1; i <= Math.ceil(upto); i++) { const k = Math.min(1, upto - (i - 1)); g.lineTo(lerp(path[i - 1][0], path[i][0], k), lerp(path[i - 1][1], path[i][1], k)); } g.stroke(); }
  circle(g, A[0], A[1], 16, ui().cream); text(g, info.from || 'STUDIO', A[0], A[1] + 50, { size: 30, color: ui().cream, font: FONTS.ui, weight: 900 });
  circle(g, B[0], B[1], 18, ui().gold); glow(g, B[0], B[1], 90, ui().gold, 0.5 + 0.3 * Math.sin(t * 4));
  text(g, info.to || 'OLD STONE BRIDGE', B[0], B[1] - 50, { size: 32, color: ui().gold, font: FONTS.ui, weight: 900, alpha: info.route ? p : 1 });
  if (info.labels) info.labels.forEach((s, i) => UI.readout(g, { value: s, x: E.W * 0.08, y: E.H * (0.16 + i * 0.1), size: 50, a: ease.out(prog(t, 0.4 + i * 0.5, 0.8 + i * 0.5)), color: i ? ui().accent : ui().gold }));
};

T.thermo = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), x = E.W * 0.32, top = E.H * 0.18, bot = E.H * 0.78;
  rr(g, x - 40, top, 80, bot - top, 40); g.fillStyle = alpha(bp, 0.12); g.fill(); g.strokeStyle = bp; g.lineWidth = 4; g.stroke(); circle(g, x, bot + 30, 66, alpha(ui().accent, 0.9));
  const val = (c) => lerp(bot, top + 30, (c + 10) / 50); // -10..40 C
  const temp = lerp(info.from ?? 37, info.to ?? 35, ease.inOut(prog(t, 0.6, info.dur - 0.3)));
  rr(g, x - 22, val(temp), 44, bot + 30 - val(temp), 22); g.fillStyle = ui().accent; g.fill();
  for (const [c, lab] of info.marks || [[37, '37°C NORMAL'], [35, '35°C HYPOTHERMIA'], [4, '4°C OUTSIDE']]) {
    const y = val(c), ty = y + (c === 37 ? -26 : c === 35 ? 26 : 0); seg(g, [[x + 50, y], [x + 110, ty]], 4, c === 35 ? ui().accent : bp);
    text(g, lab, x + 130, ty, { size: 42, color: c === 35 ? ui().accent : ui().cream, font: FONTS.ui, weight: 900, align: 'left', alpha: ease.out(prog(t, 0.3, 0.8)) }); }
  if (info.top) text(g, info.top, E.W / 2, 90, { size: 36, color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4 });
};

T.storage = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), cx = E.W / 2, cy = E.H * 0.48;
  rr(g, cx - 190, cy - 320, 380, 640, 46); g.fillStyle = '#0d1424'; g.fill(); g.strokeStyle = bp; g.lineWidth = 5; g.stroke();
  text(g, 'STORAGE', cx, cy - 210, { size: 40, color: ui().cream, font: FONTS.ui, weight: 900, spacing: 4 });
  const p = ease.inOut(prog(t, 0.2, 1.6)), w = 280 * lerp(0.6, 1, p);
  rr(g, cx - 140, cy - 40, 280, 60, 14); g.fillStyle = alpha(bp, 0.15); g.fill(); rr(g, cx - 140, cy - 40, w, 60, 14); g.fillStyle = p > 0.95 ? ui().accent : ui().gold; g.fill();
  text(g, p > 0.95 ? '0 KB FREE' : Math.round(lerp(60, 99, p)) + '%', cx, cy + 90, { size: 56, color: p > 0.95 ? ui().accent : ui().gold, font: FONTS.ui, weight: 900, glow: 16, glowColor: alpha(ui().accent, 0.5) });
  if (p > 0.95) { const blink = Math.sin(t * 8) > 0; if (blink) text(g, 'FULL', cx, cy + 190, { size: 46, color: ui().accent, font: FONTS.ui, weight: 900, spacing: 8 }); }
};

T.doc = (g, t, info) => {
  backdrop(g, mood('void').sky); FX.stars(g, t, { count: 60, color: '#8fb8e8' });
  const cw = V(1300, 720), ch = V(620, 700), cx = (E.W - cw) / 2 - V(0, 20), cy = (E.H - ch) / 2, a = ease.out(prog(t, 0, 0.4));
  g.save(); g.globalAlpha *= a; rr(g, cx, cy, cw, ch, 28); g.fillStyle = ui().card; g.fill(); g.strokeStyle = ui().cardLine; g.lineWidth = 2.5; g.stroke();
  text(g, info.title, cx + 70, cy + 100, { size: Math.min(64, (cw - 140) / Math.max(1, measure(g, info.title, 100, FONTS.ui, 900) / 100)), color: ui().gold, font: FONTS.ui, weight: 900, align: 'left', glow: 14, glowColor: alpha(ui().gold, 0.5) });
  text(g, info.sub || '', cx + 72, cy + 160, { size: 28, color: ui().sub, font: FONTS.ui, weight: 900, align: 'left', spacing: 3 });
  (info.lines || []).forEach((ln, i) => { const aa = ease.out(prog(t, 0.5 + i * 0.6, 0.9 + i * 0.6)); g.fillStyle = alpha(ui().text, 0.08); g.fillRect(cx + 70, cy + 230 + i * 110, cw - 140, 2);
    text(g, ln, cx + 70, cy + 290 + i * 110, { size: Math.min(V(44, 40), (cw - 140) / Math.max(1, measure(g, ln, 100, FONTS.ui, 800) / 100)), color: ui().cream, font: FONTS.ui, weight: 800, align: 'left', alpha: aa }); });
  g.restore();
  if (info.figure) UI.lineFigure(g, { x: cx + cw - 160, y: cy + ch - 60, s: 1.2, pose: POSES[info.figure], color: alpha(ui().blueprint, 0.6) });
};

T.run = (g, t, info) => {
  const cam = { z: info.z || 1.08, x: 0, y: info.cy || 20 };
  const sc = t * 900 + (info.off || 0);
  const { GY, M } = street(g, t, cam, { scroll: sc });
  layer(g, cam, 1, (g) => {
    const x = E.W * (info.x ?? 0.42); const pose = walkPose(t * Math.PI * 2 * 1.6, { run: true });
    drawFigure(g, { x, y: GY, s: info.s || 1.3, outfit: CAST.max, pose, expr: step(t, info.expr || 'determined'), rim: { color: M.rim, dir: [1, -0.4], w: 4 }, trail: info.trail ? { count: 3, dx: -50 } : null });
    for (let k = 0; k < 4; k++) { const ph = (t * 2.2 + k / 4) % 1; circle(g, x + 40 + ph * 70, GY - 270 - ph * 20, 8 + ph * 26, alpha('#dfe6ff', 0.25 * (1 - ph))); }
    if (info.notes) extras(g, t, { ...info, extras: [['notes', 0.82, 420]] }, GY, M);
  });
  FX.speedLines(g, t, { a: 0.1, count: 40 });
  overlay(g, t, info);
};

T.split = (g, t, info) => {
  const half = E.W / 2, sides = [info.left, info.right];
  sides.forEach((sd, i) => { if (!sd) return; g.save(); g.beginPath(); g.rect(i * half, 0, half, E.H); g.clip(); g.translate(i ? half / 2 : -half / 2, 0);
    T.scene(g, t, { ...info, ...sd, pill: null, readout: null, lineText: null, nameCard: null }); g.restore();
    if (sd.label) { const a = ease.out(prog(t, 0.2 + i * 0.25, 0.5 + i * 0.25)); const cx = half * (i + 0.5);
      rr(g, cx - half * 0.42, E.H * 0.3 - 46, half * 0.84, 92, 46); g.fillStyle = alpha('#0c0e16', 0.85 * a); g.fill(); g.strokeStyle = alpha(sd.col || ui().gold, a); g.lineWidth = 4; g.stroke();
      text(g, sd.label, cx, E.H * 0.3 + 2, { size: Math.min(46, half * 0.74 / Math.max(1, (measure(g, sd.label, 100, FONTS.ui, 900) + sd.label.length * 3) / 100)), color: sd.col || ui().gold, font: FONTS.ui, weight: 900, spacing: 3, alpha: a }); }
    if (sd.big) { const a = ease.outBack(prog(t, sd.bigAt ?? 0.8, (sd.bigAt ?? 0.8) + 0.4)); text(g, sd.big, half * (i + 0.5), E.H * 0.4, { size: 120 * Math.max(0.01, a), color: sd.col || ui().gold, font: FONTS.ui, weight: 900, glow: 24, glowColor: alpha(sd.col || ui().gold, 0.6) }); } });
  g.fillStyle = '#0c0e16'; g.fillRect(half - 5, 0, 10, E.H); circle(g, half, E.H * 0.5, 54, '#0c0e16'); ring(g, half, E.H * 0.5, 54, 5, ui().gold);
  text(g, 'VS', half, E.H * 0.5 + 2, { size: 46, color: ui().gold, font: FONTS.ui, weight: 900 });
  overlay(g, t, info);
};

T.race = (g, t, info) => {
  UI.blueprint(g); const bp = UI.bpStroke(), cx = E.W / 2, cy = E.H * 0.47, R = E.W * 0.4;
  g.save(); g.beginPath(); const r0 = rng(11); for (let k = 0; k <= 40; k++) { const an = k / 40 * Math.PI * 2, rr2 = R * (0.86 + 0.14 * Math.sin(an * 3 + 1) + (r0() - 0.5) * 0.06); g.lineTo(cx + Math.cos(an) * rr2, cy + Math.sin(an) * rr2 * 0.9); } g.closePath();
  g.fillStyle = alpha('#e8f4ff', 0.14); g.fill(); g.strokeStyle = bp; g.lineWidth = 4; g.stroke(); g.restore();
  text(g, 'ANTARCTICA', cx, cy - R * 0.55, { size: 34, color: alpha(ui().cream, 0.6), font: FONTS.ui, weight: 900, spacing: 10 });
  const P = [cx, cy], A0 = [cx + R * 0.18, cy + R * 0.7], S0 = [cx - R * 0.22, cy + R * 0.74];
  circle(g, P[0], P[1], 16, ui().gold); glow(g, P[0], P[1], 90, ui().gold, 0.5 + 0.3 * Math.sin(t * 4)); text(g, 'SOUTH POLE', P[0], P[1] - 46, { size: 32, color: ui().gold, font: FONTS.ui, weight: 900 });
  const route = (o, col, p, lab, dashed) => { const e = [lerp(o[0], P[0], p), lerp(o[1], P[1], p)]; g.save(); if (dashed) g.setLineDash([18, 14]); g.strokeStyle = col; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(...o); g.lineTo(...e); g.stroke(); g.restore();
    circle(g, o[0], o[1], 12, col); text(g, lab, o[0], o[1] + 44, { size: 30, color: col, font: FONTS.ui, weight: 900 }); circle(g, e[0], e[1], 14, '#fff'); return e; };
  const pa = ease.inOut(prog(t, info.aAt ?? 0.3, (info.aAt ?? 0.3) + (info.aDur ?? 2.2))) * (info.aTo ?? 1), ps = ease.inOut(prog(t, info.sAt ?? 0.3, (info.sAt ?? 0.3) + (info.sDur ?? 2.2))) * (info.sTo ?? 1);
  if (info.depots) for (let k = 1; k <= 4; k++) { const f = k / 5; if (f > pa + 0.02 && !info.depotsAll) continue; const x = lerp(A0[0], P[0], f), y = lerp(A0[1], P[1], f);
    for (const d of [-1, 1]) for (let j = 1; j <= 3; j++) { const fx = x + d * j * 26, a2 = ease.out(prog(t, (info.depotAt ?? 0.5) + k * 0.15, (info.depotAt ?? 0.5) + k * 0.15 + 0.3)); seg(g, [[fx, y], [fx, y - 26 * a2]], 3, '#ff6f61'); } }
  if (info.amund !== false) route(A0, '#e9b949', pa, 'AMUNDSEN', false);
  if (info.scott !== false) { const e = route(S0, '#8fc8ff', ps, 'SCOTT', false);
    if (info.back) { const pb = ease.inOut(prog(t, info.backAt ?? 0.5, (info.backAt ?? 0.5) + 2.0)) * 0.9; const b = [lerp(P[0], S0[0], pb), lerp(P[1], S0[1], pb)];
      g.save(); g.setLineDash([12, 14]); g.strokeStyle = '#ff6f61'; g.lineWidth = 7; g.beginPath(); g.moveTo(...P); g.lineTo(...b); g.stroke(); g.restore();
      const dep = [lerp(P[0], S0[0], 0.97), lerp(P[1], S0[1], 0.97)]; circle(g, dep[0] - 40, dep[1], 12, '#7ad0a0'); text(g, 'DEPOT', dep[0] - 110, dep[1] + 8, { size: 26, color: '#7ad0a0', font: FONTS.ui, weight: 900 });
      if (pb > 0.88) { text(g, '✕', b[0], b[1] + 6, { size: 70, color: '#ff6f61', font: FONTS.ui, weight: 900 }); } } }
  if (info.labels) info.labels.forEach((s2, i) => UI.readout(g, { value: s2, x: E.W * 0.08, y: E.H * (0.16 + i * 0.08), size: 50, a: ease.out(prog(t, 0.4 + i * 0.5, 0.8 + i * 0.5)), color: i ? '#8fc8ff' : ui().gold }));
  overlay(g, t, info);
};

T.seamap = (g, t, info) => {   // generic 3-point distance map: target + near (did nothing) + far (raced in)
  UI.blueprint(g); const T0 = [E.W * 0.5, E.H * 0.42], N = [E.W * 0.3, E.H * 0.34], F = [E.W * 0.76, E.H * 0.6];
  const pulse = 0.5 + 0.5 * Math.sin(t * 5); circle(g, T0[0], T0[1], 16, '#ff6f61'); for (let k = 0; k < 3; k++) { const ph = (t * 0.7 + k / 3) % 1; ring(g, T0[0], T0[1], 20 + ph * 220, 3, alpha('#ff6f61', 0.6 * (1 - ph))); }
  text(g, info.target || 'TITANIC', T0[0], T0[1] - 40, { size: 32, color: '#ff6f61', font: FONTS.ui, weight: 900 });
  const sh = (P, lab, col, sub) => { circle(g, P[0], P[1], 13, col); text(g, lab, P[0], P[1] + 44, { size: 30, color: col, font: FONTS.ui, weight: 900 }); if (sub) text(g, sub, P[0], P[1] + 80, { size: 24, color: alpha(col, 0.8), font: FONTS.ui, weight: 900 }); };
  if (info.near !== false) { g.save(); g.setLineDash([10, 12]); seg(g, [N, T0], 3, alpha('#8fc8ff', 0.6)); g.restore(); sh(N, info.nearLab || 'CALIFORNIAN', '#8fc8ff', info.nearSub || '< 20 MILES'); }
  if (info.far !== false) { const p = ease.inOut(prog(t, info.farAt ?? 0.4, (info.farAt ?? 0.4) + (info.farDur ?? 2.5))) * (info.farTo ?? 0); const e = [lerp(F[0], T0[0], p), lerp(F[1], T0[1], p)];
    g.save(); g.setLineDash([10, 12]); seg(g, [F, T0], 3, alpha('#e9b949', 0.4)); g.restore(); seg(g, [F, e], 8, '#e9b949'); sh(F, info.farLab || 'CARPATHIA', '#e9b949', info.farSub || '58 MILES'); circle(g, e[0], e[1], 12, '#fff'); }
  overlay(g, t, info);
};

T.concept = (g, t, info) => {
  UI.blueprint(g); const a1 = ease.out(prog(t, 0.0, 0.4)), a2 = ease.outBack(prog(t, info.at ?? 1.2, (info.at ?? 1.2) + 0.45));
  text(g, info.top || 'PSYCHOLOGISTS CALL IT', E.W / 2, E.H * 0.4, { size: 40, color: alpha('#ffffff', 0.85), font: FONTS.ui, weight: 900, spacing: 8, alpha: a1 });
  (info.lines || ['THE PLANNING', 'FALLACY']).forEach((ln, i) => { g.save(); g.translate(E.W / 2, E.H * (0.48 + i * 0.075)); g.scale(Math.max(0.01, a2), Math.max(0.01, a2));
    text(g, ln, 0, 0, { size: 104, color: '#3fd0c8', font: FONTS.ui, weight: 900, glow: 30, glowColor: alpha('#3fd0c8', 0.6) }); g.restore(); });
  overlay(g, t, info);
};

T.end = (g, t, info) => { UI.endScreen(g, t, { question: info.question || 'What would YOU remember forever?', cast: [CAST.max, CAST.leo, CAST.mia, CAST.nana] }); };

// ---------- register every shot of the story
for (const s of E.shots) {
  const p = s.params || {}; const fn = T[p.type || 'scene'];
  const still = ['seamap', 'concept', 'race', 'num', 'curve', 'bars', 'line', 'map', 'thermo', 'storage', 'doc'].includes(p.type);
  registerShot(s.id, { draw(g, t, info) {
    const off = info.tOff || 0, D = info.durTotal || info.dur, tt = t + off, ii = info.durTotal ? { ...info, dur: D } : info;
    if (!still) { fn(g, tt, ii); return brand(g); }
    const z = 1 + 0.06 * ease.inOut(tt / D) + (off ? V(0.07, 0.02) : 0), dx = Math.sin(tt * 0.5) * 6 + (off ? V(-50, 0) : 0);   // slow push + drift; continuation shots reframe
    g.save(); g.translate(E.W / 2 + dx, E.H / 2); g.scale(z, z); g.translate(-E.W / 2, -E.H / 2); fn(g, tt, ii); g.restore(); brand(g);
  } });
}
