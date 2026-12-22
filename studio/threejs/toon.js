// Toon kit for the t_* scenes: real 3D primitives lit in three hard steps (MeshToonMaterial + 3-step gradient),
// a navy inverted-hull outline on every solid, a warm rim light on the lit edge, canvas-drawn textures.
// makeToonKit(THREE) -> { mat, outline, solid, ... , cameraman(), tripod(), airship(), cloud(), pose() }

function makeToonKit(THREE) {
  const NAVY = 0x1F2547;
  const gradient = (() => {
    const v = [92, 170, 255], d = new Uint8Array(v.length * 4);
    v.forEach((x, i) => d.set([x, x, x, 255], i * 4));
    const t = new THREE.DataTexture(d, v.length, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
  })();
  const RIM = new THREE.Color(0xFFF1D2);
  function mat(color, o) {
    o = o || {};
    const m = new THREE.MeshToonMaterial({ color, gradientMap: gradient, map: o.map || null, transparent: !!o.transparent, opacity: o.opacity === undefined ? 1 : o.opacity });
    if (o.emissive) m.emissive = new THREE.Color(o.emissive);
    const rimAmt = o.rim === undefined ? 0.5 : o.rim;
    m.onBeforeCompile = sh => {
      sh.uniforms.rimColor = { value: RIM }; sh.uniforms.rimAmt = { value: rimAmt };
      sh.fragmentShader = "uniform vec3 rimColor; uniform float rimAmt;\n" + sh.fragmentShader.replace("#include <dithering_fragment>",
        `#include <dithering_fragment>
        { vec3 vd = normalize(vViewPosition);
          float r = 1.0 - clamp(dot(normal, vd), 0.0, 1.0);
          float side = clamp(dot(normal, normalize(vec3(-0.55, 0.65, 0.2))) * 1.6 + 0.15, 0.0, 1.0);
          r = smoothstep(0.58, 0.64, r) * side;
          gl_FragColor.rgb = mix(gl_FragColor.rgb, rimColor, r * rimAmt); }`);
    };
    m.customProgramCacheKey = () => "toonrim" + rimAmt;
    return m;
  }
  // inverted hull: the same geometry pushed out along its normals, back faces only, flat navy
  const hullMats = {};
  function hullMat(w) {
    if (hullMats[w]) return hullMats[w];
    const m = new THREE.MeshBasicMaterial({ color: NAVY, side: THREE.BackSide });
    m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", `vec3 transformed = vec3(position) + normal * ${w.toFixed(4)};`); };
    m.customProgramCacheKey = () => "hull" + w;
    return (hullMats[w] = m);
  }
  function outline(mesh, w) { const h = new THREE.Mesh(mesh.geometry, hullMat(w === undefined ? 0.02 : w)); h.castShadow = false; mesh.add(h); return mesh; }
  function solid(geo, color, o) {
    o = o || {};
    const m = new THREE.Mesh(geo, color && color.isMaterial ? color : mat(color, o));
    m.castShadow = o.shadow !== false; m.receiveShadow = !!o.receive;
    if (o.line !== false) outline(m, o.line);
    return m;
  }
  const tex = (w, h, draw, rep) => {
    const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); }
    return t;
  };
  const S = (r, ws, hs) => new THREE.SphereGeometry(r, ws || 32, hs || 20);
  const cap = (r, len) => new THREE.CapsuleGeometry(r, len, 8, 16);
  const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 4, r === undefined ? Math.min(w, h, d) * 0.12 : r);

  // ------------------------------------------------------------------------------------------------
  // the presenter: a 1937 newsreel cameraman. Big head, flat cap, teal coat, red scarf. Pivots: head, armL/R
  // (shoulder) with elbows, legL/R (hip). About 1.7 units tall, feet at y = 0, facing +z.
  const C = { skin: 0xF2C29B, cheek: 0xE98B7B, cap: 0x6B5443, coat: 0x2F8C83, coatDark: 0x24706A, scarf: 0xD9433A,
    trouser: 0x4A3B33, boot: 0x2B2A33, eye: 0xFFFFFF, pupil: 0x1F2547, brow: 0x4A3328 };
  function cameraman(o) {
    o = o || {}; const coatC = o.coat || C.coat, scarfC = o.scarf || C.scarf, capC = o.cap || C.cap;
    const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
    // legs
    const leg = side => { const g = new THREE.Group(); g.position.set(side * 0.13, 0.46, 0);
      const l = solid(cap(0.09, 0.26), C.trouser, { line: 0.018 }); l.position.y = -0.2; g.add(l);
      const b = solid(S(0.12), C.boot, { line: 0.018 }); b.scale.set(1, 0.6, 1.4); b.position.set(0, -0.4, 0.04); g.add(b);
      body.add(g); return g; };
    const legL = leg(-1), legR = leg(1);
    // coat: a turned profile, bell-shaped
    const prof = [[0.0, 0.40], [0.27, 0.40], [0.30, 0.44], [0.27, 0.62], [0.23, 0.82], [0.20, 0.98], [0.10, 1.04], [0.0, 1.05]].map(([r, y]) => new THREE.Vector2(r, y));
    const coat = solid(new THREE.LatheGeometry(prof, 40), coatC, { line: 0.02 }); body.add(coat);
    for (let i = 0; i < 3; i++) { const b = solid(S(0.022, 12, 8), C.coatDark, { line: 0.008 }); b.position.set(0.02, 0.56 + i * 0.13, 0.272 - i * 0.03); body.add(b); }
    const belt = solid(new THREE.TorusGeometry(0.262, 0.022, 8, 40), C.coatDark, { line: 0.01 }); belt.rotation.x = Math.PI / 2; belt.position.y = 0.66; body.add(belt);
    const scarf = solid(new THREE.TorusGeometry(0.15, 0.05, 12, 32), scarfC, { line: 0.014 }); scarf.rotation.x = Math.PI / 2; scarf.position.y = 1.02; body.add(scarf);
    const tail = solid(cap(0.045, 0.18), scarfC, { line: 0.012 }); tail.position.set(-0.1, 0.9, 0.17); tail.rotation.z = 0.25; body.add(tail);
    // head
    const head = new THREE.Group(); head.position.set(0, 1.08, 0); body.add(head);
    const skull = solid(S(0.3), C.skin, { line: 0.02 }); skull.position.y = 0.27; skull.scale.set(1, 0.96, 0.96); head.add(skull);
    [-1, 1].forEach(s => { const e = solid(S(0.07, 16, 12), C.skin, { line: 0.014 }); e.position.set(s * 0.29, 0.25, 0); e.scale.set(0.6, 1, 1); head.add(e); });
    const nose = solid(S(0.045, 16, 12), C.skin, { line: 0.012 }); nose.position.set(0, 0.22, 0.29); head.add(nose);
    const cheekMat = new THREE.MeshBasicMaterial({ color: C.cheek, transparent: true, opacity: 0.55, depthWrite: false });
    [-1, 1].forEach(s => { const c = new THREE.Mesh(new THREE.CircleGeometry(0.05, 20), cheekMat); c.position.set(s * 0.17, 0.17, 0.252); c.rotation.y = s * 0.55; head.add(c); });
    const eyes = [-1, 1].map(s => { const g = new THREE.Group(); g.position.set(s * 0.105, 0.3, 0.245); g.rotation.y = s * 0.28;
      const w = solid(S(0.075, 24, 16), C.eye, { line: 0.012, rim: 0.1 }); w.scale.set(0.9, 1.1, 0.45); g.add(w);
      const p = new THREE.Mesh(S(0.036, 16, 12), new THREE.MeshBasicMaterial({ color: C.pupil })); p.position.z = 0.03; p.scale.set(1, 1, 0.5); g.add(p);
      const hl = new THREE.Mesh(S(0.011, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(0.012, 0.014, 0.05); g.add(hl);
      head.add(g); return { g, w, p, hl }; });
    const brows = [-1, 1].map(s => { const b = solid(cap(0.016, 0.08), C.brow, { line: 0.006, rim: 0 }); b.rotation.z = Math.PI / 2; b.position.set(s * 0.105, 0.42, 0.262); head.add(b); return b; });
    // mouth: a smile (tube along an arc) and an open O
    const smileCurve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-0.06, 0.12, 0.275), new THREE.Vector3(0, 0.08, 0.29), new THREE.Vector3(0.06, 0.12, 0.275));
    const smile = new THREE.Mesh(new THREE.TubeGeometry(smileCurve, 16, 0.011, 8), new THREE.MeshBasicMaterial({ color: 0x5A2A2A })); head.add(smile);
    const mouthO = new THREE.Mesh(S(0.04, 16, 12), new THREE.MeshBasicMaterial({ color: 0x6B2A2A })); mouthO.scale.set(0.8, 1, 0.3); mouthO.position.set(0, 0.11, 0.28); head.add(mouthO);
    // flat cap
    const capG = new THREE.Group(); capG.position.set(0, 0.42, 0.02); capG.rotation.x = -0.12; head.add(capG);
    const crown = solid(S(0.31, 32, 16), capC, { line: 0.016 }); crown.scale.set(1.04, 0.42, 1.08); capG.add(crown);
    const brim = solid(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 32, 1, false, -Math.PI / 2, Math.PI), capC, { line: 0.012 });
    brim.position.set(0, -0.03, 0.2); brim.scale.set(1.1, 1, 0.8); capG.add(brim);
    const btn = solid(S(0.03, 12, 8), capC, { line: 0.008 }); btn.position.y = 0.13; capG.add(btn);
    // arms: shoulder -> upper, elbow -> forearm + hand
    const arm = side => { const sh = new THREE.Group(); sh.position.set(side * 0.27, 0.92, 0); body.add(sh);
      const up = solid(cap(0.065, 0.2), coatC, { line: 0.016 }); up.position.y = -0.14; sh.add(up);
      const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
      const fo = solid(cap(0.06, 0.17), coatC, { line: 0.016 }); fo.position.y = -0.12; el.add(fo);
      const hand = solid(S(0.065, 16, 12), C.skin, { line: 0.014 }); hand.position.y = -0.27; el.add(hand);
      sh.rotation.z = side * 0.12; return { sh, el, hand }; };
    const armL = arm(-1), armR = arm(1);
    root.userData = { body, head, legL, legR, armL, armR, eyes, brows, smile, mouthO, skull };
    root.traverse(o => { if (o.isMesh) o.castShadow = o.material.type !== "MeshBasicMaterial" || o.material.side === THREE.BackSide ? o.castShadow : false; });
    return root;
  }

  // one call per frame. p: {t, walk, lookUp (-1..1), lookX (-1..1), turn (head yaw), surprise (0..1),
  // point (+1 right arm / -1 left arm, amount 0..1), pointUp (0..1 how high), wave, blinkSeed, crank (0..1: cranks the camera)}
  function pose(man, p) {
    const u = man.userData, t = p.t || 0, w = p.walk || 0, ph = t * 8;
    u.legL.rotation.x = Math.sin(ph) * 0.55 * w; u.legR.rotation.x = -Math.sin(ph) * 0.55 * w;
    u.body.position.y = Math.abs(Math.sin(ph)) * 0.05 * w + Math.sin(t * 2.1) * 0.006;
    u.body.rotation.z = Math.sin(ph) * 0.04 * w;
    const sw = Math.sin(ph) * 0.45 * w;
    const pt = p.point || 0, ps = Math.sign(pt), pa = Math.abs(pt), hi = p.pointUp === undefined ? 0.5 : p.pointUp;
    [[u.armL, -1], [u.armR, 1]].forEach(([a, side]) => {
      const pointing = ps === side ? pa : 0;
      a.sh.rotation.x = side > 0 ? sw : -sw;
      a.sh.rotation.z = side * (0.12 + pointing * (1.2 + hi * 1.1));
      a.sh.rotation.x += -pointing * 0.5;
      a.el.rotation.z = side * pointing * 0.15; a.el.rotation.x = -(1 - pointing) * 0.15;
    });
    if (p.wave) { u.armL.sh.rotation.z = -(2.3 + Math.sin(t * 10) * 0.25) * p.wave; }
    if (p.crank) { u.armR.sh.rotation.x = -1.1 * p.crank; u.armR.el.rotation.x = -0.6 * p.crank + Math.sin(t * 9) * 0.5 * p.crank; }
    const up = p.lookUp || 0, lx = p.lookX || 0, s = p.surprise || 0;
    u.head.rotation.x = -up * 0.35; u.head.rotation.y = (p.turn || 0) + lx * 0.25; u.head.rotation.z = (p.tilt || 0) * 0.15;
    const blink = ((t + (p.seed || 0)) % 3.3) < 0.1 && s < 0.5 ? 0.1 : 1;
    u.eyes.forEach(e => { const k = 1 + 0.3 * s; e.g.scale.set(k, k * blink, k);
      e.p.position.x = lx * 0.022; e.p.position.y = up * 0.025; e.hl.position.x = 0.012 + lx * 0.022; e.hl.position.y = 0.014 + up * 0.025;
      const pk = 1 - 0.3 * s; e.p.scale.set(pk, pk, 0.5); });
    u.brows.forEach((b, i) => { const side = i ? 1 : -1; b.position.y = 0.42 + 0.05 * s + 0.02 * up + (p.frown || 0) * -0.02;
      b.rotation.z = Math.PI / 2 + side * (0.25 * s - 0.35 * (p.frown || 0)); });
    u.mouthO.visible = s > 0.35; u.smile.visible = s <= 0.35; u.mouthO.scale.set(0.8, 0.6 + 0.6 * s, 0.3);
  }

  // a hand-cranked newsreel camera on a wooden tripod (~1.5 units to the lens)
  function tripod(o) {
    o = o || {};
    const g = new THREE.Group(), wood = 0x9C6B3F;
    const top = new THREE.Vector3(0, 1.3, 0);
    for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2 + 0.5, foot = new THREE.Vector3(Math.sin(a) * 0.42, 0, Math.cos(a) * 0.42);
      const dir = top.clone().sub(foot), l = solid(cap(0.028, dir.length() - 0.05), wood, { line: 0.012 });
      l.position.copy(top.clone().add(foot).multiplyScalar(0.5)); l.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize()); g.add(l); }
    const headP = solid(new THREE.CylinderGeometry(0.1, 0.12, 0.08, 20), 0x3A3A44, { line: 0.012 }); headP.position.y = 1.32; g.add(headP);
    const hd = new THREE.Group(); hd.position.y = 1.4; g.add(hd);
    const box = solid(rbox(0.32, 0.34, 0.5, 0.04), o.color || 0x34343E, { line: 0.016 }); box.position.set(0, 0.14, 0); hd.add(box);
    const lens = solid(new THREE.CylinderGeometry(0.07, 0.085, 0.16, 20), 0x23232B, { line: 0.012 }); lens.rotation.x = Math.PI / 2; lens.position.set(0, 0.12, 0.32); hd.add(lens);
    const glass = new THREE.Mesh(new THREE.CircleGeometry(0.06, 20), new THREE.MeshBasicMaterial({ color: 0x7FA7C9 })); glass.position.set(0, 0.12, 0.401); hd.add(glass);
    const reels = [];
    [[-0.0, 0.4, -0.06], [0, 0.42, 0.16]].forEach(([x, y, z]) => { const r = solid(new THREE.CylinderGeometry(0.16, 0.16, 0.09, 28), 0x4A4A55, { line: 0.012 });
      r.rotation.z = Math.PI / 2; r.position.set(x, y, z); hd.add(r); reels.push(r); });
    const crank = solid(cap(0.015, 0.1), 0xB9B9C4, { line: 0.006 }); crank.position.set(0.19, 0.1, -0.05); crank.rotation.z = Math.PI / 2; hd.add(crank);
    g.userData = { reels, crank, head: hd };
    return g;
  }
  const spinReels = (tp, t) => tp.userData.reels.forEach(r => r.rotation.x = t * 5);

  // the airship: a turned hull (silver, painted panel lines and the name), four fins, the control car
  function airship(L, o) {
    o = o || {};
    const R = L * (41.2 / 245) / 2, g = new THREE.Group();
    const hr = x => x <= 0 || x >= 1 ? 0 : x < 0.36 ? Math.sqrt(Math.max(0, 1 - ((0.36 - x) / 0.36) ** 2)) : Math.max(0, 1 - ((x - 0.36) / 0.64) ** 2.1);
    const prof = []; for (let i = 80; i >= 0; i--) { const x = i / 80; prof.push(new THREE.Vector2(Math.max(0.0005, hr(x) * R), (0.5 - x) * L)); }   // y rising, so the faces point out
    // lathe UVs: u runs round the hull, v along it (v = 0 at the tail)
    const skinTex = tex(1024, 2048, (c, w, h) => {
      c.fillStyle = "#DADDE3"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(60,66,90,0.22)"; c.lineWidth = 4;
      for (let i = 1; i < 16; i++) { const y = i / 16 * h; c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }   // the rings
      c.strokeStyle = "rgba(60,66,90,0.10)"; c.lineWidth = 3;
      for (let j = 1; j < 24; j++) { const x = j / 24 * w; c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
    });
    const hullGeo = new THREE.LatheGeometry(prof, 64);
    const hull = solid(hullGeo, 0xDADDE3, { map: skinTex, line: L * 0.0025, rim: 0.6 }); hull.rotation.z = Math.PI / 2; g.add(hull);
    const X = x => (x - 0.5) * L;
    const finShape = new THREE.Shape([[X(0.83), 0], [X(0.9), R * 0.95], [X(0.985), R * 0.95], [X(0.985), 0]].map(([x, y]) => new THREE.Vector2(x, y)));
    for (let k = 0; k < 4; k++) { const fg = new THREE.ExtrudeGeometry(finShape, { depth: L * 0.004, bevelEnabled: false }); fg.translate(0, 0, -L * 0.002);
      const f = solid(fg, 0xC9CDD5, { line: L * 0.0012 }); const holder = new THREE.Group(); holder.rotation.x = k * Math.PI / 2 + Math.PI / 4 * 0; holder.add(f);
      f.position.y = hr(0.9) * R * 0.6; g.add(holder); }
    if (o.name !== false) {   // the name on both flanks near the bow: a text decal bent round the hull
      const nt = tex(1024, 160, (c, w, h) => { c.fillStyle = "#B8322C"; c.font = `700 ${h * 0.72}px IB`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("HINDENBURG", w / 2, h * 0.55); });
      const xr = 0.3, rr = R * 1.012, gw = L * 0.13, gh = gw * 160 / 1024;
      [1, -1].forEach(side => { const pg = new THREE.PlaneGeometry(gw, gh, 24, 4), pos = pg.attributes.position;
        for (let i = 0; i < pos.count; i++) { const y = pos.getY(i) + rr * 0.32, a = y / rr; pos.setXYZ(i, pos.getX(i), rr * Math.sin(a), rr * Math.cos(a)); }
        pg.computeVertexNormals();
        const m = new THREE.Mesh(pg, new THREE.MeshBasicMaterial({ map: nt, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
        m.position.x = X(xr); if (side < 0) m.rotation.x = Math.PI; if (side < 0) m.scale.set(-1, -1, 1); g.add(m); });
    }
    const car = solid(rbox(L * 0.05, R * 0.22, R * 0.2, R * 0.06), 0xC9CDD5, { line: L * 0.0012 }); car.position.set(X(0.18), -R * 1.0, 0); g.add(car);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(L * 0.04, R * 0.08), new THREE.MeshBasicMaterial({ color: 0x2B3352 })); win.position.set(X(0.18), -R * 0.98, R * 0.101); g.add(win);
    g.userData = { L, R, X, hull };
    return g;
  }
  // a cloud: a cluster of spheres
  function cloud(s, seed) {
    const g = new THREE.Group(); let a = seed || 7; const rnd = () => (a = (a * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 6; i++) { const r = s * (0.45 + rnd() * 0.4); const m = solid(S(r, 20, 14), 0xFFFFFF, { line: s * 0.04, rim: 0.2, shadow: false });
      m.position.set((i - 2.5) * s * 0.42 + rnd() * s * 0.1, (rnd() - 0.2) * s * 0.3 + (i % 2) * s * 0.12, rnd() * s * 0.2); m.scale.y = 0.8; g.add(m); }
    return g;
  }
  return { NAVY, mat, outline, solid, tex, S, cap, rbox, cameraman, pose, tripod, spinReels, airship, cloud, C };
}
