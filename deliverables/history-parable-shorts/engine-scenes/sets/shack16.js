// sets/shack16.js: Shackleton's Endurance expedition, 1914-1916 (16:9 and 9:16). Sets return { GY, CX, M }.
import { E, V, S, mood, layer, backdrop, ease, prog, clamp, lerp, rng, rr, seg, circle, ring, poly, linGrad, glow, alpha, shade, text, FONTS } from '/engine/core.js';
import { headPos } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);
const HULLW = '#2a1e18', WOOD = '#6a4a2e', ICE = '#e8f0f8', ICE_S = '#b8c8dc', SNOW = '#f4f8fc', ROCK = '#2a2a30';

function polarSky(g, t, o) {
  if (o.night) { backdrop(g, ['#02040c', '#0a1430', '#1a2a4a']); FX.stars(g, t, { count: 220, area: [0, 0, E.W, E.H * 0.6] });
    for (let k = 0; k < 3; k++) { g.fillStyle = alpha(['#5af0a0', '#4ad0c0', '#8a6af0'][k], 0.08); g.beginPath(); g.moveTo(0, E.H * (0.12 + k * 0.05)); for (let x = 0; x <= E.W; x += 40) g.lineTo(x, E.H * (0.12 + k * 0.05) + Math.sin(x * 0.004 + t * 0.3 + k) * 60); g.lineTo(E.W, E.H * (0.3 + k * 0.05)); g.lineTo(0, E.H * (0.3 + k * 0.05)); g.fill(); } }
  else if (o.storm) backdrop(g, ['#2a3040', '#4a5464', '#6a7484']);
  else if (o.dusk) backdrop(g, ['#2a2a4a', '#8a6a8a', '#e8b098']);
  else { backdrop(g, ['#7aa8d0', '#c0d8ec', '#eef4f8']); FX.sun(g, E.W * 0.8, E.H * 0.22, 46, '#fffbe8', '#fff0c0', 3); }
}
export function endurance(g, x, y, s, t, o = {}) {   // three-masted barquentine, bow right. o.crush 0..1 bends masts and tilts
  const c = o.crush || 0; g.save(); g.translate(x, y); g.rotate(-c * 0.12); g.scale(s, s);
  poly(g, [[-340, -60], [300, -60], [380, -110], [330, 30], [-300, 30], [-360, -40]], HULLW); g.fillStyle = '#e8e2d4'; g.fillRect(-330, -70, 640, 10);
  text(g, 'ENDURANCE', 230, -20, { size: 22, color: '#e9b949', font: FONTS.ui, weight: 900, spacing: 2 });
  const masts = [[-200, 560], [20, 600], [220, 520]]; masts.forEach(([mx, mh], i) => { g.save(); g.translate(mx, -60); g.rotate((i - 1) * c * 0.35); seg(g, [[0, 0], [0, -mh]], 10, WOOD);
    for (let k = 0; k < (i === 2 ? 2 : 4); k++) seg(g, [[-120 + k * 14, -mh * 0.35 - k * 100], [120 - k * 14, -mh * 0.35 - k * 100]], 6, WOOD);
    if (!o.furled && i < 2) for (let k = 0; k < 3; k++) poly(g, [[-110 + k * 14, -mh * 0.35 - k * 100], [110 - k * 14, -mh * 0.35 - k * 100], [100 - k * 14, -mh * 0.35 - k * 100 + 80], [-100 + k * 14, -mh * 0.35 - k * 100 + 80]], alpha('#efe6d2', 0.9)); g.restore(); });
  seg(g, [[-200, -620], [-360, -60]], 2, alpha('#3a2a1a', 0.6)); seg(g, [[220, -580], [380, -110]], 2, alpha('#3a2a1a', 0.6)); seg(g, [[-200, -620], [20, -660], [220, -580]], 2, alpha('#3a2a1a', 0.6));
  if (o.snow !== false) { g.fillStyle = SNOW; g.fillRect(-330, -76, 640, 8); }
  g.restore();
}
function iceSheet(g, t, y, o = {}) { g.fillStyle = linGrad(g, 0, y, 0, E.H * 1.6, o.night ? ['#5a6a8a', '#1a2030'] : [ICE, '#a8b8cc']); g.fillRect(-E.W, y, E.W * 3, E.H * 2);
  const r = rng(o.seed || 3); for (let k = 0; k < 24; k++) { const x = -E.W * 0.2 + r() * E.W * 1.4, yy = y + 10 + r() * (E.H - y), w = 80 + r() * 200; seg(g, [[x, yy], [x + w * 0.4, yy + 6], [x + w, yy - 4]], 2, alpha(o.night ? '#0a1020' : '#7a8aa8', 0.35)); }
  if (o.ridges) for (let k = 0; k < 7; k++) { const x = -E.W * 0.1 + k * E.W * 0.18 + r() * 60; poly(g, [[x - 90, y + 30], [x - 30, y - 30 - r() * 40], [x + 20, y - 10], [x + 70, y - 50 - r() * 30], [x + 120, y + 30]], o.night ? '#7a8aa8' : ICE_S); }
  if (o.leads) { g.fillStyle = o.night ? '#050a14' : '#1a2a3a'; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(-E.W, y + 80 + k * 140); for (let x = -E.W; x <= E.W * 2; x += 120) g.lineTo(x, y + 80 + k * 140 + Math.sin(x * 0.01 + k) * 20); for (let x = E.W * 2; x >= -E.W; x -= 120) g.lineTo(x, y + 100 + k * 140 + Math.sin(x * 0.01 + k) * 20); g.fill(); } } }
export function dogloo(g, x, y, s = 1) { g.fillStyle = SNOW; g.beginPath(); g.arc(x, y, 70 * s, Math.PI, 0); g.fill(); for (let k = 1; k < 4; k++) { g.strokeStyle = alpha('#8a9ab8', 0.5); g.lineWidth = 2; g.beginPath(); g.arc(x, y, 70 * s, Math.PI + k * 0.2, -k * 0.2); g.stroke(); seg(g, [[x - 70 * s + k * 35 * s, y], [x - 70 * s + k * 35 * s, y - 50 * s]], 2, alpha('#8a9ab8', 0.4)); }
  g.fillStyle = '#1a2030'; g.beginPath(); g.arc(x + 20 * s, y, 22 * s, Math.PI, 0); g.fill(); }
export function tent(g, x, y, s = 1, night) { poly(g, [[x - 80 * s, y], [x, y - 110 * s], [x + 80 * s, y]], night ? '#8a7a5a' : '#c8b088'); poly(g, [[x, y - 110 * s], [x + 80 * s, y], [x + 20 * s, y]], night ? '#6a5a40' : '#a8906a'); if (night) glow(g, x, y - 40 * s, 120 * s, '#ffcf7a', 0.25); }
export function husky(g, x, y, s, t, f = 1) { g.save(); g.translate(x, y); g.scale(s * f, s); const b = Math.sin(t * 3 + x) * 2;
  g.fillStyle = '#5a5a64'; g.beginPath(); g.ellipse(0, -46, 52, 24, 0, 0, 7); g.fill(); g.fillStyle = '#e8e8ee'; g.beginPath(); g.ellipse(6, -36, 40, 12, 0, 0, 7); g.fill();
  for (const lx of [-34, -18, 22, 38]) seg(g, [[lx, -28], [lx, 0]], 8, '#5a5a64'); g.fillStyle = '#5a5a64'; g.beginPath(); g.ellipse(56, -72 + b, 22, 18, 0, 0, 7); g.fill(); poly(g, [[44, -86 + b], [50, -110 + b], [58, -88 + b]], '#5a5a64'); poly(g, [[60, -86 + b], [68, -108 + b], [72, -84 + b]], '#5a5a64');
  g.fillStyle = '#e8e8ee'; g.beginPath(); g.ellipse(66, -66 + b, 14, 9, 0, 0, 7); g.fill(); circle(g, 76, -68 + b, 4, '#1a1a1a'); circle(g, 58, -76 + b, 3, '#7ab8e8'); g.strokeStyle = '#5a5a64'; g.lineWidth = 9; g.beginPath(); g.moveTo(-48, -54); g.quadraticCurveTo(-76, -90, -56, -96); g.stroke(); g.restore(); }
export function icefield(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : 'day'), GY = GROUND(), CX = E.W / 2, hz = E.H * V(0.55, 0.48);
  layer(g, cam, 0.1, (g) => polarSky(g, t, o));
  layer(g, cam, 0.3, (g) => { iceSheet(g, t, hz, { night: o.night, ridges: o.ridges, seed: 5 }); if (o.berg) { poly(g, [[E.W * 0.08, hz + 10], [E.W * 0.12, hz - 120], [E.W * 0.2, hz - 140], [E.W * 0.26, hz + 10]], o.night ? '#8a9ab8' : '#f0f6fc'); } });
  layer(g, cam, 0.55, (g) => { const sh = o.ship ?? 1; if (sh) { const sink = sh === 3 ? (o.sinkP ?? 0.6) : 0; g.save(); g.beginPath(); g.rect(-E.W, -E.H, E.W * 3, hz + 60 - -E.H + 40); g.clip();
      endurance(g, CX + V(80, 0), hz + 60 + sink * 260, V(0.9, 0.55), t, { crush: sh >= 2 ? (o.crush ?? 1) : 0, furled: true }); g.restore();
      if (sh >= 2) { for (let k = 0; k < 6; k++) poly(g, [[CX + V(80, 0) - 380 + k * 140, hz + 70], [CX + V(80, 0) - 330 + k * 140, hz - 10 - (k % 2) * 40], [CX + V(80, 0) - 270 + k * 140, hz + 70]], o.night ? '#9aaac8' : ICE_S); } }
    if (o.camp) { for (let k = 0; k < 4; k++) tent(g, E.W * (0.12 + k * 0.1), hz + 120, V(0.8, 0.6), o.night); for (let k = 0; k < 3; k++) dogloo(g, E.W * (0.62 + k * 0.1), hz + 130, V(0.7, 0.55)); } });
  layer(g, cam, 0.85, (g) => { iceSheet(g, t, GY - 10, { night: o.night, seed: 8, leads: o.leads }); if (o.boats) for (let k = 0; k < o.boats; k++) jcaird(g, E.W * (0.2 + k * 0.28), GY + 30, V(0.9, 0.6), t, { onIce: true, n: 3 }); });
  if (o.snow) FX.dust(g, t, { count: 60, a: 0.5 }); return { GY, CX, M: o.night ? { ...M, rim: '#a9d8ff' } : { ...M, rim: '#ffffff' } };
}
export function camp(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : 'day'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => polarSky(g, t, o));
  layer(g, cam, 0.35, (g) => { iceSheet(g, t, GY - V(260, 460), { night: o.night, ridges: true, seed: 2 }); if (o.ship) endurance(g, CX + V(420, 160), GY - V(220, 400), V(0.4, 0.28), t, { furled: true, crush: o.crush || 0 }); });
  layer(g, cam, 0.6, (g) => { if (o.tents !== false) { tent(g, CX - V(560, 330), GY - 40, 1.1, o.night); tent(g, CX - V(360, 180), GY - 60, 0.9, o.night); } if (o.dogloos !== false) { dogloo(g, CX + V(380, 160), GY - 20, 1.3); dogloo(g, CX + V(600, 300), GY - 40, 1.0); } });
  layer(g, cam, 0.85, (g) => { iceSheet(g, t, GY, { night: o.night, seed: 9 }); if (o.dogs !== false) { husky(g, CX + V(180, 80), GY + 30, 1.1, t); husky(g, CX + V(520, 260), GY + 40, 0.9, t + 1, -1); } if (o.boat) jcaird(g, CX - V(420, 220), GY + 40, V(1.1, 0.7), t, { onIce: true, n: 0 }); });
  if (o.snow) FX.dust(g, t, { count: 80, a: 0.6 }); return { GY, CX, M: o.night ? { ...M, rim: '#a9d8ff' } : { ...M, rim: '#ffffff' } };
}
export function jcaird(g, x, y, s, t, o = {}) { const r = o.onIce ? 0 : Math.sin(t * 1.6) * 0.18; g.save(); g.translate(x, y + (o.onIce ? 0 : Math.sin(t * 1.6) * 20 * s)); g.rotate(r); g.scale(s, s);
  poly(g, [[-160, -40], [150, -40], [190, -80], [160, 20], [-140, 20], [-180, -60]], '#6a4a2e'); g.fillStyle = '#c8b088'; g.fillRect(-150, -52, 300, 14); if (o.ice) { g.fillStyle = alpha('#e8f4ff', 0.85); g.fillRect(-150, -60, 300, 22); for (let k = 0; k < 8; k++) poly(g, [[-140 + k * 38, -40], [-130 + k * 38, -10], [-120 + k * 38, -40]], '#e8f4ff'); }
  if (o.sail !== false && !o.onIce) { seg(g, [[0, -50], [0, -300]], 7, '#4a3220'); poly(g, [[6, -290], [120, -80], [6, -70]], '#d8ccb0'); seg(g, [[-80, -50], [-80, -200]], 5, '#4a3220'); poly(g, [[-76, -190], [-10, -70], [-76, -64]], '#c8bc9e'); }
  for (let k = 0; k < (o.n ?? 0); k++) { const px = -100 + k * 60; circle(g, px, -86, 16, S().ink); seg(g, [[px, -72], [px, -48]], 12, S().ink); } g.restore(); }
export function sea(g, t, cam, o = {}) {
  const M = mood(o.storm !== false ? 'night' : 'day'), GY = GROUND(), CX = E.W / 2, st = o.storm !== false;
  layer(g, cam, 0.1, (g) => { polarSky(g, t, { storm: st, dusk: o.dusk }); if (o.sun) { FX.sun(g, E.W * 0.75, E.H * 0.2, 40, '#fffbe8', '#fff0c0', 3); glow(g, E.W * 0.75, E.H * 0.2, 260, '#fff0c0', 0.5); } if (o.island) { poly(g, [[E.W * 0.55, GY - 220], [E.W * 0.65, GY - 420], [E.W * 0.72, GY - 360], [E.W * 0.8, GY - 480], [E.W * 0.95, GY - 220]], '#3a3a44'); poly(g, [[E.W * 0.65, GY - 420], [E.W * 0.68, GY - 380], [E.W * 0.75, GY - 400], [E.W * 0.8, GY - 480]], SNOW); } });
  const wave = (g, base, amp, col, sp, ph) => { g.fillStyle = col; g.beginPath(); g.moveTo(-E.W, E.H * 2); for (let x = -E.W; x <= E.W * 2; x += 30) g.lineTo(x, base + Math.sin(x * 0.004 + t * sp + ph) * amp + Math.sin(x * 0.011 + t * sp * 1.7) * amp * 0.3); g.lineTo(E.W * 2, E.H * 2); g.fill(); };
  const A = st ? 1 : 0.3;
  layer(g, cam, 0.35, (g) => wave(g, GY - V(240, 380), 60 * A, st ? '#2a3a4a' : '#3a6a8a', 0.8, 0));
  layer(g, cam, 0.6, (g) => { wave(g, GY - V(120, 200), 110 * A, st ? '#1e2c3a' : '#2a5a7a', 1.0, 2); if (o.boat !== false) jcaird(g, CX + V(0, 0), GY - V(160, 240) + Math.sin(t * 1.0 + 2) * 100 * A, V(1.1, 0.7), t, { n: o.n ?? 4, ice: o.ice }); });
  layer(g, cam, 0.85, (g) => { wave(g, GY + 20, 80 * A, st ? '#121c26' : '#1e4a6a', 1.3, 4); for (let k = 0; k < 20; k++) { const x = ((k * 233 + t * 120) % (E.W + 200)) - 100; circle(g, x, GY - 20 + Math.sin(x * 0.004 + t * 1.3 + 4) * 80 * A, 10, alpha('#e8f0f8', 0.4)); } });
  if (st) { FX.dust(g, t, { count: 90, a: 0.4 }); FX.fog(g, GY - 300, 300, '#8a9aaa', 0.1); } return { GY, CX, M: { ...M, rim: '#c8e0ff' } };
}
export function island(g, t, cam, o = {}) {
  const M = mood(o.dusk ? 'dusk' : 'day'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => polarSky(g, t, { storm: !o.dusk && !o.clear, dusk: o.dusk }));
  layer(g, cam, 0.3, (g) => { g.fillStyle = '#2a3a4a'; g.fillRect(-E.W, GY - V(300, 460), E.W * 3, 400); if (o.rescue) { const sx = E.W * 0.7; poly(g, [[sx - 120, GY - V(300, 460)], [sx + 120, GY - V(300, 460)], [sx + 140, GY - V(330, 490)], [sx - 130, GY - V(320, 480)]], '#1a1a20'); g.fillStyle = '#c84a2a'; g.fillRect(sx - 10, GY - V(390, 560), 22, 60); for (let k = 0; k < 2; k++) circle(g, sx + 6 - k * 30, GY - V(410, 580) - k * 40, 18 + k * 8, alpha('#6a6a70', 0.5)); } });
  layer(g, cam, 0.55, (g) => { poly(g, [[-E.W, GY - 40], [CX - V(700, 400), GY - V(560, 760)], [CX - V(420, 240), GY - V(480, 680)], [CX - V(200, 120), GY - V(620, 840)], [CX + V(100, 40), GY - 80], [-E.W, GY]], ROCK);
    poly(g, [[CX - V(700, 400), GY - V(560, 760)], [CX - V(560, 330), GY - V(480, 680)], [CX - V(420, 240), GY - V(480, 680)], [CX - V(200, 120), GY - V(620, 840)], [CX - V(300, 180), GY - V(520, 720)]], SNOW);
    poly(g, [[CX + V(400, 200), GY - 60], [CX + V(700, 360), GY - V(420, 600)], [E.W * 2, GY - V(500, 700)], [E.W * 2, GY]], '#3a3a44'); });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#4a4a50', '#1a1a1e']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); for (let k = 0; k < 30; k++) circle(g, -E.W * 0.1 + (k * 97) % (E.W * 1.2), GY + 20 + (k % 4) * 26, 8 + (k % 3) * 4, '#5a5a60');
    if (o.boats !== false) for (let k = 0; k < 2; k++) { g.save(); g.translate(CX + V(250, 120) + k * V(260, 160), GY + 10); g.scale(V(0.9, 0.6), V(-0.9, -0.6)); poly(g, [[-160, -40], [150, -40], [190, -80], [160, 20], [-140, 20], [-180, -60]], '#6a4a2e'); g.restore(); glow(g, CX + V(250, 120) + k * V(260, 160), GY - 20, 80, '#ffcf7a', 0.15); } });
  return { GY, CX, M };
}
export function ridge(g, t, cam, o = {}) {
  const M = mood(o.night ? 'night' : 'dusk'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => polarSky(g, t, { night: o.night, dusk: !o.night }));
  layer(g, cam, 0.3, (g) => { for (let k = 0; k < 5; k++) poly(g, [[E.W * (k * 0.25 - 0.2), GY - V(200, 380)], [E.W * (k * 0.25 - 0.05), GY - V(520, 760) + (k % 2) * 80], [E.W * (k * 0.25 + 0.15), GY - V(200, 380)]], o.night ? '#3a4a6a' : '#8a8aaa'); FX.fog(g, GY - V(260, 420), 260, '#e8e8f0', 0.25); });
  layer(g, cam, 0.7, (g) => { if (o.slope) { poly(g, [[-E.W, GY], [CX + V(100, 20), GY], [E.W * 2, E.H * 1.6], [-E.W, E.H * 2]], o.night ? '#a8b8d0' : SNOW); FX.fog(g, GY + 160, 300, '#e8e8f0', 0.5); }
    else { poly(g, [[-E.W, GY], [E.W * 2, GY], [E.W * 2, E.H * 2], [-E.W, E.H * 2]], o.night ? '#a8b8d0' : SNOW); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = o.night ? '#8a9ab8' : '#e8eef6'; g.fillRect(-E.W, GY, E.W * (o.slope ? 1.5 : 3), 30); });
  if (o.slideT != null) { const p = clamp(t / (o.slideT || 2)); const x = lerp(CX - 100, E.W * 1.1, p), y = lerp(GY - 20, E.H * 1.2, p * p); g.save(); g.translate(x, y); g.rotate(0.5); for (let k = 0; k < 3; k++) { circle(g, -k * 46, -60, 16, S().ink); seg(g, [[-k * 46, -46], [-k * 46 - 10, -14]], 12, S().ink); } ring(g, -46, -4, 40, 6, '#c8b088'); g.restore(); for (let k = 0; k < 10; k++) circle(g, x - 60 - k * 30, y - 10 - k * 18, 6 + k, alpha('#fff', 0.5 - k * 0.04)); }
  FX.dust(g, t, { count: 50, a: 0.4 }); return { GY, CX, M: { ...M, rim: o.night ? '#a9d8ff' : '#ffd8b0' } };
}
export function station(g, t, cam, o = {}) {
  const M = mood('dawn' in o ? 'golden' : 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.1, (g) => { backdrop(g, ['#4a6a9a', '#c8b0a0', '#f0d8b8']); });
  layer(g, cam, 0.3, (g) => { for (let k = 0; k < 4; k++) poly(g, [[E.W * (k * 0.3 - 0.2), GY - V(160, 300)], [E.W * (k * 0.3), GY - V(480, 700)], [E.W * (k * 0.3 + 0.2), GY - V(160, 300)]], '#7a7a9a'); for (let k = 0; k < 4; k++) poly(g, [[E.W * (k * 0.3 - 0.05), GY - V(400, 600)], [E.W * (k * 0.3), GY - V(480, 700)], [E.W * (k * 0.3 + 0.05), GY - V(400, 600)]], SNOW); g.fillStyle = '#3a5a7a'; g.fillRect(-E.W, GY - V(160, 300), E.W * 3, 200); });
  layer(g, cam, 0.6, (g) => { for (let k = 0; k < 5; k++) { const hx = CX - V(600, 340) + k * V(280, 170), hw = V(220, 130), hh = 140 + (k % 2) * 60; g.fillStyle = ['#8a3a2a', '#c8b898', '#5a4a3a', '#8a3a2a', '#c8b898'][k]; g.fillRect(hx, GY - hh, hw, hh); poly(g, [[hx - 10, GY - hh], [hx + hw + 10, GY - hh], [hx + hw / 2, GY - hh - 50]], '#3a3a40'); g.fillStyle = '#1a1a20'; g.fillRect(hx + hw * 0.4, GY - 70, 30, 70); }
    const cx = CX + V(300, 140); g.fillStyle = '#3a3a40'; g.fillRect(cx, GY - 420, 40, 300); for (let k = 0; k < 5; k++) { const ph = (t * 0.25 + k / 5) % 1; circle(g, cx + 20 + ph * 140, GY - 440 - ph * 200, 26 + ph * 40, alpha('#8a8a90', 0.45 * (1 - ph))); }
    if (o.whistle) { const ph = (t * 0.6) % 1; for (let k = 0; k < 3; k++) circle(g, cx + 60 + k * 18 + ph * 80, GY - 360 - ph * 120 - k * 12, 16 + ph * 30, alpha('#ffffff', 0.7 * (1 - ph))); } });
  layer(g, cam, 0.85, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#8a8270', '#2a241a']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); });
  return { GY, CX, M };
}
export function hold(g, t, cam, o = {}) {
  const M = mood('interiorWarm'), GY = GROUND(), CX = E.W / 2, sway = Math.sin(t * 0.8) * 0.01;
  layer(g, cam, 0.45, (g) => { g.save(); g.translate(CX, GY); g.rotate(sway); g.translate(-CX, -GY); g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#3a2618', '#6a4630']); g.fillRect(-E.W, -E.H, E.W * 3, E.H * 3);
    for (let k = -10; k < 30; k++) { g.fillStyle = alpha('#000', 0.18); g.fillRect(-E.W, GY - 80 - k * 60, E.W * 3, 3); } for (let k = -6; k < 14; k++) { g.fillStyle = '#2a1a10'; g.fillRect(k * 260, -E.H, 30, E.H * 3); }
    const lx = CX + V(300, 100); seg(g, [[lx, GY - 760], [lx + Math.sin(t) * 16, GY - 660]], 3, '#2a2a2a'); rr(g, lx - 20 + Math.sin(t) * 16, GY - 660, 40, 50, 8); g.fillStyle = '#ffcf7a'; g.fill(); glow(g, lx + Math.sin(t) * 16, GY - 635, 340, '#ffcf7a', 0.45);
    if (o.cupboard) { rr(g, CX - V(560, 340), GY - 520, 260, 520, 6); g.fillStyle = '#4a3020'; g.fill(); g.fillStyle = '#140a06'; g.fillRect(CX - V(540, 320), GY - 500, 220, 500); }
    for (let k = 0; k < 4; k++) { rr(g, CX + V(380, 200) + (k % 2) * 110, GY - 120 - Math.floor(k / 2) * 110, 100, 100, 4); g.fillStyle = '#8a6a44'; g.fill(); seg(g, [[CX + V(380, 200) + (k % 2) * 110, GY - 70 - Math.floor(k / 2) * 110], [CX + V(480, 300) + (k % 2) * 110, GY - 70 - Math.floor(k / 2) * 110]], 3, '#5a4028'); } g.restore(); });
  layer(g, cam, 0.8, (g) => { g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#5a3e28', '#1a120a']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2); });
  return { GY, CX, M };
}
export function shackExtras(g, t, ex, GY, M) {
  const [name, a = 0.5, b = 0, c2 = 0] = Array.isArray(ex) ? ex : [ex]; const x = E.W * a;
  if (name === 'sextant') { const y = GY - (b || 220); g.save(); g.translate(x, y); g.rotate(-0.3); g.strokeStyle = '#c9a24a'; g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 90, Math.PI * 0.15, Math.PI * 0.85); g.stroke(); seg(g, [[0, 0], [Math.cos(Math.PI * 0.15) * 90, Math.sin(Math.PI * 0.15) * 90]], 6, '#c9a24a'); seg(g, [[0, 0], [Math.cos(Math.PI * 0.85) * 90, Math.sin(Math.PI * 0.85) * 90]], 6, '#c9a24a'); seg(g, [[0, 0], [30, 80]], 5, '#8a7a5a'); rr(g, -10, -24, 20, 24, 4); g.fillStyle = '#9fd8ff'; g.fill(); g.restore(); glow(g, x, y, 120, '#ffe8a0', 0.2); return true; }
  if (name === 'clock') { const y = GY - (b || 220); rr(g, x - 70, y - 70, 140, 140, 14); g.fillStyle = '#5a3a24'; g.fill(); circle(g, x, y, 54, '#efe6d2'); ring(g, x, y, 54, 5, '#c9a24a'); for (let k = 0; k < 12; k++) { const an = k / 12 * Math.PI * 2; seg(g, [[x + Math.cos(an) * 44, y + Math.sin(an) * 44], [x + Math.cos(an) * 50, y + Math.sin(an) * 50]], 3, '#2a2a2a'); } const ha = t * 0.3, ma = t * 3; seg(g, [[x, y], [x + Math.cos(ha - 1.57) * 26, y + Math.sin(ha - 1.57) * 26]], 5, '#1a1a1a'); seg(g, [[x, y], [x + Math.cos(ma - 1.57) * 40, y + Math.sin(ma - 1.57) * 40]], 3, '#1a1a1a'); return true; }
  if (name === 'globe') { const y = GY - (b || 330), R = 180; circle(g, x, y, R, '#2a5a8a'); g.strokeStyle = alpha('#e8f0ff', 0.6); g.lineWidth = 2; for (let k = -2; k <= 2; k++) { g.beginPath(); g.ellipse(x, y + k * R * 0.38, R * Math.cos(Math.asin(k * 0.38)), R * 0.08, 0, 0, 7); g.stroke(); } for (let k = -2; k <= 2; k++) { g.beginPath(); g.ellipse(x, y, R * Math.abs(k) * 0.3 + 2, R, 0, 0, 7); g.stroke(); } const p = clamp(t / 2); seg(g, [[x - R, y + 60], [x + R, y + 60]], 5, alpha('#ff6f61', p)); seg(g, [[x + 40, y - R], [x + 40, y + R]], 5, alpha('#e9b949', clamp(t / 2 - 0.5))); circle(g, x + 40, y + 60, 12, '#ff6f61'); return true; }
  if (name === 'husky') { husky(g, x, GY + 10, b || 1.2, t, c2 ? -1 : 1); return true; }
  if (name === 'huskies') { for (let k = 0; k < (b || 3); k++) husky(g, x + k * 150, GY + 10 + (k % 2) * 16, 1.0, t + k, k % 2 ? -1 : 1); return true; }
  if (name === 'penguin') { for (let k = 0; k < (b || 1); k++) { const px = x + k * 90, py = GY + 6, w = Math.sin(t * 4 + k) * 0.08; g.save(); g.translate(px, py); g.rotate(w); g.fillStyle = '#1a1a22'; g.beginPath(); g.ellipse(0, -60, 30, 60, 0, 0, 7); g.fill(); g.fillStyle = '#f4f4f8'; g.beginPath(); g.ellipse(6, -54, 20, 46, 0, 0, 7); g.fill(); circle(g, 0, -118, 20, '#1a1a22'); poly(g, [[16, -120], [34, -114], [16, -110]], '#e9a030'); circle(g, 8, -124, 3, '#fff'); g.restore(); } return true; }
  if (name === 'seal') { g.fillStyle = '#5a5a64'; g.beginPath(); g.ellipse(x, GY - 20, 110, 32, 0, 0, 7); g.fill(); circle(g, x + 100, GY - 40, 26, '#5a5a64'); circle(g, x + 110, GY - 46, 3, '#1a1a1a'); return true; }
  if (name === 'crate') { const y = GY; rr(g, x - 80, y - 110, 160, 110, 4); g.fillStyle = '#8a6a44'; g.fill(); seg(g, [[x - 80, y - 55], [x + 80, y - 55]], 4, '#5a4028'); text(g, 'CHOCOLATE', x, y - 76, { size: 18, color: '#3a2414', font: FONTS.ui, weight: 900, spacing: 1 }); if (b) for (let k = 0; k < 5; k++) { rr(g, x - 70 + k * 30, y - 136 - (k % 2) * 8, 26, 16, 3); g.fillStyle = '#5a2a14'; g.fill(); } return true; }
  if (name === 'typewriter') { const y = GY - (b || 200); rr(g, x - 80, y - 30, 160, 60, 8); g.fillStyle = '#1a1a20'; g.fill(); for (let k = 0; k < 8; k++) circle(g, x - 60 + k * 17, y + 6, 5, '#c8c8c8'); g.fillStyle = '#efe6d2'; g.fillRect(x - 50, y - 90, 100, 66); return true; }
  if (name === 'icechip') { for (let k = 0; k < 6; k++) { const ph = (t * 1.2 + k / 6) % 1; poly(g, [[x + ph * 120 + k * 10, GY - 200 - Math.sin(ph * 3) * 80], [x + ph * 120 + k * 10 + 12, GY - 210 - Math.sin(ph * 3) * 80], [x + ph * 120 + k * 10 + 6, GY - 192 - Math.sin(ph * 3) * 80]], '#e8f4ff'); } return true; }
  if (name === 'cracks') { const p = clamp(t / 1.5); g.strokeStyle = '#1a2a3a'; g.lineWidth = 6; g.beginPath(); let px = x - 300, py = GY + 40; g.moveTo(px, py); for (let k = 0; k < 12 * p; k++) { px += 50; py += (k % 2 ? -1 : 1) * 18; g.lineTo(px, py); } g.stroke(); return true; }
  if (name === 'rope') { ring(g, x, GY - 20, 60, 10, '#c8b088'); ring(g, x, GY - 20, 42, 8, '#a8906a'); return true; }
  return false;
}
export function accessoryS(g, kind, o) { const [hx, hy, r] = headPos(o);
  if (kind === 'scarfS') { g.fillStyle = '#a8302a'; g.fillRect(hx - r * 0.8, hy + r * 0.85, r * 1.6, r * 0.35); for (let k = 0; k < 3; k++) { g.fillStyle = '#e8dcc0'; g.fillRect(hx - r * 0.7 + k * r * 0.55, hy + r * 0.85, r * 0.2, r * 0.35); } }
  if (kind === 'balaclava') { g.fillStyle = '#4a4a54'; g.beginPath(); g.arc(hx, hy, r * 1.06, Math.PI * 0.9, Math.PI * 2.1); g.fill(); }
  if (kind === 'frost') { for (let k = 0; k < 5; k++) circle(g, hx - r * 0.6 + k * r * 0.3, hy - r * 0.9 + (k % 2) * r * 0.2, r * 0.1, alpha('#e8f4ff', 0.9)); }
}
