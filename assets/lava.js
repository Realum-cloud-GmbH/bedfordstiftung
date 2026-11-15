/**
 * Lava-Lampe (Einstiegsseite + Infoseite) — Vanilla-JS-Fassung der React-Komponente
 * LavaLampe/LavaBlob.tsx (gleiche Formeln, ohne React).
 * Reines SVG + requestAnimationFrame, Updates direkt per setAttribute.
 */
(() => {
  const POINTS = 10;
  const BASE_R = 100;

  /** Geschlossener, glatter Pfad durch alle Punkte (uniformer Catmull-Rom → kubische Bézier). */
  function catmullRomClosed(pts) {
    const n = pts.length;
    const f = (v) => v.toFixed(2);
    let d = `M${f(pts[0][0])},${f(pts[0][1])}`;
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n];
      const p1 = pts[i];
      const p2 = pts[(i + 1) % n];
      const p3 = pts[(i + 2) % n];
      const c1x = p1[0] + (p2[0] - p0[0]) / 6;
      const c1y = p1[1] + (p2[1] - p0[1]) / 6;
      const c2x = p2[0] - (p3[0] - p1[0]) / 6;
      const c2y = p2[1] - (p3[1] - p1[1]) / 6;
      d += ` C${f(c1x)},${f(c1y)} ${f(c2x)},${f(c2y)} ${f(p2[0])},${f(p2[1])}`;
    }
    return d + "Z";
  }

  /** Drei Satelliten-Tropfen (Richtung in rad, Tempo, Phase, Größe). */
  const DROPS = [
    { dir: -Math.PI / 2, sway: 0.25, speed: 0.21, phase: 0.0, r: 34 }, // nach oben
    { dir: Math.PI / 2, sway: 0.2, speed: 0.17, phase: 2.2, r: 30 }, // nach unten
    { dir: 0, sway: 0.35, speed: 0.14, phase: 4.1, r: 26 }, // zur Seite (pendelt links/rechts)
  ];

  // Jede <svg class="lava"> auf der Seite wird animiert (Einstiegsseite groß, Infoseite klein)
  const lamps = [...document.querySelectorAll("svg.lava")]
    .map((svg) => ({
      floatEl: svg.querySelector(".lava-float"),
      bodyEl: svg.querySelector(".lava-body"),
      pathEl: svg.querySelector(".lava-path"),
      dropEls: [...svg.querySelectorAll(".lava-drop")],
    }))
    .filter((l) => l.floatEl && l.bodyEl && l.pathEl);
  if (!lamps.length) return;

  const reduceMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  const pts = Array.from({ length: POINTS }, () => [0, 0]);
  const start = performance.now();

  const frame = (now) => {
    const t = reduceMotion ? 0 : (now - start) / 1000;
    lamps.forEach((lamp) => draw(lamp, t));
    if (!reduceMotion) requestAnimationFrame(frame);
  };

  const draw = ({ floatEl, bodyEl, pathEl, dropEls }, t) => {

    // 1) Kontur: drei überlagerte Sinuswellen auf 10 Kontrollpunkten
    for (let i = 0; i < POINTS; i++) {
      const a = (i / POINTS) * Math.PI * 2;
      const r =
        BASE_R *
        (1 +
          0.18 * Math.sin(2 * a + 0.45 * t) +
          0.12 * Math.sin(3 * a - 0.6 * t + 1.3) +
          0.07 * Math.sin(5 * a + 0.8 * t + 2.1));
      pts[i][0] = Math.cos(a) * r;
      pts[i][1] = Math.sin(a) * r;
    }
    pathEl.setAttribute("d", catmullRomClosed(pts));

    // 2) Quallen-Puls: abwechselnd hoch strecken / breit stauchen + leichtes Neigen
    const pulse = Math.sin(0.9 * t);
    const sy = 1 + 0.08 * pulse;
    const sx = 1 - 0.06 * pulse;
    const tilt = 4 * Math.sin(0.37 * t + 0.8);
    bodyEl.setAttribute("transform", `rotate(${tilt.toFixed(3)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)})`);

    // 3) Gesamtes Objekt schwebt sanft auf und ab
    const floatY = 14 * Math.sin(0.5 * t) + 4 * Math.sin(0.23 * t + 1);
    floatEl.setAttribute("transform", `translate(0 ${floatY.toFixed(2)})`);

    // 4) Satelliten-Tropfen: lösen sich zäh ab und verschmelzen wieder
    DROPS.forEach((d, i) => {
      const c = dropEls[i];
      if (!c) return;
      // 0 → im Körper, 1 → maximal abgelöst; Potenz macht das Ablösen zähflüssig-langsam
      const raw = 0.5 - 0.5 * Math.cos(d.speed * t + d.phase);
      const k = raw * raw * (3 - 2 * raw); // smoothstep
      const dist = 40 + 175 * k;
      // Seitlicher Tropfen pendelt zwischen links und rechts
      const sideFlip = d.dir === 0 ? Math.sign(Math.sin(0.5 * (d.speed * t + d.phase)) || 1) : 1;
      const ang = d.dir + d.sway * Math.sin(0.3 * t + i * 1.7);
      const x = Math.cos(ang) * dist * sideFlip;
      const y = Math.sin(ang) * dist;
      const r = d.r * (1 - 0.18 * k) * (1 + 0.05 * Math.sin(1.3 * t + i));
      c.setAttribute("cx", x.toFixed(2));
      c.setAttribute("cy", y.toFixed(2));
      c.setAttribute("r", r.toFixed(2));
    });
  };

  requestAnimationFrame(frame);
})();
