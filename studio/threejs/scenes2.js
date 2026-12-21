// More 3D schematics for hindenburg_1937, same look as scene.js: ink on paper, red only where the story is.
// makeScene2(THREE, canvas, width, height, show, data) -> render(t)
// show: "cameras" (four newsreel crews aim at the arriving ship), "cameras_end" (the cameras are off the ship
// when the first flame shows), "route" (storms over Lakehurst, course over Manhattan), "people" (97 on board,
// 35 died: 13 of 36 passengers, 22 of 61 crew).
function makeScene2(THREE, canvas, width, height, show, data, opts) {
  opts = opts || {}; const BT = (i, d) => (opts.beats && opts.beats[i] !== undefined ? opts.beats[i] : d), DUR = opts.dur;
  const PAPER = 0xE7DDC8, INK = 0x2A251F, FAINT = 0xB9AE98, RED = 0xC8452F;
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
  const inkMat = new THREE.LineBasicMaterial({ color: INK });
  const faintMat = new THREE.LineBasicMaterial({ color: FAINT });
  const paperMat = () => new THREE.MeshLambertMaterial({ color: PAPER, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 });
  const line = (pts, mat) => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat); scene.add(l); return l; };
  const solid = (geo, mat) => { const m = new THREE.Mesh(geo, mat || paperMat()); scene.add(m);
    scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), inkMat)); return m; };
  const label = (text, pos, h, color, weight) => {
    const c = document.createElement("canvas"), ctx = c.getContext("2d");
    const font = `${weight || 700} 64px ${weight === 400 ? "IR" : "IB"}`;
    ctx.font = font;
    c.width = Math.ceil(ctx.measureText(text).width) + 16; c.height = 84;
    ctx.font = font; ctx.fillStyle = color || "#2A251F"; ctx.textBaseline = "middle"; ctx.fillText(text, 8, 44);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
    s.scale.set(h * c.width / c.height, h, 1); s.position.copy(pos); s.renderOrder = 10; scene.add(s); return s;
  };

  // the airship, as in scene.js (opaque paper skin, ink rings and girders, cruciform fins)
  function ship(L) {
    const g = new THREE.Group(), R = L * (41.2 / 245) / 2;
    const hullR = x => x <= 0 || x >= 1 ? 0 : x < 0.36 ? Math.sqrt(Math.max(0, 1 - ((0.36 - x) / 0.36) ** 2))
      : Math.max(0, 1 - ((x - 0.36) / 0.64) ** 2.1);
    const X = x => (x - 0.5) * L, prof = [];
    for (let i = 0; i <= 120; i++) { const x = i / 120; prof.push(new THREE.Vector2(hullR(x) * R, X(x))); }
    const skin = new THREE.LatheGeometry(prof, 64); skin.rotateZ(-Math.PI / 2);
    g.add(new THREE.Mesh(skin, paperMat()));
    const add = (pts, mat) => g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat));
    for (let i = 0; i <= 16; i++) {
      const x = 0.04 + i * (0.955 - 0.04) / 16, pts = [];
      for (let j = 0; j <= 64; j++) { const a = j / 64 * Math.PI * 2; pts.push(new THREE.Vector3(X(x), Math.cos(a) * hullR(x) * R * 1.003, Math.sin(a) * hullR(x) * R * 1.003)); }
      add(pts, inkMat);
    }
    for (let k = 0; k < 24; k++) {
      const a = k / 24 * Math.PI * 2, pts = [];
      for (let i = 1; i < 120; i++) { const x = i / 120; pts.push(new THREE.Vector3(X(x), Math.cos(a) * hullR(x) * R * 1.003, Math.sin(a) * hullR(x) * R * 1.003)); }
      add(pts, k % 3 ? faintMat : inkMat);
    }
    const fin = [[X(0.835), hullR(0.835) * R * 0.98], [X(0.9), R * 0.95], [X(0.985), R * 0.95], [X(0.985), hullR(0.985) * R * 0.5]];
    for (let k = 0; k < 4; k++) {
      const sg = new THREE.ShapeGeometry(new THREE.Shape(fin.map(([x, y]) => new THREE.Vector2(x, y)))); sg.rotateX(k * Math.PI / 2);
      g.add(new THREE.Mesh(sg, paperMat())); g.add(new THREE.LineSegments(new THREE.EdgesGeometry(sg), inkMat));
    }
    g.userData = { L, R, X, hullR };
    scene.add(g);
    return g;
  }

  const camera = new THREE.PerspectiveCamera(show.startsWith("cameras") ? 40 : 32, width / height, 0.1, 400);

  if (show === "cameras" || show === "cameras_end") {
    // the field: faint survey grid, the mooring mast, the hangar behind; four camera crews in front
    for (let i = -30; i <= 30; i += 3) {
      line([new THREE.Vector3(i, 0, -30), new THREE.Vector3(i, 0, 14)], faintMat);
      if (i <= 14) line([new THREE.Vector3(-30, 0, i), new THREE.Vector3(30, 0, i)], faintMat);
    }
    const mast = new THREE.CylinderGeometry(0.12, 0.45, 2.6, 4, 1, true); mast.translate(0, 1.3, 0); solid(mast);
    const top = new THREE.CylinderGeometry(0.22, 0.22, 0.3, 8); top.translate(0, 2.75, 0); solid(top);
    const zep = ship(12);
    zep.position.set(-9, 5.2, -4); zep.rotation.y = -0.25;
    const crews = ["PATHÉ", "MOVIETONE", "HEARST", "PARAMOUNT"];
    const rigs = crews.map((name, i) => {
      const g = new THREE.Group(), x = -4.8 + i * 3.2;
      const body = new THREE.BoxGeometry(0.55, 0.42, 0.32); const lens = new THREE.CylinderGeometry(0.09, 0.11, 0.3, 12);
      lens.rotateZ(Math.PI / 2); lens.translate(0.42, 0, 0);
      const head = new THREE.Group();
      [body, lens].forEach(geo => { head.add(new THREE.Mesh(geo, paperMat())); head.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), inkMat)); });
      const mag = new THREE.CylinderGeometry(0.2, 0.2, 0.12, 16); mag.rotateX(Math.PI / 2); mag.translate(-0.05, 0.33, 0);
      head.add(new THREE.Mesh(mag, paperMat())); head.add(new THREE.LineSegments(new THREE.EdgesGeometry(mag, 30), inkMat));
      head.position.set(0, 1.35, 0); g.add(head);
      for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2 + 0.5;
        g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 1.15, 0), new THREE.Vector3(Math.cos(a) * 0.55, 0, Math.sin(a) * 0.55)]), inkMat)); }
      // the view: a faint pyramid out of the lens
      const cone = new THREE.Group(), far = 5, hw = 0.9, hh = 0.55;
      const c = [[hw, hh], [hw, -hh], [-hw, -hh], [-hw, hh]].map(([a, b]) => new THREE.Vector3(far, b, a));
      const pts = []; c.forEach(p => pts.push(new THREE.Vector3(0.55, 0, 0), p)); c.forEach((p, k) => pts.push(p, c[(k + 1) % 4]));
      cone.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts),
        new THREE.LineBasicMaterial({ color: INK, transparent: true, opacity: 0 })));
      head.add(cone);
      g.position.set(x, 0, 9); scene.add(g);
      label(name, new THREE.Vector3(x - 0.3, 2.05, 9), 0.26);
      return { g, head, cone, x };
    });
    const glow = (() => {
      const c = document.createElement("canvas"); c.width = c.height = 128; const ctx = c.getContext("2d");
      const gr = ctx.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(200,69,47,1)"); gr.addColorStop(1, "rgba(200,69,47,0)");
      ctx.fillStyle = gr; ctx.fillRect(0, 0, 128, 128);
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthTest: false }));
      s.renderOrder = 9; scene.add(s); return s;
    })();
    const dur = show === "cameras" ? 2.8 : 3.45;
    return function render(t) {
      const k = ease(t / dur);
      if (show === "cameras") {
        zep.position.set(-8 + 2.2 * k, 6.2 - 0.4 * k, -8);
        camera.position.set(0.3, 2.3 + 0.3 * k, 18.8 - 1.2 * k);
        camera.lookAt(-1.5, 3.4, 0);
        rigs.forEach((r, i) => {
          const aim = zep.position.clone().sub(new THREE.Vector3(r.x, 1.35, 9));
          r.head.rotation.set(0, Math.atan2(-aim.z, aim.x), Math.atan2(aim.y, Math.hypot(aim.x, aim.z)));
          r.cone.children[0].material.opacity = 0.55 * ramp(t, 0.4 + 0.25 * i, 0.8 + 0.25 * i);
        });
      } else {
        zep.position.set(-4.2, 5.4, -8);
        camera.position.set(0.7, 2.6, 19.6 - 0.6 * k);
        camera.lookAt(-1.5, 3.2, 0);
        rigs.forEach((r, i) => {
          // the crews are on the mast and the ground party, not on the ship
          const tgt = new THREE.Vector3(-1.5 + i * 1.2, 0.3 + 0.25 * (i % 2), 2);
          const aim = tgt.sub(new THREE.Vector3(r.x, 1.35, 9));
          r.head.rotation.set(0, Math.atan2(-aim.z, aim.x), Math.atan2(aim.y, Math.hypot(aim.x, aim.z)));
          r.cone.children[0].material.opacity = 0.55;
        });
        const u = zep.userData, tail = new THREE.Vector3(u.X(0.8), u.hullR(0.8) * u.R, 0).applyMatrix4(zep.matrixWorld);
        glow.position.copy(tail);
        const f = ramp(t, 1.3, 1.9);
        glow.material.opacity = f * (0.85 + 0.15 * Math.sin(t * 20));
        glow.scale.setScalar(0.5 + 1.3 * f);
      }
      renderer.render(scene, camera);
    };
  }

  if (show === "route") {
    // storms over Lakehurst; the course turns over Manhattan instead (from the north-east, where it came from)
    const B = data.bbox, lat0 = (B[1] + B[3]) / 2, s = 9;
    const P = (lon, lat, y) => new THREE.Vector3((lon - (B[0] + B[2]) / 2) * Math.cos(lat0 * Math.PI / 180) * s, y || 0,
      -(lat - lat0) * s);
    data.lines.forEach(l => line(l.map(([lo, la]) => P(lo, la, 0.01)), inkMat));
    for (let i = -10; i <= 10; i++) {
      line([new THREE.Vector3(i, 0, -9), new THREE.Vector3(i, 0, 9)], faintMat);
      line([new THREE.Vector3(-11, 0, i * 0.9), new THREE.Vector3(11, 0, i * 0.9)], faintMat);
    }
    const lake = P(-74.31, 40.03), nyc = P(-73.97, 40.78), from = P(-72.95, 41.22);
    const dot = (p, col, r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), new THREE.MeshBasicMaterial({ color: col })); m.position.copy(p); scene.add(m); return m; };
    dot(lake, RED, 0.11); dot(nyc, INK, 0.09);
    label("LAKEHURST", lake.clone().add(new THREE.Vector3(0.35, 0.25, 0.3)), 0.34);
    label("MANHATTAN", nyc.clone().add(new THREE.Vector3(0.35, 0.25, 0)), 0.34);
    label("ATLANTIC OCEAN", P(-73.6, 39.75, 0.02), 0.26, "#9C917C", 400);
    // the storm: a slow drift of grey cells and slanting rain over the field
    const storm = new THREE.Group(); scene.add(storm);
    const rnd = (() => { let a = 7; return () => (a = (a * 16807) % 2147483647) / 2147483647; })();
    const bandMat = new THREE.MeshBasicMaterial({ color: 0x8d8473, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
    for (let i = 0; i < 3; i++) {
      const m = new THREE.Mesh(new THREE.CircleGeometry(1.5 - i * 0.42, 48), bandMat);
      m.rotation.x = -Math.PI / 2; m.position.y = 0.02 + i * 0.01; m.scale.set(1.25, 1, 1); storm.add(m);
    }
    const rain = []; for (let i = 0; i < 60; i++) { const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * 1.35, x = Math.cos(a) * r * 1.25, z = Math.sin(a) * r, y = 0.05;
      rain.push(new THREE.Vector3(x, y, z), new THREE.Vector3(x - 0.16, y, z + 0.22)); }
    const rainMat = new THREE.LineBasicMaterial({ color: 0x5f5749, transparent: true, opacity: 0 });
    storm.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(rain), rainMat));
    label("THUNDERSTORMS", new THREE.Vector3(-1.3, 0.3, 1.75), 0.24, "#5F5749", 400).userData.storm = true;
    storm.position.copy(lake);
    // the course: from the north-east to Manhattan, drawn as it goes, with a small airship on its tip
    const curve = new THREE.QuadraticBezierCurve3(from.clone().setY(0.9), P(-73.55, 41.05, 0.9), nyc.clone().setY(0.9));
    const cpts = curve.getPoints(80);
    const courseGeo = new THREE.BufferGeometry().setFromPoints(cpts);
    const course = new THREE.Line(courseGeo, new THREE.LineDashedMaterial({ color: RED, dashSize: 0.12, gapSize: 0.08 }));
    course.computeLineDistances(); scene.add(course);
    const drop = line([nyc.clone().setY(0.9), nyc.clone()], new THREE.LineBasicMaterial({ color: RED, transparent: true, opacity: 0 }));
    const mini = ship(0.9); mini.scale.setScalar(1);
    return function render(t) {
      const k = ease(t / 5.4);
      camera.position.set(0.6 - 0.4 * k, 12.5 - 1.4 * k, 10.2 - 2.2 * k);
      camera.lookAt(0.1 + 0.3 * k, 0, 0.7 - 1.8 * k);
      bandMat.opacity = 0.22 * ramp(t, 0.1, 0.8); rainMat.opacity = 0.75 * ramp(t, 0.2, 0.9);
      storm.position.x = lake.x + 0.25 * Math.sin(t * 0.7); storm.rotation.y = 0.05 * t;
      const f = ramp(t, 1.6, 4.6), n = Math.max(2, Math.round(f * cpts.length));
      courseGeo.setDrawRange(0, n);
      const p = cpts[Math.min(cpts.length - 1, n - 1)], q = cpts[Math.max(0, n - 2)];
      mini.position.copy(p); mini.lookAt(q.clone().add(p.clone().sub(q).multiplyScalar(2))); mini.rotateY(Math.PI / 2);
      mini.visible = f > 0.01;
      drop.material.opacity = 0.7 * ramp(t, 4.6, 5.0);
      renderer.render(scene, camera);
    };
  }

  if (show === "people") {
    // 97 on board: 36 passengers and 61 crew; 35 died, 13 passengers and 22 crew. Who is who is not shown.
    const pawn = new THREE.CylinderGeometry(0.08, 0.11, 0.3, 14); pawn.translate(0, 0.15, 0);
    const head = new THREE.SphereGeometry(0.075, 14, 10); head.translate(0, 0.38, 0);
    const edgeP = new THREE.EdgesGeometry(pawn, 40);
    const figs = [];
    const group = (n, cols, x0, died, seed) => {
      const idx = [...Array(n).keys()]; let a = seed;
      for (let i = n - 1; i > 0; i--) { a = (a * 16807) % 2147483647; const j = a % (i + 1); [idx[i], idx[j]] = [idx[j], idx[i]]; }
      const dead = new Set(idx.slice(0, died));
      for (let i = 0; i < n; i++) {
        const mat = new THREE.MeshLambertMaterial({ color: INK, transparent: true });
        const g = new THREE.Group();
        g.add(new THREE.Mesh(pawn, mat)); g.add(new THREE.Mesh(head, mat));
        const lm = new THREE.LineBasicMaterial({ color: INK, transparent: true, opacity: 0 });
        g.add(new THREE.LineSegments(edgeP, lm));
        g.position.set(x0 + (i % cols) * 0.36, 0, Math.floor(i / cols) * 0.4 - 1.0);
        scene.add(g);
        figs.push({ mat, lm, dead: dead.has(i), order: figs.length });
      }
    };
    group(36, 6, -3.4, 13, 11);
    group(61, 9, 0.1, 22, 29);
    label("PASSENGERS · 36", new THREE.Vector3(-3.45, 0.55, -2.0), 0.24);
    label("CREW · 61", new THREE.Vector3(0.05, 0.55, -2.0), 0.24);
    for (let i = -12; i <= 12; i++) line([new THREE.Vector3(i * 0.6, 0, -4), new THREE.Vector3(i * 0.6, 0, 5)], faintMat);
    const dead = figs.filter(f => f.dead);
    return function render(t) {
      const k = ease(t / 4.63);
      camera.position.set(-0.9 + 0.9 * k, 6.2 - 0.5 * k, 6.4 - 0.4 * k);
      camera.lookAt(-0.2 + 0.2 * k, 0, 0.1);
      dead.forEach((f, i) => {
        const v = ramp(t, 0.5 + i * 0.045, 0.9 + i * 0.045);
        f.mat.color.setHex(INK).lerp(new THREE.Color(PAPER), v);
        f.mat.opacity = 1 - 0.75 * v; f.lm.opacity = 0.6 * v;
      });
      renderer.render(scene, camera);
    };
  }

  const pawnAt = (x, z, mat, s) => { s = s || 1;
    const g = new THREE.Group(), body = new THREE.CylinderGeometry(0.08 * s, 0.11 * s, 0.3 * s, 12); body.translate(0, 0.15 * s, 0);
    const hd = new THREE.SphereGeometry(0.075 * s, 12, 8); hd.translate(0, 0.38 * s, 0);
    g.add(new THREE.Mesh(body, mat)); g.add(new THREE.Mesh(hd, mat)); g.position.set(x, 0, z); scene.add(g); return g; };
  const glowSprite = (col) => {
    const c = document.createElement("canvas"); c.width = c.height = 128; const ctx = c.getContext("2d");
    const gr = ctx.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, `rgba(${col},1)`); gr.addColorStop(1, `rgba(${col},0)`);
    ctx.fillStyle = gr; ctx.fillRect(0, 0, 128, 128);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthTest: false }));
    s.renderOrder = 9; scene.add(s); return s; };
  const fade = (spr, v) => { spr.material.opacity = v; return spr; };

  if (show === "ropes") {
    // 7:21 p.m., 295 ft: the starboard line drops from the bow, then the port line; men on the field take hold.
    // The fire comes about four minutes later. Height to scale with the ship (245 m long, 90 m up).
    const Ls = 12, H = Ls * 90 / 245;
    for (let i = -24; i <= 24; i += 2) { line([new THREE.Vector3(i, 0, -14), new THREE.Vector3(i, 0, 10)], faintMat);
      if (i >= -14 && i <= 10) line([new THREE.Vector3(-24, 0, i), new THREE.Vector3(24, 0, i)], faintMat); }
    const mx = 5.0;
    const mast = new THREE.CylinderGeometry(0.1, 0.4, 2.4, 4, 1, true); mast.translate(mx, 1.2, 0); solid(mast);
    const top = new THREE.CylinderGeometry(0.2, 0.2, 0.28, 8); top.translate(mx, 2.54, 0); solid(top);
    const zep = ship(Ls); zep.rotation.y = Math.PI; zep.position.set(mx - 1.2 - Ls / 2, H, 0);
    const nose = new THREE.Vector3(mx - 1.2 - 0.05, H - 0.18, 0);
    const ropeMat = new THREE.LineBasicMaterial({ color: INK });
    const ropes = [1, -1].map((side, i) => {
      const end = new THREE.Vector3(nose.x - 0.4, 0.01, side * 2.2);
      const c = new THREE.QuadraticBezierCurve3(nose.clone().add(new THREE.Vector3(0, 0, side * 0.08)),
        new THREE.Vector3(nose.x - 0.1, H * 0.35, side * 0.7), end);
      const pts = c.getPoints(60), geo = new THREE.BufferGeometry().setFromPoints(pts);
      scene.add(new THREE.Line(geo, ropeMat)); geo.setDrawRange(0, 0);
      const men = [], hand = new THREE.MeshLambertMaterial({ color: INK, transparent: true, opacity: 0 });
      for (let k = 0; k < 8; k++) men.push(pawnAt(end.x - 0.4 - k * 0.38, end.z + side * (0.1 + k * 0.07), hand, 1.0));
      const pull = new THREE.BufferGeometry().setFromPoints([end, new THREE.Vector3(end.x - 3.2, 0.25, end.z + side * 0.55)]);
      const pm = new THREE.LineBasicMaterial({ color: INK, transparent: true, opacity: 0 });
      scene.add(new THREE.Line(pull, pm));
      return { geo, n: pts.length, hand, pm, t0: BT(0, 0.08) + i * 0.32 };
    });
    label("MOORING LINES", new THREE.Vector3(nose.x - 3.6, H * 0.55, 0), 0.24, "#5F5749", 400);
    label("295 FT", new THREE.Vector3(mx + 0.5, H * 0.92, -0.2), 0.26, "#5F5749", 400);
    line([new THREE.Vector3(mx + 0.35, 0.02, 0), new THREE.Vector3(mx + 0.35, H - 0.2, 0)], faintMat);
    const c21 = label("7:21 P.M.", new THREE.Vector3(-3.4, H + 1.9, 0), 0.5);
    const c25 = label("7:25 P.M.", new THREE.Vector3(-3.4, H + 1.9, 0), 0.5, "#C8452F");
    const dt = label("+ 4 MINUTES", new THREE.Vector3(-3.35, H + 1.35, 0), 0.26, "#5F5749", 400);
    return function render(t) {
      const k = ease(t / (DUR || 2.1));
      camera.position.set(9.5 - 1.5 * k, 1.7 + 0.3 * k, 14.5 - 1.0 * k);
      camera.lookAt(0.6 - 0.4 * k, 2.7, 0);
      ropes.forEach(r => { r.geo.setDrawRange(0, Math.max(0, Math.round(r.n * ramp(t, r.t0, r.t0 + 0.45))));
        r.hand.opacity = ramp(t, r.t0 + 0.4, r.t0 + 0.7); r.pm.opacity = 0.8 * ramp(t, r.t0 + 0.5, r.t0 + 0.75); });
      const sw = DUR ? 0 : ramp(t, 1.3, 1.6);
      fade(c21, 1 - sw); fade(c25, sw); fade(dt, DUR ? 0 : ramp(t, 1.45, 1.75));
      renderer.render(scene, camera);
    };
  }

  if (show === "tank") {
    // Werner Franz, 14: a water tank above him split and put out the fire around him; he walked away unhurt.
    // A reconstruction: where in the ship he stood is not drawn.
    for (let i = -6; i <= 6; i++) line([new THREE.Vector3(i * 0.7, 0, -3), new THREE.Vector3(i * 0.7, 0, 3)], faintMat);
    for (let i = -4; i <= 4; i++) line([new THREE.Vector3(-4.2, 0, i * 0.7), new THREE.Vector3(4.2, 0, i * 0.7)], faintMat);
    // girders behind: a lattice of ink
    for (let i = -4; i <= 4; i++) { const x = i * 1.1;
      line([new THREE.Vector3(x, 0, -1.6), new THREE.Vector3(x, 4.2, -1.6)], faintMat);
      line([new THREE.Vector3(x, 0, -1.6), new THREE.Vector3(x + 1.1, 2.1, -1.6)], faintMat);
      line([new THREE.Vector3(x + 1.1, 2.1, -1.6), new THREE.Vector3(x, 4.2, -1.6)], faintMat); }
    line([new THREE.Vector3(-4.4, 4.2, -1.6), new THREE.Vector3(4.4, 4.2, -1.6)], inkMat);
    const boy = pawnAt(0, 0, new THREE.MeshLambertMaterial({ color: INK }), 2.2);
    // the tank: a horizontal cylinder in two halves that open
    const halves = [0, 1].map(i => {
      const geo = new THREE.CylinderGeometry(0.55, 0.55, 1.6, 28, 1, false, i * Math.PI, Math.PI); geo.rotateZ(Math.PI / 2);
      const g = new THREE.Group(); const m = new THREE.Mesh(geo, paperMat()); g.add(m);
      g.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), inkMat)); g.position.set(0, 2.9, 0); scene.add(g); return g; });
    const bracket = line([new THREE.Vector3(-0.9, 3.5, 0), new THREE.Vector3(-0.9, 4.2, -1.6)], inkMat);
    line([new THREE.Vector3(0.9, 3.5, 0), new THREE.Vector3(0.9, 4.2, -1.6)], inkMat);
    label("WATER TANK", new THREE.Vector3(1.05, 3.35, 0), 0.26);
    const name = label("WERNER FRANZ, 14", new THREE.Vector3(1.15, 0.75, 0.2), 0.24, "#5F5749", 400);
    // fire around him: red glows that go out under the water
    const fires = []; for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2;
      const s = glowSprite("200,69,47"); s.position.set(Math.cos(a) * 1.0, 0.35 + 0.25 * (i % 3), Math.sin(a) * 0.7); fires.push({ s, ph: i * 1.7 }); }
    // water: short ink strokes falling from the split
    const N = 140, wpos = new Float32Array(N * 6), seeds = [];
    let a = 3; const rnd = () => (a = (a * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < N; i++) seeds.push([(rnd() - 0.5) * 1.5, (rnd() - 0.5) * 0.9, rnd()]);
    const wgeo = new THREE.BufferGeometry(); wgeo.setAttribute("position", new THREE.BufferAttribute(wpos, 3));
    const wmat = new THREE.LineBasicMaterial({ color: 0x5F5749, transparent: true, opacity: 0 });
    scene.add(new THREE.LineSegments(wgeo, wmat));
    const pool = new THREE.Mesh(new THREE.CircleGeometry(1.3, 48), new THREE.MeshBasicMaterial({ color: 0x8d8473, transparent: true, opacity: 0, depthWrite: false }));
    pool.rotation.x = -Math.PI / 2; pool.position.y = 0.01; scene.add(pool);
    const T0 = 1.1;
    return function render(t) {
      const k = ease(t / 4.1);
      camera.position.set(-2.2 + 1.6 * k, 2.3 + 0.2 * k, 7.4 - 0.6 * k);
      camera.lookAt(0.2 * k, 1.6, 0);
      const open = ramp(t, T0, T0 + 0.35);
      halves[0].rotation.x = -0.5 * open; halves[1].rotation.x = 0.5 * open;
      halves[0].position.z = -0.12 * open; halves[1].position.z = 0.12 * open;
      const wet = ramp(t, T0 + 0.35, T0 + 1.3);
      fires.forEach(f => { const flick = 0.85 + 0.15 * Math.sin(t * 17 + f.ph);
        f.s.material.opacity = ramp(t, 0.0, 0.4) * (1 - wet) * flick; f.s.scale.setScalar((0.9 + 0.3 * Math.sin(t * 9 + f.ph)) * (1 - 0.6 * wet)); });
      for (let i = 0; i < N; i++) { const [x, z, ph] = seeds[i]; const u = ((t - T0) * 1.6 + ph) % 1;
        const y = 2.6 - u * 2.6, on = t > T0 + ph * 0.25 ? 1 : 0;
        wpos.set([x * (0.6 + u), y * on, z * (0.6 + u), x * (0.6 + u), (y + 0.22) * on, z * (0.6 + u)], i * 6); }
      wgeo.attributes.position.needsUpdate = true;
      wmat.opacity = 0.8 * ramp(t, T0, T0 + 0.2) * (1 - ramp(t, 3.0, 3.6));
      pool.material.opacity = 0.25 * ramp(t, T0 + 0.4, T0 + 1.2);
      boy.position.x = 1.6 * ramp(t, 2.6, 4.1); name.position.x = 1.15 + boy.position.x;
      renderer.render(scene, camera);
    };
  }

  if (show === "theories") {
    // Three explanations, in the order the narration names them; none is shown as the answer.
    for (let i = -12; i <= 12; i++) line([new THREE.Vector3(i * 1.2, -3.2, -6), new THREE.Vector3(i * 1.2, -3.2, 6)], faintMat);
    const zep = ship(12), u = zep.userData;
    const tags = [
      ["SABOTAGE?", null, new THREE.Vector3(-3.2, 3.1, 0)],
      ["A SNAPPED WIRE?", 0.78, new THREE.Vector3(1.4, 3.1, 0)],
      ["THE PAINT ON THE SKIN?", 0.45, new THREE.Vector3(-1.6, -2.6, 0)],
    ].map(([txt, x, pos], i) => {
      const lab = label(txt, pos, 0.42); fade(lab, 0);
      let lead = null, mark = null;
      if (x !== null) {
        const up = i === 1 ? 1 : -1, p = new THREE.Vector3(u.X(x), up * u.hullR(x) * u.R, 0);
        const lm = new THREE.LineBasicMaterial({ color: RED, transparent: true, opacity: 0 });
        lead = new THREE.Line(new THREE.BufferGeometry().setFromPoints([p, new THREE.Vector3(pos.x + 0.2, pos.y - up * 0.28, 0)]), lm);
        lead.renderOrder = 11; lm.depthTest = false; zep.add(lead);
        mark = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 10), new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0, depthTest: false }));
        mark.position.copy(p); mark.renderOrder = 11; zep.add(mark);
      }
      return { lab, lead, mark, t0: BT(i, 0.25 + i * 1.25) - 0.1 };
    });
    // the skin: a red ring band along the hull for the paint theory
    const band = []; for (let j = 0; j < 7; j++) { const x = 0.3 + j * 0.05, pts = [];
      for (let q = 0; q <= 64; q++) { const a = q / 64 * Math.PI * 2; pts.push(new THREE.Vector3(u.X(x), Math.cos(a) * u.hullR(x) * u.R * 1.01, Math.sin(a) * u.hullR(x) * u.R * 1.01)); }
      const m = new THREE.LineBasicMaterial({ color: RED, transparent: true, opacity: 0 }); zep.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), m)); band.push(m); }
    return function render(t) {
      const k = ease(t / (DUR || 4.2));
      zep.rotation.y = -0.35 + 0.25 * k; zep.rotation.x = 0.06;
      camera.position.set(0.4, 1.4 - 0.3 * k, 15.5 - 1.5 * k); camera.lookAt(0, 0.2, 0);
      tags.forEach(g => { const v = ramp(t, g.t0, g.t0 + 0.35); fade(g.lab, v);
        if (g.lead) { g.lead.material.opacity = v; g.mark.material.opacity = v; } });
      const pv = ramp(t, tags[2].t0, tags[2].t0 + 0.5); band.forEach(m => m.opacity = 0.9 * pv);
      renderer.render(scene, camera);
    };
  }
  throw new Error("unknown show " + show);
}
