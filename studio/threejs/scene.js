// LZ 129 Hindenburg as a 3D technical drawing: ink on paper, red only where the story is.
// makeScene(THREE, canvas, width, height, show) -> render(t), t in seconds from the start of the shot.
// show: "cells" (16 gas cells fill with hydrogen, bow to stern) or "fin" (fabric ahead of the upper fin ripples).
function makeScene(THREE, canvas, width, height, show) {
  const PAPER = 0xE7DDC8, INK = 0x2A251F, FAINT = 0xB9AE98, RED = 0xC8452F;
  const L = 10, R = L * (41.2 / 245) / 2, CELLS = 16, FLUTTER_X = 0.78;
  const hullR = x => {
    if (x <= 0 || x >= 1) return 0;
    if (x < 0.36) return Math.sqrt(Math.max(0, 1 - ((0.36 - x) / 0.36) ** 2));
    return Math.max(0, 1 - ((x - 0.36) / 0.64) ** 2.1);
  };
  const X = x => (x - 0.5) * L;                       // hull fraction -> world x (bow at -L/2)
  const ease = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  const ramp = (t, a, b) => ease((t - a) / (b - a));

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(width, height, false);
  renderer.setClearColor(PAPER);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcdbfa6, 2.4));
  const sun = new THREE.DirectionalLight(0xffffff, 0.9);
  sun.position.set(-3, 6, 5);
  scene.add(sun);

  // hull skin: a lathe around x. Opaque paper for "fin" (hidden lines), a faint wash for the "cells" cutaway.
  const N = 160, SEG = 96;
  const prof = [];
  for (let i = 0; i <= N; i++) { const x = i / N; prof.push(new THREE.Vector2(hullR(x) * R, X(x))); }
  const skinGeo = new THREE.LatheGeometry(prof, SEG);
  skinGeo.rotateZ(-Math.PI / 2);                     // lathe axis y -> world x, bow at -x
  const base = skinGeo.attributes.position.array.slice();
  const skinMat = new THREE.MeshLambertMaterial({
    color: PAPER, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2,
    transparent: show === "cells", opacity: show === "cells" ? 0.22 : 1, depthWrite: show !== "cells",
  });
  const skin = new THREE.Mesh(skinGeo, skinMat);
  scene.add(skin);

  const inkMat = new THREE.LineBasicMaterial({ color: INK });
  const faintMat = new THREE.LineBasicMaterial({ color: FAINT });
  const ring = (x, k, mat) => {
    const pts = [];
    for (let j = 0; j <= 96; j++) {
      const a = j / 96 * Math.PI * 2;
      pts.push(new THREE.Vector3(X(x), Math.cos(a) * hullR(x) * R * k, Math.sin(a) * hullR(x) * R * k));
    }
    scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat));
  };
  const bounds = [];
  for (let i = 0; i <= CELLS; i++) bounds.push(0.04 + i * (0.955 - 0.04) / CELLS);
  bounds.forEach(x => ring(x, 1.002, inkMat));                         // main rings
  bounds.slice(0, -1).forEach((x, i) => ring((x + bounds[i + 1]) / 2, 1.001, faintMat));  // intermediate rings
  for (let g = 0; g < 36; g++) {                                        // longitudinal girders
    const a = g / 36 * Math.PI * 2, pts = [];
    for (let i = 1; i < N; i++) { const x = i / N; pts.push(new THREE.Vector3(X(x), Math.cos(a) * hullR(x) * R * 1.002, Math.sin(a) * hullR(x) * R * 1.002)); }
    scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), g % 3 ? faintMat : inkMat));
  }

  // cruciform tail fins and the control car, drawn as flat plates with ink edges
  const plate = (pts2, rot) => {
    const shape = new THREE.Shape(pts2.map(([x, y]) => new THREE.Vector2(x, y)));
    const g = new THREE.ShapeGeometry(shape);
    g.rotateX(rot);
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: PAPER, side: THREE.DoubleSide,
      polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 }));
    scene.add(m);
    scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(g), inkMat));
  };
  const fin = [[X(0.835), hullR(0.835) * R * 0.98], [X(0.9), R * 0.95], [X(0.985), R * 0.95], [X(0.985), hullR(0.985) * R * 0.5]];
  for (let k = 0; k < 4; k++) plate(fin, k * Math.PI / 2);
  const car = new THREE.BoxGeometry(L * 0.05, R * 0.16, R * 0.18);
  car.translate(X(0.17), -R * 0.93, 0);
  scene.add(new THREE.Mesh(car, new THREE.MeshLambertMaterial({ color: PAPER })));
  scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(car), inkMat));

  // gas cells (cutaway only): one lathe slice per cell, slightly inside the hull
  const cells = [];
  if (show === "cells") {
    for (let i = 0; i < CELLS; i++) {
      const a = bounds[i] + 0.004, b = bounds[i + 1] - 0.004, p = [];
      for (let k = 0; k <= 12; k++) { const x = a + (b - a) * k / 12; p.push(new THREE.Vector2(hullR(x) * R * 0.86, X(x))); }
      p.unshift(new THREE.Vector2(0, X(a))); p.push(new THREE.Vector2(0, X(b)));
      const g = new THREE.LatheGeometry(p, 64);
      g.rotateZ(-Math.PI / 2);
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: RED, transparent: true, opacity: 0, depthWrite: false }));
      scene.add(m);
      cells.push(m);
    }
  }

  // the mark: a red ring standing on the hull ahead of the upper fin
  const markPos = new THREE.Vector3(X(FLUTTER_X), hullR(FLUTTER_X) * R, 0);
  const mark = new THREE.Mesh(new THREE.TorusGeometry(R * 0.5, R * 0.03, 12, 64),
    new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0 }));
  mark.position.copy(markPos).add(new THREE.Vector3(0, R * 0.04, 0));
  mark.rotation.x = Math.PI / 2;
  if (show === "fin") scene.add(mark);

  const camera = new THREE.PerspectiveCamera(show === "fin" ? 30 : 26, width / height, 0.1, 100);
  const pos = skinGeo.attributes.position;

  return function render(t) {
    if (show === "cells") {
      // slow orbit from below the bow round to a 3/4 view; the cells fill bow to stern
      const a = -0.62 + 0.16 * ease(t / 3.8);
      camera.position.set(Math.sin(a) * 13.5, 2.4 + 0.3 * ease(t / 3.8), Math.cos(a) * 13.5);
      camera.lookAt(0, 0.55, 0);
      cells.forEach((m, i) => { m.material.opacity = 0.78 * ramp(t, 0.5 + 0.13 * i, 0.9 + 0.13 * i); });
    } else {
      // push in on the top of the hull ahead of the upper fin; the fabric there ripples
      const k = ease(t / 3.2);
      camera.position.set(X(0.62) + 1.2 * k, 2.4 - 0.5 * k, 6.2 - 1.6 * k);
      camera.lookAt(X(0.80), R * 0.55, 0);
      for (let v = 0; v < pos.count; v++) {
        const bx = base[v * 3], by = base[v * 3 + 1], bz = base[v * 3 + 2];
        const x = bx / L + 0.5, ang = Math.atan2(bz, by);               // ang 0 = top of the hull
        const w = Math.max(0, 1 - Math.abs(x - FLUTTER_X) / 0.05) * Math.max(0, 1 - Math.abs(ang) / 0.5);
        const d = 1 - 0.05 * w * Math.sin(t * 9 + x * 160) * ramp(t, 0.3, 1.0);
        pos.array[v * 3] = bx; pos.array[v * 3 + 1] = by * d; pos.array[v * 3 + 2] = bz * d;
      }
      pos.needsUpdate = true;
      skinGeo.computeVertexNormals();
      mark.material.opacity = ramp(t, 0.9, 1.4);
      mark.scale.setScalar(1.25 - 0.25 * ramp(t, 0.9, 1.6));
    }
    renderer.render(scene, camera);
  };
}
if (typeof module !== "undefined") module.exports = { makeScene };
