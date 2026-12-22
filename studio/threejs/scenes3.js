// Scenes for the threejs shot type (studio/blender/threejs.py), same look as scene.js and scenes2.js:
// ink on paper, red only where the story is. Every scene gets opts = {dur, beats, coast}: the shot's length and
// the times (s from the shot's start) of the narration words it moves on. B(i, d) is beat i, or d without it.
// Every fact drawn here is a claim in episodes/hindenburg_1937/chapters/ch01_four_cameras/script.json.

function makeAnyScene(THREE, canvas, w, h, name, opts) {
  // the older scenes ran on fixed timings; they are stretched to the shot (and some take beats)
  const OLD1 = { cells: 3.8, fin: 3.17 };
  const OLD2 = { cameras: 2.8, cameras_end: 3.45, route: 5.4 };
  if (name in OLD1) { const r = makeScene(THREE, canvas, w, h, name); return t => r(t * OLD1[name] / opts.dur); }
  if (name in OLD2) { const r = makeScene2(THREE, canvas, w, h, name, opts.coast); return t => r(t * OLD2[name] / opts.dur); }
  if (name.startsWith("t_")) return makeScene5(THREE, canvas, w, h, name, opts);
  return makeScene3(THREE, canvas, w, h, name, opts);
}

function makeScene3(THREE, canvas, width, height, name, opts) {
  const PAPER = 0xE7DDC8, INK = 0x2A251F, FAINT = 0xB9AE98, RED = 0xC8452F, MID = 0x8d8473, BLUE = 0x5b7fa6;
  const D = opts.dur, beats = opts.beats || [];
  const B = (i, d) => (beats[i] !== undefined ? beats[i] : d);
  const ease = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  const ramp = (t, a, b) => ease((t - a) / (b - a));
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(width, height, false); renderer.setClearColor(PAPER);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcdbfa6, 2.4));
  const sun = new THREE.DirectionalLight(0xffffff, 0.9); sun.position.set(-3, 6, 5); scene.add(sun);
  const camera = new THREE.PerspectiveCamera(32, width / height, 0.05, 500);
  const inkMat = new THREE.LineBasicMaterial({ color: INK });
  const faintMat = new THREE.LineBasicMaterial({ color: FAINT });
  const paperMat = () => new THREE.MeshLambertMaterial({ color: PAPER, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 });
  const tmat = (color, op) => new THREE.LineBasicMaterial({ color, transparent: true, opacity: op === undefined ? 1 : op });
  const line = (pts, mat, parent) => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat); (parent || scene).add(l); return l; };
  const V = (x, y, z) => new THREE.Vector3(x, y, z || 0);
  const solid = (geo, mat, parent) => { const g = new THREE.Group(); g.add(new THREE.Mesh(geo, mat || paperMat()));
    g.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), inkMat)); (parent || scene).add(g); return g; };
  const label = (text, pos, h, color, weight, parent) => {
    const c = document.createElement("canvas"), ctx = c.getContext("2d");
    const font = `${weight || 700} 64px ${weight === 400 ? "IR" : "IB"}`;
    ctx.font = font; c.width = Math.ceil(ctx.measureText(text).width) + 16; c.height = 84;
    ctx.font = font; ctx.fillStyle = color || "#2A251F"; ctx.textBaseline = "middle"; ctx.fillText(text, 8, 44);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, opacity: 1 }));
    s.center.set(0, 0.5); s.scale.set(h * c.width / c.height, h, 1); s.position.copy(pos); s.renderOrder = 20;
    (parent || scene).add(s); return s;
  };
  const show = (obj, v) => { obj.traverse(o => { if (o.material) { o.material.transparent = true; o.material.opacity = v; } }); obj.visible = v > 0.002; };
  const glow = (rgb, parent) => {
    const c = document.createElement("canvas"); c.width = c.height = 128; const ctx = c.getContext("2d");
    const gr = ctx.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, `rgba(${rgb},1)`); gr.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = gr; ctx.fillRect(0, 0, 128, 128);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthTest: false }));
    s.renderOrder = 15; (parent || scene).add(s); return s;
  };
  const pawn = (mat, s, parent) => {
    s = s || 1; const g = new THREE.Group();
    const body = new THREE.CylinderGeometry(0.08 * s, 0.11 * s, 0.3 * s, 12); body.translate(0, 0.15 * s, 0);
    const hd = new THREE.SphereGeometry(0.075 * s, 12, 8); hd.translate(0, 0.38 * s, 0);
    g.add(new THREE.Mesh(body, mat)); g.add(new THREE.Mesh(hd, mat)); (parent || scene).add(g); return g;
  };
  const grid = (x0, x1, z0, z1, step, y) => {
    for (let x = x0; x <= x1 + 1e-6; x += step) line([V(x, y || 0, z0), V(x, y || 0, z1)], faintMat);
    for (let z = z0; z <= z1 + 1e-6; z += step) line([V(x0, y || 0, z), V(x1, y || 0, z)], faintMat);
  };
  // hull radius along the ship (0 = nose, 1 = tail), as in scene.js
  const hullR = x => x <= 0 || x >= 1 ? 0 : x < 0.36 ? Math.sqrt(Math.max(0, 1 - ((0.36 - x) / 0.36) ** 2))
    : Math.max(0, 1 - ((x - 0.36) / 0.64) ** 2.1);
  // the airship: nose at -x. parts: skin (opaque paper), rings, stringers, fins, cells (16 red lathe cells), walkway
  function ship(L, o) {
    o = o || {};
    const g = new THREE.Group(), R = L * (41.2 / 245) / 2, X = x => (x - 0.5) * L;
    const lathe = (r0, r1, scale) => { const prof = [];
      for (let i = 0; i <= 40; i++) { const x = r0 + (r1 - r0) * i / 40; prof.push(new THREE.Vector2(Math.max(0.001, hullR(x) * R * scale), X(x))); }
      const geo = new THREE.LatheGeometry(prof, 48); geo.rotateZ(-Math.PI / 2); return geo; };
    const parts = { rings: new THREE.Group(), stringers: new THREE.Group(), fins: new THREE.Group(), cells: [], skin: null, walk: null };
    const skin = new THREE.Mesh(lathe(0, 1, 1), o.skinMat || paperMat()); parts.skin = skin; g.add(skin);
    const ringX = [];
    for (let i = 0; i <= 16; i++) ringX.push(0.04 + i * (0.955 - 0.04) / 16);
    ringX.forEach(x => { const pts = [];
      for (let j = 0; j <= 64; j++) { const a = j / 64 * Math.PI * 2; pts.push(V(X(x), Math.cos(a) * hullR(x) * R * 1.004, Math.sin(a) * hullR(x) * R * 1.004)); }
      line(pts, o.ringMat || inkMat, parts.rings); });
    for (let k = 0; k < 24; k++) { const a = k / 24 * Math.PI * 2, pts = [];
      for (let i = 1; i < 120; i++) { const x = i / 120; pts.push(V(X(x), Math.cos(a) * hullR(x) * R * 1.004, Math.sin(a) * hullR(x) * R * 1.004)); }
      line(pts, k % 3 ? (o.faintMat || faintMat) : (o.ringMat || inkMat), parts.stringers); }
    const fin = [[X(0.835), hullR(0.835) * R * 0.98], [X(0.9), R * 0.95], [X(0.985), R * 0.95], [X(0.985), hullR(0.985) * R * 0.5]];
    for (let k = 0; k < 4; k++) {
      const sg = new THREE.ShapeGeometry(new THREE.Shape(fin.map(([x, y]) => new THREE.Vector2(x, y)))); sg.rotateX(k * Math.PI / 2);
      parts.fins.add(new THREE.Mesh(sg, paperMat())); parts.fins.add(new THREE.LineSegments(new THREE.EdgesGeometry(sg), inkMat));
    }
    g.add(parts.rings, parts.stringers, parts.fins);
    if (o.cells) for (let i = 0; i < 16; i++) {   // cell i between ring i and i+1, numbered 1 at the tail
      const m = new THREE.MeshLambertMaterial({ color: RED, transparent: true, opacity: 0, depthWrite: false });
      const c = new THREE.Mesh(lathe(ringX[i] + 0.004, ringX[i + 1] - 0.004, 0.93), m); g.add(c);
      parts.cells.push({ mesh: c, mat: m, n: 16 - i, x0: ringX[i], x1: ringX[i + 1] });
    }
    if (o.walk) { parts.walk = line([V(X(0.02), 0, 0), V(X(0.97), 0, 0)], tmat(RED, 0), g); }
    g.userData = { L, R, X, parts, ringX };
    scene.add(g); return g;
  }
  const P = (g, x, up, side) => { const u = g.userData; return V(u.X(x), (up || 0) * hullR(x) * u.R, (side || 0) * hullR(x) * u.R); };
  const world = (g, v) => v.clone().applyMatrix4(g.matrixWorld);
  // coastline map on the floor: lon/lat -> x/z, scale s units per degree of latitude
  function mapFloor(data, s) {
    const B0 = data.bbox, lat0 = (B0[1] + B0[3]) / 2, k = Math.cos(lat0 * Math.PI / 180);
    const Pm = (lon, lat, y) => V((lon - (B0[0] + B0[2]) / 2) * k * s, y || 0, -(lat - lat0) * s);
    data.lines.forEach(l => line(l.map(([lo, la]) => Pm(lo, la, 0.01)), inkMat));
    return Pm;
  }
  const dot = (p, col, r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), new THREE.MeshBasicMaterial({ color: col, transparent: true })); m.position.copy(p); scene.add(m); return m; };
  const arc = (a, b, hgt, n) => new THREE.QuadraticBezierCurve3(a, a.clone().add(b).multiplyScalar(0.5).setY(hgt), b).getPoints(n || 60);
  const drawn = (pts, mat) => { const geo = new THREE.BufferGeometry().setFromPoints(pts); const l = new THREE.Line(geo, mat); scene.add(l);
    return f => geo.setDrawRange(0, Math.max(0, Math.round(pts.length * f))); };
  // the presenter scenes (scenes4.js) share this kit
  if (name.startsWith("p_")) return makeScene4(THREE, name, { scene, camera, renderer, D, B, ease, ramp, line, V, solid, label, show,
    glow, grid, ship, P, world, mapFloor, dot, arc, drawn, tmat, inkMat, faintMat, paperMat, opts, width, height,
    PAPER, INK, FAINT, RED, MID, BLUE });

  // ---------------------------------------------------------------------------------------------------
  if (name === "scale") {
    // the longest flying machine: the outline draws itself, then a 245 m rule under it
    grid(-12, 12, -6, 6, 1.5, -2.2);
    const z = ship(12); z.rotation.y = 0.0; show(z, 0);
    const rule = drawn([V(-6, -1.55), V(6, -1.55)], tmat(RED, 1));
    const ticks = []; for (let i = 0; i <= 10; i++) { const x = -6 + i * 1.2;
      ticks.push(line([V(x, -1.55), V(x, i % 5 ? -1.68 : -1.8)], tmat(RED, 0))); }
    const lab = label("245 M", V(-0.95, -2.3, 0), 0.62, "#C8452F"); show(lab, 0);
    const lab2 = label("NOSE TO TAIL", V(-1.05, -2.95, 0), 0.32, "#5F5749", 400); show(lab2, 0);
    return t => {
      const k = ease(t / D);
      show(z, ramp(t, 0, 0.6));
      z.userData.parts.rings.children.forEach((r, i) => show(r, ramp(t, 0.1 + i * 0.04, 0.3 + i * 0.04)));
      const b = B(1, D * 0.5);
      rule(ramp(t, b - 0.2, b + 0.5)); ticks.forEach((tk, i) => tk.material.opacity = ramp(t, b - 0.1 + i * 0.05, b + i * 0.05));
      show(lab, ramp(t, b + 0.2, b + 0.5)); show(lab2, ramp(t, b + 0.4, b + 0.7));
      camera.position.set(-1.0 + 1.6 * k, 0.2 + 0.4 * k, 15.0 - 1.2 * k); camera.lookAt(0, -0.9, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "skeleton") {
    // frame of rings, 16 gas bags between them, a cotton skin over all of it
    const z = ship(12, { cells: true, skinMat: new THREE.MeshLambertMaterial({ color: PAPER, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }) });
    const u = z.userData; u.parts.skin.renderOrder = 5;
    const tags = [label("RINGS", V(-5.2, 1.6, 0), 0.3), label("16 GAS BAGS", V(-1.4, 1.6, 0), 0.3), label("COTTON SKIN", V(2.6, 1.6, 0), 0.3)];
    tags.forEach(l => show(l, 0));
    return t => {
      const k = ease(t / D), b0 = B(0, 0.2), b1 = B(1, D * 0.35), b2 = B(2, D * 0.7);
      u.parts.rings.children.forEach((r, i) => show(r, ramp(t, b0 - 0.3 + i * 0.05, b0 + i * 0.05)));
      show(u.parts.stringers, ramp(t, b0 + 0.4, b0 + 1.0) * 0.8); show(u.parts.fins, ramp(t, b0 + 0.6, b0 + 1.1));
      u.parts.cells.forEach((c, i) => c.mat.opacity = 0.55 * ramp(t, b1 - 0.2 + i * 0.06, b1 + 0.2 + i * 0.06));
      u.parts.skin.material.opacity = 0.93 * ramp(t, b2 - 0.1, b2 + 0.7);
      show(tags[0], ramp(t, b0, b0 + 0.3) * (1 - ramp(t, b1 - 0.2, b1)));
      show(tags[1], ramp(t, b1, b1 + 0.3) * (1 - ramp(t, b2 - 0.2, b2)));
      show(tags[2], ramp(t, b2, b2 + 0.3));
      z.rotation.y = -0.5 + 0.35 * k; z.rotation.x = 0.12;
      camera.position.set(0, 2.2 - 0.4 * k, 14.5 - 1.2 * k); camera.lookAt(0, 0.2, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "decks") {
    // the passenger decks in section: cabins, dining room, lounge, and a smoking room kept under pressure
    const W = 7, H1 = 1.1;
    const fl = (y) => solid(new THREE.BoxGeometry(W, 0.06, 2.6), null).position.set(0, y, 0);
    fl(0); fl(H1); fl(2 * H1 + 0.05);
    line([V(-W / 2, 0, 1.3), V(-W / 2, 2 * H1, 1.3)], inkMat); line([V(W / 2, 0, 1.3), V(W / 2, 2 * H1, 1.3)], inkMat);
    line([V(-W / 2, 0, -1.3), V(-W / 2, 2 * H1, -1.3)], inkMat); line([V(W / 2, 0, -1.3), V(W / 2, 2 * H1, -1.3)], inkMat);
    // A deck: cabins in the middle, dining one side, lounge the other
    const room = (x0, x1, y, txt, col) => {
      const g = new THREE.Group(); scene.add(g);
      const box = new THREE.BoxGeometry(x1 - x0 - 0.08, H1 - 0.12, 2.4); box.translate((x0 + x1) / 2, y + H1 / 2, 0);
      g.add(new THREE.LineSegments(new THREE.EdgesGeometry(box), tmat(col || INK, 1)));
      const l = label(txt, V(x0 + 0.12, y + H1 - 0.28, 1.35), 0.2, col === RED ? "#C8452F" : "#2A251F", 700, g);
      return g;
    };
    const dining = room(-3.5, -1.3, H1, "DINING ROOM"), cabins = room(-1.3, 1.3, H1, "CABINS"), lounge = room(1.3, 3.5, H1, "LOUNGE");
    for (let i = 0; i < 5; i++) line([V(-1.3 + 0.52 * i, H1 + 0.06, -1.2), V(-1.3 + 0.52 * i, 2 * H1 - 0.06, -1.2)], faintMat, cabins);
    const smoke = room(0.4, 2.4, 0, "SMOKING ROOM", RED);
    const press = label("UNDER PRESSURE", V(0.52, 0.42, 1.35), 0.16, "#C8452F", 400, smoke);
    const door = new THREE.Group(); scene.add(door); door.position.set(0.4, 0.06, 0.6);
    const dgeo = new THREE.BoxGeometry(0.03, H1 - 0.2, 0.55); dgeo.translate(0, (H1 - 0.2) / 2, 0.27); solid(dgeo, null, door);
    const rooms = [cabins, dining, lounge, smoke]; rooms.forEach(r => show(r, 0));
    label("A DECK", V(-W / 2 - 1.2, H1 + 0.45, 1.3), 0.22, "#5F5749", 400); label("B DECK", V(-W / 2 - 1.2, 0.45, 1.3), 0.22, "#5F5749", 400);
    return t => {
      const k = ease(t / D);
      rooms.forEach((r, i) => show(r, ramp(t, B(i, 0.3 + i * 0.8), B(i, 0.3 + i * 0.8) + 0.3)));
      const bs = B(3, D * 0.6); door.rotation.y = Math.sin(Math.max(0, t - bs) * 3) * 0.9 * ramp(t, bs, bs + 0.3);
      show(press, ramp(t, bs + 0.4, bs + 0.8));
      camera.position.set(-0.6 + 1.4 * k, 2.3 - 0.5 * k, 13.0 - 2.0 * k); camera.lookAt(-0.2 + 0.6 * k, 1.0 - 0.2 * k, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "helium") {
    // designed for helium, which does not burn; the US would not sell it; rebuilt for hydrogen
    grid(-8, 8, -4, 4, 1, -1.6);
    const cellGeo = new THREE.SphereGeometry(1.3, 40, 24); cellGeo.scale(1, 1, 1);
    const mat = new THREE.MeshLambertMaterial({ color: 0xB9B3A6, transparent: true, opacity: 0.95 });
    const cell = new THREE.Mesh(cellGeo, mat); scene.add(cell);
    const edge = line((() => { const p = []; for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2; p.push(V(Math.cos(a) * 1.31, Math.sin(a) * 1.31, 0)); } return p; })(), inkMat);
    const he = label("He", V(-0.42, 0.05, 1.4), 0.7), heTxt = label("HELIUM · DOES NOT BURN", V(-1.9, -1.95, 0), 0.26);
    const h2 = label("H₂", V(-0.45, 0.05, 1.4), 0.7, "#F4ECDD"), h2Txt = label("HYDROGEN", V(-0.95, -1.95, 0), 0.3, "#C8452F");
    show(h2, 0); show(h2Txt, 0);
    // the stamp: a red box with text, slammed onto the helium
    const stamp = new THREE.Group(); scene.add(stamp);
    const sb = []; const w2 = 2.0, h2s = 0.5; [[-w2, -h2s], [w2, -h2s], [w2, h2s], [-w2, h2s], [-w2, -h2s]].forEach(([x, y]) => sb.push(V(x, y, 0)));
    const bgm = new THREE.Mesh(new THREE.PlaneGeometry(2 * w2, 2 * h2s), new THREE.MeshBasicMaterial({ color: PAPER, depthTest: false })); bgm.renderOrder = 18; stamp.add(bgm);
    const sl = line(sb, tmat(RED, 1), stamp); sl.renderOrder = 19; sl.material.depthTest = false; label("US EXPORT BAN", V(-1.75, 0.0, 0), 0.42, "#C8452F", 700, stamp);
    stamp.position.set(0, 0.2, 1.6); stamp.rotation.z = 0.12; show(stamp, 0);
    return t => {
      const k = ease(t / D), b1 = B(1, D * 0.4), b2 = B(2, D * 0.75);
      const s = ramp(t, b1, b1 + 0.15); show(stamp, s * (1 - ramp(t, b2 - 0.2, b2 + 0.1))); stamp.scale.setScalar(1 + 0.5 * (1 - s));
      const r = ramp(t, b2, b2 + 0.6);
      mat.color.setHex(0xB9B3A6).lerp(new THREE.Color(RED), r);
      show(he, (1 - r) * (1 - s)); show(heTxt, 1 - r); show(h2, r); show(h2Txt, r);
      cell.rotation.y = t * 0.3;
      camera.position.set(0.6 * Math.sin(k * 0.8), 0.9, 8.2 - 1.0 * k); camera.lookAt(0, -0.2, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "atlantic1936" || name === "atlantic1937") {
    const Pm = mapFloor(opts.coast, 0.13);
    const fra = Pm(8.68, 50.11), lak = Pm(-74.33, 40.03), rio = Pm(-43.2, -22.9), bos = Pm(-71.06, 42.36);
    dot(fra, INK, 0.07); dot(lak, RED, 0.08);
    label("FRANKFURT", fra.clone().add(V(0.15, 0.25, 0)), 0.24); label("LAKEHURST", lak.clone().add(V(-2.0, 0.25, 0.25)), 0.24);
    if (name === "atlantic1936") {
      dot(rio, INK, 0.07); label("RIO DE JANEIRO", rio.clone().add(V(0.15, 0.25, 0)), 0.24);
      const usa = [], bra = [];
      for (let i = 0; i < 10; i++) usa.push(drawn(arc(fra, lak, 0.8 + i * 0.22, 60), tmat(RED, 0.55)));
      for (let i = 0; i < 7; i++) bra.push(drawn(arc(fra, rio, 0.6 + i * 0.22, 60), tmat(INK, 0.45)));
      const n1 = label("1936 · 17 ROUND TRIPS", Pm(-48, 14, 0.2), 0.42);
      const n2 = label("10 TO THE UNITED STATES", Pm(-48, 10, 0.2), 0.32, "#C8452F"); show(n2, 0);
      const n3 = label("7 TO BRAZIL", Pm(-48, 6.5, 0.2), 0.32); show(n3, 0);
      return t => {
        const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.5);
        bra.forEach((f, i) => f(ramp(t, b0 + i * 0.18, b0 + 0.5 + i * 0.18)));
        usa.forEach((f, i) => f(ramp(t, b1 - 0.3 + i * 0.14, b1 + 0.2 + i * 0.14)));
        show(n1, ramp(t, b0, b0 + 0.3)); show(n3, ramp(t, b0 + 0.6, b0 + 0.9)); show(n2, ramp(t, b1, b1 + 0.3));
        camera.position.set(-0.2 + 0.4 * k, 10.5 - 0.6 * k, 11.5 - 0.6 * k); camera.lookAt(0, 0, 1.2);
        renderer.render(scene, camera);
      };
    }
    // 1937: one red line, 3 MAY -> 6 MAY, headwinds, Boston
    dot(bos, INK, 0.06); const bl = label("BOSTON", bos.clone().add(V(0.12, 0.22, -0.2)), 0.22); show(bl, 0);
    const path = arc(fra, bos, 1.2, 90).concat(arc(bos, lak, 0.6, 20).slice(1));
    const draw = drawn(path, tmat(RED, 1));
    const mini = ship(0.45);
    const date = ["3 MAY", "4 MAY", "5 MAY", "6 MAY"].map((d, i) => { const l = label(d + " 1937", V(-5.6, 0.2, -4.9), 0.36, i === 3 ? "#C8452F" : "#2A251F"); show(l, 0); return l; });
    const winds = []; for (let i = 0; i < 9; i++) { const a = V(-1.5 + (i % 3) * 1.7, 0.4 + 0.15 * (i % 2), -2.4 + Math.floor(i / 3) * 0.9);
      winds.push(line([a, a.clone().add(V(0.9, 0, 0.12)), a.clone().add(V(0.75, 0, 0.05)), a.clone().add(V(0.9, 0, 0.12)), a.clone().add(V(0.78, 0, 0.22))], tmat(MID, 0))); }
    const wl = label("HEADWINDS", V(-0.8, 0.5, -3.3), 0.24, "#5F5749", 400); show(wl, 0);
    return t => {
      const k = ease(t / D), b1 = B(1, D * 0.35), b2 = B(2, D * 0.75);
      const f = Math.min(ramp(t, 0.1, b2 + 0.1) * 0.95, 1); draw(f);
      const p = path[Math.min(path.length - 1, Math.round(f * (path.length - 1)))], q = path[Math.max(0, Math.round(f * (path.length - 1)) - 2)];
      mini.position.copy(p); mini.lookAt(p.clone().add(p.clone().sub(q))); mini.rotateY(Math.PI / 2);
      const di = Math.min(3, Math.floor(ramp(t, 0.1, b2 + 0.2) * 3.999)); date.forEach((l, i) => show(l, i === di ? 1 : 0));
      winds.forEach((w, i) => { w.material.opacity = 0.8 * ramp(t, b1 + i * 0.05, b1 + 0.3 + i * 0.05); w.position.x = -((t * 0.6 + i * 0.3) % 1) * 0.6; });
      show(wl, ramp(t, b1, b1 + 0.3)); show(bl, ramp(t, b2, b2 + 0.3));
      camera.position.set(0.0 + 0.2 * k, 11.0 - 0.6 * k, 6.2 - 0.6 * k); camera.lookAt(0.0 - 0.2 * k, 0, -1.0);
      renderer.render(scene, camera);
    };
  }

  if (name === "pencil") {
    // so smooth a pencil could stand on end on a table
    const top = new THREE.CylinderGeometry(1.6, 1.6, 0.08, 48); solid(top).position.set(0, 1.0, 0);
    const leg = new THREE.CylinderGeometry(0.08, 0.12, 1.0, 12); leg.translate(0, 0.5, 0); solid(leg);
    const foot = new THREE.CylinderGeometry(0.6, 0.6, 0.04, 32); solid(foot);
    const pen = new THREE.Group(); scene.add(pen);
    const body = new THREE.CylinderGeometry(0.045, 0.045, 0.85, 6); body.translate(0, 0.425 + 0.08, 0); solid(body, null, pen);
    const tip = new THREE.ConeGeometry(0.045, 0.08, 6); tip.rotateX(Math.PI); tip.translate(0, 0.04, 0); solid(tip, null, pen);
    pen.position.set(0.2, 1.04, 0.1);
    // a window behind: slanted, with clouds moving past
    const wf = [V(-3, 0.6, -2.5), V(3, 0.6, -2.5), V(3.4, 3.2, -3.2), V(-3.4, 3.2, -3.2), V(-3, 0.6, -2.5)]; line(wf, inkMat);
    for (let i = 1; i < 5; i++) { const x = -3 + i * 1.2; line([V(x, 0.6, -2.5), V(x * 1.13, 3.2, -3.2)], inkMat); }
    const clouds = []; for (let i = 0; i < 5; i++) { const g = glow("200,190,170"); g.scale.set(1.4, 0.4, 1); g.position.set(-4 + i * 1.9, 2.3 + (i % 3) * 0.3, -3.6); clouds.push(g); }
    return t => {
      const k = ease(t / D);
      clouds.forEach((c, i) => { c.position.x = ((-4 + i * 1.9 + t * 0.9 + 4.5) % 9) - 4.5; c.material.opacity = 0.45; });
      camera.position.set(Math.sin(-0.5 + 0.6 * k) * 3.2, 1.6 - 0.1 * k, Math.cos(-0.5 + 0.6 * k) * 3.2); camera.lookAt(0.15, 1.4, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "clock") {
    // 4:00 p.m. over the field, then a wait along the shore; 6:22 p.m. the storms have passed
    const x = h => (h - 17.2) * 3.0;   // hours -> x
    line([V(x(15.6), 0), V(x(19.6), 0)], inkMat);
    for (let hh = 16; hh <= 19; hh++) { line([V(x(hh), -0.18), V(x(hh), 0.18)], inkMat); label(`${hh - 12}:00`, V(x(hh) - 0.3, -0.5, 0), 0.24, "#5F5749", 400); }
    for (let m = 0; m < 16; m++) { const hh = 16 + m * 0.25; line([V(x(hh), -0.07), V(x(hh), 0.07)], faintMat); }
    const mk = (hh, txt, sub, col) => { const g = new THREE.Group(); scene.add(g);
      line([V(x(hh), 0), V(x(hh), 1.3)], tmat(col, 1), g); g.add(dot(V(x(hh), 0), col, 0.07));
      label(txt, V(x(hh) + 0.12, 1.25, 0), 0.34, col === RED ? "#C8452F" : "#2A251F", 700, g);
      label(sub, V(x(hh) + 0.12, 0.85, 0), 0.22, "#5F5749", 400, g); show(g, 0); return g; };
    const m1 = mk(16, "4:00 P.M.", "OVER THE FIELD", INK), m2 = mk(18 + 22 / 60, "6:22 P.M.", "STORMS HAVE PASSED", RED);
    const span = drawn([V(x(16), 0.04), V(x(18 + 22 / 60), 0.04)], tmat(MID, 1));
    const wait = label("WAITING ALONG THE JERSEY SHORE", V(x(16.4), 0.3, 0), 0.2, "#5F5749", 400); show(wait, 0);
    const storm = []; for (let i = 0; i < 5; i++) { const g = glow("110,102,90"); g.scale.set(1.2, 0.7, 1); g.position.set(x(16.3 + i * 0.4), 2.2 + (i % 2) * 0.3, -1.5); storm.push(g); }
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.6);
      show(m1, ramp(t, b0, b0 + 0.3)); span(ramp(t, b0 + 0.3, b1)); show(wait, ramp(t, b0 + 0.6, b0 + 1.0));
      show(m2, ramp(t, b1, b1 + 0.3));
      storm.forEach((s, i) => { s.material.opacity = 0.5 * ramp(t, 0, 0.4) * (1 - ramp(t, b1 - 0.2, b1 + 0.6)); s.position.x += 0.004; });
      camera.position.set(0.0 + 0.8 * k, 1.3, 11.5 - 0.6 * k); camera.lookAt(0.6 + 0.4 * k, 0.5, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "moor") {
    // a flying moor: ropes dropped high, then the ship winched down to the mast
    grid(-14, 14, -8, 8, 2, 0);
    const mast = new THREE.CylinderGeometry(0.1, 0.42, 2.6, 4, 1, true); mast.translate(4, 1.3, 0); solid(mast);
    const zep = ship(12); zep.rotation.y = Math.PI;
    const ghost = ship(12, { ringMat: tmat(FAINT, 0), faintMat: tmat(FAINT, 0),
      skinMat: new THREE.MeshLambertMaterial({ color: PAPER, transparent: true, opacity: 0, depthWrite: false }) });
    ghost.rotation.y = Math.PI; ghost.position.set(4 - 6 - 0.1, 2.75, 0);
    const H = 12 * 200 / 245;   // 650 ft, to scale with the ship
    zep.position.set(4 - 6 - 1.0, H, 0);
    const nose = () => V(zep.position.x + 6, zep.position.y - 0.2, 0);
    const rope = line([V(0, 0), V(0, 0)], tmat(INK, 1));
    const winch = line([V(0, 0), V(0, 0)], new THREE.LineDashedMaterial({ color: RED, dashSize: 0.18, gapSize: 0.12, transparent: true, opacity: 0 }));
    const t1 = label("ROPES DROPPED HIGH", V(-8.5, H + 1.6, 0), 0.32); const t2 = label("WINCHED DOWN TO THE MAST", V(-8.5, H + 1.05, 0), 0.32, "#C8452F");
    const ft = label("650 FT", V(5.0, H * 0.55, 0), 0.3, "#5F5749", 400); line([V(4.8, 0.02), V(4.8, H - 0.2)], faintMat);
    show(t1, 0); show(t2, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.4), b1 = B(1, D * 0.45), b2 = B(2, D * 0.75);
      const drop = ramp(t, b0, b0 + 0.6), n = nose();
      rope.geometry.setFromPoints([n, V(n.x - 0.5 * drop, n.y - (n.y - 0.02) * drop, 0)]);
      const wv = ramp(t, b1, b1 + 0.4); winch.geometry.setFromPoints([V(n.x - 0.5, 0.02), V(4, 2.7)]); winch.computeLineDistances(); winch.material.opacity = wv;
      const down = ramp(t, b1 + 0.3, b2 + 0.6);
      zep.position.y = H - (H - 2.75) * down * 0.35; zep.position.x = -3 + 0.9 * down * 0.35;   // the start of the winching, not the end
      show(ghost, 0.6 * ramp(t, b2, b2 + 0.4));
      show(t1, ramp(t, b0, b0 + 0.3)); show(t2, ramp(t, b1, b1 + 0.3));
      camera.position.set(1.0 - 1.0 * k, 5.2, 25 - 1.5 * k); camera.lookAt(-0.5, 5.0, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "sturn") {
    // from above: hard left around the field at 7:09, back at 7:11, wind shift and a hard turn at 7:17, S to the mast
    grid(-10, 10, -6, 6, 1, 0);
    const mast = V(2.5, 0, 0.5);
    const m = new THREE.CylinderGeometry(0.12, 0.3, 0.6, 4); m.translate(mast.x, 0.3, mast.z); solid(m); label("MAST", V(mast.x + 0.3, 0.3, mast.z + 0.2), 0.26);
    const curve = new THREE.CatmullRomCurve3([V(-8, 0.2, -4.5), V(-3, 0.2, -3.5), V(1.5, 0.2, -3.8), V(4.0, 0.2, -2.0), V(2.8, 0.2, -0.3),
      V(-0.5, 0.2, -0.8), V(-3.2, 0.2, 1.2), V(-1.2, 0.2, 2.8), V(1.5, 0.2, 1.8), V(2.3, 0.2, 0.7)]);
    const pts = curve.getPoints(300), draw = drawn(pts, tmat(RED, 1));
    const mini = ship(0.9);
    const stops = [[0.27, "7:09", "HARD LEFT"], [0.47, "7:11", "TURNS BACK"], [0.72, "7:17", "WIND SHIFTS · HARD TURN"]];
    const tags = stops.map(([f, a, s]) => { const p = curve.getPoint(f); const g = new THREE.Group(); scene.add(g);
      g.add(dot(p, RED, 0.08)); label(a, p.clone().add(V(0.2, 0.3, -0.25)), 0.38, "#C8452F", 700, g); label(s, p.clone().add(V(0.2, 0.3, 0.2)), 0.22, "#2A251F", 400, g); show(g, 0); return g; });
    const wind1 = label("WIND", V(-9, 0.3, 4.5), 0.26, "#5F5749", 400);
    return t => {
      const k = ease(t / D), b = [B(0, D * 0.2), B(1, D * 0.45), B(2, D * 0.7)];
      // the path is drawn so the ship reaches each stop on its word
      const fr = [0, ...stops.map(s => s[0]), 0.98], tm = [0, ...b, D - 0.2];
      let f = 0; for (let i = 0; i < tm.length - 1; i++) if (t >= tm[i]) f = fr[i] + (fr[i + 1] - fr[i]) * Math.min(1, (t - tm[i]) / Math.max(0.01, tm[i + 1] - tm[i]));
      draw(f); const p = curve.getPoint(f), d = curve.getTangent(Math.min(0.999, f));
      mini.position.copy(p).setY(0.35); mini.rotation.y = Math.atan2(d.z, -d.x) + 0; mini.rotation.y = -Math.atan2(d.z, d.x) + Math.PI;
      tags.forEach((g, i) => show(g, ramp(t, b[i] - 0.1, b[i] + 0.2)));
      camera.position.set(-1.0 + 0.8 * k, 15.5 - 1.5 * k, 7.5 - 1.0 * k); camera.lookAt(-0.6, 0, -0.4);
      renderer.render(scene, camera);
    };
  }

  if (name === "trim") {
    // the tail too heavy: water ballast three times, then six men sent forward into the nose; three of them die
    grid(-12, 12, -6, 6, 2, -3.2);
    const z = ship(12, { walk: true }); const u = z.userData;
    const drops = [0, 1, 2].map(i => { const g = []; for (let j = 0; j < 30; j++) g.push(new THREE.Vector3()); const geo = new THREE.BufferGeometry().setFromPoints(g);
      const l = new THREE.LineSegments(geo, tmat(BLUE, 0)); z.add(l); return { geo, l, n: 15 }; });
    const men = []; for (let i = 0; i < 6; i++) { const m = new THREE.MeshLambertMaterial({ color: INK, transparent: true }); const p = pawn(m, 0.9, z); p.position.set(u.X(0.62) + i * 0.25, -u.R * 0.62, 0); men.push({ p, m }); }
    const lb = label("WATER BALLAST ×3", V(2.2, -2.3, 0), 0.28, "#5b7fa6"); const lm = label("SIX MEN TO THE NOSE", V(-6.4, 2.0, 0), 0.28); show(lb, 0); show(lm, 0);
    const tilt = label("TAIL-HEAVY", V(3.6, 1.7, 0), 0.3, "#C8452F"); show(tilt, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.2), b1 = B(1, D * 0.3), b2 = B(2, D * 0.6), b3 = B(3, D * 0.85);
      z.rotation.z = -0.09 * ramp(t, 0, 0.6) + 0.04 * ramp(t, b2 + 0.5, b2 + 1.8);
      show(tilt, ramp(t, b0, b0 + 0.3) * (1 - ramp(t, b2, b2 + 0.5)));
      drops.forEach((d, i) => { const t0 = b1 + i * 0.45, pts = [];
        for (let j = 0; j < d.n; j++) { const v = ((t - t0) * 1.4 + j / d.n); const on = t > t0 && v < 1.6 + j / d.n ? 1 : 0; const y = -u.R * 0.6 - v * 2.2;
          pts.push(V(u.X(0.8) + (j % 5) * 0.06, on ? y : -u.R * 0.6, 0), V(u.X(0.8) + (j % 5) * 0.06, on ? y - 0.18 : -u.R * 0.6, 0)); }
        d.geo.setFromPoints(pts); d.l.material.opacity = 0.9 * ramp(t, t0, t0 + 0.1) * (1 - ramp(t, t0 + 1.4, t0 + 1.8)); });
      show(lb, ramp(t, b1, b1 + 0.3) * (1 - ramp(t, b2, b2 + 0.3)));
      show(lm, ramp(t, b2, b2 + 0.3));
      men.forEach((m, i) => { m.p.position.x = u.X(0.62) + i * 0.25 - (u.X(0.62) - u.X(0.1)) * ramp(t, b2 + i * 0.08, b2 + 1.4 + i * 0.08);
        const pale = i % 2 === 0 ? ramp(t, b3, b3 + 0.6) : 0; m.m.color.setHex(INK).lerp(new THREE.Color(PAPER), pale); m.m.opacity = 1 - 0.7 * pale; });
      u.parts.walk.material.opacity = 0.5 * ramp(t, b2, b2 + 0.4);
      show(u.parts.skin, 0.25); show(u.parts.stringers, 0.5);
      camera.position.set(0.5, 0.2 - 0.2 * k, 17 - 1.5 * k); camera.lookAt(0, -0.3, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "flutter") {
    // 7:25: fabric ahead of the upper fin flutters; one man sees a dim blue light along the top
    const z = ship(12); const u = z.userData;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.035, 8, 48), new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0, depthTest: false }));
    ring.position.copy(P(z, 0.78, 1.02)); ring.rotation.x = Math.PI / 2; ring.renderOrder = 12; z.add(ring);
    const flick = []; for (let i = 0; i < 9; i++) { const s = glow("120,160,230", z); s.position.copy(P(z, 0.25 + i * 0.05, 1.03)); s.scale.set(0.8, 0.35, 1); flick.push(s); }
    const l1 = label("7:25 P.M. · FABRIC FLUTTERS", V(-1.0, 2.6, 0), 0.3, "#C8452F"), l2 = label("A DIM BLUE LIGHT ALONG THE TOP", V(-5.8, 2.15, 0), 0.26, "#5b7fa6");
    show(l1, 0); show(l2, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.6);
      ring.material.opacity = ramp(t, b0, b0 + 0.3); ring.scale.setScalar(1 + 0.08 * Math.sin(t * 14) * ramp(t, b0, b0 + 0.3));
      show(l1, ramp(t, b0, b0 + 0.3));
      flick.forEach((s, i) => s.material.opacity = ramp(t, b1, b1 + 0.4) * (0.35 + 0.35 * Math.sin(t * 23 + i * 2.1)));
      show(l2, ramp(t, b1, b1 + 0.3));
      z.rotation.y = -0.25 + 0.12 * k; z.rotation.x = 0.28;
      camera.position.set(0.5, 3.4, 15 - 1.6 * k); camera.lookAt(0, 0.8, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "firespread" || name === "chimney") {
    // fire from the tail forward through cells 1-9, the stern drops, the bow swings up; then the walkway acts
    // as a chimney and fire bursts from the nose (9 of the 12 men in the bow killed)
    grid(-14, 14, -6, 6, 2, -3.0);
    const z = ship(12, { cells: true, walk: true }); const u = z.userData;
    show(u.parts.skin, 0.35);
    const fires = []; for (let i = 0; i < 9; i++) { const c = u.parts.cells.find(c => c.n === i + 1); const s = glow("230,120,60", z);
      s.position.copy(V(u.X((c.x0 + c.x1) / 2), u.R * 0.3, 0)); s.scale.set(1.6, 1.6, 1); fires.push({ c, s }); }
    const pivot = new THREE.Group(); scene.add(pivot); pivot.add(z); z.position.set(-u.X(0.78), 0, 0); pivot.position.set(u.X(0.78), 0.4, 0);
    const jet = glow("240,150,70"); const nine = label("9 OF 12 IN THE BOW KILLED", V(1.5, 6.0, 0), 0.3, "#C8452F"); show(nine, 0);
    const lab = label(name === "firespread" ? "CELLS 1 → 9, TAIL FIRST" : "THE WALKWAY: A CHIMNEY", V(name === "firespread" ? -7.5 : 1.5, name === "firespread" ? 0.2 : 5.4, 0), 0.3); show(lab, 0);
    const full = name === "chimney";
    return t => {
      const k = ease(t / D), b0 = B(0, 0.2), b1 = B(1, D * 0.45), b2 = B(2, D * 0.75);
      const burn = full ? 1 : ramp(t, b0, b1 + 0.6);
      fires.forEach((f, i) => { const v = full ? 1 : ramp(burn, i / 10, i / 10 + 0.15);
        f.c.mat.color.setHex(RED).lerp(new THREE.Color(0xE89A4A), v * 0.5); f.c.mat.opacity = 0.7 * v; f.s.material.opacity = 0.75 * v * (0.85 + 0.15 * Math.sin(t * 19 + i)); });
      pivot.rotation.z = -(full ? 0.62 : 0.62 * ramp(t, b1, b2 + 0.8)); pivot.updateMatrixWorld(true);   // bow up toward 45 degrees
      show(lab, ramp(t, full ? b0 : b0, (full ? b0 : b0) + 0.3));
      if (full) {
        u.parts.walk.material.opacity = ramp(t, b0, b0 + 0.6); u.parts.walk.material.color.setHex(0xE07030);
        const nose = world(z, V(u.X(0.0) - 0.2, 0, 0)); jet.position.copy(nose); const jv = ramp(t, b1, b1 + 0.3);
        jet.material.opacity = jv * (0.8 + 0.2 * Math.sin(t * 25)); jet.scale.set(2.5 * jv, 1.4 * jv, 1);
        show(nine, ramp(t, b2, b2 + 0.3));
      }
      camera.position.set(-0.5 + 1.0 * k, 3.4, 22 - 1.5 * k); camera.lookAt(-0.3, 3.2, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "deckplan") {
    // the passenger deck from above: wind pushes the fire to starboard, the ship rolls that way, a sliding door
    // jams; on the port side almost everyone got out. No figures of the dead.
    const W = 8, Hh = 3.2;
    const box = (x0, z0, x1, z1, mat, y) => line([V(x0, y || 0, z0), V(x1, y || 0, z0), V(x1, y || 0, z1), V(x0, y || 0, z1), V(x0, y || 0, z0)], mat);
    box(-W / 2, -Hh / 2, W / 2, Hh / 2, inkMat);
    line([V(-W / 2, 0, 0), V(-0.6, 0, 0)], faintMat); line([V(0.6, 0, 0), V(W / 2, 0, 0)], faintMat);
    const stb = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.1, Hh / 2 - 0.1), new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0, depthWrite: false }));
    stb.rotation.x = -Math.PI / 2; stb.position.set(0, 0.005, Hh / 4); scene.add(stb);
    label("STARBOARD (RIGHT)", V(-W / 2, 0.05, Hh / 2 + 0.55), 0.28); label("PORT (LEFT)", V(-W / 2, 0.05, -Hh / 2 - 0.35), 0.28);
    const pl = label("ALMOST EVERYONE GOT OUT", V(-2.2, 0.05, -Hh / 4), 0.26); show(pl, 0);
    const wind = new THREE.Group(); scene.add(wind);
    for (let i = 0; i < 3; i++) { const a = V(-2.5 + i * 2.5, 0.06, -Hh / 2 - 1.2); line([a, a.clone().add(V(0, 0, 1.2)), a.clone().add(V(-0.15, 0, 0.95)), a.clone().add(V(0, 0, 1.2)), a.clone().add(V(0.15, 0, 0.95))], tmat(MID, 1), wind); }
    label("WIND", V(3.6, 0.06, -Hh / 2 - 0.9), 0.24, "#5F5749", 400, wind); show(wind, 0);
    const door = new THREE.Group(); scene.add(door); door.position.set(0, 0.02, 0.15);
    line([V(-0.45, 0, 0), V(0.45, 0, 0)], tmat(INK, 1), door); const xx = line([V(-0.25, 0.01, -0.25), V(0.25, 0.01, 0.25)], tmat(RED, 0), door);
    const xx2 = line([V(-0.25, 0.01, 0.25), V(0.25, 0.01, -0.25)], tmat(RED, 0), door);
    const dl = label("DOOR JAMMED", V(0.55, 0.05, 0.55), 0.24, "#C8452F"); show(dl, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.35), b2 = B(2, D * 0.6), b3 = B(3, D * 0.85);
      show(wind, ramp(t, b0, b0 + 0.3)); wind.position.z = 0.3 * Math.sin(t * 2) * ramp(t, b0, b0 + 0.3);
      stb.material.opacity = 0.35 * ramp(t, b0 + 0.2, b0 + 0.8);
      const roll = 0.12 * ramp(t, b1, b1 + 0.6);
      xx.material.opacity = xx2.material.opacity = ramp(t, b2, b2 + 0.2); show(dl, ramp(t, b2, b2 + 0.3)); show(pl, ramp(t, b3, b3 + 0.3));
      scene.rotation.x = roll;
      camera.position.set(0.0, 9.5 - 0.6 * k, 4.2 - 0.4 * k); camera.lookAt(0, 0, 0.1);
      renderer.render(scene, camera);
    };
  }

  if (name === "spah") {
    // Joseph Späh: window smashed with his movie camera, hung from the ledge, let go at about 20 feet
    grid(-6, 6, -3, 3, 0.8, 0);
    const wall = new THREE.Group(); scene.add(wall);
    const Hw = 6.1 * 12 / 245 * 20; // not used for scale; the 20 ft is a label
    const wy = 3.6;
    const panel = new THREE.PlaneGeometry(5, 1.6); const pm = new THREE.Mesh(panel, paperMat()); pm.position.set(0, wy + 0.4, -0.05); wall.add(pm);
    wall.add(new THREE.LineSegments(new THREE.EdgesGeometry(panel), inkMat)); wall.children[1].position.copy(pm.position);
    const win = []; for (let i = 0; i < 3; i++) { const x = -1.5 + i * 1.5; const w = line([V(x - 0.55, wy), V(x + 0.55, wy), V(x + 0.6, wy + 0.8), V(x - 0.6, wy + 0.8), V(x - 0.55, wy)], inkMat, wall); win.push(w); }
    const crack = []; for (let i = 0; i < 5; i++) crack.push(line([V(0, wy + 0.4), V(Math.cos(i * 1.3) * 0.45, wy + 0.4 + Math.sin(i * 1.3) * 0.35)], tmat(RED, 0), wall));
    const man = pawn(new THREE.MeshLambertMaterial({ color: INK }), 1.6); man.position.set(0, wy + 0.2, 0.2);
    const ruler = line([V(1.6, 0.02, 0.3), V(1.6, wy, 0.3)], tmat(RED, 0)); const rl = label("~20 FT", V(1.75, wy / 2, 0.3), 0.3, "#C8452F"); show(rl, 0);
    const ll = label("JOSEPH SPÄH, ACROBAT", V(-4.5, wy + 1.5, 0), 0.28); show(ll, 0);
    const helper = pawn(new THREE.MeshLambertMaterial({ color: INK, transparent: true, opacity: 0 }), 1.6); helper.position.set(3.5, 0, 0.6);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.35), b2 = B(2, D * 0.6), b3 = B(3, D * 0.8);
      crack.forEach(c => c.material.opacity = ramp(t, b0, b0 + 0.1)); show(ll, ramp(t, 0, 0.3));
      const hang = ramp(t, b1, b1 + 0.4), fall = ramp(t, b2, b2 + 0.45);
      man.position.y = wy + 0.2 - 0.95 * hang - (wy - 0.75) * fall * fall; man.rotation.z = hang * 0.0;
      ruler.material.opacity = ramp(t, b2 - 0.3, b2); show(rl, ramp(t, b2 - 0.3, b2));
      helper.children.forEach(c => c.material.opacity = ramp(t, b3 - 0.2, b3 + 0.2));
      helper.position.x = 3.5 - 3.1 * ramp(t, b3, b3 + 0.6); const carry = ramp(t, b3 + 0.6, D);
      if (carry > 0) { man.position.set(0.4 + 3.5 * carry, 0.55, 0.6); man.rotation.z = Math.PI / 2; helper.position.x = 0.4 + 3.5 * carry; }
      camera.position.set(-2.4 + 1.6 * k, 2.6, 10.5 - 1.0 * k); camera.lookAt(0.4, 2.0, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "franz") {
    // Werner Franz, 14: a water tank above him split and put out the fire around him; he dropped through a hatch,
    // ran, turned back because the wind pushed the fire that way, and walked away unhurt. Where he stood is not drawn.
    grid(-6, 6, -3, 4, 0.7, 0);
    const deck = new THREE.Group(); scene.add(deck);
    const floor = new THREE.BoxGeometry(5, 0.08, 2.4); floor.translate(-1.2, 2.2, 0); solid(floor, null, deck);
    const hatch = line([V(-0.4, 2.25, -0.4), V(0.4, 2.25, -0.4), V(0.4, 2.25, 0.4), V(-0.4, 2.25, 0.4), V(-0.4, 2.25, -0.4)], tmat(RED, 0), deck);
    const halves = [0, 1].map(i => { const geo = new THREE.CylinderGeometry(0.45, 0.45, 1.4, 28, 1, false, i * Math.PI, Math.PI); geo.rotateZ(Math.PI / 2);
      const g = solid(geo); g.position.set(0, 4.4, 0); return g; });
    label("WATER TANK", V(0.85, 4.75, 0), 0.26);
    const boy = pawn(new THREE.MeshLambertMaterial({ color: INK }), 1.8); boy.position.set(0, 2.26, 0);
    const name = label("WERNER FRANZ, 14", V(0.6, 3.25, 0.2), 0.24, "#5F5749", 400);
    const fires = []; for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; const s = glow("200,69,47"); s.position.set(Math.cos(a) * 0.9, 2.55 + 0.2 * (i % 3), Math.sin(a) * 0.6); fires.push(s); }
    const N = 120, wpos = new Float32Array(N * 6); const wgeo = new THREE.BufferGeometry(); wgeo.setAttribute("position", new THREE.BufferAttribute(wpos, 3));
    const wmat = tmat(0x5F5749, 0); scene.add(new THREE.LineSegments(wgeo, wmat));
    let a = 3; const rnd = () => (a = (a * 16807) % 2147483647) / 2147483647; const seeds = []; for (let i = 0; i < N; i++) seeds.push([(rnd() - 0.5) * 1.3, (rnd() - 0.5) * 0.8, rnd()]);
    const windL = label("WIND", V(2.6, 0.4, 1.6), 0.24, "#5F5749", 400); show(windL, 0);
    const wind = line([V(1.4, 0.3, 1.4), V(3.2, 0.3, 1.4), V(2.95, 0.3, 1.25), V(3.2, 0.3, 1.4), V(2.95, 0.3, 1.55)], tmat(MID, 0));
    const ok = label("UNHURT", V(-3.6, 0.9, 0.2), 0.3, "#2A251F"); show(ok, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.6), b1 = B(1, D * 0.45), b2 = B(2, D * 0.6), b3 = B(3, D * 0.75), b4 = B(4, D * 0.9);
      const open = ramp(t, b0, b0 + 0.3); halves[0].rotation.x = -0.5 * open; halves[1].rotation.x = 0.5 * open;
      const wet = ramp(t, b0 + 0.3, b0 + 1.2);
      fires.forEach((s, i) => { s.material.opacity = ramp(t, 0, 0.3) * (1 - wet) * (0.85 + 0.15 * Math.sin(t * 17 + i)); s.scale.setScalar(0.9 * (1 - 0.5 * wet)); });
      for (let i = 0; i < N; i++) { const [x, zz, ph] = seeds[i]; const v = ((t - b0) * 1.6 + ph) % 1; const on = t > b0 && t < b1 ? 1 : 0; const y = 4.1 - v * 1.85;
        wpos.set([x * (0.6 + v), on ? y : -9, zz * (0.6 + v), x * (0.6 + v), on ? y + 0.2 : -9, zz * (0.6 + v)], i * 6); }
      wgeo.attributes.position.needsUpdate = true; wmat.opacity = 0.8 * ramp(t, b0, b0 + 0.15);
      hatch.material.opacity = ramp(t, b1 - 0.3, b1);
      const drop = ramp(t, b1, b1 + 0.35); let x = 0, y = 2.26 - 2.26 * drop * drop;
      const run = ramp(t, b2, b2 + 0.8), back = ramp(t, b3, b4 + 0.6);
      x = 2.0 * run - 5.0 * back; boy.position.set(x, y, 0); name.position.set(x + 0.6, y + 1.0, 0.2);
      wind.material.opacity = 0.8 * ramp(t, b3 - 0.2, b3 + 0.2); show(windL, ramp(t, b3 - 0.2, b3 + 0.2));
      show(ok, ramp(t, b4, b4 + 0.3));
      halves.forEach(hh => show(hh, 1 - ramp(t, b1 + 0.5, b1 + 1.0)));
      camera.position.set(-0.8 + 0.2 * k, 3.0 - 0.6 * ramp(t, b1, b2), 9.5 + 0.8 * ramp(t, b1, b2)); camera.lookAt(-0.3 * ramp(t, b2, D), 2.0 - 0.9 * ramp(t, b1, b2), 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "static") {
    // skin insulated from the frame; ropes earth the frame, not the skin; a spark jumps the gap into leaking hydrogen
    grid(-10, 10, -5, 5, 1, -2.6);
    const frame = new THREE.Group(); scene.add(frame);
    for (let i = 0; i < 9; i++) { const x = -6 + i * 1.5; line([V(x, -0.6), V(x, 0.6)], inkMat, frame); if (i < 8) { line([V(x, 0.6), V(x + 1.5, 0.6)], inkMat, frame); line([V(x, -0.6), V(x + 1.5, -0.6)], inkMat, frame); line([V(x, -0.6), V(x + 1.5, 0.6)], faintMat, frame); } }
    const skin = new THREE.Mesh(new THREE.PlaneGeometry(13, 0.12), new THREE.MeshBasicMaterial({ color: 0xB9B3A6 })); skin.position.set(0, 1.15, 0); scene.add(skin);
    line([V(-6.5, 1.09), V(6.5, 1.09)], inkMat); line([V(-6.5, 1.21), V(6.5, 1.21)], inkMat);
    for (let i = 0; i < 6; i++) line([V(-5.4 + i * 2.2, 0.62), V(-5.4 + i * 2.2, 1.09)], new THREE.LineDashedMaterial({ color: MID, dashSize: 0.05, gapSize: 0.05 })).computeLineDistances();
    label("SKIN", V(-7.6, 1.55, 0), 0.28); label("METAL FRAME", V(-7.6, -0.75, 0), 0.28);
    const ins = label("INSULATED FROM EACH OTHER", V(-2.4, 1.6, 0), 0.24, "#5F5749", 400); show(ins, 0);
    const plus = []; for (let i = 0; i < 14; i++) { const l = label("+", V(-6.2 + i * 0.95, 1.5, 0), 0.32, "#C8452F"); show(l, 0); plus.push(l); }
    const fplus = []; for (let i = 0; i < 9; i++) { const l = label("+", V(-5.8 + i * 1.45, 0, 0.2), 0.26, "#C8452F"); show(l, 0); fplus.push(l); }
    const rope = drawn([V(-6, -0.6), V(-6.3, -1.6), V(-6.6, -2.58)], tmat(INK, 1));
    const ground = label("ROPE TOUCHES THE GROUND", V(-7.0, -2.3, 0.3), 0.22, "#5F5749", 400); show(ground, 0);
    const spark = new THREE.Group(); scene.add(spark); const sp = []; let y = 1.09, xx = 4.2;
    for (let i = 0; i < 6; i++) { const ny = y - 0.09; sp.push(V(xx, y), V(xx + (i % 2 ? 0.12 : -0.12), ny)); y = ny; xx += (i % 2 ? 0.12 : -0.12); }
    const sparkL = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(sp), tmat(0x2a4fd0, 0)); spark.add(sparkL);
    const sg = glow("120,160,240"); sg.position.set(4.2, 0.85, 0.1);
    const h2 = glow("200,69,47"); h2.position.set(4.6, 0.85, 0.1); const h2l = label("LEAKING HYDROGEN", V(3.4, 2.2, 0), 0.24, "#C8452F"); show(h2l, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.4), b2 = B(2, D * 0.65), b3 = B(3, D * 0.85);
      show(ins, ramp(t, b0, b0 + 0.3)); plus.forEach((p, i) => show(p, ramp(t, 0.1 + i * 0.03, 0.4 + i * 0.03)));
      rope(ramp(t, b1 - 0.2, b1 + 0.3)); show(ground, ramp(t, b1, b1 + 0.3));
      const earth = ramp(t, b1 + 0.3, b1 + 0.9); fplus.forEach((p, i) => show(p, ramp(t, 0.2, 0.5) * (1 - earth)));
      const s = ramp(t, b2, b2 + 0.1) * (1 - ramp(t, b2 + 0.6, b2 + 1.0)); sparkL.material.opacity = s; sg.material.opacity = s; sg.scale.setScalar(1.2);
      const fire = ramp(t, b3 - 0.2, b3 + 0.4); h2.material.opacity = 0.35 + 0.6 * fire; h2.scale.set(1.6 + 2.0 * fire, 1.0 + 1.6 * fire, 1); show(h2l, ramp(t, b3 - 0.4, b3));
      camera.position.set(-0.2 + 0.6 * k, 0.6, 17.5 - 1.0 * k); camera.lookAt(0.0 + 0.3 * k, 0.0, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "capacitor") {
    // the painted skin kept storing charge, like a capacitor, through the four minutes from 7:21 to 7:25
    const bar = new THREE.Group(); scene.add(bar);
    line([V(-4, 0), V(4, 0), V(4, 0.5), V(-4, 0.5), V(-4, 0)], inkMat, bar);
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.42), new THREE.MeshBasicMaterial({ color: RED })); fill.position.set(-4, 0.25, -0.01); bar.add(fill);
    label("CHARGE ON THE SKIN", V(-4, 0.95, 0), 0.28);
    const c21 = label("7:21", V(-4.25, -0.5, 0), 0.3); const c25 = label("7:25", V(3.7, -0.5, 0), 0.3, "#C8452F");
    const clk = label("7:21", V(-0.45, 1.6, 0), 0.5);
    const clks = ["7:21", "7:22", "7:23", "7:24", "7:25"].map((s, i) => { const l = label(s, V(-0.45, 1.6, 0), 0.5, i === 4 ? "#C8452F" : "#2A251F"); show(l, 0); return l; }); show(clk, 0);
    const spark = glow("120,160,240"); spark.position.set(4.1, 0.25, 0.1);
    const cap = label("LIKE A CAPACITOR", V(-1.9, -1.2, 0), 0.3, "#5F5749", 400); show(cap, 0);
    // capacitor symbol: two plates
    const sym = new THREE.Group(); scene.add(sym); sym.position.set(-6.2, 0.25, 0);
    line([V(-0.8, 0), V(-0.1, 0)], inkMat, sym); line([V(0.1, 0), V(0.8, 0)], inkMat, sym); line([V(-0.1, -0.4), V(-0.1, 0.4)], inkMat, sym); line([V(0.1, -0.4), V(0.1, 0.4)], inkMat, sym); show(sym, 0);
    return t => {
      const k = ease(t / D), b0 = B(0, 0.2), b1 = B(1, D * 0.55), end = Math.min(D - 0.4, Math.max(b1 + 1.2, D * 0.8));
      const f = ramp(t, b0, end); fill.scale.x = Math.max(0.001, 8 * f); fill.position.x = -4 + 4 * f;
      const i = Math.min(4, Math.floor(f * 4.999)); clks.forEach((l, j) => show(l, j === i ? 1 : 0));
      show(cap, ramp(t, b1, b1 + 0.3)); show(sym, ramp(t, b1, b1 + 0.3));
      spark.material.opacity = ramp(t, end, end + 0.08) * (0.7 + 0.3 * Math.sin(t * 40)); spark.scale.setScalar(1.8);
      camera.position.set(-0.4 + 0.4 * k, 0.6, 11 - 0.8 * k); camera.lookAt(0, 0.4, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "people") {
    // 97 on board: 36 passengers and 61 crew; 35 died, 13 passengers and 22 crew; the dead fade on "Sixty-two"
    const pw = new THREE.CylinderGeometry(0.08, 0.11, 0.3, 14); pw.translate(0, 0.15, 0);
    const hd = new THREE.SphereGeometry(0.075, 14, 10); hd.translate(0, 0.38, 0);
    const figs = [];
    const group = (n, cols, x0, died, seed) => {
      const idx = [...Array(n).keys()]; let a = seed;
      for (let i = n - 1; i > 0; i--) { a = (a * 16807) % 2147483647; const j = a % (i + 1); [idx[i], idx[j]] = [idx[j], idx[i]]; }
      const dead = new Set(idx.slice(0, died));
      for (let i = 0; i < n; i++) { const mat = new THREE.MeshLambertMaterial({ color: INK, transparent: true }); const g = new THREE.Group();
        g.add(new THREE.Mesh(pw, mat)); g.add(new THREE.Mesh(hd, mat)); g.position.set(x0 + (i % cols) * 0.36, 0, Math.floor(i / cols) * 0.4 - 1.0); scene.add(g);
        figs.push({ mat, dead: dead.has(i) }); }
    };
    group(36, 6, -3.4, 13, 11); group(61, 9, 0.1, 22, 29);
    label("PASSENGERS · 36", V(-3.45, 0.55, -2.0), 0.24); label("CREW · 61", V(0.05, 0.55, -2.0), 0.24);
    for (let i = -12; i <= 12; i++) line([V(i * 0.6, 0, -4), V(i * 0.6, 0, 5)], faintMat);
    const n97 = label("97 ON BOARD", V(-2.6, 0.6, 2.4), 0.36); const n62 = label("62 SURVIVED", V(-2.6, 0.6, 2.4), 0.36, "#C8452F"); show(n62, 0);
    const dead = figs.filter(f => f.dead);
    return t => {
      const k = ease(t / D), b1 = B(1, D * 0.6);
      dead.forEach((f, i) => { const v = ramp(t, b1 + i * 0.03, b1 + 0.4 + i * 0.03); f.mat.color.setHex(INK).lerp(new THREE.Color(PAPER), v); f.mat.opacity = 1 - 0.75 * v; });
      show(n97, 1 - ramp(t, b1, b1 + 0.3)); show(n62, ramp(t, b1, b1 + 0.3));
      camera.position.set(-0.5 + 0.5 * k, 6.6 - 0.5 * k, 7.4 - 0.4 * k); camera.lookAt(0, 0, 0.4);
      renderer.render(scene, camera);
    };
  }

  if (name === "ropes" || name === "theories" || name === "cameras_close") {
    if (name === "cameras_close") { const r = makeScene2(THREE, canvas, width, height, "cameras_end", null);
      return t => r(3.45 * (0.4 + 0.6 * t / D)); }
    const r = makeScene2(THREE, canvas, width, height, name, null, opts);
    return r;
  }
  throw new Error("unknown scene " + name);
}
