// sets/pompeii16.js: Pompeii, autumn 79 AD (16:9 and 9:16). Sets return { GY, CX, M }.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, glow, alpha, shade, text, FONTS } from '/engine/core.js';
import { headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);
const PLASTER = '#c89a6a', RED = '#a8302a', TILE = '#a8522e', WOOD = '#5a3a24', MARBLE = '#e8e2d4', GOLD = '#e9b949', ASHSKY = ['#1a1618', '#3a3030', '#5a4a40'];

function sky(g, t, o) {
  if (o.ash) { backdrop(g, ASHSKY); }
  else if (o.night) { backdrop(g, ['#03040c', '#0a1024', '#1a1c3a']); FX.stars(g, t, { count: 160, area: [0, 0, E.W, E.H * 0.5] }); }
  else if (o.dawn) backdrop(g, ['#2a2a3a', '#6a5a5a', '#c89a7a']);
  else { backdrop(g, ['#5a92c8', '#a8c8e0', '#f0e2c8']); FX.sun(g, E.W * 0.82, E.H * 0.14, 54, '#fffbe8', '#fff0c0', 4); FX.clouds(g, { y: 100, a: 0.22 }); }
}
export function pumice(g, t, n = 120, seed = 5, a = 1) { const r = rng(seed); for (let i = 0; i < n; i++) { const sp = 0.6 + r(), x = (r() * E.W * 1.2 + t * 40 * sp) % (E.W * 1.2) - E.W * 0.1, y = (t * 320 * sp + r() * E.H * 1.2) % (E.H * 1.2) - E.H * 0.1; circle(g, x, y, 3 + r() * 5, alpha(i % 3 ? '#d8d0c0' : '#a89a8a', 0.85 * a)); } }
export function vesuvius(g, x, y, s, t, o = {}) {   // the mountain, optionally erupting (o.erupt 0..1)
  const green = o.ash ? '#3a3430' : '#5a7a3a';
  poly(g, [[x - 900 * s, y], [x - 260 * s, y - 420 * s], [x - 120 * s, y - 470 * s], [x + 60 * s, y - 440 * s], [x + 200 * s, y - 470 * s], [x + 900 * s, y]], green);
  if (!o.ash) for (let row = 0; row < 7; row++) for (let k = 0; k < 18; k++) { const px = x - 640 * s + k * 74 * s + row * 30 * s, py = y - 40 * s - row * 48 * s; if (Math.abs(px - x) > (620 - row * 70) * s) continue; seg(g, [[px, py], [px + 40 * s, py - 6 * s]], 3, alpha('#2a4a1a', 0.5)); }
  poly(g, [[x - 260 * s, y - 420 * s], [x - 120 * s, y - 470 * s], [x + 60 * s, y - 440 * s], [x + 200 * s, y - 470 * s], [x + 120 * s, y - 380 * s], [x - 180 * s, y - 370 * s]], shade(green, -0.15));
  const e = o.erupt || 0; if (e > 0) { const top = y - 460 * s, h = 330 * s * e, cw = 100 * s;
    g.fillStyle = linGrad(g, x, top - h, x, top, ['#8a8078', '#5a5048']); poly(g, [[x - cw * 0.5, top], [x + cw * 0.5, top], [x + cw, top - h * 0.8], [x - cw, top - h * 0.8]], '#6a6058');
    for (let k = 0; k < 14; k++) { const a = (k / 13) * Math.PI, rr2 = 260 * s * e; circle(g, x + Math.cos(a) * rr2 * 1.6 * (0.6 + 0.4 * Math.sin(t + k)), top - h * 0.82 - Math.sin(a) * rr2 * 0.55, (90 + (k % 3) * 30) * s * e, k % 2 ? '#7a7068' : '#8a8078'); }
    for (let k = 0; k < 6; k++) { const ph = (t * 0.3 + k / 6) % 1; circle(g, x + (k - 2.5) * 40 * s, top - ph * h * 0.8, (50 + ph * 40) * s, alpha('#9a9088', 0.5)); }
    glow(g, x, top, 300 * s, '#ff7a2a', 0.5 * e); if (o.flow) { const f = Math.min(o.flow, 1.3); for (const side of [-1, 1]) for (let k = 0; k < 16; k++) { const u = k / 15 * f, px = x + side * (60 + u * 640) * s, py = top + 10 * s + u * 470 * s, rr3 = (40 + u * 120) * s * (0.85 + 0.15 * Math.sin(t * 3 + k)); if (u > 1.25) continue; circle(g, px, py - rr3 * 0.4, rr3, k % 2 ? '#8a7a6e' : '#a8988a'); circle(g, px + side * rr3 * 0.5, py - rr3 * 0.9, rr3 * 0.7, '#b8a898'); }
      glow(g, x, y - 120 * s, 600 * s, '#ff9a5a', 0.3); } }
}
function townRow(g, y, o, seed = 3) { const r = rng(seed), n = o.night || o.ash;
  for (let k = 0; k < 22; k++) { const x = -E.W * 0.2 + k * E.W * 0.07 + r() * 40, h = 60 + r() * 60, w = 90 + r() * 50; g.fillStyle = n ? '#3a3034' : shade(PLASTER, -r() * 0.2); g.fillRect(x, y - h, w, h);
    poly(g, [[x - 6, y - h], [x + w + 6, y - h], [x + w / 2, y - h - 22]], n ? '#3a2420' : TILE); g.fillStyle = n ? (r() < 0.25 ? '#ffcf7a' : '#140e10') : '#3a2418'; g.fillRect(x + w * 0.3, y - h * 0.6, 12, 16); }
  for (let k = 0; k < 4; k++) { const cx = E.W * (0.2 + k * 0.2); g.fillStyle = n ? '#4a4044' : MARBLE; for (let c = 0; c < 4; c++) g.fillRect(cx + c * 22, y - 150, 10, 120); poly(g, [[cx - 10, y - 150], [cx + 86, y - 150], [cx + 38, y - 190]], n ? '#4a4044' : MARBLE); }
}
export function vista(g, t, cam, o = {}) {
  const M = mood(o.ash ? 'night' : o.night ? 'night' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, t, o));
  layer(g, cam, 0.25, (g) => vesuvius(g, CX + V(160, 60), GY - V(120, 320), V(0.72, 0.6), t, o));
  layer(g, cam, 0.55, (g) => townRow(g, GY - V(60, 90), o));
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY - 40, 0, GY + 400, [o.ash ? '#5a5048' : '#a88a64', '#1a140e']); g.fillRect(-E.W, GY - 40, E.W * 3, E.H * 2); if (o.pumice) { g.fillStyle = alpha('#d8d0c0', 0.5 * o.pumice); g.fillRect(-E.W, GY - 40, E.W * 3, 30 * o.pumice); } });
  if (o.pumice) pumice(g, t, 140 * o.pumice); if (o.ash) FX.fog(g, GY - 300, 400, '#8a8078', 0.12);
  return { GY, CX, M: o.ash ? { ...M, rim: '#ffb070' } : M };
}
export function bakery(g, t, cam, o = {}) {
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2, sh = o.shake ? Math.sin(t * 60) * 4 * o.shake : 0;
  layer(g, cam, 0.45, (g) => { g.save(); g.translate(sh, 0); g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#6a3a2a', '#a8624a']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    g.fillStyle = alpha(RED, 0.5); g.fillRect(-E.W, GY - 360, E.W * 3, 200); g.fillStyle = alpha('#2a1a14', 0.6); g.fillRect(-E.W, GY - 166, E.W * 3, 8);
    const ox = CX + V(460, 220); g.fillStyle = '#8a4a34'; g.beginPath(); g.arc(ox, GY - 120, 260, Math.PI, 0); g.fill(); g.fillRect(ox - 260, GY - 120, 520, 120); for (let k = 0; k < 9; k++) { g.strokeStyle = alpha('#3a1a10', 0.35); g.lineWidth = 2; g.beginPath(); g.arc(ox, GY - 120, 260 - k * 4, Math.PI, 0); g.stroke(); }
    g.fillStyle = '#140804'; g.beginPath(); g.arc(ox, GY - 100, 110, Math.PI, 0); g.fill(); g.fillRect(ox - 110, GY - 100, 220, 60); const fl = 0.8 + 0.2 * Math.sin(t * 9); poly(g, [[ox - 80, GY - 40], [ox - 30, GY - 130 * fl], [ox, GY - 70], [ox + 40, GY - 140 * fl], [ox + 80, GY - 40]], '#ff8a30'); glow(g, ox, GY - 90, 300, '#ff8a30', 0.5);
    g.restore(); });
  layer(g, cam, 0.8, (g) => { g.save(); g.translate(sh, 0); g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#7a6650', '#1a140e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    const mx = CX - V(560, 330); for (const dx of [0, 230]) { poly(g, [[mx + dx - 60, GY], [mx + dx + 60, GY], [mx + dx + 20, GY - 120], [mx + dx + 70, GY - 240], [mx + dx - 70, GY - 240], [mx + dx - 20, GY - 120]], '#4a4448'); seg(g, [[mx + dx - 70, GY - 200], [mx + dx - 120, GY - 210]], 10, WOOD); }
    rr(g, CX - V(180, 120), GY - 200, V(360, 240), 30, 4); g.fillStyle = '#c8b090'; g.fill(); g.fillStyle = '#8a6a4a'; g.fillRect(CX - V(170, 110), GY - 170, V(340, 220), 170);
    if (o.flour) { g.fillStyle = '#f0ece0'; g.beginPath(); g.ellipse(CX - V(60, 30), GY + 16, 300, 50, 0, Math.PI, 0); g.fill(); for (let k = 0; k < 20; k++) circle(g, CX - V(300, 200) + (k * 37) % 520, GY - (k * 13) % 40, 4, alpha('#fff', 0.6)); }
    for (let k = 0; k < (o.loaves ?? 4); k++) loaf(g, CX - V(140, 90) + k * V(70, 50), GY - 214, 0.8);
    g.restore(); });
  FX.dust(g, t, { count: 30, a: 0.35 }); return { GY, CX, M };
}
export function loaf(g, x, y, s = 1) { g.fillStyle = '#a8642a'; g.beginPath(); g.ellipse(x, y, 34 * s, 16 * s, 0, Math.PI, 0); g.fill(); for (let k = 0; k < 4; k++) { const a = Math.PI + (k + 0.5) * Math.PI / 4; seg(g, [[x, y - 2 * s], [x + Math.cos(a) * 30 * s, y + Math.sin(a) * 14 * s]], 2 * s, '#6a3a14'); } }
export function slope(g, t, cam, o = {}) {
  const M = mood('golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { sky(g, t, {}); });
  layer(g, cam, 0.3, (g) => { g.fillStyle = '#4a7aa8'; g.fillRect(-E.W, GY - V(260, 420), E.W * 3, 200); townRow(g, GY - V(220, 380), {}, 7); });
  layer(g, cam, 0.6, (g) => { poly(g, [[-E.W, GY - 120], [CX - 200, GY - 220], [CX + 300, GY - 360], [E.W * 2, GY - 520], [E.W * 2, E.H * 2], [-E.W, E.H * 2]], '#6a7a3a');
    for (let k = 0; k < 6; k++) { const vx = CX + V(200, 60) + k * 110, vy = GY - 280 - k * 30; for (let j = 0; j < 3; j++) { const ph = (t * 0.4 + j / 3 + k * 0.17) % 1; circle(g, vx + Math.sin(ph * 6 + k) * 10, vy - ph * 160, 14 + ph * 26, alpha('#e8e0a0', 0.35 * (1 - ph))); } }
    if (o.spring) { for (let k = 0; k < 7; k++) { g.fillStyle = shade('#8a8278', -(k % 3) * 0.1); g.beginPath(); g.ellipse(CX - V(320, 200) + k * 40, GY - 130 - (k % 2) * 10, 30, 18, 0, 0, 7); g.fill(); } g.fillStyle = '#6a5a40'; g.beginPath(); g.ellipse(CX - V(200, 120), GY - 100, 120, 20, 0, 0, 7); g.fill(); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#7a7a3a', '#1a1a0e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); for (let k = 0; k < 14; k++) { const vx = -E.W * 0.1 + k * 140; seg(g, [[vx, GY + 30], [vx, GY - 60]], 5, WOOD); circle(g, vx - 16, GY - 50, 14, '#5a2a5a'); circle(g, vx + 12, GY - 44, 12, '#6a3a6a'); } });
  FX.fog(g, GY - 260, 260, '#e8e0a0', 0.07); return { GY, CX, M };
}
export function forum(g, t, cam, o = {}) {
  const M = mood(o.ash ? 'night' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { sky(g, t, o); if (!o.ash) vesuvius(g, CX + V(200, 80), GY - V(300, 500), V(0.7, 0.5), t, {}); });
  layer(g, cam, 0.5, (g) => { const top = GY - V(560, 700); g.fillStyle = o.ash ? '#4a4044' : MARBLE; for (let k = 0; k < 8; k++) { const cx = CX - V(560, 330) + k * V(160, 95); g.fillRect(cx, top, V(34, 24), GY - top); g.fillRect(cx - 8, top - 10, V(50, 40), 16); }
    g.fillRect(-E.W, top - 40, E.W * 3, 34);
    const wx = CX - V(760, 420); g.fillStyle = o.ash ? '#5a4a40' : PLASTER; g.fillRect(wx - 260, GY - 380, 360, 380); if (o.graffiti !== false) { text(g, 'VOTE', wx - 80, GY - 300, { size: 40, color: RED, font: FONTS.ui, weight: 900, spacing: 4 }); text(g, 'M · LIVIVS', wx - 80, GY - 250, { size: 30, color: RED, font: FONTS.ui, weight: 900, spacing: 2 }); text(g, 'AED · O · V · F', wx - 80, GY - 210, { size: 22, color: RED, font: FONTS.ui, weight: 900, spacing: 2 }); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [o.ash ? '#5a5048' : '#c8b898', '#2a241a']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); for (let k = 0; k < 20; k++) { g.fillStyle = alpha('#000', 0.08); g.fillRect(-E.W + k * 160, GY, 2, 300); }
    if (o.podium) { rr(g, CX + V(220, 120) - 110, GY - 120, 220, 120, 6); g.fillStyle = o.ash ? '#5a5048' : MARBLE; g.fill(); } });
  if (o.pumice) pumice(g, t, 120 * o.pumice); return { GY, CX, M };
}
export function cart(g, x, y, s, t, o = {}) {
  g.save(); g.translate(x, y); g.scale(s * (o.f || 1), s);
  if (o.mule !== false) { const b = Math.sin(t * 4) * 3; g.fillStyle = '#6a5a4a'; g.beginPath(); g.ellipse(250, -90, 70, 34, 0, 0, 7); g.fill(); for (const lx of [205, 225, 280, 300]) seg(g, [[lx, -64], [lx + (lx % 2 ? b : -b), 0]], 9, '#5a4a3a');
    g.beginPath(); g.ellipse(330, -128 + b, 30, 20, -0.5, 0, 7); g.fill(); seg(g, [[322, -146 + b], [314, -184 + b]], 7, '#5a4a3a'); seg(g, [[336, -146 + b], [340, -186 + b]], 7, '#5a4a3a'); seg(g, [[180, -100], [100, -80]], 5, WOOD); }
  rr(g, -150, -150, 260, 90, 8); g.fillStyle = WOOD; g.fill(); for (const wx of [-100, 60]) { ring(g, wx, -40, 40, 8, '#3a2414'); seg(g, [[wx - 38, -40], [wx + 38, -40]], 4, '#3a2414'); seg(g, [[wx, -78], [wx, -2]], 4, '#3a2414'); }
  if (o.load === 'gold') { for (let k = 0; k < 4; k++) amphora(g, -120 + k * 56, -150, 0.8, k % 2 ? '#c8803a' : '#a8642a'); for (let k = 0; k < 9; k++) circle(g, -110 + k * 24, -158, 10, GOLD); glow(g, -20, -170, 160, GOLD, 0.4); }
  if (o.load === 'people') { for (let k = 0; k < (o.n || 4); k++) { const px = -120 + k * 64; circle(g, px, -196, 18, S().ink); seg(g, [[px, -180], [px, -150]], 14, S().ink); if (o.pillows) { rr(g, px - 22, -230, 44, 18, 8); g.fillStyle = '#efe6d2'; g.fill(); } } }
  g.restore();
}
export function amphora(g, x, y, s = 1, col = '#a8642a') { g.fillStyle = col; g.beginPath(); g.ellipse(x, y - 50 * s, 22 * s, 40 * s, 0, 0, 7); g.fill(); g.fillRect(x - 7 * s, y - 104 * s, 14 * s, 20 * s); seg(g, [[x - 7 * s, y - 96 * s], [x - 20 * s, y - 80 * s]], 4 * s, col); seg(g, [[x + 7 * s, y - 96 * s], [x + 20 * s, y - 80 * s]], 4 * s, col); poly(g, [[x - 10 * s, y - 14 * s], [x + 10 * s, y - 14 * s], [x, y + 6 * s]], col); }
export function villa(g, t, cam, o = {}) {
  const M = mood(o.ash ? 'night' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, t, o));
  layer(g, cam, 0.45, (g) => { const top = GY - V(620, 760); g.fillStyle = o.ash ? '#4a3a3a' : RED; g.fillRect(-E.W, top + 60, E.W * 3, GY - top - 60); g.fillStyle = o.ash ? '#2a2020' : '#1a1210'; g.fillRect(-E.W, GY - 120, E.W * 3, 120);
    for (let k = 0; k < 6; k++) { const px = CX - V(600, 340) + k * V(240, 140); g.fillStyle = alpha('#e9b949', o.ash ? 0.2 : 0.5); g.fillRect(px, top + 140, V(140, 80), 200); g.strokeStyle = alpha('#2a1a14', 0.5); g.lineWidth = 3; g.strokeRect(px, top + 140, V(140, 80), 200); }
    poly(g, [[-E.W, top + 60], [E.W * 2, top + 60], [E.W * 2, top], [-E.W, top]], o.ash ? '#3a2420' : TILE);
    for (let k = 0; k < 6; k++) { const cx = CX - V(700, 400) + k * V(280, 160); g.fillStyle = o.ash ? '#6a6058' : MARBLE; g.fillRect(cx, top + 60, V(40, 26), GY - top - 60); } });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [o.ash ? '#4a4038' : '#d8c8a8', '#1a140e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    if (o.pool !== false && !o.carts) { g.fillStyle = '#4a8ab8'; g.beginPath(); g.ellipse(CX, GY + 50, V(260, 160), 30, 0, 0, 7); g.fill(); }
    if (o.carts) for (let k = 0; k < (o.carts || 2); k++) cart(g, CX - V(560, 330) + k * V(520, 300), GY + 20, V(1.0, 0.65), t, { load: o.load || 'gold', mule: true, pillows: o.pillows });
    if (o.ash) { g.fillStyle = alpha('#d8d0c0', 0.6); g.fillRect(-E.W, GY - 4, E.W * 3, 24); } });
  if (o.pumice) pumice(g, t, 120 * o.pumice); return { GY, CX, M: o.ash ? { ...M, rim: '#ffb070' } : M };
}
export function road(g, t, cam, o = {}) {
  const M = mood(o.dawn ? 'dusk' : 'night'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, t, o.dawn ? { dawn: true } : { ash: true }));
  layer(g, cam, 0.2, (g) => vesuvius(g, CX - V(300, 120), GY - V(240, 400), V(0.6, 0.42), t, { ash: true, erupt: o.dawn ? 0.7 : 1, flow: o.flow }));
  layer(g, cam, 0.5, (g) => { FX.hills(g, { y: GY - V(120, 200), amp: 40, color: o.dawn ? '#5a5050' : '#2a2424', seed: 6 }); });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, [o.dawn ? '#8a8078' : '#4a4038', '#140e0a']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); for (let k = 0; k < 30; k++) { g.fillStyle = alpha('#000', 0.12); g.fillRect(-E.W + k * 130, GY + 30 + (k % 3) * 24, 90, 8); }
    g.fillStyle = alpha('#d8d0c0', o.dawn ? 0.7 : 0.5); g.fillRect(-E.W, GY - 4, E.W * 3, 20);
    if (o.carts) { const off = o.move ? (t * 40) % 600 : 0; for (let k = 0; k < (o.carts || 2); k++) cart(g, CX - V(700, 400) + k * V(620, 360) + off * 0.3, GY + 20, V(0.9, 0.6), t, { load: 'people', n: 4, pillows: true }); } });
  if (!o.dawn) { pumice(g, t, 160); FX.fog(g, GY - 300, 400, '#6a6058', 0.15); } return { GY, CX, M: { ...M, rim: o.dawn ? '#ffc890' : '#ffb070' } };
}
export function pompeiiExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c2 = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'winebowl') { const y = GY - (b || 220); g.fillStyle = '#c8a070'; g.beginPath(); g.ellipse(x, y + 10, 130, 34, 0, 0, Math.PI); g.fill(); g.fillStyle = '#6a1a2a'; g.beginPath(); g.ellipse(x, y, 120, 26, 0, 0, 7); g.fill();
    const k = c2 || 1; for (let i = 0; i < 3; i++) { const ph = (t * 0.8 * k + i / 3) % 1; g.strokeStyle = alpha('#ffb0c0', 0.7 * (1 - ph)); g.lineWidth = 3; g.beginPath(); g.ellipse(x, y, 110 * ph, 24 * ph, 0, 0, 7); g.stroke(); } return true; }
  if (name === 'tally') { const n = b || 3; for (let i = 0; i < n; i++) seg(g, [[x + i * 22 - (i % 5 === 4 ? 100 : 0), GY - 360 + (i % 5 === 4 ? 30 : 0)], [x + i * 22 + (i % 5 === 4 ? 10 : 0), GY - 300 - (i % 5 === 4 ? 30 : 0)]], 6, '#efe6d2'); return true; }
  if (name === 'gold') { for (let k = 0; k < 3; k++) amphora(g, x + k * 70, GY, 1.2, k % 2 ? '#c8803a' : '#a8642a'); for (let k = 0; k < 14; k++) circle(g, x - 60 + (k * 23) % 260, GY - 8 - Math.floor(k / 7) * 14, 12, GOLD); glow(g, x + 60, GY - 60, 200, GOLD, 0.35); return true; }
  if (name === 'throwgold') { const ph = (t * 0.9) % 1; circle(g, x + ph * 260, GY - 260 + ph * ph * 260 - Math.sin(ph * Math.PI) * 80, 14, GOLD); amphora(g, x + 120 + ph * 150, GY - 60 + ph * 50, 0.9, '#a8642a'); return true; }
  if (name === 'cart') { cart(g, x, GY + 20, b || 1, t, { load: c2 === 1 ? 'people' : 'gold', n: 4, pillows: c2 === 1 }); return true; }
  if (name === 'pumice') { pumice(g, t, b || 120); return true; }
  if (name === 'loaves') { for (let k = 0; k < (b || 4); k++) loaf(g, x + k * 80, GY - 200, 1); return true; }
  if (name === 'stones') { const r = rng(4); for (let k = 0; k < 16; k++) { const sx = x + (r() - 0.5) * 300, sy = GY - 300 + (r() - 0.5) * 200; g.fillStyle = '#d8d0c0'; g.beginPath(); g.ellipse(sx, sy, 22 + r() * 16, 16 + r() * 10, r() * 3, 0, 7); g.fill(); for (let j = 0; j < 4; j++) circle(g, sx + (r() - 0.5) * 20, sy + (r() - 0.5) * 12, 3, '#a89a8a'); } return true; }
  if (name === 'waves') { for (let k = 0; k < 8; k++) { const ph = (t * 0.6 + k / 8) % 1, wx = -E.W * 0.1 + k * E.W * 0.15; g.fillStyle = alpha('#e8f0ff', 0.6 * (1 - ph)); g.beginPath(); g.ellipse(wx + ph * 200, GY - 140 + ph * 60, 120, 18, 0, Math.PI, 0); g.fill(); } return true; }
  return false;
}
export function accessoryPo(g, kind, o) { const [hx, hy, r] = headPos(o);
  if (kind === 'pillow') { rr(g, hx - r * 1.3, hy - r * 1.75, r * 2.6, r * 0.9, r * 0.35); g.fillStyle = '#efe6d2'; g.fill(); seg(g, [[hx - r * 1.1, hy - r * 1.3], [hx - r, hy - r * 0.2]], r * 0.1, '#a89a7a'); seg(g, [[hx + r * 1.1, hy - r * 1.3], [hx + r, hy - r * 0.2]], r * 0.1, '#a89a7a'); }
  if (kind === 'cloth') { rr(g, hx - r * 0.5, hy + r * 0.05, r * 1.35, r * 0.6, r * 0.2); g.fillStyle = '#d8ccb0'; g.fill(); }
  if (kind === 'stola') { g.fillStyle = '#2a6a8a'; g.beginPath(); g.arc(hx, hy - r * 0.1, r * 1.1, Math.PI * 0.95, Math.PI * 2.05); g.fill(); }
  if (kind === 'flour') { for (let k = 0; k < 6; k++) circle(g, hx - r * 0.6 + k * r * 0.25, hy - r * 0.3 + (k % 2) * r * 0.5, r * 0.12, alpha('#fff', 0.8)); }
}
