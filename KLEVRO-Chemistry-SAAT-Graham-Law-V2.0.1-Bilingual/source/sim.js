/* ---- Molecular simulation: ideal gas in the effusion (Knudsen) regime ----
   Molecules do not collide with each other (the opening is much smaller than the mean free path); they reflect elastically off the
   walls and leave only if they reach the opening. Both chambers: same temperature, same number density, identical opening.
   Speeds are 2-D Maxwell-Boltzmann (Rayleigh) with scale sigma ~ 1/sqrt(M), so the mean-speed ratio is sqrt(M2/M1). */
const SIM = { W: 600, H: 220, AP: 64, N: 36, DT: 1 / 120, OPEN_S: 0.6 };
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
class GasSim {
  constructor(sigmas, seed, t0, gateT) { this.sig = sigmas; this.seed = seed; this.t0 = t0; this.gateT = gateT; this.reset(); }
  reset() {
    const r = mulberry32(this.seed); this.t = this.t0;
    this.p = this.sig.map(sg => { const a = { x: [], y: [], vx: [], vy: [], esc: [], ph: [], ph2: [], om: [] };
      for (let i = 0; i < SIM.N; i++) { const sp = sg * Math.sqrt(-2 * Math.log(1 - r() * .999)), an = r() * 6.2832;
        a.x.push(r() * SIM.W); a.y.push(r() * SIM.H); a.vx.push(sp * Math.cos(an)); a.vy.push(sp * Math.sin(an)); a.esc.push(false);
        a.ph.push(r() * 6.2832); a.ph2.push(r() * 6.2832); a.om.push((r() < .5 ? -1 : 1) * (1.2 + r() * 1.6)); }
      return a; });
    this.cnt = this.sig.map(() => 0);
  }
  step() {
    const W = SIM.W, H = SIM.H, dt = SIM.DT, lo = H / 2 - SIM.AP / 2, hi = H / 2 + SIM.AP / 2, open = this.t >= this.gateT + SIM.OPEN_S;
    this.p.forEach((a, c) => { for (let i = 0; i < SIM.N; i++) {
      a.x[i] += a.vx[i] * dt; a.y[i] += a.vy[i] * dt;
      if (a.esc[i]) continue;
      if (a.y[i] < 0) { a.y[i] = -a.y[i]; a.vy[i] = -a.vy[i]; } else if (a.y[i] > H) { a.y[i] = 2 * H - a.y[i]; a.vy[i] = -a.vy[i]; }
      if (a.x[i] < 0) { a.x[i] = -a.x[i]; a.vx[i] = -a.vx[i]; }
      else if (a.x[i] > W) { if (open && a.y[i] > lo && a.y[i] < hi) { a.esc[i] = true; this.cnt[c]++; } else { a.x[i] = 2 * W - a.x[i]; a.vx[i] = -a.vx[i]; } }
    } });
    this.t += dt;
  }
  advance(t) { if (t < this.t - 1e-9) this.reset(); while (this.t + SIM.DT <= t + 1e-9) this.step(); }
}
if (typeof module !== 'undefined') module.exports = { SIM, GasSim };
