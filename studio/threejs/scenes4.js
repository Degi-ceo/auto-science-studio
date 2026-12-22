// Presenter scenes (scene names p_*): the same paper-and-ink 3D scenes, now with a guide in them. He is a drawn
// newsreel cameraman of 1937 (presenter.js), an illustration and no real person, who stands at the
// size the scene needs, looks where the story goes and reacts to the number. Numbers count up in badges
// pinned to the 3D point they measure (DOM over the canvas, so they stay sharp). The kit `k` comes from makeScene3.
// Every fact drawn here is a claim in episodes/hindenburg_1937/chapters/ch01_four_cameras/script.json.

function makeScene4(THREE, name, k) {
  const { scene, camera, renderer, D, B, ease, ramp, line, V, solid, label, show, glow, grid, ship, mapFloor, dot, arc,
    drawn, tmat, inkMat, faintMat, paperMat, opts, width, height, INK, RED, MID, PAPER } = k;
  const PK = makePresenterKit(THREE);
  const hud = document.getElementById("hud");
  // a badge pinned to a point in the scene; html may hold <b>number</b> (drawn in amber)
  const badge = cls => {
    const d = document.createElement("div"); d.className = "badge " + (cls || ""); d.style.opacity = 0; hud.appendChild(d);
    return (html, p3, op, dx, dy) => {
      if (!(op > 0.002)) { d.style.opacity = 0; return; }
      const v = p3.clone().project(camera);
      d.style.left = ((v.x + 1) / 2 * width + (dx || 0) * width / 1280) + "px";
      d.style.top = ((1 - v.y) / 2 * height + (dy || 0) * height / 720) + "px";
      d.style.opacity = Math.min(1, op); d.innerHTML = html;
      d.style.transform = `translate(-50%, -100%) translateY(-0.5em) scale(${0.85 + 0.15 * Math.min(1, op)})`;
    };
  };
  const count = (a, b, f) => Math.round(a + (b - a) * Math.max(0, Math.min(1, f)));
  const man = PK.cameraman(); scene.add(man);
  const pose = p => { PK.pose(man, p); PK.face(man, camera); };
  const floorLines = (x0, x1, z0, z1, s, y) => grid(x0, x1, z0, z1, s, y);

  // ---------------------------------------------------------------------------------------------------
  if (name === "p_open") {
    // four cameras were pointed at this airship; he runs one of them
    floorLines(-14, 14, -16, 6, 2, 0);
    const pods = [];
    [[-1.0, 0, 0.2], [3.6, 0, -4.5], [-4.8, 0, -6.5], [7.5, 0, -10]].forEach(([x, y, z], i) => {
      const p = PK.tripod(); p.position.set(x, y, z); p.scale.setScalar(0.9); scene.add(p); pods.push(p); });
    const z = ship(60); z.position.set(-1, 10.5, -60); z.rotation.y = -0.25; z.rotation.z = 0.04;
    man.position.set(0.25, 0, 0.6); man.scale.setScalar(0.85);
    const bCams = badge("big"), bShip = badge();
    return t => {
      const kk = ease(t / D), b0 = B(0, 0.15), b1 = B(1, D * 0.55), b2 = B(2, D * 0.85);
      pods.forEach((p, i) => { const s = ramp(t, b0 + i * 0.18, b0 + 0.2 + i * 0.18); p.scale.setScalar(0.9 * s); p.visible = s > 0.01; });
      const nCams = pods.filter((p, i) => t > b0 + 0.1 + i * 0.18).length;
      camera.position.set(2.6 - 1.2 * kk, 1.5 + 0.3 * kk, 7.5 + 1.5 * kk); camera.lookAt(0.2 - 0.6 * kk, 2.6 + 1.6 * kk, -6);
      PK.pose(man, { t, lookUp: ramp(t, b1 - 0.2, b1 + 0.2), point: -ramp(t, b1, b1 + 0.35) * 1.1, lookX: -0.5 * ramp(t, b1 - 0.2, b1 + 0.2), surprise: ramp(t, b2, b2 + 0.2), seed: 0.7 });
      PK.face(man, camera); pods.forEach(p => PK.face(p, camera));
      bCams(`<b>${nCams}</b> CAMERA${nCams === 1 ? "" : "S"}`, V(1.2, 3.3, -3), ramp(t, b0, b0 + 0.2) * (1 - ramp(t, b1, b1 + 0.3)));
      bShip("HINDENBURG", V(-1, 16.2, -60), ramp(t, b1, b1 + 0.3));
      renderer.render(scene, camera);
    };
  }

  if (name === "p_scale") {
    // he stands under it, life size; the camera pulls back until the whole 245 m is in frame
    floorLines(-160, 160, -100, 60, 10, 0);
    const z = ship(245); z.position.set(0, 42, -30);
    man.position.set(-70, 0, 0); man.scale.setScalar(0.85);
    const rule = drawn([V(-122.5, 0.05, -8), V(122.5, 0.05, -8)], tmat(RED, 1));
    const ticks = []; for (let i = 0; i <= 10; i++) { const x = -122.5 + i * 24.5;
      ticks.push(line([V(x, 0.05, -8), V(x, 0.05, i % 5 ? -5 : -2)], tmat(RED, 0))); }
    const bLen = badge("big"), bMan = badge("flat");
    const c0 = V(-68.2, 1.4, 6.0), l0 = V(-70, 3.6, -10), c1 = V(-15, 50, 275), l1 = V(0, 25, 0);
    return t => {
      const kk = ease(t / D), b0 = B(0, D * 0.33), b1 = B(1, D * 0.7);
      const f = Math.pow(ramp(t, 0.35, D - 0.15), 2.2);
      camera.position.copy(c0).lerp(c1, f); camera.lookAt(l0.clone().lerp(l1, Math.pow(f, 0.6)));
      camera.fov = 54 - 22 * Math.pow(f, 0.5); camera.updateProjectionMatrix();
      camera.updateMatrixWorld();
      const r = ramp(t, b0 - 0.1, b1 + 0.2); rule(r); ticks.forEach((tk, i) => tk.material.opacity = r > i / 10 ? 1 : 0);
      bLen(`<b>${count(0, 245, r)}</b> M`, V(-62 + 62 * Math.min(1, f * 1.5), 0, -8), ramp(t, b0 - 0.1, b0 + 0.2), 0, -10);
      bMan("HIM", man.position.clone().add(V(0, 2.4, 0)), ramp(t, b0 + 0.4, b0 + 0.8));
      PK.pose(man, { t, lookUp: 1, surprise: ramp(t, 0.1, 0.4), lookX: -0.5, seed: 1.3 });
      PK.face(man, camera);
      renderer.render(scene, camera);
    };
  }

  if (name === "p_skeleton") {
    // a lecture next to a model: rings, then sixteen gas bags counted one by one, then the cotton skin
    const z = ship(12, { cells: true, skinMat: new THREE.MeshLambertMaterial({ color: PAPER, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }) });
    const u = z.userData; u.parts.skin.renderOrder = 5; z.position.set(-0.6, 1.0, 0);
    z.traverse(o => { if (o.isLine || o.isLineSegments) o.material = o.material.clone(); });   // each ring fades on its own
    floorLines(-10, 10, -6, 6, 1, -1.9);
    man.position.set(5.2, -1.9, 1.8); man.scale.setScalar(1.25);
    const bBags = badge("big"), bTag = badge();
    return t => {
      const kk = ease(t / D), b0 = B(0, 0.2), b1 = B(1, D * 0.45), b2 = B(2, D * 0.8);
      u.parts.rings.children.forEach((r, i) => show(r, ramp(t, b0 - 0.3 + i * 0.04, b0 + i * 0.04)));
      show(u.parts.stringers, ramp(t, b0 + 0.3, b0 + 0.9) * 0.8); show(u.parts.fins, ramp(t, b0 + 0.5, b0 + 1.0));
      const lit = (i) => ramp(t, b1 - 0.1 + i * 0.07, b1 + 0.05 + i * 0.07);
      u.parts.cells.forEach((c, i) => c.mat.opacity = 0.6 * lit(15 - i));
      const n = u.parts.cells.filter((c, i) => lit(15 - i) > 0.5).length;
      u.parts.skin.material.opacity = 0.9 * ramp(t, b2 + 0.3, b2 + 1.0);
      z.rotation.y = -0.35 + 0.25 * kk; z.rotation.x = 0.1;
      camera.position.set(1.4 + 0.6 * kk, 2.0 - 0.3 * kk, 15.5 - 1.5 * kk); camera.lookAt(1.2, 0.4, 0);
      camera.updateMatrixWorld(); z.updateMatrixWorld();
      bTag("METAL RINGS", V(-3.2, 2.5, 0), ramp(t, b0, b0 + 0.3) * (1 - ramp(t, b1 - 0.3, b1)));
      bBags(`<b>${n}</b> GAS BAGS`, V(-0.6, 3.2, 0), ramp(t, b1 - 0.2, b1 + 0.1));
      PK.pose(man, { t, point: -ramp(t, b0 - 0.2, b0 + 0.2) * (0.55 + 0.25 * ramp(t, b1, b1 + 0.4)), lookX: -0.8, surprise: ramp(t, b1 + 1.0, b1 + 1.2) * (1 - ramp(t, b2 + 0.3, b2 + 0.5)), seed: 2.1 });
      PK.face(man, camera);
      renderer.render(scene, camera);
    };
  }

  if (name === "p_decks") {
    // he walks the lower deck while the rooms above draw in, and stops at the smoking room door
    const W = 7, H1 = 1.1;
    const fl = (y) => solid(new THREE.BoxGeometry(W, 0.06, 2.6), null).position.set(0, y, 0);
    fl(0); fl(H1); fl(2 * H1 + 0.05);
    [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([sx, sz]) => line([V(sx * W / 2, 0, sz * 1.3), V(sx * W / 2, 2 * H1, sz * 1.3)], inkMat));
    const room = (x0, x1, y, txt, col) => {
      const g = new THREE.Group(); scene.add(g);
      const box = new THREE.BoxGeometry(x1 - x0 - 0.08, H1 - 0.12, 2.4); box.translate((x0 + x1) / 2, y + H1 / 2, 0);
      g.add(new THREE.LineSegments(new THREE.EdgesGeometry(box), tmat(col || INK, 1)));
      label(txt, V(x0 + 0.12, y + H1 - 0.28, 1.35), 0.2, col === RED ? "#C8452F" : "#2A251F", 700, g);
      return g;
    };
    const cabins = room(-1.3, 1.3, H1, "CABINS"), dining = room(-3.5, -1.3, H1, "DINING ROOM"), lounge = room(1.3, 3.5, H1, "LOUNGE");
    for (let i = 0; i < 5; i++) line([V(-1.3 + 0.52 * i, H1 + 0.06, -1.2), V(-1.3 + 0.52 * i, 2 * H1 - 0.06, -1.2)], faintMat, cabins);
    const smoke = room(0.4, 2.4, 0, "SMOKING ROOM", RED);
    const door = new THREE.Group(); scene.add(door); door.position.set(0.4, 0.06, 0.6);
    const dgeo = new THREE.BoxGeometry(0.03, H1 - 0.2, 0.55); dgeo.translate(0, (H1 - 0.2) / 2, 0.27); solid(dgeo, null, door);
    const rooms = [cabins, dining, lounge, smoke]; rooms.forEach(r => show(r, 0));
    label("A DECK", V(-W / 2 - 1.2, H1 + 0.45, 1.3), 0.22, "#5F5749", 400); label("B DECK", V(-W / 2 - 1.2, 0.45, 1.3), 0.22, "#5F5749", 400);
    man.scale.setScalar(0.45);
    const bPress = badge();
    return t => {
      const kk = ease(t / D), bs = B(3, D * 0.6);
      rooms.forEach((r, i) => show(r, ramp(t, B(i, 0.3 + i * 0.8), B(i, 0.3 + i * 0.8) + 0.3)));
      const walk = ramp(t, 0.0, bs - 0.15);
      man.position.set(-3.0 + 3.05 * walk, 0.03, 0.75);
      door.rotation.y = Math.sin(Math.max(0, t - bs) * 3) * 0.9 * ramp(t, bs, bs + 0.3);
      camera.position.set(-0.6 + 0.9 * kk, 2.3 - 0.5 * kk, 13.0 - 1.8 * kk); camera.lookAt(-0.2 + 0.4 * kk, 1.0 - 0.2 * kk, 0);
      if (t >= bs - 0.05) {   // cut in close: him at the smoking room door
        const c = ramp(t, bs, D); camera.position.set(1.3 - 0.4 * c, 0.85, 4.6 - 0.6 * c); camera.lookAt(0.75, 0.62, 0); }
      camera.updateMatrixWorld();
      PK.pose(man, { t, walk: t < bs - 0.15 ? 1 : 0, lookUp: t < bs ? 0.6 * ramp(t, 0.5, 1.2) : 0, surprise: ramp(t, bs + 0.1, bs + 0.25), lookX: t > bs ? 1 : 0, point: ramp(t, bs + 0.15, bs + 0.4) * 0.45, seed: 0.4 });
      PK.face(man, camera);
      bPress("UNDER <b>PRESSURE</b>", V(1.4, 0.98, 1.3), ramp(t, bs + 0.1, bs + 0.35));
      renderer.render(scene, camera);
    };
  }

  if (name === "p_helium") {
    // designed for helium, which does not burn; America would not sell it; rebuilt for hydrogen
    floorLines(-8, 8, -4, 4, 1, -1.6);
    const cell = new THREE.Mesh(new THREE.SphereGeometry(1.3, 40, 24), new THREE.MeshLambertMaterial({ color: 0xB9B3A6, transparent: true, opacity: 0.95 }));
    scene.add(cell); const mat = cell.material;
    line((() => { const p = []; for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2; p.push(V(Math.cos(a) * 1.31, Math.sin(a) * 1.31, 0)); } return p; })(), inkMat);
    const he = label("He", V(-0.42, 0.05, 1.4), 0.7), h2 = label("H₂", V(-0.45, 0.05, 1.4), 0.7, "#F4ECDD"); show(h2, 0);
    const stamp = new THREE.Group(); scene.add(stamp);
    const w2 = 2.0, h2s = 0.5, sb = [[-w2, -h2s], [w2, -h2s], [w2, h2s], [-w2, h2s], [-w2, -h2s]].map(([x, y]) => V(x, y, 0));
    const bgm = new THREE.Mesh(new THREE.PlaneGeometry(2 * w2, 2 * h2s), new THREE.MeshBasicMaterial({ color: PAPER, depthTest: false })); bgm.renderOrder = 18; stamp.add(bgm);
    const sl = line(sb, tmat(RED, 1), stamp); sl.renderOrder = 19; sl.material.depthTest = false; label("US EXPORT BAN", V(-1.75, 0.0, 0), 0.42, "#C8452F", 700, stamp);
    stamp.position.set(0, 0.2, 1.6); stamp.rotation.z = 0.12; show(stamp, 0);
    man.position.set(2.5, -1.6, 0.6); man.scale.setScalar(0.85);
    const bGas = badge();
    return t => {
      const kk = ease(t / D), b0 = B(0, 0.15), b1 = B(1, D * 0.45), b2 = B(2, D * 0.7);
      const s = ramp(t, b1, b1 + 0.15); show(stamp, s * (1 - ramp(t, b2 - 0.2, b2 + 0.1))); stamp.scale.setScalar(1 + 0.5 * (1 - s));
      const r = ramp(t, b2, b2 + 0.6);
      mat.color.setHex(0xB9B3A6).lerp(new THREE.Color(RED), r);
      show(he, (1 - r) * (1 - s)); show(h2, r);
      cell.rotation.y = t * 0.3;
      man.position.x = 2.5 + 0.5 * ramp(t, b2 + 0.2, b2 + 0.8);
      camera.position.set(0.9 + 0.6 * Math.sin(kk * 0.8), 0.9, 9.4 - 1.0 * kk); camera.lookAt(0.9, -0.3, 0);
      camera.updateMatrixWorld();
      PK.pose(man, { t, point: -ramp(t, b0, b0 + 0.3) * 0.6 * (1 - ramp(t, b1, b1 + 0.2)), lookX: -1, surprise: ramp(t, b1, b1 + 0.12) * (1 - ramp(t, b2 - 0.4, b2 - 0.1)) + ramp(t, b2 + 0.3, b2 + 0.5),
        walk: t > b2 + 0.2 && t < b2 + 0.8 ? 0.6 : 0, seed: 1.9 });
      PK.face(man, camera);
      bGas(r > 0.5 ? "<b>HYDROGEN</b>" : "HELIUM · DOES NOT BURN", V(0, 1.45, 0), ramp(t, 0.1, 0.4) * (1 - s * (1 - ramp(t, b2 - 0.2, b2)) ) , 0, -6);
      renderer.render(scene, camera);
    };
  }

  if (name === "p_atl36") {
    // 1936: he stands on the map; seventeen crossings count up as they draw, then the ten to America light up
    const Pm = mapFloor(opts.coast, 0.13);
    const fra = Pm(8.68, 50.11), lak = Pm(-74.33, 40.03), rio = Pm(-43.2, -22.9);
    dot(fra, INK, 0.07); dot(lak, RED, 0.08); dot(rio, INK, 0.07);
    label("FRANKFURT", fra.clone().add(V(0.15, 0.25, 0)), 0.24); label("LAKEHURST", lak.clone().add(V(-2.0, 0.25, 0.25)), 0.24);
    label("RIO DE JANEIRO", rio.clone().add(V(0.15, 0.25, 0)), 0.24);
    const arcs = [];
    const order = "UUBUBUUBUUBUBUUBB", seen = { U: 0, B: 0 };   // 10 to the United States, 7 to Brazil, interleaved
    for (const c of order) { const us = c === "U", n = seen[c]++, m = tmat(us ? RED : INK, 0.5);
      arcs.push({ us, m, f: drawn(us ? arc(fra, lak, 0.8 + n * 0.22, 60) : arc(fra, rio, 0.6 + n * 0.22, 60), m) }); }
    man.position.copy(Pm(-58, 6)); man.scale.setScalar(0.95);
    const bAll = badge("big"), bUs = badge();
    return t => {
      const kk = ease(t / D), b0 = B(0, D * 0.37), b1 = B(1, D * 0.68);
      const start = b0 - 1.0, step = 1.5 / 17;
      arcs.forEach((a, i) => a.f(ramp(t, start + i * step, start + 0.35 + i * step)));
      const n = arcs.filter((a, i) => t > start + 0.3 + i * step).length;
      arcs.forEach(a => a.m.opacity = a.us ? 0.5 + 0.5 * ramp(t, b1, b1 + 0.3) : 0.5 - 0.3 * ramp(t, b1, b1 + 0.3));
      camera.position.set(-0.8 + 0.4 * kk, 10.5 - 0.6 * kk, 11.5 - 0.6 * kk); camera.lookAt(-0.6, 0, 1.0);
      camera.updateMatrixWorld();
      bAll(`<b>${n}</b> CROSSINGS · 1936`, Pm(-38, 20, 0.5), ramp(t, start - 0.1, start + 0.2));
      bUs(`<b>10</b> TO THE UNITED STATES`, lak.clone().add(V(0, 0.4, 0)), ramp(t, b1, b1 + 0.3), 70, -16);
      PK.pose(man, { t, point: ramp(t, start, start + 0.4) * (0.5 + 0.3 * ramp(t, b1, b1 + 0.4)), lookX: 0.6, lookUp: 0.3, surprise: ramp(t, b0 + 0.6, b0 + 0.8) * (1 - ramp(t, b1, b1 + 0.2)), seed: 0.2 });
      PK.face(man, camera);
      renderer.render(scene, camera);
    };
  }

  if (name === "p_pencil") {
    // so smooth a pencil could stand on end on a table: he stands it up and steps back
    const top = new THREE.CylinderGeometry(1.6, 1.6, 0.08, 48); solid(top).position.set(0, 1.0, 0);
    const leg = new THREE.CylinderGeometry(0.08, 0.12, 1.0, 12); leg.translate(0, 0.5, 0); solid(leg);
    solid(new THREE.CylinderGeometry(0.6, 0.6, 0.04, 32));
    const pen = new THREE.Group(); scene.add(pen);
    const body = new THREE.CylinderGeometry(0.045, 0.045, 0.85, 6); body.translate(0, 0.425 + 0.08, 0); solid(body, null, pen);
    const tip = new THREE.ConeGeometry(0.045, 0.08, 6); tip.rotateX(Math.PI); tip.translate(0, 0.04, 0); solid(tip, null, pen);
    const wf = [V(-3, 0.6, -2.5), V(3, 0.6, -2.5), V(3.4, 3.2, -3.2), V(-3.4, 3.2, -3.2), V(-3, 0.6, -2.5)]; line(wf, inkMat);
    for (let i = 1; i < 5; i++) { const x = -3 + i * 1.2; line([V(x, 0.6, -2.5), V(x * 1.13, 3.2, -3.2)], inkMat); }
    const clouds = []; for (let i = 0; i < 5; i++) { const g = glow("200,190,170"); g.scale.set(1.4, 0.4, 1); g.position.set(-4 + i * 1.9, 2.3 + (i % 3) * 0.3, -3.6); clouds.push(g); }
    man.scale.setScalar(0.95);
    const bOk = badge();
    return t => {
      const kk = ease(t / D), b0 = B(0, D * 0.4), b1 = B(1, D * 0.82);
      clouds.forEach((c, i) => { c.position.x = ((-4 + i * 1.9 + t * 0.9 + 4.5) % 9) - 4.5; c.material.opacity = 0.45; });
      // the pencil comes down from his hand and stands
      const d = ramp(t, b0 - 0.6, b0);
      pen.position.set(0.2, 1.04 + 0.9 * (1 - d), 0.1);
      man.position.set(-1.0 - 0.55 * ramp(t, b0 + 0.3, b0 + 1.0), 0, -0.6);
      const a = -0.5 + 0.6 * kk;
      camera.position.set(Math.sin(a) * 5.0 - 0.3, 1.95 - 0.1 * kk, Math.cos(a) * 5.0); camera.lookAt(-0.4, 1.4, 0);
      camera.updateMatrixWorld();
      PK.pose(man, { t, point: (1 - ramp(t, b0 + 0.1, b0 + 0.5)) * 0.45, walk: t > b0 + 0.3 && t < b0 + 1.0 ? 0.6 : 0, lookX: 1, lookUp: -0.4,
        surprise: ramp(t, b1, b1 + 0.15), seed: 0.9 });
      PK.face(man, camera);
      bOk("STILL <b>STANDING</b>", V(0.2, 2.05, 0.1), ramp(t, b1, b1 + 0.3));
      renderer.render(scene, camera);
    };
  }
  throw new Error("unknown presenter scene " + name);
}
