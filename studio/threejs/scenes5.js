// Toon scenes (names t_*): Lakehurst 1936-37 as a lit, outlined cartoon world, with the presenter (a drawn
// 1937 newsreel cameraman, no real person) living in it. Kit in toon.js. Badges are DOM over the canvas,
// pinned to 3D points. Every fact shown is a claim in episodes/hindenburg_1937/chapters/ch01_four_cameras/script.json.

function makeScene5(THREE, canvas, width, height, name, opts) {
  const K = makeToonKit(THREE);
  const D = opts.dur, beats = opts.beats || [];
  const B = (i, d) => (beats[i] !== undefined ? beats[i] : d);
  const ease = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  const ramp = (t, a, b) => ease((t - a) / (b - a));
  const pop = (t, a, d) => { const k = Math.max(0, Math.min(1, (t - a) / (d || 0.35))); return k <= 0 ? 0 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2) * 0 ; };
  const back = (t, a, d) => { const k = Math.max(0, Math.min(1, (t - a) / (d || 0.35))); const c = 1.7; return k === 0 ? 0 : 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
  const V = (x, y, z) => new THREE.Vector3(x, y, z || 0);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 4000);

  // sky: a vertical gradient on the background, evening over New Jersey
  const sky = (top, mid, low) => { scene.background = K.tex(8, 512, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, top); gr.addColorStop(0.55, mid); gr.addColorStop(1, low); c.fillStyle = gr; c.fillRect(0, 0, w, h); }); };
  const hemi = new THREE.HemisphereLight(0xDDE6FF, 0x6E6A4E, 1.3); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xFFF2DC, 2.6); sun.position.set(-30, 50, 30); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.02;
  const sc = sun.shadow.camera; sc.left = -20; sc.right = 20; sc.top = 20; sc.bottom = -20; sc.near = 1; sc.far = 200;
  scene.add(sun); scene.add(sun.target);
  const shadowBox = (cx, cz, r) => { sun.target.position.set(cx, 0, cz); sun.position.set(cx - 30, 50, cz + 30); sc.left = sc.bottom = -r; sc.right = sc.top = r; sc.updateProjectionMatrix(); };

  // ground: the airfield, mown stripes on a canvas texture
  const field = (size, rep) => {
    const t = K.tex(512, 512, (c, w, h) => { c.fillStyle = "#86A35C"; c.fillRect(0, 0, w, h);
      for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? "rgba(255,255,220,0.07)" : "rgba(40,60,20,0.05)"; c.fillRect(0, i * h / 8, w, h / 8); }
      let a = 3; const r = () => (a = (a * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 900; i++) { c.fillStyle = r() > 0.5 ? "rgba(60,90,40,0.25)" : "rgba(200,210,140,0.25)"; c.fillRect(r() * w, r() * h, 2, 5); } }, [rep, rep]);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(size, size), K.mat(0xFFFFFF, { map: t, rim: 0 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g); return g;
  };

  // DOM badges in the reference's spirit, our colours: cream card, navy edge, red number
  const hud = document.getElementById("hud");
  const style = document.createElement("style");
  style.textContent = `.tb{position:absolute;background:#FFF6E4;color:#1F2547;border:.13em solid #1F2547;border-radius:.45em;padding:.18em .6em .22em;
    font-family:IB;white-space:nowrap;box-shadow:0 .14em 0 #1F2547;transform-origin:50% 100%}
    .tb b{color:#D9433A} .tb small{font-size:.55em;margin-left:.25em} .tb.big{font-size:1.7em} .tb i{display:inline-block;width:.13em;height:1em;background:#1F2547;margin:0 .45em;vertical-align:-.15em}`;
  document.head.appendChild(style);
  const badge = cls => { const d = document.createElement("div"); d.className = "tb " + (cls || ""); d.style.opacity = 0; hud.appendChild(d);
    return (html, p3, s, dx, dy) => { if (!(s > 0.003)) { d.style.opacity = 0; return; }
      camera.updateMatrixWorld(); const v = p3.clone().project(camera);
      d.style.left = ((v.x + 1) / 2 * width + (dx || 0) * width / 1280) + "px"; d.style.top = ((1 - v.y) / 2 * height + (dy || 0) * height / 720) + "px";
      d.style.opacity = Math.min(1, s * 3); d.innerHTML = html; d.style.transform = `translate(-50%, -100%) scale(${s})`; }; };
  const count = (a, b, f) => Math.round(a + (b - a) * Math.max(0, Math.min(1, f)));

  // ------------------------------------------------------------------------------------------------
  if (name === "t_open") {
    // Lakehurst, evening: four newsreel cameras on the field, pointed at the sky; he runs the nearest one
    sky("#4B5C9A", "#9DB2D6", "#F3D9A8");
    field(400, 40); scene.fog = new THREE.Fog(0xE9D6B4, 60, 320);
    shadowBox(0, -2, 14);
    // the big hangar on the horizon and the mooring mast
    const hangarTex = K.tex(1024, 256, (c, w, h) => { c.fillStyle = "#A9B3C8"; c.fillRect(0, 0, w, h); c.strokeStyle = "rgba(40,50,80,0.25)"; c.lineWidth = 3;
      for (let i = 1; i < 12; i++) { c.beginPath(); c.moveTo(0, i / 12 * h); c.lineTo(w, i / 12 * h); c.stroke(); } });
    const hangar = K.solid(new THREE.CylinderGeometry(14, 14, 90, 48, 1, false, -Math.PI / 2, Math.PI), 0xFFFFFF, { map: hangarTex, line: 0.25, shadow: false });
    hangar.rotation.z = Math.PI / 2; hangar.rotation.y = 0.35; hangar.position.set(-55, 0, -120); hangar.scale.y = 1; scene.add(hangar);
    const mast = new THREE.Group(); scene.add(mast); mast.position.set(30, 0, -70);
    const mast1 = K.solid(new THREE.CylinderGeometry(0.6, 1.8, 22, 4), 0xB7463C, { line: 0.12 }); mast1.position.y = 11; mast.add(mast1);
    const mastTop = K.solid(new THREE.CylinderGeometry(1.2, 1.2, 1.4, 16), 0x3A3F5A, { line: 0.1 }); mastTop.position.y = 22.5; mast.add(mastTop);
    const ship = K.airship(70); ship.position.set(-8, 24, -95); ship.rotation.y = 0.25; ship.rotation.z = 0.03; scene.add(ship);
    const clouds = [[-60, 38, -160, 9, 3], [20, 44, -170, 11, 5], [70, 30, -150, 8, 9], [-20, 52, -200, 12, 11]].map(([x, y, z, s, sd]) => { const c = K.cloud(s, sd); c.position.set(x, y, z); scene.add(c); return c; });
    // the crews
    const man = K.cameraman(); man.position.set(0.55, 0, 0.6); man.rotation.y = -0.5; scene.add(man);
    const pods = [[-0.6, 0, 0.0, 0.1], [4.2, 0, -5.5, -0.2], [-5.0, 0, -7.5, 0.25], [9, 0, -12, -0.3]].map(([x, y, z, ry]) => {
      const p = K.tripod(); p.position.set(x, y, z); p.rotation.y = Math.PI - 0.55 + ry; p.userData.head.rotation.x = -0.45; scene.add(p); return p; });
    const looks = [{ coat: 0x8A5A3B, scarf: 0xE2B33C, cap: 0x3D3F55 }, { coat: 0x3D4B78, scarf: 0xE8E1CF, cap: 0x6B5443 }, { coat: 0xC9962F, scarf: 0x2F8C83, cap: 0x4A3B33 }];
    const crew = [[4.7, -4.7], [-5.5, -6.8], [9.7, -11.3]].map(([x, z], i) => { const m = K.cameraman(looks[i]); m.position.set(x, 0, z); m.rotation.y = Math.PI - 0.5 + i * 0.2; m.scale.setScalar(1); scene.add(m); return m; });
    const bCams = badge("big"), bShip = badge();
    return t => {
      const k = ease(t / D), b0 = B(0, 0.15), b1 = B(1, D * 0.5), b2 = B(2, D * 0.85);
      pods.forEach((p, i) => { const s = back(t, b0 + i * 0.16, 0.35); p.scale.setScalar(Math.max(0.001, s)); K.spinReels(p, t); });
      crew.forEach((m, i) => { const s = back(t, b0 + (i + 1) * 0.16, 0.35); m.scale.setScalar(Math.max(0.001, s)); K.pose(m, { t: t + i, lookUp: 0.6, crank: 1, seed: i * 1.7 }); });
      const nCams = pods.filter((p, i) => t > b0 + 0.08 + i * 0.16).length;
      ship.position.x = -8 + t * 1.2;
      camera.position.set(3.0 - 1.4 * k, 1.5 + 0.4 * k, 6.8 + 2.2 * k); camera.lookAt(0.2 - 0.6 * k, 2.4 + 1.2 * k, -6);
      K.pose(man, { t, lookUp: 0.2 + 0.8 * ramp(t, b1 - 0.3, b1 + 0.2), turn: 0.5 * (1 - ramp(t, b1 - 0.3, b1 + 0.2)), point: -ramp(t, b1, b1 + 0.3), pointUp: 1,
        surprise: ramp(t, b2, b2 + 0.15), crank: 1 - ramp(t, b1 - 0.4, b1), seed: 0.7 });
      K.spinReels(pods[0], t * (1 - ramp(t, b1 - 0.4, b1)));
      bCams(`<b>${nCams}</b> CAMERA${nCams === 1 ? "" : "S"}`, V(2.2, 3.4, -4), back(t, b0, 0.35) * (1 - ramp(t, b1 - 0.1, b1 + 0.2)));
      bShip("HINDENBURG", ship.position.clone().add(V(0, 8, 0)), back(t, b1, 0.35));
      renderer.render(scene, camera);
    };
  }

  // a warm studio set for the explainer scenes: a wooden floor and a cream backdrop
  const studio = () => {
    sky("#F6E7C8", "#F1DDB8", "#E8CFA2");
    const wood = K.tex(512, 512, (c, w, h) => { c.fillStyle = "#C99A62"; c.fillRect(0, 0, w, h);
      for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? "rgba(90,50,20,0.10)" : "rgba(255,240,200,0.08)"; c.fillRect(0, i * h / 8, w, h / 8);
        c.strokeStyle = "rgba(70,40,20,0.35)"; c.lineWidth = 2; c.beginPath(); c.moveTo(0, i * h / 8); c.lineTo(w, i * h / 8); c.stroke(); } }, [10, 10]);
    const f = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), K.mat(0xFFFFFF, { map: wood, rim: 0 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f);
    scene.fog = new THREE.Fog(0xF1DDB8, 14, 34); hemi.intensity = 1.9;
    return f;
  };

  if (name === "t_scale") {
    // he stands under it, life size; the camera pulls back until all 245 m are in frame (and its shadow on the grass)
    sky("#4B5C9A", "#9DB2D6", "#F3D9A8"); field(3000, 300); scene.fog = new THREE.Fog(0xE9D6B4, 300, 1400);
    shadowBox(0, -20, 150); sun.shadow.mapSize.set(4096, 4096);
    const ship = K.airship(245); ship.position.set(0, 42, -25); scene.add(ship);
    [[-200, 120, -500, 40, 3], [150, 140, -520, 50, 5], [380, 90, -480, 35, 9]].forEach(([x, y, z, sz, sd]) => { const c = K.cloud(sz, sd); c.position.set(x, y, z); scene.add(c); });
    const man = K.cameraman(); man.position.set(-70, 0, 0); man.rotation.y = 0.35; scene.add(man);
    const tp = K.tripod(); tp.position.set(-71.2, 0, -0.4); tp.rotation.y = Math.PI + 0.6; tp.userData.head.rotation.x = -0.6; scene.add(tp);
    // a red measuring tape on the grass, under the ship
    const tape = K.solid(new THREE.BoxGeometry(245, 0.08, 3), 0xD9433A, { line: false, shadow: false }); tape.position.set(0, 0.05, 8); tape.receiveShadow = true; scene.add(tape);
    const ticks = []; for (let i = 0; i <= 10; i++) { const tk = K.solid(new THREE.BoxGeometry(0.8, 0.12, i % 5 ? 3 : 5), 0xFFF6E4, { line: false, shadow: false }); tk.position.set(-122.5 + i * 24.5, 0.07, 8); scene.add(tk); ticks.push(tk); }
    const bLen = badge("big"), bMan = badge();
    const c0 = V(-67.4, 1.3, 4.4), l0 = V(-70, 2.6, -8), c1 = V(-30, 70, 300), l1 = V(0, 22, 0);
    return t => {
      const b0 = B(0, D * 0.33), b1 = B(1, D * 0.7);
      const f = Math.pow(ramp(t, 0.3, D - 0.1), 2.0);
      camera.position.copy(c0).lerp(c1, f); camera.lookAt(l0.clone().lerp(l1, Math.pow(f, 0.6)));
      camera.fov = 58 - 24 * Math.pow(f, 0.5); camera.updateProjectionMatrix();
      const r = ramp(t, b0 - 0.1, b1 + 0.2);
      tape.scale.x = Math.max(0.001, r); tape.position.x = -122.5 + 122.5 * r; ticks.forEach((tk, i) => tk.visible = r > i / 10 - 0.001);
      K.pose(man, { t, lookUp: 1, surprise: ramp(t, 0.05, 0.3), turn: -0.2, seed: 1.3, point: ramp(t, 0.6, 1.0) * 0.8, pointUp: 1 });
      bLen(`<b>${count(0, 245, r)}</b><small>m</small>`, V(Math.min(40, -122.5 + 245 * r), 0, 8), back(t, b0 - 0.1, 0.35), 0, -14);
      bMan("HIM", man.position.clone().add(V(0, 2.2, 0)), back(t, b0 + 0.3, 0.35) * 0.8);
      renderer.render(scene, camera);
    };
  }

  if (name === "t_skeleton" || name === "t_cells") {
    // a lecture next to a cut-open model: metal rings, sixteen gas bags lit one by one, then the cotton skin closes over
    studio(); shadowBox(0, 0, 10);
    const L = 11, R = L * (41.2 / 245) / 2, X = x => (x - 0.5) * L;
    const hr = x => x <= 0 || x >= 1 ? 0 : x < 0.36 ? Math.sqrt(Math.max(0, 1 - ((0.36 - x) / 0.36) ** 2)) : Math.max(0, 1 - ((x - 0.36) / 0.64) ** 2.1);
    const model = new THREE.Group(); model.position.set(-1.2, 2.3, 0); scene.add(model);
    const stand = [-0.25, 0.25].map(x => { const s1 = K.solid(new THREE.CylinderGeometry(0.06, 0.06, 2.3 - 0.2, 12), 0x6B5443, { line: 0.02 }); s1.position.set(X(x + 0.5) * 0.6 - 1.2, 1.1, 0); scene.add(s1); return s1; });
    const ringX = []; for (let i = 0; i <= 16; i++) ringX.push(0.04 + i * (0.955 - 0.04) / 16);
    const rings = ringX.map(x => { const r = K.solid(new THREE.TorusGeometry(Math.max(0.05, hr(x) * R), 0.035, 8, 48), 0x8E97A8, { line: 0.015 }); r.rotation.y = Math.PI / 2; r.position.x = X(x); model.add(r); return r; });
    const keel = K.solid(new THREE.CylinderGeometry(0.03, 0.03, L * 0.92, 8), 0x8E97A8, { line: 0.012 }); keel.rotation.z = Math.PI / 2; keel.position.y = -R * 0.85; model.add(keel);
    const cells = []; for (let i = 0; i < 16; i++) { const x0 = ringX[i] + 0.004, x1 = ringX[i + 1] - 0.004, xm = (x0 + x1) / 2;
      const m = K.mat(0xEADFC4, { rim: 0.4 }); const c = new THREE.Mesh(K.S(1, 28, 18), m); c.castShadow = true; K.outline(c, 0.03);
      c.scale.set((x1 - x0) * L * 0.5, hr(xm) * R * 0.9, hr(xm) * R * 0.9); c.position.x = X(xm); model.add(c); cells.push({ c, m, n: 16 - i }); }
    const fins = []; for (let k = 0; k < 4; k++) { const sh = new THREE.Shape([[X(0.83), 0], [X(0.9), R * 0.95], [X(0.985), R * 0.95], [X(0.985), 0]].map(([x, y]) => new THREE.Vector2(x, y)));
      const g = new THREE.ExtrudeGeometry(sh, { depth: 0.04, bevelEnabled: false }); g.translate(0, R * 0.3, -0.02);
      const f = K.solid(g, 0xC9CDD5, { line: 0.012 }); const h = new THREE.Group(); h.rotation.x = k * Math.PI / 2; h.add(f); model.add(h); fins.push(h); }
    const prof = []; for (let i = 80; i >= 0; i--) { const x = i / 80; prof.push(new THREE.Vector2(Math.max(0.001, hr(x) * R * 1.08 + 0.02), (0.5 - x) * L)); }
    const skinMat = K.mat(0xE7E2D6, { transparent: true, opacity: 0, rim: 0.6 });
    const skin = new THREE.Mesh(new THREE.LatheGeometry(prof, 64), skinMat); skin.rotation.z = Math.PI / 2; model.add(skin);
    const man = K.cameraman(); man.position.set(4.4, 0, 1.6); man.rotation.y = -0.5; man.scale.setScalar(1.3); scene.add(man);
    const bBags = badge("big"), bTag = badge(), bSkin = badge();
    if (name === "t_cells") {   // what filled those bags was hydrogen: the full frame, the bags turn red
      const bH = badge("big");
      return t => {
        const k = ease(t / D), bh = B(0, D * 0.6);
        cells.forEach((c, i) => { c.c.scale.x = (ringX[i + 1] - ringX[i]) * L * 0.5;
          c.m.color.setHex(0xEADFC4).lerp(new THREE.Color(0xE0533B), ramp(t, bh - 0.5 + (15 - i) * 0.03, bh + (15 - i) * 0.03)); });
        model.rotation.y = -0.2 + 0.25 * k; model.rotation.x = 0.08;
        camera.position.set(1.0 + 0.5 * k, 3.2, 11.5 - 1.0 * k); camera.lookAt(0.2, 2.0, 0);
        K.pose(man, { t, lookX: -0.8, turn: -0.4, surprise: ramp(t, bh, bh + 0.15), point: -0.6 * (1 - ramp(t, bh, bh + 0.3)), pointUp: 0.3, seed: 0.5 });
        bH("<b>HYDROGEN</b>", model.localToWorld(V(X(0.5), R + 0.3, 0)), back(t, bh, 0.35));
        renderer.render(scene, camera);
      };
    }
    return t => {
      const k = ease(t / D), b0 = B(0, 0.3), b1 = B(1, D * 0.45), b2 = B(2, D * 0.8);
      rings.forEach((r, i) => r.scale.setScalar(Math.max(0.001, back(t, b0 - 0.35 + i * 0.03, 0.3))));
      keel.visible = t > b0 - 0.3; fins.forEach(f => f.scale.setScalar(Math.max(0.001, back(t, b0 + 0.2, 0.4))));
      const lit = i => ramp(t, b1 - 0.15 + i * 0.065, b1 + 0.0 + i * 0.065);
      cells.forEach((c, i) => { const v = lit(15 - i); c.c.scale.x = Math.max(0.001, v) * (ringX[i + 1] - ringX[i]) * L * 0.5; c.c.visible = v > 0.01;
        c.m.color.setHex(0xEADFC4).lerp(new THREE.Color(0xE9A23B), ramp(t, b1 - 0.15 + (15 - i) * 0.065, b1 + 0.3 + (15 - i) * 0.065) * (1 - ramp(t, b2 - 0.3, b2))); });
      const n = cells.filter((c, i) => lit(15 - i) > 0.5).length;
      skinMat.opacity = 0.97 * ramp(t, b2, b2 + 0.6); skin.visible = skinMat.opacity > 0.01;
      model.rotation.y = -0.45 + 0.3 * k; model.rotation.x = 0.08;
      camera.position.set(2.2 + 0.6 * k, 3.0 - 0.3 * k, 13.5 - 1.2 * k); camera.lookAt(0.6, 1.8, 0);
      K.pose(man, { t, point: -ramp(t, b0 - 0.2, b0 + 0.2) * 0.9, pointUp: 0.3, lookX: -0.6, turn: -0.3, surprise: ramp(t, b1 + 0.9, b1 + 1.1) * (1 - ramp(t, b2, b2 + 0.2)), seed: 2.1 });
      bTag("METAL RINGS", model.localToWorld(V(X(0.25), R + 0.3, 0)), back(t, b0, 0.35) * (1 - ramp(t, b1 - 0.3, b1 - 0.1)));
      bBags(`<b>${n}</b> GAS BAGS`, model.localToWorld(V(X(0.5), R + 0.3, 0)), back(t, b1 - 0.2, 0.35) * (1 - ramp(t, b2 - 0.1, b2 + 0.1)));
      bSkin("COTTON SKIN", model.localToWorld(V(X(0.5), R + 0.3, 0)), back(t, b2 + 0.1, 0.35));
      renderer.render(scene, camera);
    };
  }

  if (name === "t_decks") {
    // a doll's-house cut through the passenger decks: rooms light up as they are named; he walks to the smoking room
    studio(); shadowBox(0, 0, 8);
    const W = 8, H = 1.25, Dp = 2.6, house = new THREE.Group(); scene.add(house);
    const slab = y => { const s1 = K.solid(K.rbox(W, 0.12, Dp, 0.04), 0xE9DCC2, { line: 0.02, receive: true }); s1.position.set(0, y, 0); house.add(s1); return s1; };
    slab(0.0); slab(H + 0.06); slab(2 * H + 0.12);
    const wallBack = K.solid(new THREE.BoxGeometry(W, 2 * H + 0.12, 0.08), 0xD8C6A3, { line: 0.02, receive: true }); wallBack.position.set(0, H + 0.06, -Dp / 2); house.add(wallBack);
    const room = (x0, x1, y, col, items) => { const g = new THREE.Group(); house.add(g);
      const back1 = K.solid(new THREE.BoxGeometry(x1 - x0 - 0.06, H - 0.1, 0.04), col, { line: 0.015, receive: true }); back1.position.set((x0 + x1) / 2, y + H / 2 + 0.06, -Dp / 2 + 0.07); g.add(back1);
      [x0, x1].forEach(x => { const w1 = K.solid(new THREE.BoxGeometry(0.06, H - 0.02, Dp - 0.1), 0xEFE3CC, { line: 0.015, receive: true }); w1.position.set(x, y + H / 2 + 0.06, 0); g.add(w1); });
      items(g, (x0 + x1) / 2, y + 0.06); g.userData.y = y; return g; };
    const table = (g, x, y, z, col) => { const top = K.solid(new THREE.CylinderGeometry(0.28, 0.28, 0.05, 20), col || 0xFFFFFF, { line: 0.012 }); top.position.set(x, y + 0.42, z); g.add(top);
      const leg = K.solid(new THREE.CylinderGeometry(0.03, 0.05, 0.42, 8), 0x6B5443, { line: 0.01 }); leg.position.set(x, y + 0.21, z); g.add(leg); };
    const chair = (g, x, y, z, col) => { const c1 = K.solid(K.rbox(0.22, 0.24, 0.22, 0.04), col, { line: 0.01 }); c1.position.set(x, y + 0.12, z); g.add(c1);
      const c2 = K.solid(K.rbox(0.22, 0.3, 0.06, 0.03), col, { line: 0.01 }); c2.position.set(x, y + 0.36, z - 0.09); g.add(c2); };
    const dining = room(-4, -1.5, H + 0.06, 0xB8463C, (g, x, y) => { [-0.7, 0.5].forEach(dx => { table(g, x + dx, y, 0.1); chair(g, x + dx - 0.38, y, 0.1, 0x6B5443); chair(g, x + dx + 0.38, y, 0.1, 0x6B5443); }); });
    const cabins = room(-1.5, 1.5, H + 0.06, 0x4F6B9A, (g, x, y) => { for (let i = 0; i < 3; i++) { const bed = K.solid(K.rbox(0.7, 0.22, 0.5, 0.05), 0xF6F0E2, { line: 0.01 }); bed.position.set(x - 1 + i, y + 0.11, -0.6); g.add(bed);
      const pil = K.solid(K.rbox(0.18, 0.08, 0.36, 0.03), 0xFFFFFF, { line: 0.008 }); pil.position.set(x - 1.25 + i, y + 0.27, -0.6); g.add(pil);
      const wl = K.solid(new THREE.BoxGeometry(0.04, H - 0.1, 1.1), 0xEFE3CC, { line: 0.01 }); wl.position.set(x - 1.5 + i + 1, y + H / 2, -0.7); if (i < 2) g.add(wl); } });
    const lounge = room(1.5, 4, H + 0.06, 0x2F8C83, (g, x, y) => { const sofa = K.solid(K.rbox(1.3, 0.3, 0.45, 0.08), 0xE2B33C, { line: 0.012 }); sofa.position.set(x, y + 0.15, -0.8); g.add(sofa);
      const back2 = K.solid(K.rbox(1.3, 0.35, 0.12, 0.05), 0xE2B33C, { line: 0.012 }); back2.position.set(x, y + 0.45, -1.0); g.add(back2);
      const piano = K.solid(K.rbox(0.6, 0.55, 0.35, 0.04), 0x3A2F2A, { line: 0.012 }); piano.position.set(x + 0.8, y + 0.28, 0.3); g.add(piano); table(g, x - 0.5, y, 0.4, 0xF6F0E2); });
    const smoke = room(0.3, 2.6, 0, 0x7A2E2A, (g, x, y) => { table(g, x + 0.3, y, -0.2, 0xF6F0E2); chair(g, x - 0.1, y, -0.2, 0xC9962F); chair(g, x + 0.7, y, -0.2, 0xC9962F);
      const tray = K.solid(new THREE.CylinderGeometry(0.07, 0.06, 0.03, 12), 0xB9B9C4, { line: 0.006 }); tray.position.set(x + 0.3, y + 0.46, -0.2); g.add(tray); });
    const door = new THREE.Group(); house.add(door); door.position.set(0.3, 0.06, 0.95);
    const dp = K.solid(K.rbox(0.05, H - 0.2, 0.62, 0.02), 0xC9962F, { line: 0.012 }); dp.position.set(0, (H - 0.2) / 2, -0.31); door.add(dp);
    const rooms = [cabins, dining, lounge, smoke]; rooms.forEach(r => r.scale.setScalar(0.001));
    const man = K.cameraman(); man.scale.setScalar(0.62); scene.add(man);
    const bRoom = [badge(), badge(), badge(), badge()], names = ["CABINS", "DINING ROOM", "LOUNGE", "SMOKING ROOM"], bP = badge();
    const at = [V(0, 2 * H + 0.3, 0), V(-2.75, 2 * H + 0.3, 0), V(2.75, 2 * H + 0.3, 0), V(1.45, H + 0.15, 0.9)];
    return t => {
      const k = ease(t / D), bs = B(3, D * 0.75);
      rooms.forEach((r, i) => { const s1 = back(t, B(i, 0.3 + i * 0.8), 0.4); r.scale.setScalar(Math.max(0.001, s1)); });
      const walk = ramp(t, 0.2, bs - 0.2); man.position.set(-3.4 + 3.3 * walk, 0.06, 0.6);
      door.rotation.y = -1.3 * ramp(t, bs, bs + 0.4);
      if (t < bs - 0.05) { camera.position.set(-0.4 + 0.8 * k, 2.2 - 0.2 * k, 11.0 - 1.0 * k); camera.lookAt(0.0 + 0.3 * k, 1.25, 0); }
      else { const c = ramp(t, bs, D); camera.position.set(-1.5 + 0.2 * c, 1.05, 3.4 - 0.3 * c); camera.lookAt(0.2, 0.65, 0); }
      man.rotation.y = t < bs - 0.2 ? Math.PI / 2 - 0.4 : -0.2;
      K.pose(man, { t, walk: t > 0.2 && t < bs - 0.2 ? 1 : 0, surprise: ramp(t, bs + 0.1, bs + 0.25), lookX: t > bs ? 0.8 : 0, point: ramp(t, bs + 0.15, bs + 0.4) * 0.7, pointUp: 0.2, seed: 0.4 });
      bRoom.forEach((b, i) => b(names[i], at[i], back(t, B(i, 0.3 + i * 0.8) + 0.1, 0.35) * (t < bs - 0.05 ? 1 : 0)));
      bP("SMOKING ROOM · UNDER <b>PRESSURE</b>", V(0.7, 1.25, 0.9), back(t, bs + 0.2, 0.35), 0, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "t_helium") {
    // a gas bag on the floor: helium, which doesn't burn; America wouldn't sell it; rebuilt for hydrogen
    studio(); shadowBox(0, 0, 8);
    const bagMat = K.mat(0xD9DDE6, { rim: 0.7 });
    const bag = new THREE.Mesh(K.S(1.4, 48, 32), bagMat); bag.castShadow = true; K.outline(bag, 0.035); bag.position.set(-0.9, 1.75, 0); scene.add(bag);
    const ropes = [-1, 1].map(s1 => { const r = K.solid(K.cap(0.02, 0.5), 0x8A6A45, { line: 0.008 }); r.position.set(-0.9 + s1 * 0.5, 0.25, 0.3); r.rotation.z = s1 * 0.3; scene.add(r); return r; });
    const sym = K.tex(512, 256, (c, w, h) => { c.fillStyle = "#1F2547"; c.font = `800 ${h * 0.7}px IB`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("He", w / 2, h * 0.55); });
    const sym2 = K.tex(512, 256, (c, w, h) => { c.fillStyle = "#FFF6E4"; c.font = `800 ${h * 0.7}px IB`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("H₂", w / 2, h * 0.55); });
    const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshBasicMaterial({ map: sym, transparent: true })); lab.position.set(-0.9, 1.75, 1.43); scene.add(lab);
    const lab2 = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshBasicMaterial({ map: sym2, transparent: true, opacity: 0 })); lab2.position.set(-0.9, 1.75, 1.44); scene.add(lab2);
    const man = K.cameraman(); man.position.set(1.6, 0, 0.9); man.rotation.y = -0.45; scene.add(man);
    const stampD = document.createElement("div"); stampD.className = "tb"; stampD.style.cssText += ";font-size:2.2em;color:#D9433A;border-color:#D9433A;box-shadow:none;background:rgba(255,246,228,.92);opacity:0";
    stampD.textContent = "US EXPORT BAN"; hud.appendChild(stampD);
    const bGas = badge();
    return t => {
      const k = ease(t / D), b0 = B(0, 0.15), b1 = B(1, D * 0.45), b2 = B(2, D * 0.7);
      const r = ramp(t, b2, b2 + 0.6);
      bagMat.color.setHex(0xD9DDE6).lerp(new THREE.Color(0xE0533B), r); lab.material.opacity = 1 - r; lab2.material.opacity = r;
      const wob = r * Math.sin(t * 14) * 0.02 * (1 - ramp(t, b2 + 0.6, b2 + 1.4));
      bag.scale.set(1 + wob, 1 - wob, 1 + wob); bag.position.y = 1.75 + Math.sin(t * 1.6) * 0.04; lab.position.y = lab2.position.y = bag.position.y;
      man.position.x = 1.6 + 0.7 * ramp(t, b2 + 0.2, b2 + 0.9);
      camera.position.set(0.6 + 0.5 * Math.sin(k * 0.8), 1.9, 8.6 - 0.9 * k); camera.lookAt(0.2, 1.4, 0);
      camera.updateMatrixWorld();
      const s1 = ramp(t, b1, b1 + 0.12), off = 1 - ramp(t, b2 - 0.25, b2);
      const sp = V(-0.9, 1.9, 1.5).project(camera);
      stampD.style.left = ((sp.x + 1) / 2 * width) + "px"; stampD.style.top = ((1 - sp.y) / 2 * height) + "px";
      stampD.style.opacity = s1 * off; stampD.style.transform = `translate(-50%, -50%) rotate(-8deg) scale(${1.6 - 0.6 * s1})`;
      K.pose(man, { t, point: -ramp(t, b0, b0 + 0.3) * (1 - ramp(t, b1 - 0.1, b1 + 0.1)) * 0.8, pointUp: 0.4, lookX: -0.8, turn: -0.2,
        surprise: Math.max(ramp(t, b1, b1 + 0.1) * (1 - ramp(t, b2 - 0.4, b2 - 0.1)), ramp(t, b2 + 0.3, b2 + 0.45)), frown: ramp(t, b2 + 0.3, b2 + 0.5),
        walk: t > b2 + 0.2 && t < b2 + 0.9 ? 0.7 : 0, seed: 1.9 });
      bGas(r > 0.5 ? "<b>HYDROGEN</b>" : "HELIUM · DOESN'T BURN", V(-0.9, 3.25, 0), back(t, 0.05, 0.35) * (1 - s1 * off) + (r > 0.5 ? 0 : 0), 0, 0);
      renderer.render(scene, camera);
    };
  }

  if (name === "t_atl36") {
    // 1936 on a painted map: little airships fly seventeen crossings while the count goes up; then the ten to the US light up
    sky("#F6E7C8", "#F1DDB8", "#E8CFA2"); shadowBox(0, 0, 12);
    const Lb = opts.land.bbox, lat0 = (Lb[1] + Lb[3]) / 2, kx = Math.cos(lat0 * Math.PI / 180), sc1 = 0.16;
    const Pm = (lon, lat, y) => V((lon - (Lb[0] + Lb[2]) / 2) * kx * sc1, y || 0, -(lat - lat0) * sc1);
    const Wm = (Lb[2] - Lb[0]) * kx * sc1, Hm = (Lb[3] - Lb[1]) * sc1;
    const map = K.tex(2048, Math.round(2048 * Hm / Wm), (c, w, h) => {
      c.fillStyle = "#5C9BC4"; c.fillRect(0, 0, w, h);
      for (let i = 0; i < 40; i++) { c.strokeStyle = "rgba(255,255,255,0.06)"; c.lineWidth = 2; c.beginPath(); c.moveTo(0, i / 40 * h); c.lineTo(w, i / 40 * h); c.stroke(); }
      const px = ([lo, la]) => [(lo - Lb[0]) / (Lb[2] - Lb[0]) * w, (Lb[3] - la) / (Lb[3] - Lb[1]) * h];
      c.beginPath(); opts.land.rings.forEach(r => { r.forEach((p, i) => { const [x, y] = px(p); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); });
      c.fillStyle = "#8DBB6A"; c.fill("evenodd"); c.strokeStyle = "#1F2547"; c.lineWidth = 3; c.stroke();
    });
    const table = K.solid(K.rbox(Wm + 0.4, 0.3, Hm + 0.4, 0.1), 0x9C6B3F, { line: 0.03, receive: true }); table.position.y = -0.16; scene.add(table);
    const mapM = new THREE.Mesh(new THREE.PlaneGeometry(Wm, Hm), K.mat(0xFFFFFF, { map, rim: 0 })); mapM.rotation.x = -Math.PI / 2; mapM.position.y = 0.002; mapM.receiveShadow = true; scene.add(mapM);
    const fra = Pm(8.68, 50.11), lak = Pm(-74.33, 40.03), rio = Pm(-43.2, -22.9);
    const pin = (p, col) => { const g = new THREE.Group(); const s1 = K.solid(K.S(0.14), col, { line: 0.02 }); s1.position.y = 0.45; g.add(s1);
      const st = K.solid(new THREE.CylinderGeometry(0.02, 0.02, 0.45, 8), 0x3A3A44, { line: 0.008 }); st.position.y = 0.22; g.add(st); g.position.copy(p); scene.add(g); return g; };
    pin(fra, 0x1F2547); pin(lak, 0xD9433A); pin(rio, 0x1F2547);
    const bF = badge(), bL = badge(), bR = badge();
    const order = "UUBUBUUBUUBUBUUBB", seen = { U: 0, B: 0 }, trips = [];
    for (const ch of order) { const us = ch === "U", n = seen[ch]++, to = us ? lak : rio;
      const mid = fra.clone().add(to).multiplyScalar(0.5); mid.y = (us ? 1.0 : 1.8) + n * 0.22;
      const curve = new THREE.QuadraticBezierCurve3(fra.clone().setY(0.5), mid, to.clone().setY(0.5));
      const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 64, 0.025, 6), K.mat(us ? 0xD9433A : 0x1F2547, { rim: 0 })); tube.geometry.setDrawRange(0, 0); scene.add(tube);
      const zep = K.airship(1.5, { name: false }); scene.add(zep); zep.visible = false;
      trips.push({ us, curve, tube, zep, total: tube.geometry.index.count }); }
    const man = K.cameraman(); man.position.copy(Pm(-55, 8)); man.scale.setScalar(1.25); scene.add(man);
    const bAll = badge("big"), bUs = badge();
    return t => {
      const k = ease(t / D), b0 = B(0, D * 0.37), b1 = B(1, D * 0.68), start = b0 - 1.0, step = 1.5 / 17;
      let n = 0;
      trips.forEach((tr, i) => { const f = ramp(t, start + i * step, start + 0.55 + i * step);
        tr.tube.geometry.setDrawRange(0, Math.floor(tr.total * f / 6) * 6);
        tr.zep.visible = f > 0.01 && f < 0.99; const p = tr.curve.getPoint(Math.min(f, 0.999)), q = tr.curve.getPoint(Math.min(f + 0.01, 1));
        tr.zep.position.copy(p).add(V(0, 0.15, 0)); tr.zep.lookAt(q.add(V(0, 0.15, 0))); tr.zep.rotateY(-Math.PI / 2);
        if (f > 0.98) n++;
        tr.tube.material.opacity = 1; tr.tube.material.transparent = true;
        tr.tube.material.opacity = tr.us ? 1 : 1 - 0.6 * ramp(t, b1, b1 + 0.3); });
      camera.position.set(-1.2 + 0.6 * k, 9.6 - 0.5 * k, 10.4 - 0.5 * k); camera.lookAt(-0.6 + 0.3 * k, 0, -1.3);
      bF("FRANKFURT", fra.clone().setY(0.7), back(t, 0.1, 0.3)); bL("LAKEHURST", lak.clone().setY(0.7), back(t, 0.2, 0.3)); bR("RIO DE JANEIRO", rio.clone().setY(0.7), back(t, 0.3, 0.3));
      bAll(`<b>${n}</b> CROSSINGS <small>1936</small>`, Pm(-28, 18, 0.5), back(t, start, 0.35));
      bUs(`<b>10</b> TO THE UNITED STATES`, Pm(-48, 48, 1.6), back(t, b1, 0.35));
      K.pose(man, { t, point: ramp(t, start, start + 0.4) * 0.8, pointUp: 0.2, lookX: 0.6, turn: 0.3, surprise: ramp(t, b0 + 0.5, b0 + 0.7) * (1 - ramp(t, b1, b1 + 0.2)), seed: 0.2 });
      renderer.render(scene, camera);
    };
  }

  if (name === "t_pencil") {
    // in the lounge: so smooth a pencil could stand on end on a table and wouldn't fall
    sky("#F6E7C8", "#F1DDB8", "#E8CFA2"); shadowBox(0, 0, 5);
    const carpet = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), K.mat(0x7A3E37, { rim: 0 })); carpet.rotation.x = -Math.PI / 2; carpet.receiveShadow = true; scene.add(carpet);
    const wall = K.solid(new THREE.BoxGeometry(12, 4, 0.2), 0xEFE3CC, { line: 0.03, receive: true }); wall.position.set(0, 2, -2.5); scene.add(wall);
    // slanted windows (the ship's lounge windows lean outward) with the sky and clouds going by
    const winSky = K.tex(8, 256, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#6D8FC9"); gr.addColorStop(1, "#CFE0F2"); c.fillStyle = gr; c.fillRect(0, 0, w, h); });
    const outside = new THREE.Mesh(new THREE.PlaneGeometry(40, 14), new THREE.MeshBasicMaterial({ map: winSky })); outside.position.set(0, 3, -12); scene.add(outside);
    const clouds = [0, 1, 2, 3].map(i => { const c = K.cloud(1.2, 3 + i * 4); c.position.set(-8 + i * 5, 2.5 + (i % 2) * 0.8, -9); scene.add(c); return c; });
    // the wall gets three holes: build it as frames instead
    scene.remove(wall);
    const frameMat = 0xEFE3CC;
    [[-6, 4.6], [-1.4, 0.4], [1.0, 0.4], [3.4, 0.4], [6, 4.6]].forEach(([x, w], i) => { const p = K.solid(new THREE.BoxGeometry(i === 0 || i === 4 ? 3.8 : 0.4, 4, 0.2), frameMat, { line: 0.03 }); p.position.set(i === 0 ? -5.2 : i === 4 ? 5.2 : x - 0.2 + 0.2, 2, -2.5); scene.add(p); });
    const sill = K.solid(new THREE.BoxGeometry(12, 1.1, 0.25), frameMat, { line: 0.03 }); sill.position.set(0, 0.55, -2.5); scene.add(sill);
    const lintel = K.solid(new THREE.BoxGeometry(12, 0.8, 0.25), frameMat, { line: 0.03 }); lintel.position.set(0, 3.6, -2.5); scene.add(lintel);
    // table with a cloth, the pencil
    const top = K.solid(new THREE.CylinderGeometry(0.9, 0.9, 0.06, 40), 0xFFFFFF, { line: 0.02, receive: true }); top.position.y = 0.95; scene.add(top);
    const cloth = K.solid(new THREE.CylinderGeometry(0.93, 1.0, 0.25, 40, 1, true), 0xF6F0E2, { line: 0.015 }); cloth.position.y = 0.84; scene.add(cloth);
    const leg = K.solid(new THREE.CylinderGeometry(0.06, 0.1, 0.9, 12), 0x6B5443, { line: 0.015 }); leg.position.y = 0.45; scene.add(leg);
    const pencil = new THREE.Group(); scene.add(pencil);
    const pb = K.solid(new THREE.CylinderGeometry(0.035, 0.035, 0.5, 6), 0xF2C230, { line: 0.008 }); pb.position.y = 0.33; pencil.add(pb);
    const pt = K.solid(new THREE.ConeGeometry(0.035, 0.08, 6), 0xF2D7A8, { line: 0.006 }); pt.rotation.x = Math.PI; pt.position.y = 0.04; pencil.add(pt);
    const er = K.solid(new THREE.CylinderGeometry(0.036, 0.036, 0.06, 12), 0xE98B9B, { line: 0.006 }); er.position.y = 0.61; pencil.add(er);
    const man = K.cameraman(); man.position.set(-1.25, 0, 0.1); man.rotation.y = 0.5; scene.add(man);
    const bOk = badge();
    return t => {
      const k = ease(t / D), b0 = B(0, D * 0.45), b1 = B(1, D * 0.85);
      clouds.forEach((c, i) => c.position.x = ((-8 + i * 5 + t * 0.8 + 10) % 20) - 10);
      const d = ramp(t, b0 - 0.7, b0);
      pencil.position.set(0.1 - 0.45 * (1 - d), 0.98 + 0.45 * (1 - d), 0.15); pencil.visible = t > b0 - 0.75;
      man.position.x = -1.25 - 0.5 * ramp(t, b0 + 0.3, b0 + 1.0);
      const a = -0.35 + 0.45 * k;
      camera.position.set(Math.sin(a) * 4.4 - 0.3, 1.75, Math.cos(a) * 4.4); camera.lookAt(-0.35, 1.15, 0);
      K.pose(man, { t, point: (1 - ramp(t, b0 + 0.1, b0 + 0.4)) * 0.75, pointUp: 0.15, walk: t > b0 + 0.3 && t < b0 + 1.0 ? 0.6 : 0, lookX: 0.7,
        lookUp: -0.3, turn: 0.1, surprise: ramp(t, b1 - 0.3, b1 - 0.15), seed: 0.9 });
      bOk("STILL <b>STANDING</b>", V(0.1, 1.85, 0.15), back(t, b1, 0.35));
      renderer.render(scene, camera);
    };
  }
  throw new Error("unknown toon scene " + name);
}
