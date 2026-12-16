// sets/world.js: every location for "What If Your Memory Was 100x Sharper?"
// Each set: fn(g, t, cam, o) draws background layers (depth < 1) and returns { GY, CX, M }.
import { E, V, mood, layer, backdrop, rr, seg, circle, ring, poly, linGrad, radGrad, glow, alpha, shade, mix, text, FONTS } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';

export const GROUND = () => E.H * V(0.8, 0.68);

function floor(g, M, GY, lights = []) {
  g.fillStyle = linGrad(g, 0, GY, 0, GY + 500, [shade(M.floor, -0.05), shade(M.dark, -0.2)]); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
  FX.floorLines(g, GY, GY + 600, 'rgba(0,0,0,.22)', 0.07);
  for (const [x, r, a] of lights) FX.pool(g, x, GY + 24, r, r * 0.17, M.practical, a);
}

// ---- home: living room, big window with dusk skyline, sofa, lamp, shelves, family photos
export function home(g, t, cam, o = {}) {
  const M = mood(o.mood || 'interiorWarm'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => {
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, [M.dark, shade(M.wall, -0.15)]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    const wx = CX - 360, wy = GY - 600, ww = 720, wh = 400;
    FX.windowFrame(g, { x: wx, y: wy, w: ww, h: wh, cols: 3, frame: shade(M.wall, -0.55), bar: 10 }, (g, x, y, w, h) => {
      const sky = o.night ? mood('night').sky : mood('dusk').sky;
      g.fillStyle = linGrad(g, 0, y, 0, y + h, sky); g.fillRect(x, y, w, h);
      if (o.night) { FX.stars(g, t, { area: [x, y, w, h * 0.6], count: 40 }); FX.moon(g, x + w * 0.75, y + h * 0.3, 26); }
      else FX.sun(g, x + w * 0.5, y + h * 0.78, 50, '#fff7e6', M.key, 4);
      FX.skyline(g, { x, y: y + h, w, maxH: h * 0.55, color: alpha(shade(M.wall, -0.4), 0.85), windowColor: alpha(M.practical, 0.75), seed: 7 });
    });
    glow(g, CX, GY - 400, 620, o.night ? '#8fa0ff' : M.key, 0.14);
    for (const [x, w, h] of [[-640, 90, 110], [-520, 70, 90], [560, 110, 80]]) { rr(g, CX + x, GY - 560, w, h, 6); g.fillStyle = shade(M.wall, -0.5); g.fill(); rr(g, CX + x + 8, GY - 552, w - 16, h - 16, 4); g.fillStyle = alpha(M.practical, 0.25); g.fill(); }
    // bookshelf right
    const bx = CX + 470; g.fillStyle = shade(M.wall, -0.55); g.fillRect(bx, GY - 420, 260, 420);
    for (let r = 0; r < 4; r++) { g.fillStyle = shade(M.wall, -0.7); g.fillRect(bx + 10, GY - 405 + r * 100, 240, 8);
      for (let k = 0; k < 9; k++) { g.fillStyle = [M.practical, '#c96a5a', '#7f8fc9', '#c9b06a'][(k + r) % 4]; g.globalAlpha = 0.45; g.fillRect(bx + 18 + k * 25, GY - 395 + r * 100, 18, 70 + (k % 3) * 6); g.globalAlpha = 1; } }
  });
  layer(g, cam, 0.8, (g) => {
    floor(g, M, GY, [[CX - 560, 260, 0.3], [CX, 420, 0.12]]);
    // lamp left
    const lx = CX - 560; seg(g, [[lx, GY], [lx, GY - 330]], 8, shade(M.dark, -0.3));
    poly(g, [[lx - 60, GY - 330], [lx + 60, GY - 330], [lx + 40, GY - 410], [lx - 40, GY - 410]], M.practical); glow(g, lx, GY - 360, 260, M.practical, 0.5);
    if (o.sofa !== false) { // sofa behind the actors
      const sx = CX - 330, sw = 660; rr(g, sx, GY - 190, sw, 120, 24); g.fillStyle = shade(M.wall, -0.45); g.fill();
      rr(g, sx - 30, GY - 130, sw + 60, 130, 26); g.fillStyle = shade(M.wall, -0.35); g.fill();
      for (const k of [0, 1, 2]) { rr(g, sx + 20 + k * 210, GY - 130, 200, 46, 16); g.fillStyle = shade(M.wall, -0.2); g.fill(); }
    }
  });
  FX.dust(g, t, { count: 30, color: '#ffe2bd', a: 0.3 });
  return { GY, CX, M };
}

// ---- classroom: windows left, chalkboard centre (o.board = text), desks, clock
export function classroom(g, t, cam, o = {}) {
  const M = mood(o.mood || 'golden'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => {
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, [shade(M.wall, -0.5), shade(M.wall, -0.2)]); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    for (const wx of [CX - 980, CX - 760]) FX.windowFrame(g, { x: wx, y: GY - 640, w: 180, h: 380, cols: 1, rows: 2, frame: shade(M.wall, -0.6), bar: 8 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, M.sky); g.fillRect(x, y, w, h); FX.sun(g, x + w * 0.5, y + h * 0.7, 30, '#fff7e6', M.key, 3); });
    FX.godRays(g, CX - 800, GY - 520, { count: 8, angle: 0.5, spread: 0.6, color: M.key, a: 0.08 });
    const bx = CX - 430, by = GY - 600, bw = 860, bh = 330;
    rr(g, bx - 16, by - 16, bw + 32, bh + 32, 8); g.fillStyle = shade(M.dark, -0.2); g.fill();
    g.fillStyle = linGrad(g, 0, by, 0, by + bh, ['#24352e', '#1b2a24']); g.fillRect(bx, by, bw, bh);
    if (o.board) { const lines = String(o.board).split('|'); const n = Math.max(0, Math.min(1, o.boardP ?? 1));
      lines.forEach((ln, i) => { const s = ln.slice(0, Math.ceil(ln.length * n)); text(g, s, bx + 40, by + 80 + i * 90, { size: 56, color: 'rgba(240,240,230,.85)', font: FONTS.ui, weight: 800, align: 'left', spacing: 4 }); }); }
    FX.clock(g, CX + 620, GY - 560, 46, 10 * 3600 + 15 * 60 + t, { face: '#e9e2ea' });
  });
  layer(g, cam, 0.8, (g) => { floor(g, M, GY, [[CX - 760, 300, 0.25]]); });
  FX.dust(g, t, { count: 40, color: '#ffe2bd', a: 0.35 });
  return { GY, CX, M };
}
export function desk(g, x, GY, s = 1, c = '#2a1e22') { rr(g, x - 110 * s, GY - 120 * s, 220 * s, 16 * s, 6); g.fillStyle = c; g.fill(); seg(g, [[x - 95 * s, GY - 110 * s], [x - 95 * s, GY]], 8 * s, c); seg(g, [[x + 95 * s, GY - 110 * s], [x + 95 * s, GY]], 8 * s, c); }

// ---- TV studio: dark stage, spotlight cones, big LED screen (o.screen text), audience rows
export function studio(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2, ui = { gold: '#ffd47e' };
  layer(g, cam, 0.35, (g) => {
    backdrop(g, ['#07060f', '#120d24', '#1d1433']);
    const sw = 900, sh = 380, sx = CX - sw / 2, sy = GY - 720;
    rr(g, sx - 14, sy - 14, sw + 28, sh + 28, 10); g.fillStyle = '#05040a'; g.fill();
    g.fillStyle = linGrad(g, 0, sy, 0, sy + sh, ['#1a2a6a', '#3a1a5a']); g.fillRect(sx, sy, sw, sh);
    for (let i = 0; i < 18; i++) { g.fillStyle = alpha('#9fb8ff', 0.05); g.fillRect(sx, sy + i * 22, sw, 2); }
    text(g, o.screen || 'MEMORY CHAMPIONSHIP', CX, sy + sh * 0.45, { size: 64, color: ui.gold, glow: 30, glowColor: 'rgba(255,190,90,.8)', spacing: 4 });
    text(g, o.sub || 'LIVE', CX, sy + sh * 0.75, { size: 34, color: '#ff6f61', font: FONTS.ui, weight: 900, spacing: 6 });
    glow(g, CX, sy + sh / 2, 700, '#6a5aff', 0.18);
    for (const k of [-1, 1]) for (let i = 0; i < 3; i++) { const lx = CX + k * (560 + i * 170), ly = 40;
      FX.lightCone(g, lx, ly, { angle: Math.PI / 2 - k * 0.32 + Math.sin(t * 0.6 + i) * 0.05, spread: 0.18, len: 1100, color: i % 2 ? '#ffd8a0' : '#cfd8ff', a: 0.13 }); circle(g, lx, ly, 10, '#fff'); glow(g, lx, ly, 80, '#fff', 0.5); }
  });
  layer(g, cam, 0.8, (g) => {
    g.fillStyle = linGrad(g, 0, GY, 0, GY + 400, ['#1a1430', '#08060f']); g.fillRect(-E.W, GY, E.W * 3, E.H * 2);
    g.fillStyle = alpha('#9fb8ff', 0.35); g.fillRect(-E.W, GY - 2, E.W * 3, 3);
    FX.pool(g, CX, GY + 30, 520, 70, '#ffe0b0', 0.25);
  });
  FX.dust(g, t, { count: 50, color: '#cfd8ff', a: 0.3 });
  return { GY, CX, M };
}
export function audience(g, t, cam, cheer = 0) {
  blurLayer2(g, cam, (g) => FX.crowd(g, t, { y: E.H * 0.9, rows: 4, rowH: 34, size: 2.4, color: '#120e1e', cheer }));
}
function blurLayer2(g, cam, fn) { layer(g, cam, 1.4, fn); }

// ---- night street: facades with lit windows, lamp posts, optional scroll (running)
export function street(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2, sc = o.scroll || 0;
  layer(g, cam, 0.15, (g) => { backdrop(g, M.sky); FX.stars(g, t, { count: 90 }); FX.moon(g, CX + 520, 170, 34); });
  layer(g, cam, 0.35, (g) => { g.save(); g.translate(-(sc * 0.35) % 1200, 0);
    FX.skyline(g, { x: -E.W, y: GY - 200, w: E.W * 4, minH: 120, maxH: 380, color: '#141831', windowColor: alpha(M.practical, 0.6), lit: 0.2, seed: 21 }); g.restore(); });
  layer(g, cam, 0.65, (g) => { g.save(); const off = (sc * 0.65) % 1500; g.translate(-off, 0);
    for (let k = -2; k < 5; k++) FX.facade(g, { x: k * 500, y: GY - 40, w: 470, h: 420 + (k % 3) * 60, color: '#232845', win: M.practical, dark: '#151a30', cols: 4, rows: 3, lit: 0.45, seed: 30 + ((k % 3) + 3) });
    g.restore(); });
  layer(g, cam, 0.85, (g) => {
    g.fillStyle = linGrad(g, 0, GY - 40, 0, GY + 400, ['#1d2140', '#0b0d1c']); g.fillRect(-E.W, GY - 40, E.W * 3, E.H * 2);
    g.save(); const off = (sc * 0.85) % 700; g.translate(-off, 0);
    for (let k = -2; k < 6; k++) { FX.lampPost(g, k * 700 + 200, GY - 10, 360, { light: M.practical }); FX.pool(g, k * 700 + 236, GY + 10, 240, 40, M.practical, 0.3); }
    g.restore();
  });
  if (o.breath !== false) FX.fog(g, GY - 120, 260, '#9fb0ff', 0.08);
  return { GY, CX, M };
}

// ---- the old stone bridge over the river at night
export function bridge(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND() - 40, CX = E.W / 2;
  layer(g, cam, 0.12, (g) => { backdrop(g, M.sky); FX.stars(g, t, { count: 140 }); FX.moon(g, CX - 420, 190, 44); });
  layer(g, cam, 0.3, (g) => { FX.skyline(g, { x: -E.W, y: GY + 40, w: E.W * 3, minH: 60, maxH: 220, color: '#121630', windowColor: alpha(M.practical, 0.5), lit: 0.15, seed: 44 }); });
  layer(g, cam, 0.6, (g) => {
    g.fillStyle = linGrad(g, 0, GY + 60, 0, E.H + 300, ['#141a3a', '#070914']); g.fillRect(-E.W, GY + 60, E.W * 3, E.H);
    for (let i = 0; i < 14; i++) { const y = GY + 90 + i * 22, w = 120 + Math.sin(t * 1.3 + i) * 40; g.fillStyle = alpha('#e8ecff', 0.1 - i * 0.005); g.fillRect(CX - 420 - w / 2 + Math.sin(t + i) * 10, y, w, 3); }
  });
  layer(g, cam, 0.85, (g) => {
    const stone = '#3a3550', dark = '#1e1a2e';
    g.fillStyle = stone; g.fillRect(-E.W, GY - 10, E.W * 3, 70);
    for (const ax of [CX - 520, CX, CX + 520]) { g.fillStyle = dark; g.beginPath(); g.ellipse(ax, GY + 140, 210, 150, 0, Math.PI, 0); g.fill(); }
    g.fillStyle = shade(stone, 0.12); g.fillRect(-E.W, GY - 70, E.W * 3, 18);
    for (let x = -E.W; x < E.W * 2; x += 90) g.fillRect(x, GY - 60, 26, 52);
    for (let x = -E.W; x < E.W * 2; x += 120) { g.fillStyle = alpha('#000', 0.18); g.fillRect(x, GY + 8, 2, 48); }
    FX.lampPost(g, CX + 420, GY - 10, 340, { light: M.practical }); FX.pool(g, CX + 456, GY, 260, 40, M.practical, 0.35);
  });
  FX.fog(g, GY + 20, 200, '#8fa0d0', 0.12);
  return { GY, CX, M };
}

// ---- bedroom at night: moonlit window, bed
export function bedroom(g, t, cam, o = {}) {
  const M = mood('night'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.45, (g) => {
    g.fillStyle = linGrad(g, 0, -E.H, 0, GY, ['#0d1026', '#1c2140']); g.fillRect(-E.W, -E.H, E.W * 3, GY + E.H);
    FX.windowFrame(g, { x: CX - 120, y: GY - 640, w: 380, h: 330, cols: 2, rows: 2, frame: '#0b0d1e', bar: 9 }, (g, x, y, w, h) => {
      g.fillStyle = linGrad(g, 0, y, 0, y + h, M.sky); g.fillRect(x, y, w, h); FX.stars(g, t, { area: [x, y, w, h], count: 30 }); FX.moon(g, x + w * 0.65, y + h * 0.35, 30); });
    FX.godRays(g, CX + 70, GY - 480, { count: 6, angle: 2.2, spread: 0.4, color: '#a9b8ff', a: 0.07 });
  });
  layer(g, cam, 0.8, (g) => { floor(g, M, GY, []); FX.pool(g, CX - 200, GY + 20, 380, 60, '#a9b8ff', 0.18);
    FX.bed(g, { x: CX - 470, y: GY, w: 520, color: '#3a3f72', frame: '#1a1d36', pillow: '#c9cfee' }); });
  return { GY, CX, M };
}

// ---- bus interior at night: window band with streaming city lights
export function bus(g, t, cam, o = {}) {
  const M = mood('interiorCool'), GY = GROUND(), CX = E.W / 2;
  layer(g, cam, 0.2, (g) => { backdrop(g, ['#0b1028', '#1d2550']);
    for (let i = 0; i < 30; i++) { const x = ((i * 233 - t * 520) % (E.W * 2) + E.W * 2) % (E.W * 2) - E.W / 2; glow(g, x, GY - 420 + (i % 4) * 30, 40 + (i % 3) * 20, i % 2 ? '#ffb860' : '#9fd0ff', 0.4); } });
  layer(g, cam, 0.5, (g) => {
    g.fillStyle = '#1a1e36'; g.fillRect(-E.W, -E.H, E.W * 3, GY - 620 + E.H); g.fillRect(-E.W, GY - 260, E.W * 3, 260);
    for (let x = -E.W; x < E.W * 2; x += 420) g.fillRect(x, GY - 640, 26, 400);
    seg(g, [[-E.W, GY - 700], [E.W * 2, GY - 700]], 10, '#9aa3c0');
  });
  layer(g, cam, 0.8, (g) => { floor(g, M, GY, []); for (const x of [CX - 300, CX + 300]) seg(g, [[x, GY], [x, -50]], 10, '#b8c0dc'); });
  return { GY, CX, M };
}
