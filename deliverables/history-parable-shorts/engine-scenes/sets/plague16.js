// sets/plague16.js: Messina, Sicily, 1347 (16:9 and 9:16). Sets return { GY, CX, M }.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, glow, alpha, shade, text, FONTS } from '/engine/core.js';
import { headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);
const STONE = '#b8a07a', STONE_D = '#7a6648', TILE = '#a8522e', WOOD = '#5a3a24', SAIL = '#e8dcc0', GOLD = '#e9b949';

function sky(g, t, o) {
  if (o.night) { backdrop(g, ['#03040c', '#0a1024', '#1a1c3a']); FX.stars(g, t, { count: 200, area: [0, 0, E.W, E.H * 0.6] }); FX.moon(g, E.W * 0.78, E.H * 0.16, 34); }
  else if (o.dusk) { backdrop(g, ['#2a1e3a', '#8a4a4a', '#e8a060']); }
  else { backdrop(g, ['#6a9ac8', '#b8d0e0', '#f0e2c8']); FX.sun(g, E.W * 0.8, E.H * 0.16, 56, '#fffbe8', '#fff0c0', 4); FX.clouds(g, { y: 110, a: 0.25 }); }
}
function townHill(g, y, o, seed = 2) {   // houses climbing a hill, with a church tower
  const n = o.night, r = rng(seed); FX.hills(g, { y, amp: 60, color: n ? '#1a1a2a' : '#7a7a5a', seed });
  for (let k = 0; k < 26; k++) { const x = -E.W * 0.2 + r() * E.W * 1.4, h = 50 + r() * 70, w = 60 + r() * 60, yy = y + 30 + r() * 80;
    g.fillStyle = n ? '#2a2630' : shade(STONE, -0.05 - r() * 0.15); g.fillRect(x, yy - h, w, h); poly(g, [[x - 8, yy - h], [x + w + 8, yy - h], [x + w / 2, yy - h - 26]], n ? '#3a1e1a' : TILE);
    g.fillStyle = n ? (r() < 0.3 ? '#ffcf7a' : '#141018') : '#3a2a20'; g.fillRect(x + w * 0.4, yy - h * 0.6, 10, 14); }
  const tx = E.W * 0.36; g.fillStyle = n ? '#2a2630' : STONE; g.fillRect(tx, y - 160, 60, 220); poly(g, [[tx - 8, y - 160], [tx + 68, y - 160], [tx + 30, y - 230]], n ? '#3a1e1a' : TILE);
}
function water(g, t, y, o) { g.fillStyle = linGrad(g, 0, y, 0, E.H * 1.6, o.night ? ['#0a1430', '#020408'] : ['#3a7aa8', '#1a3a5a']); g.fillRect(-E.W, y, E.W * 3, E.H * 2);
  for (let i = 0; i < 26; i++) { g.fillStyle = alpha('#e8f0ff', o.night ? 0.06 : 0.18); g.fillRect(((i * 211) % (E.W + 200)) - 100 + Math.sin(t * 0.7 + i) * 18, y + 14 + i * 18, 70 + Math.sin(t + i) * 30, 2); } }

export function galley(g, x, y, s, t, o = {}) {   // medieval galley, bow to the right
  g.save(); g.translate(x, y + Math.sin(t * 1.2 + x) * 3 * s); g.scale(s, s);
  poly(g, [[-300, -20], [280, -20], [360, -60], [300, 20], [-260, 20], [-330, -40]], o.night ? '#1a120e' : '#4a2e1c'); g.fillStyle = o.night ? '#3a2418' : '#8a5a34'; g.fillRect(-270, -30, 540, 10);
  for (let k = 0; k < 14; k++) { const ox = -230 + k * 36, sw = Math.sin(t * 1.5 + k * 0.2) * (o.still ? 0 : 6); seg(g, [[ox, -10], [ox - 30 + sw, 70]], 4, o.night ? '#2a1c14' : '#6a4a2e'); }
  seg(g, [[0, -20], [0, -380]], 9, WOOD); poly(g, [[-200, -120], [180, -360], [10, -110]], o.night ? shade(SAIL, -0.55) : (o.dirty ? '#c8b890' : SAIL)); seg(g, [[-210, -110], [200, -370]], 5, WOOD);
  if (o.flag) { poly(g, [[0, -380], [50, -368], [0, -356]], '#c8302c'); }
  g.restore();
}
export function harbour(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : o.dusk ? 'dusk' : 'day'), GY = GROUND(), CX = E.W / 2, hz = E.H * V(0.48, 0.42);
  layer(g, cam, 0.1, (g) => sky(g, t, o));
  layer(g, cam, 0.25, (g) => { water(g, t, hz, o); FX.hills(g, { y: hz - 40, amp: 40, color: o.night ? '#141826' : '#8a9aa8', seed: 9 }); });
  layer(g, cam, 0.45, (g) => { const n = Math.min(o.ships ?? 3, 3); for (let k = 0; k < n; k++) galley(g, E.W * (0.16 + k * 0.34) + (k % 2) * 40, hz + 120 + (k % 2) * 40, V(0.85, 0.5) * (1 - (k % 2) * 0.12), t, { night: o.night, flag: k === 1, dirty: o.sick, still: o.sick });
    if (o.sick) for (let k = 0; k < 4; k++) circle(g, E.W * (0.12 + k * 0.07), hz + 50 + Math.sin(k) * 10, 8, alpha('#1a1a1a', 0.0)); });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY - 30, 0, GY + 400, [o.night ? '#3a3440' : STONE, o.night ? '#121016' : STONE_D]); g.fillRect(-E.W, GY - 30, E.W * 3, E.H * 2);
    for (let k = -8; k < 30; k++) { g.fillStyle = alpha('#000', 0.15); g.fillRect(k * 110, GY - 30, 3, 60); } g.fillStyle = alpha('#000', 0.2); g.fillRect(-E.W, GY - 32, E.W * 3, 6);
    for (const bx of [CX - V(700, 380), CX + V(700, 380)]) { rr(g, bx - 20, GY - 70, 40, 60, 8); g.fillStyle = o.night ? '#2a2420' : '#4a3a2a'; g.fill(); }
    if (o.rope) { const bx = CX + V(700, 380); seg(g, [[bx, GY - 50], [bx + 400, GY - 300]], 6, '#c8b088'); if (o.guard) { const gx = bx + 180, gy = GY - 50 - 180 * 250 / 400; g.save(); g.translate(gx, gy); g.rotate(-0.56); g.fillStyle = o.night ? '#6a5a4a' : '#8a6a44'; g.beginPath(); g.ellipse(0, 0, 14, 70, 0, 0, 7); g.fill(); ring(g, 0, 0, 10, 3, '#3a2a1a'); g.restore(); } }
    if (o.nets) { const nx = CX - V(260, 120); for (let k = 0; k < 4; k++) { g.fillStyle = shade('#6a5a3e', -k * 0.08); g.beginPath(); g.ellipse(nx + (k - 1.5) * 90, GY + 16, 200 - k * 20, 46 + (k % 2) * 10, 0, Math.PI, 0); g.fill(); }
      g.strokeStyle = alpha('#c8b888', 0.55); g.lineWidth = 2; for (let k = -6; k < 7; k++) { g.beginPath(); g.moveTo(nx + k * 40 - 30, GY + 14); g.lineTo(nx + k * 40 + 30, GY - 40); g.stroke(); g.beginPath(); g.moveTo(nx + k * 40 + 30, GY + 14); g.lineTo(nx + k * 40 - 30, GY - 40); g.stroke(); }
      for (let k = 0; k < 6; k++) circle(g, nx - 220 + k * 90, GY - 6 - (k % 2) * 20, 9, '#e8dcb0');
    } });
  if (o.night) FX.fog(g, hz, 200, '#8fa0d0', 0.06); else FX.dust(g, t, { count: 14, a: 0.15 });
  return { GY, CX, M: o.night ? { ...M, rim: '#a9b8ff' } : M };
}
export function gate(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : o.dusk ? 'dusk' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, t, o));
  layer(g, cam, 0.5, (g) => { const top = GY - V(560, 760), wall = o.night ? '#3a3440' : STONE; g.fillStyle = wall; g.fillRect(-E.W, top, E.W * 3, GY - top);
    for (let row = 0; row < 12; row++) for (let k = -10; k < 30; k++) { g.fillStyle = alpha('#000', 0.08); g.fillRect(k * 120 + (row % 2) * 60, top + row * 50, 2, 50); g.fillRect(-E.W, top + row * 50, E.W * 3, 2); }
    for (let k = -10; k < 30; k++) { g.fillStyle = wall; g.fillRect(k * 120, top - 50, 70, 50); }
    const gw = V(300, 260), gh = V(400, 440); g.fillStyle = o.night ? '#060408' : '#1a120c'; g.beginPath(); g.moveTo(CX - gw / 2, GY); g.lineTo(CX - gw / 2, GY - gh + gw / 2); g.arc(CX, GY - gh + gw / 2, gw / 2, Math.PI, 0); g.lineTo(CX + gw / 2, GY); g.fill();
    if (!o.closed) { g.fillStyle = linGrad(g, 0, GY - gh, 0, GY, o.night ? ['#1a1c3a', '#2a2a3a'] : ['#e8c890', '#a8a070']); g.beginPath(); g.moveTo(CX - gw / 2 + 20, GY); g.lineTo(CX - gw / 2 + 20, GY - gh + gw / 2); g.arc(CX, GY - gh + gw / 2, gw / 2 - 20, Math.PI, 0); g.lineTo(CX + gw / 2 - 20, GY); g.fill(); }
    else { g.fillStyle = WOOD; g.fillRect(CX - gw / 2 + 20, GY - gh + 40, gw - 40, gh - 40); for (let k = 0; k < 5; k++) seg(g, [[CX - gw / 2 + 30 + k * (gw - 60) / 4, GY - gh + 40], [CX - gw / 2 + 30 + k * (gw - 60) / 4, GY]], 4, '#2a1a10'); }
    for (const tx of [CX - V(380, 260), CX + V(380, 260)]) { seg(g, [[tx, GY - 360], [tx, GY - 300]], 8, '#3a2a1a'); const fl = 0.8 + 0.2 * Math.sin(t * 9 + tx); circle(g, tx, GY - 380, 14 * fl, '#ffb050'); glow(g, tx, GY - 380, 200, '#ffb050', o.night ? 0.5 : 0.15); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [o.night ? '#2a2630' : '#9a8460', '#1a140e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); });
  return { GY, CX, M: o.night ? { ...M, rim: '#ffc890' } : M };
}
function goat(g, x, y, s, t, f = 1) { g.save(); g.translate(x, y); g.scale(s * f, s); const b = Math.sin(t * 2 + x) * 3;
  g.fillStyle = '#e8e0d0'; g.beginPath(); g.ellipse(0, -50, 60, 30, 0, 0, 7); g.fill(); for (const lx of [-40, -20, 25, 45]) seg(g, [[lx, -30], [lx, 0]], 7, '#d8d0c0');
  g.beginPath(); g.ellipse(70, -80 + b, 22, 16, -0.4, 0, 7); g.fill(); seg(g, [[62, -94 + b], [52, -120 + b]], 5, '#8a7a6a'); seg(g, [[76, -94 + b], [72, -122 + b]], 5, '#8a7a6a'); circle(g, 80, -84 + b, 3, '#1a1a1a'); seg(g, [[84, -66 + b], [86, -52 + b]], 4, '#e8e0d0'); g.restore(); }
export function bed(g, x, y, s = 1, who = false) { rr(g, x - 110 * s, y - 40 * s, 220 * s, 40 * s, 8 * s); g.fillStyle = '#c8a860'; g.fill(); for (let k = 0; k < 8; k++) seg(g, [[x - 100 * s + k * 28 * s, y - 40 * s], [x - 92 * s + k * 28 * s, y - 50 * s]], 2, '#e8c878'); rr(g, x - 106 * s, y - 52 * s, 60 * s, 18 * s, 8 * s); g.fillStyle = '#efe6d2'; g.fill();
  if (who) { circle(g, x - 70 * s, y - 66 * s, 22 * s, S().ink); rr(g, x - 50 * s, y - 64 * s, 150 * s, 26 * s, 10 * s); g.fillStyle = '#8a6a9a'; g.fill(); } }
export function farm(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : o.winter ? 'dusk' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, t, { night: o.night, dusk: o.winter }));
  layer(g, cam, 0.3, (g) => { water(g, t, GY - V(330, 560), o); townHill(g, GY - V(300, 520), { night: o.night }, 4); if (o.sick && !o.night) for (let k = 0; k < 3; k++) { const ph = (t * 0.15 + k / 3) % 1; circle(g, E.W * (0.25 + k * 0.2), GY - V(380, 600) - ph * 120, 30 + ph * 50, alpha('#3a3a40', 0.25 * (1 - ph))); } });
  layer(g, cam, 0.6, (g) => { const hx = CX + V(380, 180), top = GY - V(380, 460); g.fillStyle = o.night ? '#3a3440' : STONE; g.fillRect(hx - 220, top, 440, GY - top); poly(g, [[hx - 250, top], [hx + 250, top], [hx, top - 140]], o.night ? '#3a1e1a' : TILE);
    rr(g, hx - 50, GY - 200, 100, 200, 8); g.fillStyle = o.night ? (o.lit ? '#ffcf7a' : '#140e10') : '#2a1a14'; g.fill(); if (o.night && o.lit) glow(g, hx, GY - 100, 200, '#ffcf7a', 0.45);
    g.fillStyle = o.night ? '#140e10' : '#3a2a20'; g.fillRect(hx + 110, top + 60, 60, 60); if (o.winter || o.beds) { for (let k = 0; k < 4; k++) { g.fillStyle = alpha('#efe6d2', 0.8); g.fillRect(hx - 360 - k * 140, top + 100, 110, 160); poly(g, [[hx - 370 - k * 140, top + 100], [hx - 240 - k * 140, top + 100], [hx - 305 - k * 140, top + 50]], '#d8ccb0'); } }
    for (let k = -10; k < 8; k++) { const fx = CX - V(200, 120) + k * 90; seg(g, [[fx, GY - 10], [fx, GY - 90]], 6, '#6a4a2e'); } seg(g, [[-E.W, GY - 70], [CX + V(480, 300), GY - 70]], 5, '#6a4a2e'); seg(g, [[-E.W, GY - 40], [CX + V(480, 300), GY - 40]], 5, '#6a4a2e'); });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [o.night ? '#2a3020' : o.winter ? '#8a8a70' : '#8a8a4a', '#1a1a10']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    for (let k = 0; k < 40; k++) { g.fillStyle = alpha('#3a4a1a', 0.3); g.fillRect(-E.W + (k * 173) % (E.W * 3), GY + 10 + (k % 5) * 30, 18, 4); }
    if (o.goats !== false && !o.beds) { goat(g, CX - V(620, 340), GY + 20, 0.9, t); goat(g, CX - V(460, 230), GY + 40, 0.75, t + 2, -1); }
    if (o.beds) for (let k = 0; k < o.beds; k++) bed(g, CX - V(620, 330) + (k % 4) * V(240, 150), GY + 30 + Math.floor(k / 4) * 70, V(1, 0.65), k % 2 === 0); });
  if (o.winter) FX.fog(g, GY - 300, 300, '#e8e8f0', 0.08); return { GY, CX, M: o.night ? { ...M, rim: '#ffc890' } : M };
}
export function study(g, t, cam, o = {}) {
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#3a2a22', '#6a4a36']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    const bx = CX - V(560, 320); for (let sh = 0; sh < 4; sh++) { const sy = GY - 220 - sh * 150; g.fillStyle = '#2a1a10'; g.fillRect(bx - 220, sy, 440, 14); for (let k = 0; k < 13; k++) { const bw = 22 + (k * 7 + sh * 3) % 14, bh = 90 + (k * 13 + sh) % 30; g.fillStyle = ['#7a2a24', '#2a4a6a', '#5a6a2a', '#8a6a3a', '#4a2a4a'][(k + sh) % 5]; g.fillRect(bx - 210 + k * 32, sy - bh, bw, bh); } }
    const wx = CX + V(420, 220); g.fillStyle = '#1a1c3a'; g.beginPath(); g.moveTo(wx - 90, GY - 380); g.lineTo(wx - 90, GY - 620); g.arc(wx, GY - 620, 90, Math.PI, 0); g.lineTo(wx + 90, GY - 380); g.fill(); seg(g, [[wx, GY - 710], [wx, GY - 380]], 6, '#2a1a10'); seg(g, [[wx - 90, GY - 520], [wx + 90, GY - 520]], 6, '#2a1a10');
    if (!o.dayWin) FX.stars(g, t, { area: [wx - 80, GY - 700, 160, 300], count: 10 }); });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#4a3426', '#140c08']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    const dx = CX + V(80, 0); rr(g, dx - 260, GY - 200, 520, 30, 6); g.fillStyle = '#5a3a24'; g.fill(); seg(g, [[dx - 230, GY - 170], [dx - 230, GY]], 12, '#3a2414'); seg(g, [[dx + 230, GY - 170], [dx + 230, GY]], 12, '#3a2414');
    g.save(); g.translate(dx - 80, GY - 206); g.rotate(-0.05); g.fillStyle = '#efe6d2'; g.fillRect(-90, -12, 180, 14); seg(g, [[0, -12], [0, 2]], 2, '#a89a7a'); g.restore();
    for (let k = 0; k < 3; k++) { rr(g, dx + 80 + k * 50, GY - 260, 34, 56, 8); g.fillStyle = alpha(['#6aa0a0', '#a06a6a', '#a0a06a'][k], 0.8); g.fill(); }
    const cx = dx + 220, fl = 0.85 + 0.15 * Math.sin(t * 11); rr(g, cx - 10, GY - 260, 20, 56, 4); g.fillStyle = '#efe6d2'; g.fill(); g.fillStyle = '#ffb050'; g.beginPath(); g.ellipse(cx, GY - 276, 7 * fl, 16 * fl, 0, 0, 7); g.fill(); glow(g, cx, GY - 276, 300, '#ffb050', 0.4); });
  return { GY, CX, M };
}

// ---------- props
function candle(g, x, y, t, s = 1) { rr(g, x - 9 * s, y - 50 * s, 18 * s, 50 * s, 3 * s); g.fillStyle = '#efe6d2'; g.fill(); const fl = 0.85 + 0.15 * Math.sin(t * 11 + x); g.fillStyle = '#ffb050'; g.beginPath(); g.ellipse(x, y - 64 * s, 7 * s * fl, 15 * s * fl, 0, 0, 7); g.fill(); glow(g, x, y - 64 * s, 160 * s, '#ffb050', 0.45); }
function rat(g, x, y, s, t, f = 1, rot = 0) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(s * f, s); const w = Math.sin(t * 14) * 3;
  g.fillStyle = '#4a4248'; g.beginPath(); g.ellipse(0, -16, 34, 15, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(32, -20, 16, 11, 0.2, 0, 7); g.fill(); circle(g, 26, -32, 7, '#5a5258'); circle(g, 40, -23, 2.5, '#fff');
  g.strokeStyle = '#8a7a80'; g.lineWidth = 3; g.beginPath(); g.moveTo(-32, -14); g.quadraticCurveTo(-60, -20 + w, -78, -4); g.stroke(); for (const lx of [-16, 14]) seg(g, [[lx, -4], [lx + w, 2]], 4, '#4a4248'); g.restore(); }
export function fleatrap(g, x, y, t, count = 0, s = 1) {
  g.fillStyle = '#8a8a90'; g.beginPath(); g.ellipse(x, y - 14 * s, 110 * s, 26 * s, 0, 0, 7); g.fill(); g.fillStyle = '#9ac8e0'; g.beginPath(); g.ellipse(x, y - 20 * s, 96 * s, 18 * s, 0, 0, 7); g.fill();
  for (let k = 0; k < 6; k++) circle(g, x - 60 * s + k * 24 * s, y - 24 * s + Math.sin(t * 2 + k) * 2, 4 * s, alpha('#fff', 0.5));
  candle(g, x, y - 22 * s, t, s);
  for (let k = 0; k < 3; k++) { const ph = (t * 0.9 + k / 3) % 1, fx = x + (k - 1) * 120 * s * (1 - ph), fy = y - 30 * s - Math.sin(ph * Math.PI) * 120 * s; circle(g, fx, fy, 4 * s, '#2a1a10'); }
  const r = rng(7); for (let k = 0; k < Math.min(count, 40); k++) circle(g, x - 80 * s + r() * 160 * s, y - 20 * s + (r() - 0.5) * 22 * s, 3 * s, '#2a1a10');
}
function cauldron(g, x, y, t, s = 1) { for (let k = 0; k < 3; k++) { const ph = (t * 0.6 + k / 3) % 1; circle(g, x + (k - 1) * 30 * s, y - 150 * s - ph * 140 * s, (20 + ph * 30) * s, alpha('#e8e8f0', 0.35 * (1 - ph))); }
  const fl = 0.8 + 0.2 * Math.sin(t * 9); poly(g, [[x - 50 * s, y], [x - 20 * s, y - 60 * s * fl], [x, y - 20 * s], [x + 22 * s, y - 70 * s * fl], [x + 50 * s, y]], '#ff8a30'); glow(g, x, y - 30 * s, 160 * s, '#ff8a30', 0.4);
  g.fillStyle = '#2a2a2e'; g.beginPath(); g.arc(x, y - 110 * s, 80 * s, 0, Math.PI); g.fill(); g.fillRect(x - 86 * s, y - 120 * s, 172 * s, 14 * s); }
export function plagueExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c2 = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'fleatrap') { fleatrap(g, x, GY - (c2 || 0), t, b, 1.2); return true; }
  if (name === 'fleatraps') { for (let k = 0; k < (b || 3); k++) fleatrap(g, x + k * 200, GY + 10, t, 12, 0.7); return true; }
  if (name === 'rat') { const run = c2 ? ((t * 0.3) % 1) : 0; rat(g, x + run * 600, GY - 6, 1.3, t, b ? -1 : 1); return true; }
  if (name === 'rats') { for (let k = 0; k < (b || 3); k++) { const ph = ((t * 0.25 + k * 0.3) % 1); rat(g, x + ph * E.W * 0.5, GY - 4, 1.1, t + k, 1); } return true; }
  if (name === 'ropeRats') { const x0 = x, y0 = GY - 50, x1 = x0 + 400, y1 = GY - 300; for (let k = 0; k < 2; k++) { const ph = clamp(((t * 0.35 + k * 0.5) % 1) * (b ? 0.45 : 1)); rat(g, lerp(x1, x0, ph), lerp(y1, y0, ph) - 4, 0.9, t + k, -1, Math.atan2(y1 - y0, x1 - x0)); } return true; }
  if (name === 'guard') { g.save(); g.translate(x, GY - b); g.fillStyle = '#8a6a44'; g.beginPath(); g.ellipse(0, 0, 70, 70, 0, 0, 7); g.fill(); ring(g, 0, 0, 54, 6, '#6a4a2e'); ring(g, 0, 0, 12, 4, '#3a2a1a'); for (let k = 0; k < 4; k++) seg(g, [[-60 + k * 40, -40], [-60 + k * 40, 40]], 3, alpha('#3a2a1a', 0.4)); g.restore(); return true; }
  if (name === 'posy') { g.save(); g.translate(x, GY - b); rr(g, -20, -10, 40, 40, 14); g.fillStyle = '#e8dcc0'; g.fill(); for (let k = 0; k < 5; k++) circle(g, -16 + k * 8, -16 - (k % 2) * 8, 9, ['#d65a8a', '#e9b949', '#9a6ad8', '#d65a8a', '#f0f0f0'][k]); g.restore(); return true; }
  if (name === 'fish') { const ph = Math.sin(t * 6) * 0.15; g.save(); g.translate(x, GY - (b || 200)); g.rotate(ph); g.fillStyle = '#9ab0c0'; g.beginPath(); g.ellipse(0, 0, 50, 18, 0, 0, 7); g.fill(); poly(g, [[-46, 0], [-80, -22], [-80, 22]], '#7a90a0'); circle(g, 30, -4, 4, '#1a1a1a'); g.restore(); return true; }
  if (name === 'book') { g.save(); g.translate(x, GY - (b || 200)); rr(g, -70, -50, 140, 100, 6); g.fillStyle = '#7a2a24'; g.fill(); g.fillStyle = '#efe6d2'; g.fillRect(-62, -44, 60, 88); g.fillRect(2, -44, 60, 88); for (let k = 0; k < 6; k++) { seg(g, [[-56, -32 + k * 14], [-10, -32 + k * 14]], 2, '#8a7a6a'); seg(g, [[8, -32 + k * 14], [54, -32 + k * 14]], 2, '#8a7a6a'); } g.restore(); return true; }
  if (name === 'bed') { bed(g, x, GY + 10, b || 1.3, c2 !== 2); if (c2 === 1) { circle(g, x - 91, GY - 76, 6, '#ff6a5a'); } return true; }
  if (name === 'cauldron') { cauldron(g, x, GY, t, b || 1); return true; }
  if (name === 'cup') { const y = GY - (b || 200); poly(g, [[x - 26, y - 40], [x + 26, y - 40], [x + 20, y + 10], [x - 20, y + 10]], '#a8724a'); g.fillStyle = '#e8dcb0'; g.fillRect(x - 24, y - 40, 48, 6); return true; }
  if (name === 'candles') { for (let k = 0; k < (b || 4); k++) candle(g, x + k * 140, GY, t, 1.2); return true; }
  if (name === 'goat') { goat(g, x, GY + 10, b || 1, t, c2 ? -1 : 1); return true; }
  if (name === 'scroll') { g.save(); g.translate(x, GY - (b || 200)); g.fillStyle = '#efe6d2'; g.fillRect(-90, -60, 180, 120); circle(g, -90, 0, 14, '#d8ccb0'); circle(g, 90, 0, 14, '#d8ccb0'); for (let k = 0; k < 6; k++) seg(g, [[-70, -40 + k * 16], [70, -40 + k * 16]], 2, '#8a7a6a'); g.restore(); return true; }
  if (name === 'germs') { const r = rng(3); for (let k = 0; k < 18; k++) { const gx = x + (r() - 0.5) * 520, gy = GY - 320 + (r() - 0.5) * 360 + Math.sin(t * 2 + k) * 8; g.save(); g.translate(gx, gy); g.rotate(r() * 3); g.fillStyle = alpha('#d86a5a', 0.9); g.beginPath(); g.ellipse(0, 0, 26, 12, 0, 0, 7); g.fill(); g.fillStyle = alpha('#fff', 0.35); g.beginPath(); g.ellipse(-6, -3, 10, 4, 0, 0, 7); g.fill(); g.restore(); } glow(g, x, GY - 320, 400, '#d86a5a', 0.15); return true; }
  if (name === 'flea') { g.save(); g.translate(x, GY - (b || 300)); g.scale(4, 4); g.fillStyle = '#5a2a14'; g.beginPath(); g.ellipse(0, 0, 22, 14, -0.2, 0, 7); g.fill(); circle(g, 20, -6, 7, '#5a2a14'); for (let k = 0; k < 3; k++) seg(g, [[-6 + k * 8, 10], [-14 + k * 10, 28], [-22 + k * 10, 30]], 2, '#5a2a14'); g.restore(); glow(g, x, GY - (b || 300), 200, '#ffb050', 0.15); return true; }
  return false;
}
export function accessoryP(g, kind, o) { const [hx, hy, r] = headPos(o);
  if (kind === 'beret') { g.fillStyle = '#5a1e3a'; g.beginPath(); g.ellipse(hx - r * 0.1, hy - r * 0.8, r * 1.15, r * 0.45, -0.15, 0, 7); g.fill(); circle(g, hx + r * 0.5, hy - r * 1.0, r * 0.16, GOLD); }
  if (kind === 'docCap') { g.fillStyle = '#1a1414'; g.beginPath(); g.arc(hx, hy - r * 0.35, r * 0.95, Math.PI, 0); g.fill(); g.fillRect(hx - r, hy - r * 0.42, r * 2, r * 0.18); }
  if (kind === 'kerchief') { g.fillStyle = '#e8dcc0'; g.beginPath(); g.arc(hx, hy - r * 0.1, r * 1.08, Math.PI * 0.95, Math.PI * 2.05); g.fill(); poly(g, [[hx - r * 0.9, hy], [hx - r * 1.3, hy + r * 0.9], [hx - r * 0.5, hy + r * 0.3]], '#e8dcc0'); }
  if (kind === 'scarf') { g.fillStyle = '#c8803a'; g.beginPath(); g.arc(hx, hy - r * 0.3, r * 1.02, Math.PI, Math.PI * 2); g.fill(); g.fillRect(hx - r * 1.02, hy - r * 0.42, r * 2.04, r * 0.24); }
}
