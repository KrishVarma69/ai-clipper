// sets/hist16.js: extra sets for the history parables (Moscow 1812, winter road, war camp). Sets return { GY, CX, M }.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, glow, alpha, shade, text, FONTS } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';
import { flames, smoke, embers } from './rome16.js';
export const GROUND = () => E.H * V(0.8, 0.68);
function snowfall(g, t, n = 120, sp = 1) { const r = rng(4); for (let i = 0; i < n; i++) { const x = (r() * E.W * 1.3 + Math.sin(t + i) * 30 + t * 40 * sp) % (E.W * 1.2) - E.W * 0.1, y = (r() * E.H + t * (80 + r() * 60) * sp) % E.H; circle(g, x, y, 2 + r() * 3, alpha('#ffffff', 0.7)); } }
function sky(g, o) { backdrop(g, o.fire ? ['#1a0a0a', '#5a1a10', '#c8501a'] : o.night ? ['#0a0e1e', '#1a2240', '#2a3050'] : o.snow ? ['#8a94a4', '#b8c0cc', '#dde2e8'] : ['#6a8ab8', '#b8c8dc', '#f0e2c8']); }
function dome(g, x, y, s, c) { g.fillStyle = shade(c, -0.1); g.fillRect(x - 40 * s, y - 120 * s, 80 * s, 120 * s); g.fillStyle = c; g.beginPath(); g.moveTo(x - 52 * s, y - 120 * s); g.quadraticCurveTo(x - 60 * s, y - 200 * s, x, y - 250 * s); g.quadraticCurveTo(x + 60 * s, y - 200 * s, x + 52 * s, y - 120 * s); g.closePath(); g.fill(); seg(g, [[x, y - 250 * s], [x, y - 290 * s]], 4 * s, '#d8b050'); seg(g, [[x - 14 * s, y - 276 * s], [x + 14 * s, y - 276 * s]], 4 * s, '#d8b050'); }
export function moscow(g, t, cam, o = {}) {
  const M = mood(o.fire || o.night ? 'night' : 'day'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { sky(g, o); if (o.fire) glow(g, CX, GY - 300, E.W, '#ff6a1a', 0.35); });
  layer(g, cam, 0.35, (g) => { g.fillStyle = o.fire ? '#2a1410' : '#6a6a7a'; g.fillRect(-E.W, GY - V(160, 300), E.W * 3, 400);
    const cols = ['#c8a030', '#3a7a5a', '#c84a3a', '#3a5a9a', '#c8a030'];
    for (let k = 0; k < 7; k++) { const x = CX - V(800, 470) + k * V(270, 160), y = GY - V(160, 300); dome(g, x, y, V(1, 0.85) * (0.8 + (k % 3) * 0.2), o.fire ? shade(cols[k % 5], -0.5) : cols[k % 5]); }
    g.fillStyle = o.fire ? '#3a1a12' : '#c8b898'; g.fillRect(-E.W, GY - V(160, 300), E.W * 3, 30);
    if (o.fire) for (let k = 0; k < 6; k++) { const x = CX - V(700, 420) + k * V(280, 170); flames(g, x, GY - V(140, 280), 180, 220 + (k % 2) * 80, t, k + 1); smoke(g, x, GY - V(300, 460), t + k, 1.2, 0.5, 0.4); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, o.snow ? ['#e8eef4', '#a8b4c4'] : o.fire ? ['#3a2420', '#120a08'] : ['#8a8270', '#3a3428']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); });
  if (o.fire) embers(g, t, 50); if (o.snow) snowfall(g, t, 140);
  return { GY, CX, M: o.fire ? { ...M, rim: '#ff9a4a' } : M };
}
export function winter(g, t, cam, o = {}) {   // the retreat: flat white road, dead trees, blizzard
  const M = mood('night'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => sky(g, { snow: true, night: o.night }));
  layer(g, cam, 0.35, (g) => { for (let k = 0; k < 9; k++) { const x = k * E.W * 0.16 - E.W * 0.1, h = 200 + (k % 3) * 80; seg(g, [[x, GY - V(200, 340)], [x, GY - V(200, 340) - h]], 8, '#3a3a44'); seg(g, [[x, GY - V(200, 340) - h * 0.6], [x + 50, GY - V(200, 340) - h * 0.85]], 5, '#3a3a44'); seg(g, [[x, GY - V(200, 340) - h * 0.4], [x - 40, GY - V(200, 340) - h * 0.7]], 5, '#3a3a44'); }
    g.fillStyle = o.night ? '#7a86a0' : '#e4e8ee'; g.fillRect(-E.W, GY - V(200, 340), E.W * 3, 400); });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, o.night ? ['#9aa6c0', '#4a5470'] : ['#f2f5f8', '#b8c2d0']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); if (o.cannon) { const x = CX + V(400, 250); circle(g, x - 40, GY - 30, 34, '#3a2a1a'); circle(g, x + 60, GY - 30, 34, '#3a2a1a'); seg(g, [[x - 80, GY - 50], [x + 180, GY - 110]], 30, '#2a2a30'); g.fillStyle = '#f4f8fc'; g.fillRect(x - 100, GY - 140, 300, 24); } });
  snowfall(g, t, o.blizzard ? 320 : 120, o.blizzard ? 3 : 1); if (o.blizzard) FX.fog(g, GY - 200, 500, '#ffffff', 0.25);
  return { GY, CX, M: { ...M, rim: '#cfe0ff' } };
}
export function warcamp(g, t, cam, o = {}) {   // command tent interior with map table
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => { g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#4a3a24', '#8a6a40']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3); for (let k = -6; k < 14; k++) seg(g, [[k * 160, -E.H], [k * 160 + 80, GY]], 3, alpha('#2a1a0a', 0.3));
    seg(g, [[CX + V(300, 200), GY - 800], [CX + V(300, 200), GY - 700]], 3, '#2a2a2a'); circle(g, CX + V(300, 200), GY - 690, 16, '#ffd890'); glow(g, CX + V(300, 200), GY - 690, 300, '#ffd890', 0.4); });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#5a4228', '#1a1008']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    if (o.table !== false) { const x = CX + V(320, 180); rr(g, x - 160, GY - 150, 320, 20, 6); g.fillStyle = '#5a3a20'; g.fill(); seg(g, [[x - 140, GY - 130], [x - 140, GY]], 10, '#4a2a18'); seg(g, [[x + 140, GY - 130], [x + 140, GY]], 10, '#4a2a18'); g.fillStyle = '#e8d8b0'; g.fillRect(x - 130, GY - 160, 260, 12); } });
  return { GY, CX, M };
}
function flyer(g, x, y, s) {   // 1903-style biplane silhouette: two long wings, struts, front elevator, twin props
  const c = '#e8dcc0', d = '#5a4a36';
  g.fillStyle = c; g.fillRect(x - 220 * s, y - 60 * s, 440 * s, 12 * s); g.fillRect(x - 220 * s, y, 440 * s, 12 * s);
  for (let k = -4; k <= 4; k++) seg(g, [[x + k * 52 * s, y - 50 * s], [x + k * 52 * s, y]], 3 * s, d);
  seg(g, [[x - 60 * s, y - 20 * s], [x - 230 * s, y - 24 * s]], 3 * s, d); g.fillRect(x - 300 * s, y - 34 * s, 90 * s, 9 * s);
  seg(g, [[x + 60 * s, y - 20 * s], [x + 200 * s, y - 24 * s]], 3 * s, d); g.fillRect(x + 196 * s, y - 60 * s, 8 * s, 70 * s);
  circle(g, x, y - 18 * s, 10 * s, '#2a2a2a');
}
export function dunes(g, t, cam, o = {}) {   // Kitty Hawk: windy sand dunes, sea, wooden camp shed; o.flyer: 'ground' | 'fly'
  const M = mood('day'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { backdrop(g, ['#7a9ac0', '#b8cadc', '#ece2cc']); for (let k = 0; k < 4; k++) { const x = ((k * 520 + t * 30) % (E.W + 600)) - 300; g.fillStyle = alpha('#ffffff', 0.5); g.beginPath(); g.ellipse(x, 220 + k * 90, 180, 34, 0, 0, 7); g.fill(); } });
  layer(g, cam, 0.3, (g) => { g.fillStyle = '#4a7a9a'; g.fillRect(-E.W, GY - V(230, 360), E.W * 3, 60);
    g.fillStyle = '#d8c49a'; g.beginPath(); g.moveTo(-E.W, GY - V(170, 300)); for (let k = -10; k <= 30; k++) g.lineTo(k * 120, GY - V(170, 300) - 40 - 40 * Math.sin(k * 0.9)); g.lineTo(E.W * 2, GY); g.lineTo(-E.W, GY); g.fill();
    if (o.shed !== false) { const x = CX + V(520, 300), y = GY - V(150, 270); g.fillStyle = '#7a5a3a'; g.fillRect(x - 110, y - 120, 220, 120); poly(g, [[x - 130, y - 116], [x, y - 180], [x + 130, y - 116]], '#5a4028'); g.fillStyle = '#3a2a18'; g.fillRect(x - 30, y - 70, 60, 70); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#e2d0a4', '#a8946a']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    const r = rng(7); for (let k = 0; k < 30; k++) seg(g, [[r() * E.W, GY + 10 + r() * 200], [r() * E.W + 20, GY + 4 + r() * 200]], 2, alpha('#8a7650', 0.5));
    if (o.flyer === 'ground') flyer(g, CX + V(260, 120), GY - 50, V(1.6, 1.7));
    if (o.flyer === 'fly') { const p = ease.out(prog(t, 0.0, 1.6)); flyer(g, lerp(CX - V(500, 380), CX + V(300, 200), p), GY - 180 - p * V(300, 330), V(1.6, 1.7)); }
    for (let k = 0; k < 14; k++) { const yy = 300 + k * 60, xx = ((k * 333 + t * 500) % (E.W + 200)) - 100; seg(g, [[xx, yy], [xx + 60, yy]], 2, alpha('#ffffff', 0.35)); } });
  return { GY, CX, M };
}
