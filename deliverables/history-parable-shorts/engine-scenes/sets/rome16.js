// sets/rome16.js: Ancient Rome, July 64 AD (16:9 and 9:16). Sets return { GY, CX, M } like world.js.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, radGrad, glow, alpha, shade, text, measure, FONTS } from '/engine/core.js';
import { drawFigure, POSES, walkPose, headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);
const GOLD = '#e9b949', TERRA = '#a8522e', WOOD = '#5a3a24', PLASTER = '#b89a7a';

// ---------- fire & smoke
export function flames(g, x, y, w, h, t, seed = 1) {
  const r = rng(seed); g.save(); g.globalCompositeOperation = 'lighter';
  glow(g, x, y - h * 0.4, Math.max(w, h) * 1.3, '#ff6a1a', 0.45);
  for (let layerI = 0; layerI < 3; layerI++) { const col = ['#c0300a', '#ff7a1a', '#ffd27a'][layerI], sc = 1 - layerI * 0.3;
    g.fillStyle = col; g.beginPath(); g.moveTo(x - w / 2 * sc, y);
    const n = 6; for (let i = 0; i <= n; i++) { const u = i / n, fx = x - w / 2 * sc + u * w * sc, fl = Math.sin(t * (9 + r() * 6) + i * 1.7 + seed) * 0.25 + 0.75;
      g.quadraticCurveTo(fx - w / n * 0.5 * sc, y - h * sc * fl * (0.5 + 0.5 * Math.sin(u * Math.PI)), fx, y - h * sc * 0.15 * fl); }
    g.lineTo(x + w / 2 * sc, y); g.closePath(); g.fill(); }
  g.restore();
}
export function smoke(g, x, y, t, s = 1, wind = 0.6, a = 0.35) {
  for (let k = 0; k < 9; k++) { const ph = (t * 0.25 + k / 9) % 1; const px = x + ph * 420 * wind * s + Math.sin(ph * 6 + k) * 20 * s, py = y - ph * 520 * s;
    circle(g, px, py, (30 + ph * 120) * s, alpha('#2a2228', a * (1 - ph))); }
}
export function embers(g, t, n = 40, seed = 3) { const r = rng(seed); for (let i = 0; i < n; i++) { const sp = 0.3 + r(), x = (r() * E.W * 1.2 + t * 60 * sp) % (E.W * 1.2) - E.W * 0.1, y = E.H - ((t * 120 * sp + r() * E.H) % (E.H * 1.1));
  circle(g, x, y, 2 + r() * 3, alpha('#ffb050', 0.6 + 0.4 * Math.sin(t * 8 + i))); } }

// ---------- sets
export function fullery(g, t, cam, o = {}) {
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.4, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#2a1c18', '#5a4034']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    for (let k = -3; k <= 3; k++) { const ax = CX + k * 420; g.fillStyle = '#3a2620'; g.beginPath(); g.arc(ax, GY - 520, 150, Math.PI, 0); g.lineTo(ax + 150, GY - 200); g.lineTo(ax - 150, GY - 200); g.fill();
      g.fillStyle = linGrad(g, 0, GY - 670, 0, GY - 300, ['#f7cf98', '#c98a74']); g.beginPath(); g.arc(ax, GY - 520, 110, Math.PI, 0); g.lineTo(ax + 110, GY - 380); g.lineTo(ax - 110, GY - 380); g.fill(); }
    FX.godRays(g, CX, GY - 620, { count: 10, angle: Math.PI / 2, spread: 1.3, color: M.key, a: 0.07 }); });
  layer(g, cam, 0.6, (g) => { const cols = ['#c94a3a', '#e8e2d8', '#3a6ec0', '#d9a530', '#7a2a9a', '#e8e2d8'];
    for (let line = 0; line < 2; line++) { const ly = GY - 470 + line * 90; seg(g, [[-E.W, ly], [E.W * 2, ly]], 3, '#2a1a14');
      for (let k = -2; k < 10; k++) { const x = k * 230 + line * 110, sw = Math.sin(t * 1.4 + k) * 8; poly(g, [[x, ly], [x + 150, ly], [x + 150 + sw, ly + 130], [x + sw, ly + 140]], alpha(cols[(k + 6) % 6], 0.75)); } } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#5a4636', '#1a120e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    for (const x of [-0.45, -0.25, 0.3, 0.5]) { const vx = CX + x * E.W * 1.2; rr(g, vx - 110, GY - 90, 220, 110, 14); g.fillStyle = WOOD; g.fill(); g.fillStyle = '#d9c25a'; g.fillRect(vx - 100, GY - 86, 200, 16); }
    for (let k = 0; k < 6; k++) { const ph = (t * 0.3 + k / 6) % 1; circle(g, CX + (k - 3) * 260 + Math.sin(ph * 5) * 30, GY - 100 - ph * 300, 30 + ph * 50, alpha('#f2e8d8', 0.12 * (1 - ph))); } });
  FX.dust(g, t, { count: 30, color: '#ffe2bd', a: 0.3 }); return { GY, CX, M };
}
function insulaFacade(g, x, top, w, GY, t, o) { const floors = 5, fh = (GY - top) / (floors + 0.6), burn = o.fire || 0, n = o.night;
  const wall = n ? '#4a3a40' : '#c08a5a', trim = n ? '#2a1e22' : '#7a4a2e';
  g.fillStyle = wall; g.fillRect(x, top, w, GY - top);
  for (let k = 0; k < 14; k++) { g.fillStyle = alpha('#000', 0.05); g.fillRect(x + (k * 37) % w, top + (k * 89) % (GY - top), 40, 18); }   // weathered plaster
  poly(g, [[x - 30, top + 6], [x + w + 30, top + 6], [x + w + 10, top - 34], [x - 10, top - 34]], n ? '#5a2a1e' : '#a8522e');               // tiled roof eave
  for (let k = 0; k < Math.floor(w / 30); k++) seg(g, [[x - 20 + k * 30, top + 4], [x - 6 + k * 30, top - 32]], 3, alpha('#000', 0.18));
  const shopH = fh * 1.3, shopTop = GY - shopH;                                                                                            // ground floor: arched shops
  for (let k = 0; k < 3; k++) { const sw = (w - 40) / 3, sx = x + 20 + k * sw; g.fillStyle = n ? '#120c0e' : '#2a1a14'; g.beginPath(); g.moveTo(sx + 12, GY); g.lineTo(sx + 12, shopTop + sw * 0.35); g.arc(sx + sw / 2, shopTop + sw * 0.35, sw / 2 - 12, Math.PI, 0); g.lineTo(sx + sw - 12, GY); g.fill();
    if (n && k === 1) glow(g, sx + sw / 2, GY - shopH * 0.4, 90, '#ffb860', 0.35);
    poly(g, [[sx + 6, shopTop - 4], [sx + sw - 6, shopTop - 4], [sx + sw + 4, shopTop + 26], [sx - 4, shopTop + 26]], [n ? '#5a1e1a' : '#b8302c', n ? '#3a3a20' : '#d9a530', n ? '#1e2a4a' : '#3a6ec0'][k]); }
  for (let f = 0; f < floors - 1; f++) { const fy = shopTop - (f + 1) * fh; seg(g, [[x, fy + fh], [x + w, fy + fh]], 6, trim);
    if (f === 0) { g.fillStyle = trim; g.fillRect(x - 18, fy + fh - 16, w + 36, 14); for (let k = 0; k <= 8; k++) seg(g, [[x - 14 + k * (w + 28) / 8, fy + fh - 16], [x - 14 + k * (w + 28) / 8, fy + fh - 52]], 4, trim); seg(g, [[x - 18, fy + fh - 52], [x + w + 18, fy + fh - 52]], 5, trim); }   // wooden balcony
    for (let k = 0; k < 3; k++) { const ww = w * 0.13, wx = x + w * (0.16 + k * 0.3), wy = fy + fh * 0.22, lit = n && ((f * 5 + k * 3 + Math.round(x)) % 4 === 0);
      g.fillStyle = lit ? '#ffcf7a' : (n ? '#140e10' : '#3a2418'); g.fillRect(wx, wy, ww, fh * 0.42); if (lit) glow(g, wx + ww / 2, wy + fh * 0.2, 70, '#ffcf7a', 0.3);
      if (!lit) { g.fillStyle = n ? '#2a1a14' : '#6a4024'; g.fillRect(wx - ww * 0.45, wy, ww * 0.42, fh * 0.42); g.fillRect(wx + ww * 1.03, wy, ww * 0.42, fh * 0.42); } } }   // shutters
  if (burn > 0) { const nb = Math.ceil(burn * floors); for (let f = 0; f < nb; f++) flames(g, x + w * 0.5, shopTop - f * fh + fh * 0.2, w * 0.95, fh * 1.7, t, f + Math.round(x)); }
}
export function insula(g, t, cam, o = {}) {
  const night = o.night || o.fire, M = mood(night ? 'night' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.12, (g) => { backdrop(g, o.fire ? ['#1a0a10', '#6a1a10', '#d0501a'] : M.sky); if (!night) FX.sun(g, CX, GY - V(700, 1150), 60, '#fff3dc', M.key, 4); else if (!o.fire) { FX.stars(g, t, { count: 80 }); FX.moon(g, CX + 300, 120, 30); } });
  layer(g, cam, 0.35, (g) => { FX.skyline(g, { x: -E.W, y: GY - V(250, 420), w: E.W * 3, minH: 80, maxH: 260, color: o.fire ? '#2a1214' : shade(M.wall, -0.3), windowColor: alpha(M.practical, 0.5), lit: 0.15, seed: 5 }); if (o.fire) smoke(g, CX + 200, GY - 300, t, 1.6, 0.6, 0.5); });
  layer(g, cam, 0.6, (g) => { const w = V(520, 440), top = GY - V(720, 1150);
    insulaFacade(g, CX - w - V(260, 40), top, w, GY, t, { night, fire: o.fireLeft || 0 }); if (!o.rightGone) insulaFacade(g, CX + V(260, 40), top + 30, w, GY, t, { night, fire: o.fireRight || 0 }); else { for (let k = 0; k < 14; k++) { const rx = CX + V(260, 40) + (k * 53) % w - 120, ry = GY - 30 - (k % 4) * 26; poly(g, [[rx, GY], [rx + 60, ry], [rx + 130, GY]], ['#7a4a2e', '#5a3a24', '#a8522e'][k % 3]); } }
    const cols = ['#c94a3a', '#e8e2d8', '#3a6ec0', '#d9a530']; for (let k = 0; k < (o.rightGone ? 0 : 2); k++) { const ly = top + 180 + k * 160; g.strokeStyle = '#2a1a14'; g.lineWidth = 3; g.beginPath(); g.moveTo(CX - V(260, 40), ly); g.quadraticCurveTo(CX, ly + 60, CX + V(260, 40), ly + 10); g.stroke();
      for (let i = 0; i < 5; i++) { const px = CX - V(220, 30) + i * V(110, 20); rr(g, px, ly + 20 + Math.sin(i) * 10, V(70, 14), 60, 4); g.fillStyle = alpha(cols[i % 4], 0.8); g.fill(); } } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [night ? '#2a2230' : '#7a6450', '#120e10']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    for (let k = 0; k < 40; k++) { g.fillStyle = alpha('#000', 0.15); g.fillRect(-E.W + k * 120, GY + 20 + (k % 3) * 30, 70, 6); } if (o.fire) FX.pool(g, CX, GY + 30, 600, 70, '#ff7a2a', 0.3); });
  if (o.fire) embers(g, t, 50); else FX.dust(g, t, { count: 25, a: 0.25 }); return { GY, CX, M: o.fire ? { ...M, rim: '#ffb070' } : M };
}
export function rooftop(g, t, cam, o = {}) {
  const night = o.night || o.fire, M = mood(night ? 'night' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { backdrop(g, o.fire ? ['#1a0a10', '#7a1a10', '#e0601a'] : night ? M.sky : mood('dusk').sky); if (!night) FX.sun(g, CX - 380, GY - V(520, 900), 70, '#fff3dc', M.key, 5); else if (!o.fire) { FX.stars(g, t, { count: 100 }); FX.moon(g, CX + 380, 140, 32); } });
  layer(g, cam, 0.3, (g) => { FX.hills(g, { y: GY - V(260, 420), amp: 70, color: o.fire ? '#2a1214' : '#5a3a4e', seed: 3 });
    const cx = CX + V(380, 160), cy = GY - V(250, 400); g.fillStyle = o.fire ? '#3a1a16' : '#8a6a5a'; g.beginPath(); g.ellipse(cx, cy, V(260, 200), 40, 0, 0, 7); g.fill(); g.fillStyle = o.fire ? '#1a0a0a' : '#6a4a3e'; g.beginPath(); g.ellipse(cx, cy - 6, V(220, 170), 22, 0, 0, 7); g.fill();   // Circus Maximus
    if (o.fire) { flames(g, cx - 120, cy, 220, 160, t, 4); flames(g, cx + 80, cy + 4, 260, 200, t, 7); smoke(g, cx, cy - 100, t, 2.2, 0.8, 0.55); }
    for (const [x, h] of [[-0.3, 140], [-0.1, 180], [0.15, 120]]) { const tx = CX + x * E.W; g.fillStyle = o.fire ? '#2a1214' : '#7a5a52'; g.fillRect(tx - 80, GY - V(260, 420) - h, 160, h); poly(g, [[tx - 95, GY - V(260, 420) - h], [tx + 95, GY - V(260, 420) - h], [tx, GY - V(260, 420) - h - 60]], o.fire ? '#2a1214' : '#6a4a44'); }
    if (!o.fire) for (const x of [-0.4, -0.05, 0.25]) smoke(g, CX + x * E.W, GY - V(280, 440), t, 0.6, 0.9, 0.18); });
  layer(g, cam, 0.85, (g) => { g.fillStyle = TERRA; poly(g, [[-E.W, GY - 40], [E.W * 2, GY - 40], [E.W * 2, E.H * 2], [-E.W, E.H * 2]], TERRA);
    for (let row = 0; row < 8; row++) for (let k = -10; k < 30; k++) { const x = k * 90 + (row % 2) * 45, y = GY - 30 + row * 46; g.fillStyle = shade(TERRA, (row + k) % 2 ? -0.15 : 0.05); g.beginPath(); g.ellipse(x, y, 44, 20, 0, Math.PI, 0); g.fill(); }
    if (o.pigeons !== false) for (let i = 0; i < 3; i++) { const px = CX + V(500, 260) + i * 50, py = GY - 50 + Math.abs(Math.sin(t * 3 + i)) * -4; g.fillStyle = '#5a5a66'; g.beginPath(); g.ellipse(px, py, 18, 12, 0, 0, 7); g.fill(); circle(g, px + 14, py - 10, 7, '#5a5a66'); } });
  if (o.fire) embers(g, t, 50); return { GY, CX, M: o.fire ? { ...M, rim: '#ffb070' } : M };
}
export function circus(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2, burn = o.burn ?? 1;
  layer(g, cam, 0.12, (g) => { backdrop(g, ['#0d0a18', '#3a1220', '#a0381a']); });
  layer(g, cam, 0.5, (g) => { const top = GY - V(380, 600); g.fillStyle = '#3a2a2e'; g.fillRect(-E.W, top, E.W * 3, GY - top);
    for (let k = -8; k < 16; k++) { const ax = k * 150; g.fillStyle = '#1a1014'; g.beginPath(); g.arc(ax + 60, top + 110, 50, Math.PI, 0); g.lineTo(ax + 110, top + 200); g.lineTo(ax + 10, top + 200); g.fill();
      rr(g, ax + 15, GY - 150, 90, 150, 6); g.fillStyle = '#2a1a14'; g.fill(); } });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, E.H, ['#2a1a18', '#0a0608']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    const n = Math.ceil(lerp(1, 7, clamp(burn * t / 2))); for (let i = 0; i < n; i++) flames(g, CX - V(500, 300) + i * V(170, 110), GY, V(180, 140), V(220, 300) + 40 * Math.sin(i), t, i + 2);
    smoke(g, CX, GY - 300, t, 2, 0.7, 0.5); FX.pool(g, CX, GY + 30, 700, 80, '#ff7a2a', 0.35); });
  embers(g, t, 70); return { GY, CX, M: { ...M, rim: '#ffb070' } };
}

// ---------- accessories & props
export function accessory(g, kind, o) {
  const [hx, hy, r] = headPos(o);
  if (kind === 'helmet') { g.fillStyle = '#b8863a'; g.beginPath(); g.arc(hx, hy - r * 0.05, r * 1.08, Math.PI, 0); g.fill(); g.fillRect(hx - r * 1.15, hy - r * 0.1, r * 2.3, r * 0.18); }
  if (kind === 'hat') { poly(g, [[hx - r * 0.9, hy - r * 0.7], [hx + r * 0.9, hy - r * 0.7], [hx, hy - r * 2.0]], '#efe6d2'); seg(g, [[hx - r * 0.95, hy - r * 0.7], [hx + r * 0.95, hy - r * 0.7]], r * 0.18, '#3a6ec0'); }
  if (kind === 'laurel') for (let k = 0; k < 9; k++) { if (k === 4) continue; const a = Math.PI * (1.05 + k * 0.1); g.save(); g.translate(hx + Math.cos(a) * r * 1.05, hy + Math.sin(a) * r * 1.05); g.rotate(a + Math.PI / 2); g.fillStyle = '#4fa860'; g.beginPath(); g.ellipse(0, 0, r * 0.2, r * 0.09, 0, 0, 7); g.fill(); g.restore(); }
}
function bucket(g, x, y, s = 1, full = true) { poly(g, [[x - 22 * s, y - 44 * s], [x + 22 * s, y - 44 * s], [x + 16 * s, y], [x - 16 * s, y]], WOOD); seg(g, [[x - 22 * s, y - 30 * s], [x + 22 * s, y - 30 * s]], 3 * s, '#2a1a10'); if (full) { g.fillStyle = '#6aa0d8'; g.fillRect(x - 20 * s, y - 44 * s, 40 * s, 6 * s); } }
export function romeExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c2 = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'tub') { rr(g, x - 160, GY - 120, 320, 140, 20); g.fillStyle = WOOD; g.fill(); g.fillStyle = '#d9c25a'; g.fillRect(x - 148, GY - 116, 296, 20); for (const dx of [-110, 0, 110]) seg(g, [[x + dx, GY - 110], [x + dx, GY + 16]], 4, '#2a1a10'); for (let k = 0; k < 4; k++) { const ph = (t * 0.5 + k / 4) % 1; circle(g, x - 100 + k * 60, GY - 130 - ph * 120, 14 + ph * 20, alpha('#f2e8d8', 0.2 * (1 - ph))); } return true; }
  if (name === 'pump') { rr(g, x - 70, GY - 170, 140, 170, 30); g.fillStyle = WOOD; g.fill(); for (const dy of [-140, -30]) seg(g, [[x - 72, GY + dy], [x + 72, GY + dy]], 6, '#2a1a10');
    const pumpY = Math.sin(t * 5) * 20; seg(g, [[x, GY - 170], [x, GY - 230 + pumpY]], 10, '#5a5a62'); seg(g, [[x - 50, GY - 230 + pumpY], [x + 50, GY - 230 + pumpY]], 12, '#5a3a22'); seg(g, [[x + 60, GY - 120], [x + 110, GY - 140]], 14, '#5a5a62');
    if (t > b) { for (let k = 0; k < 14; k++) { const ph = ((t - b) * 1.8 + k / 14) % 1; circle(g, x + 115 + ph * (c2 || 380), GY - 145 - Math.sin(ph * Math.PI) * 90 + ph * 40, 9 - ph * 4, alpha('#8ac4f0', 0.8)); } } return true; }
  if (name === 'map') { g.save(); g.translate(x, GY - 140); g.rotate(-0.08); g.fillStyle = TERRA; g.beginPath(); g.ellipse(0, 0, 150, 90, 0, 0, 7); g.fill(); g.strokeStyle = '#2a1a10'; g.lineWidth = 4;
    for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(-120, -50 + k * 32); g.lineTo(120, -40 + k * 30); g.stroke(); } const p = clamp(t - b); g.strokeStyle = '#e0302a'; g.lineWidth = 7; g.beginPath(); g.moveTo(-110, 60); g.lineTo(-110 + 200 * p, 60 - 110 * p); g.stroke(); g.restore(); return true; }
  if (name === 'ladder') { for (const dx of [-30, 30]) seg(g, [[x + dx, GY], [x + dx * 0.7, GY - 420]], 8, WOOD); for (let k = 0; k < 9; k++) seg(g, [[x - 28 + k * 0.5, GY - 30 - k * 45], [x + 28 - k * 0.5, GY - 30 - k * 45]], 6, WOOD); return true; }
  if (name === 'cistern') { rr(g, x - 120, GY - 150, 240, 150, 10); g.fillStyle = '#7a7268'; g.fill(); rr(g, x - 20, GY - 110, 40, 50, 6); g.fillStyle = GOLD; g.fill(); ring(g, x, GY - 115, 14, 5, GOLD); return true; }
  if (name === 'buckets') { for (let k = 0; k < (b || 4); k++) bucket(g, x + k * 60, GY, 1.2, true); return true; }
  if (name === 'bucketLine') { const n = b || 8; for (let k = 0; k < n; k++) { const kx = x + k * V(110, 70), sw = Math.sin(t * 6 - k * 0.8);
      drawFigure(g, { x: kx, y: GY + 20, s: 0.9, facing: 1, outfit: { top: 'tshirt', color: ['#c9a46a', '#8a6a4a', '#a0522d'][k % 3], kid: true }, pose: sw > 0 ? POSES.holdFront : POSES.reach, expr: 'determined', rim: { color: M.rim, dir: [0, -1], w: 3 } });
      bucket(g, kx + 26 + sw * 20, GY - 70, 0.8); } return true; }
  if (name === 'bread') { g.fillStyle = '#c98a3a'; g.beginPath(); g.ellipse(x, GY - 120, 50, 26, 0, 0, 7); g.fill(); for (let k = 0; k < 3; k++) seg(g, [[x - 20 + k * 20, GY - 140], [x - 10 + k * 20, GY - 104]], 3, '#8a5a2a'); return true; }
  if (name === 'blanket') { const sw = Math.sin(t * 3) * 10; poly(g, [[x - 120, GY - 200], [x + 120, GY - 200 + sw], [x + 110, GY - 40], [x - 130, GY - 50 + sw]], '#6a7aa0'); for (let k = 0; k < 6; k++) circle(g, x - 100 + k * 40, GY - 30 + ((t * 80 + k * 30) % 60), 4, '#8ac4f0'); return true; }
  if (name === 'ropes') { const top = GY - V(700, 1100); for (let k = 0; k < 3; k++) { const sag = Math.sin(t * 2 + k) * 10; g.strokeStyle = '#c9a46a'; g.lineWidth = 6; g.beginPath(); g.moveTo(x + (k - 1) * 120, top); g.quadraticCurveTo(x + (k - 1) * 160 + sag, (top + GY) / 2, x + (k - 1) * 220, GY - 120); g.stroke(); } return true; }
  if (name === 'flames') { flames(g, x, GY - (c2 || 0), b || 300, (b || 300) * 1.1, t, Math.round(a * 10)); return true; }
  if (name === 'collapse') { const p = ease.in(clamp((t - b) / 1.8)), w = V(520, 440), x0 = E.W / 2 + V(260, 40), h = V(720, 1150) - 30; if (p < 1) { g.save(); g.translate(x0, GY); g.rotate(-p * 1.45); insulaFacade(g, 0, -h, w, 0, t, { night: true }); g.restore(); }
    if (p > 0.85) for (let k = 0; k < 10; k++) { const ph = clamp((t - b - 1.6) / 1.5); circle(g, x0 - 300 + k * 90, GY - 40 - ph * 160 * (1 + k % 3), 50 + ph * 60, alpha('#6a5a54', 0.35 * (1 - ph))); } return true; }
  if (name === 'coins') { for (let k = 0; k < 3; k++) { circle(g, x + k * 30, GY - 120 - k * 6, 14, GOLD); ring(g, x + k * 30, GY - 120 - k * 6, 14, 3, '#b8863a'); } return true; }
  return false;
}

// ---------- overlays
export function dayCard(g, t, str) { const k = ease.outBack(prog(t, 0, 0.3)); if (k <= 0) return; g.save(); g.translate(V(150, E.W / 2), V(120, 260)); g.scale(k, k); g.rotate(-0.06);
  rr(g, -120, -50, 240, 100, 12); g.fillStyle = '#e8d8b8'; g.fill(); g.strokeStyle = '#7a2a1e'; g.lineWidth = 6; g.stroke(); text(g, str, 0, 4, { size: 56, color: '#7a2a1e', font: FONTS.title, weight: 700, spacing: 3 }); g.restore(); }
export function nameCard16(g, t, o) { const a = ease.out(prog(t, 0.1, 0.4)); if (a <= 0) return; const x = V(80, E.W / 2), y = V(E.H - 230, E.H * 0.2), al = V('left', 'center');
  g.save(); g.globalAlpha *= a; if (V(1, 0)) { g.fillStyle = alpha('#000', 0.45); g.fillRect(x - 30, y - 60, 620, 120); g.fillStyle = o.color || GOLD; g.fillRect(x - 30, y - 60, 8, 120); }
  const nameFit = Math.min(64, E.W * V(0.6, 0.64) / Math.max(1, measure(g, o.name, 100, FONTS.title, 700) / 100)); text(g, o.name, x, y - 10, { size: nameFit, color: o.color || GOLD, font: FONTS.title, weight: 700, align: al, spacing: 2 }); if (o.sub) text(g, o.sub, x, y + 40, { size: 28, color: '#fff1dc', font: FONTS.ui, weight: 800, align: al, spacing: 2 }); g.restore(); }
