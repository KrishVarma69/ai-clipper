// sets/titanic16.js: RMS Titanic, April 1912 (16:9 and 9:16). Sets return { GY, CX, M }.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, glow, alpha, shade, text, FONTS } from '/engine/core.js';
import { drawFigure, POSES, headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);
const BUFF = '#d9a24a', HULL = '#141218', WHITE = '#e8e4da', RUST = '#8a2a1e', BRASS = '#c9a24a';
const nightSky = (g, t, o = {}) => { backdrop(g, o.dawn ? ['#2a2a4a', '#8a6a7a', '#f0b080'] : ['#03040c', '#0a1024', '#141c3a']); if (!o.dawn) FX.stars(g, t, { count: 260, area: [0, 0, E.W, E.H * 0.7] }); };

export function drawShip(g, x, y, s, t, o = {}) {   // side view, bow to the right; o.tilt (radians) sinks the bow
  g.save(); g.translate(x, y); g.rotate(o.tilt || 0); g.scale(s, s);
  poly(g, [[-620, -60], [600, -60], [660, -130], [700, -130], [640, 40], [-560, 40], [-640, -40]], HULL); g.fillStyle = RUST; g.fillRect(-560, 20, 1190, 20);
  g.fillStyle = WHITE; g.fillRect(-480, -150, 900, 90); g.fillRect(-380, -200, 700, 50);
  for (let row = 0; row < 3; row++) for (let k = 0; k < 40; k++) { const px = -560 + k * 28, py = -40 + row * 22 - (row === 0 ? 0 : 0); if (px > 600) continue; circle(g, px, row < 2 ? py - 70 * (row === 0) : py, 4, (k * 7 + row * 3) % 5 ? '#ffd890' : '#3a3428'); }
  for (let k = 0; k < 30; k++) circle(g, -460 + k * 30, -110, 4, '#ffd890');
  for (let f = 0; f < 4; f++) { const fx = -300 + f * 190; poly(g, [[fx - 34, -200], [fx + 34, -200], [fx + 44, -420], [fx - 24, -420]], BUFF); poly(g, [[fx - 24, -420], [fx + 44, -420], [fx + 46, -470], [fx - 22, -470]], '#0c0a0c');
    if (!o.noSmoke && f < 3) for (let k = 0; k < 4; k++) { const ph = (t * 0.2 + k / 4) % 1; circle(g, fx + 10 - ph * 260, -500 - ph * 120, 30 + ph * 60, alpha('#3a3a44', 0.3 * (1 - ph))); } }
  g.restore(); glow(g, x, y - 60 * s, 900 * s, '#ffd890', o.dark ? 0.04 : 0.1);
}
export function iceberg(g, x, y, s) { poly(g, [[x - 260 * s, y], [x - 180 * s, y - 180 * s], [x - 90 * s, y - 210 * s], [x - 20 * s, y - 330 * s], [x + 60 * s, y - 250 * s], [x + 170 * s, y - 220 * s], [x + 260 * s, y]], '#c8d4e8');
  poly(g, [[x - 20 * s, y - 330 * s], [x + 60 * s, y - 250 * s], [x + 170 * s, y - 220 * s], [x + 260 * s, y], [x + 40 * s, y]], '#8a9ab8'); glow(g, x, y - 120 * s, 300 * s, '#c8d8ff', 0.1); }
function sea(g, t, y, o = {}) { g.fillStyle = linGrad(g, 0, y, 0, E.H * 2, o.dawn ? ['#3a3a5a', '#141428'] : ['#0a1024', '#020306']); g.fillRect(-E.W, y, E.W * 3, E.H * 2);
  for (let i = 0; i < 30; i++) { const w = 80 + Math.sin(t + i) * 40; g.fillStyle = alpha('#c8d8ff', o.dawn ? 0.15 : 0.06); g.fillRect(((i * 197) % (E.W + 200)) - 100 + Math.sin(t * 0.7 + i) * 20, y + 16 + i * 22, w, 2); } }

// ---------- sets
export function ocean(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2, hz = E.H * V(0.55, 0.5);
  layer(g, cam, 0.1, (g) => nightSky(g, t, o));
  layer(g, cam, 0.4, (g) => { sea(g, t, hz, o); if (o.berg != null) iceberg(g, E.W * o.berg, hz + 30, o.bergS || 0.8); if (o.carpathia) { const cx = E.W * 0.75; g.fillStyle = HULL; poly(g, [[cx - 160, hz], [cx + 160, hz], [cx + 180, hz - 30], [cx - 170, hz - 20]], HULL); g.fillStyle = '#c84a2a'; g.fillRect(cx - 10, hz - 90, 26, 60); for (let k = 0; k < 10; k++) circle(g, cx - 140 + k * 30, hz - 10, 3, '#ffd890'); } });
  layer(g, cam, 0.65, (g) => { if (o.ship !== false) { const sink = o.sink || 0; drawShip(g, CX + V(0, 60) + (o.shipX || 0), hz + 40 + sink * 120, V(0.75, 0.42) * (o.shipS || 1), t, { tilt: sink * 0.3, dark: o.dark, noSmoke: sink > 0.3 }); if (sink) { g.save(); g.globalAlpha = 0.96; sea(g, t, hz + 30 + 20 * Math.sin(t)); g.restore(); } }
    if (o.farShip) { const fx = E.W * 0.7, fy = hz - 6; for (let k = 0; k < 7; k++) { circle(g, fx + k * 14, fy - (k === 3 ? 10 : 0), 3, '#ffd890'); } glow(g, fx + 42, fy, 90, '#ffd890', 0.35); }
    if (o.boats) for (let k = 0; k < o.boats; k++) { const bx = E.W * (0.12 + k * 0.18), by = hz + 140 + (k % 2) * 60; lifeboat(g, bx, by, V(0.7, 0.5), t, 2 + (k % 3)); } });
  layer(g, cam, 0.9, (g) => { sea(g, t, GY + 40, o); });
  if (o.rockets) for (let k = 0; k < 3; k++) { const ph = (t * 0.4 + k / 3) % 1; if (ph < 0.6) { const rx = CX + V(80, 30), ry = hz - 200 - ph * 500; circle(g, rx, ry, 4, '#fff'); if (ph > 0.5) for (let j = 0; j < 10; j++) { const a = j / 10 * Math.PI * 2; circle(g, rx + Math.cos(a) * 60 * (ph - 0.5) * 10, ry + Math.sin(a) * 60 * (ph - 0.5) * 10, 3, '#fff8e0'); } } }
  return { GY, CX, M: { ...M, rim: '#a9b8ff' } };
}
export function deck(g, t, cam, o = {}) {
  const night = !o.day, M = mood(night ? 'night' : 'day'), GY = GROUND(), CX = E.W / 2, tilt = o.tilt || 0;
  layer(g, cam, 0.1, (g) => { if (night) nightSky(g, t); else { backdrop(g, ['#7aa8d8', '#c8dcec', '#f0ead8']); FX.sun(g, CX + 500, 160, 60, '#fffbe8', '#fff0c0', 4); FX.clouds(g, { y: 120, a: 0.3 }); } });
  layer(g, cam, 0.3, (g) => { sea(g, t, GY - V(330, 520)); });
  layer(g, cam, 0.55, (g) => { g.save(); g.translate(CX, GY); g.rotate(tilt); g.translate(-CX, -GY);
    for (let f = 0; f < 3; f++) { const fx = CX - V(520, 300) + f * V(520, 300); poly(g, [[fx - 70, GY - 260], [fx + 70, GY - 260], [fx + 90, GY - 760], [fx - 50, GY - 760]], night ? shade(BUFF, -0.45) : BUFF); poly(g, [[fx - 50, GY - 760], [fx + 90, GY - 760], [fx + 92, GY - 830], [fx - 48, GY - 830]], '#0c0a0c'); }
    g.fillStyle = night ? '#3a3a40' : WHITE; g.fillRect(-E.W, GY - 260, E.W * 3, 200); for (let k = -10; k < 30; k++) { rr(g, k * 120, GY - 220, 70, 50, 6); g.fillStyle = night ? ((k * 3) % 4 ? '#ffd890' : '#1a1a20') : '#2a3a4a'; g.fill(); }
    if (o.boats !== false) for (let k = -2; k < 6; k++) { const bx = k * 420 + 120; if (o.gone && k % 2) continue; seg(g, [[bx - 140, GY - 60], [bx - 150, GY - 360], [bx - 100, GY - 380]], 8, night ? '#6a6a70' : '#3a3a40'); seg(g, [[bx + 140, GY - 60], [bx + 150, GY - 360], [bx + 100, GY - 380]], 8, night ? '#6a6a70' : '#3a3a40');
      rr(g, bx - 130, GY - 340, 260, 70, 30); g.fillStyle = night ? '#c8c4ba' : '#f4f0e8'; g.fill(); g.fillStyle = night ? '#6a5a4a' : '#8a6a4a'; g.fillRect(bx - 120, GY - 290, 240, 10); }
    g.restore(); });
  layer(g, cam, 0.85, (g) => { g.save(); g.translate(CX, GY); g.rotate(tilt); g.translate(-CX, -GY);
    g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [night ? '#5a4a3a' : '#c8a878', night ? '#1a140e' : '#6a5038']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); for (let k = 0; k < 20; k++) { g.fillStyle = alpha('#000', 0.12); g.fillRect(-E.W, GY + 10 + k * 24, E.W * 3, 2); }
    if (o.water) { g.fillStyle = alpha('#1a2a4a', 0.85); g.fillRect(-E.W, GY + 40 - o.water * 120, E.W * 3, E.H); }
    g.restore(); });
  if (night) FX.fog(g, GY - 200, 300, '#8fa0d0', 0.06); return { GY, CX, M: night ? { ...M, rim: '#a9b8ff' } : M };
}
export function cabin(g, t, cam, o = {}) {
  const M = mood('interiorCool'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#c8c4b8', '#8a8478']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    for (let k = -6; k < 20; k++) circle(g, k * 140, GY - 760, 6, '#6a645a');
    const px = CX + V(180, 0), py = GY - 520; circle(g, px, py, 90, BRASS); circle(g, px, py, 72, o.night ? '#0a1024' : '#3a6a9a'); if (o.water) { g.save(); g.beginPath(); g.arc(px, py, 72, 0, 7); g.clip(); g.fillStyle = '#0a2a4a'; g.fillRect(px - 80, py - 72 + (1 - o.water) * 144, 160, 160); g.restore(); }
    seg(g, [[CX - V(300, 120), GY - 860], [CX - V(300, 120), GY - 760]], 3, '#2a2a2a'); circle(g, CX - V(300, 120), GY - 750, 14, '#ffe8a0'); glow(g, CX - V(300, 120), GY - 750, 300, '#ffe8a0', 0.35); });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#6a6458', '#2a2620']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    for (const bx of [CX - V(620, 400), CX + V(520, 320)]) { for (const by of [GY - 90, GY - 420]) { g.fillStyle = '#4a4a50'; g.fillRect(bx - 200, by - 20, 400, 20); rr(g, bx - 190, by - 50, 380, 34, 12); g.fillStyle = '#d8d0c0'; g.fill(); } seg(g, [[bx - 200, GY], [bx - 200, GY - 480]], 8, '#4a4a50'); seg(g, [[bx + 200, GY], [bx + 200, GY - 480]], 8, '#4a4a50'); } });
  return { GY, CX, M };
}
export function crowsnest(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => nightSky(g, t));
  layer(g, cam, 0.3, (g) => { sea(g, t, E.H * V(0.62, 0.55)); if (o.berg != null) iceberg(g, E.W * o.berg, E.H * V(0.62, 0.55) + 10, o.bergS || 0.35); });
  layer(g, cam, 0.8, (g) => { seg(g, [[CX, E.H * 2], [CX, GY - 500]], 26, '#2a2420'); rr(g, CX - 260, GY - 120, 520, 140, 20); g.fillStyle = '#3a3028'; g.fill(); g.fillStyle = '#2a2420'; g.fillRect(CX - 280, GY - 130, 560, 22);
    for (let k = 0; k < 7; k++) seg(g, [[CX - 240 + k * 80, GY - 120], [CX - 240 + k * 80, GY + 20]], 4, '#1a1410'); });
  FX.fog(g, E.H * 0.5, 200, '#8fa0d0', 0.06); return { GY, CX, M: { ...M, rim: '#a9b8ff' } };
}
export function radio(g, t, cam, o = {}) {
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#3a2c22', '#6a5040']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3); for (let k = -8; k < 20; k++) { g.fillStyle = alpha('#000', 0.15); g.fillRect(k * 140, -E.H, 4, E.H * 3); }
    const px = CX + V(560, 300), py = GY - 600; circle(g, px, py, 70, BRASS); circle(g, px, py, 56, '#0a1024'); FX.stars(g, t, { area: [px - 50, py - 50, 100, 100], count: 8 });
    rr(g, CX - V(420, 300), GY - 640, V(560, 400), 260, 10); g.fillStyle = '#1a1410'; g.fill(); for (let k = 0; k < 6; k++) { circle(g, CX - V(360, 250) + k * V(90, 64), GY - 560, 22, '#3a3a3a'); ring(g, CX - V(360, 250) + k * V(90, 64), GY - 560, 22, 4, BRASS); }
    const sp = Math.sin(t * 30) > 0.3; if (sp) { seg(g, [[CX - V(200, 140), GY - 470], [CX - V(170, 120), GY - 440], [CX - V(140, 100), GY - 470]], 3, '#9fd8ff'); glow(g, CX - V(170, 120), GY - 455, 140, '#9fd8ff', 0.6); } });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#4a3a2e', '#1a120e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    rr(g, CX - V(700, 480), GY - 200, V(1400, 960), 40, 6); g.fillStyle = '#5a3a24'; g.fill(); for (let k = 0; k < 9; k++) { g.save(); g.translate(CX + V(200, 120) + (k % 3) * 18, GY - 205 - k * 7); g.rotate(-0.1 + (k % 2) * 0.15); g.fillStyle = '#efe6d2'; g.fillRect(-60, -6, 120, 8); g.restore(); }
    rr(g, CX - V(60, 40), GY - 230, 120, 30, 6); g.fillStyle = BRASS; g.fill(); const tap = Math.sin(t * 14) > 0 ? 6 : 0; seg(g, [[CX - V(20, 14), GY - 232 - tap], [CX + V(40, 28), GY - 240 - tap]], 8, '#2a2a2a'); });
  return { GY, CX, M };
}
export function corridor(g, t, cam, o = {}) {
  const M = mood('interiorCool'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#b8b4a8', '#7a766a']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    for (let k = -6; k < 20; k++) { rr(g, k * 300 + 40, GY - 560, 140, 560, 6); g.fillStyle = '#5a4a3a'; g.fill(); circle(g, k * 300 + 160, GY - 280, 8, BRASS); }
    for (let k = -6; k < 20; k++) { circle(g, k * 300 + 260, GY - 760, 12, '#ffe8a0'); glow(g, k * 300 + 260, GY - 760, 160, '#ffe8a0', 0.25); } });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#5a2a24', '#1a0e0c']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); if (o.water) { g.fillStyle = alpha('#1a2a4a', 0.8); g.fillRect(-E.W, GY + 30 - o.water * 90, E.W * 3, E.H); } });
  return { GY, CX, M };
}
export function plan(g, t, cam, o = {}) { const GY = GROUND(), CX = E.W / 2; layer(g, cam, 0.5, (g) => UI.blueprint(g)); return { GY, CX, M: { ...mood('void'), rim: '#8fb8e8' } }; }

// ---------- props
export function lifeboat(g, x, y, s, t, n = 3) { g.save(); g.translate(x, y + Math.sin(t * 1.5 + x) * 4 * s); g.scale(s, s);
  rr(g, -140, -30, 280, 50, 24); g.fillStyle = '#e8e4da'; g.fill(); g.fillStyle = '#6a5a4a'; g.fillRect(-130, -30, 260, 8);
  for (let k = 0; k < n; k++) { const px = -90 + k * (180 / Math.max(1, n - 1)); circle(g, px, -70, 16, S().ink); seg(g, [[px, -56], [px, -28]], 12, S().ink); } g.restore(); }
function deckchair(g, x, y, s = 1) { seg(g, [[x - 50 * s, y], [x - 30 * s, y - 60 * s], [x + 40 * s, y - 40 * s], [x + 60 * s, y]], 7 * s, '#8a6238'); seg(g, [[x - 30 * s, y - 60 * s], [x - 50 * s, y - 110 * s]], 7 * s, '#8a6238'); }
export function titanicExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c2 = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'telescope') { g.save(); g.translate(x, GY - b); g.rotate(-0.15); rr(g, -90, -16, 180, 32, 10); g.fillStyle = BRASS; g.fill(); circle(g, 92, 0, 18, '#9fd8ff'); circle(g, -92, 0, 12, '#9fd8ff'); g.restore(); glow(g, x + 90, GY - b - 14, 80, '#9fd8ff', 0.3); return true; }
  if (name === 'lenses') { ring(g, x - 60, GY - 140, 40, 8, BRASS); circle(g, x - 60, GY - 140, 32, alpha('#9fd8ff', 0.4)); ring(g, x + 60, GY - 140, 26, 6, '#5a5a5a'); circle(g, x + 60, GY - 140, 20, alpha('#9fd8ff', 0.4)); seg(g, [[x - 20, GY - 140], [x + 34, GY - 140]], 4, '#5a5a5a'); return true; }
  if (name === 'gate') { for (let k = 0; k < 9; k++) seg(g, [[x - 160 + k * 40, GY], [x - 160 + k * 40, GY - 420]], 10, '#3a3a40'); seg(g, [[x - 170, GY - 420], [x + 170, GY - 420]], 14, '#3a3a40'); seg(g, [[x - 170, GY - 210], [x + 170, GY - 210]], 10, '#3a3a40'); if (!b) { rr(g, x - 20, GY - 240, 40, 50, 6); g.fillStyle = BRASS; g.fill(); } return true; }
  if (name === 'keys') { const sw = Math.sin(t * 4) * 0.3; g.save(); g.translate(x, GY - b); g.rotate(sw); ring(g, 0, 0, 16, 4, BRASS); for (let k = 0; k < 3; k++) { g.save(); g.rotate(-0.5 + k * 0.5); seg(g, [[0, 16], [0, 56]], 6, BRASS); seg(g, [[0, 50], [10, 50]], 5, BRASS); g.restore(); } g.restore(); return true; }
  if (name === 'deckchairs') { for (let k = 0; k < (b || 5); k++) deckchair(g, x + k * 120, GY + 10, 1.1); return true; }
  if (name === 'raft') { const n = b || 4; for (let k = 0; k < n; k++) { g.save(); g.translate(x + k * 95, GY - 10); g.rotate(Math.PI / 2 * 0.0); deckchair(g, 0, 0, 0.9); g.restore(); } seg(g, [[x - 40, GY - 40], [x + n * 95 - 40, GY - 40]], 5, '#d8c8a0'); for (let k = 0; k < n; k++) ring(g, x + k * 95 - 10, GY - 40, 10, 4, '#d8c8a0'); return true; }
  if (name === 'lamp') { const pat = [1, 0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0]; const on = pat[Math.floor(t * 6) % pat.length]; rr(g, x - 40, GY - b - 40, 80, 80, 10); g.fillStyle = '#3a3a40'; g.fill(); circle(g, x + 44, GY - b, 22, on ? '#fff8d0' : '#5a5a50'); if (on) { glow(g, x + 44, GY - b, 260, '#fff8d0', 0.7); FX.lightCone(g, x + 44, GY - b, { angle: 0, spread: 0.12, len: 900, color: '#fff8d0', a: 0.18 }); } return true; }
  if (name === 'iceberg') { iceberg(g, x, GY + 20, b || 1); return true; }
  if (name === 'lifeboat') { lifeboat(g, x, GY - 20, b || 1, t, c2 || 3); return true; }
  if (name === 'coin') { const ph = (t * 1.5) % 1; circle(g, x, GY - 260 - Math.sin(ph * Math.PI) * 120, 16, BRASS); return true; }
  if (name === 'knot') { g.strokeStyle = '#d8c8a0'; g.lineWidth = 10; g.beginPath(); g.moveTo(x - 120, GY - 150); g.bezierCurveTo(x - 20, GY - 260, x + 60, GY - 60, x - 20, GY - 140); g.bezierCurveTo(x - 80, GY - 200, x + 40, GY - 220, x + 120, GY - 150); g.stroke(); glow(g, x, GY - 160, 120, '#ffe8a0', 0.2); return true; }
  if (name === 'bars') { const people = b || 2224, seats = c2 || 1178; return false; }
  if (name === 'compartments') { const x0 = E.W * V(0.1, 0.05), x1 = E.W * V(0.9, 0.95), y0 = E.H * V(0.42, 0.42), h = V(220, 160), w = (x1 - x0) / 16, flood = b || 0, bp = UI.bpStroke();
    g.strokeStyle = bp; g.lineWidth = 4; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1 - 40, y0); g.lineTo(x1 + 40, y0 - 40); g.lineTo(x1, y0 + h); g.lineTo(x0 + 30, y0 + h); g.lineTo(x0, y0 + h * 0.6); g.closePath(); g.stroke();
    for (let k = 1; k < 16; k++) seg(g, [[x0 + k * w, y0 + 10], [x0 + k * w, y0 + h - 4]], 3, alpha(bp, 0.7));
    const p = clamp(t / 2.5); for (let k = 0; k < flood; k++) { const kk = 15 - k, fh = h * (0.3 + 0.7 * clamp(p * 1.4 - k * 0.12)); g.fillStyle = alpha('#3a7ad8', 0.7); g.fillRect(x0 + kk * w + 3, y0 + h - fh, w - 6, fh - 4); }
    text(g, flood ? `${flood} FLOODED` : '16 WATERTIGHT COMPARTMENTS', E.W / 2, y0 - 80, { size: V(44, 36), color: flood > 4 ? '#ff6f61' : S().ui.gold, font: FONTS.ui, weight: 900, spacing: 3 });
    text(g, 'CAN FLOAT WITH 4  ·  5 = SINKS', E.W / 2, y0 + h + 70, { size: V(34, 28), color: S().ui.cream, font: FONTS.ui, weight: 900, spacing: 2 }); return true; }
  return false;
}
export function accessoryT(g, kind, o) { const [hx, hy, r] = headPos(o);
  if (kind === 'pillbox') { rr(g, hx - r * 0.7, hy - r * 1.35, r * 1.4, r * 0.55, r * 0.12); g.fillStyle = '#c42a2a'; g.fill(); seg(g, [[hx - r * 0.7, hy - r * 0.95], [hx + r * 0.7, hy - r * 0.95]], r * 0.12, BRASS); }
  if (kind === 'tophat') { g.fillStyle = '#0c0a0c'; g.fillRect(hx - r * 0.6, hy - r * 2.0, r * 1.2, r * 1.2); g.fillRect(hx - r * 1.0, hy - r * 0.85, r * 2.0, r * 0.18); }
  if (kind === 'lifejacket') { const x = o.x, y = o.y, s = o.s; rr(g, x - 26 * s, y - 175 * s, 52 * s, 70 * s, 8 * s); g.fillStyle = '#f0ece0'; g.fill(); for (let k = 0; k < 3; k++) seg(g, [[x - 24 * s, y - 160 * s + k * 20 * s], [x + 24 * s, y - 160 * s + k * 20 * s]], 3 * s, '#b8b0a0'); }
}
