// The presenter: a flat, drawn newsreel cameraman of 1937 (an illustration, not a real person) who stands inside
// the 3D scenes at human scale, so the numbers are felt against a body: 245 m of airship over a 1.75 m man.
// Flat cut-out parts (canvas drawings on planes) rigged at the joints; the cut-out turns to face the camera.
// Same paper and ink as the other scenes; colour only on the man and on what the story points at.

function makePresenterKit(THREE) {
  const INK = "#2A251F";
  const COAT = "#4F6378", COAT_D = "#3E4F61", CAP = "#3A332B", SKIN = "#E3B58F", SKIN_D = "#CF9C76",
    TROUSER = "#3F3832", SCARF = "#C8452F", SHOE = "#2A251F";
  const tex = (w, h, draw) => {
    const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d");
    g.lineJoin = "round"; g.lineCap = "round"; draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
  };
  // a part: a plane of size (pw, ph) metres, drawn on a canvas, hung from a pivot at (px, py) of the plane (0..1)
  const part = (pw, ph, px, py, draw, z) => {
    const t = tex(Math.round(pw * 400), Math.round(ph * 400), draw);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph),
      new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, depthWrite: false }));
    m.renderOrder = 8 + Math.round((z || 0) * 500);   // parts layer by draw order, not depth (they are a few mm apart)
    m.position.set((0.5 - px) * pw, (py - 0.5) * ph, 0);   // (px, py): pivot on the drawing, from its top left
    const pivot = new THREE.Group(); pivot.add(m); pivot.position.z = z || 0; return pivot;
  };
  const outline = (g, w) => { g.strokeStyle = INK; g.lineWidth = Math.max(5, w * 0.03); g.stroke(); };
  const fill = (g, col) => { g.fillStyle = col; g.fill(); };

  function cameraman() {
    const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
    // legs (pivot at the hip)
    const leg = side => part(0.2, 0.86, 0.5, 0.04, (g, w, h) => {
      g.beginPath(); g.moveTo(w * 0.22, h * 0.02); g.lineTo(w * 0.8, h * 0.02); g.lineTo(w * 0.74, h * 0.86); g.lineTo(w * 0.26, h * 0.86); g.closePath();
      fill(g, TROUSER); outline(g, w);
      g.beginPath(); g.ellipse(w * (side < 0 ? 0.42 : 0.58), h * 0.91, w * 0.36, h * 0.055, 0, 0, Math.PI * 2); fill(g, SHOE); outline(g, w);
    }, side * 0.002);
    const legL = leg(-1), legR = leg(1); legL.position.set(-0.09, 0.9, -0.01); legR.position.set(0.09, 0.9, -0.012);
    body.add(legL, legR);
    // coat (torso), with a red scarf
    const torso = part(0.62, 0.78, 0.5, 0.0, (g, w, h) => {
      g.beginPath(); g.moveTo(w * 0.2, h * 0.04); g.quadraticCurveTo(w * 0.5, -h * 0.02, w * 0.8, h * 0.04);
      g.lineTo(w * 0.92, h * 0.97); g.lineTo(w * 0.08, h * 0.97); g.closePath(); fill(g, COAT); outline(g, w);
      g.beginPath(); g.moveTo(w * 0.5, h * 0.08); g.lineTo(w * 0.5, h * 0.95); g.strokeStyle = COAT_D; g.lineWidth = w * 0.025; g.stroke();
      for (const y of [0.32, 0.52, 0.72]) { g.beginPath(); g.arc(w * 0.56, h * y, w * 0.025, 0, Math.PI * 2); fill(g, INK); }
      g.beginPath(); g.moveTo(w * 0.08, h * 0.78); g.lineTo(w * 0.92, h * 0.78); g.strokeStyle = COAT_D; g.lineWidth = w * 0.02; g.stroke();
      g.beginPath(); g.ellipse(w * 0.5, h * 0.07, w * 0.27, h * 0.06, 0, 0, Math.PI * 2); fill(g, SCARF); outline(g, w);
      g.beginPath(); g.moveTo(w * 0.36, h * 0.1); g.lineTo(w * 0.31, h * 0.36); g.lineTo(w * 0.42, h * 0.34); g.closePath(); fill(g, SCARF); outline(g, w);
    }, 0.004);
    torso.position.set(0, 1.66, 0); body.add(torso);
    // head: face, cap, ears; eyes and mouth are separate so they can blink, look and open
    const head = new THREE.Group(); head.position.set(0, 1.62, 0.02); body.add(head);
    const face = part(0.4, 0.46, 0.5, 0.92, (g, w, h) => {
      g.beginPath(); g.ellipse(w * 0.5, h * 0.52, w * 0.42, h * 0.42, 0, 0, Math.PI * 2); fill(g, SKIN); outline(g, w);
      g.beginPath(); g.ellipse(w * 0.06, h * 0.55, w * 0.07, h * 0.09, 0, 0, Math.PI * 2); fill(g, SKIN); outline(g, w);
      g.beginPath(); g.ellipse(w * 0.94, h * 0.55, w * 0.07, h * 0.09, 0, 0, Math.PI * 2); fill(g, SKIN); outline(g, w);
      g.beginPath(); g.moveTo(w * 0.5, h * 0.52); g.quadraticCurveTo(w * 0.58, h * 0.66, w * 0.48, h * 0.68); g.strokeStyle = SKIN_D; g.lineWidth = w * 0.03; g.stroke();
      g.beginPath(); g.arc(w * 0.22, h * 0.68, w * 0.06, 0, Math.PI * 2); g.fillStyle = "rgba(200,69,47,0.25)"; g.fill();
      g.beginPath(); g.arc(w * 0.78, h * 0.68, w * 0.06, 0, Math.PI * 2); g.fill();
    });
    head.add(face);
    const cap = part(0.5, 0.26, 0.5, 0.5, (g, w, h) => {
      g.beginPath(); g.moveTo(w * 0.1, h * 0.78); g.quadraticCurveTo(w * 0.18, h * 0.08, w * 0.55, h * 0.1);
      g.quadraticCurveTo(w * 0.9, h * 0.14, w * 0.88, h * 0.72); g.closePath(); fill(g, CAP); outline(g, w);
      g.beginPath(); g.moveTo(w * 0.04, h * 0.8); g.quadraticCurveTo(w * 0.45, h * 0.62, w * 0.98, h * 0.78);
      g.quadraticCurveTo(w * 0.5, h * 0.98, w * 0.04, h * 0.8); fill(g, "#2E2822"); outline(g, w);
      g.beginPath(); g.arc(w * 0.52, h * 0.12, w * 0.04, 0, Math.PI * 2); fill(g, CAP); outline(g, w);
    }, 0.01);
    cap.position.set(0, 0.40, 0); head.add(cap);
    const eye = () => part(0.1, 0.12, 0.5, 0.5, (g, w, h) => {
      g.beginPath(); g.ellipse(w / 2, h / 2, w * 0.42, h * 0.44, 0, 0, Math.PI * 2); fill(g, "#FFFDF6"); outline(g, w);
    }, 0.006);
    const pupil = () => part(0.05, 0.05, 0.5, 0.5, (g, w, h) => { g.beginPath(); g.arc(w / 2, h / 2, w * 0.45, 0, Math.PI * 2); fill(g, INK); }, 0.009);
    const eyeL = eye(), eyeR = eye(), pupL = pupil(), pupR = pupil();
    eyeL.position.set(-0.085, 0.18, 0.006); eyeR.position.set(0.085, 0.18, 0.006); head.add(eyeL, eyeR);
    pupL.position.set(-0.085, 0.18, 0.009); pupR.position.set(0.085, 0.18, 0.009); head.add(pupL, pupR);
    const brow = side => { const b = part(0.1, 0.03, 0.5, 0.5, (g, w, h) => { g.beginPath(); g.moveTo(w * 0.1, h * 0.6); g.quadraticCurveTo(w * 0.5, h * 0.1, w * 0.9, h * 0.6); g.strokeStyle = INK; g.lineWidth = h * 0.45; g.stroke(); }, 0.01);
      b.position.set(side * 0.085, 0.27, 0.01); head.add(b); return b; };
    const browL = brow(-1), browR = brow(1);
    const mouthClosed = part(0.1, 0.04, 0.5, 0.5, (g, w, h) => { g.beginPath(); g.moveTo(w * 0.1, h * 0.3); g.quadraticCurveTo(w * 0.5, h * 0.95, w * 0.9, h * 0.3); g.strokeStyle = INK; g.lineWidth = h * 0.3; g.stroke(); }, 0.01);
    const mouthO = part(0.07, 0.08, 0.5, 0.5, (g, w, h) => { g.beginPath(); g.ellipse(w / 2, h / 2, w * 0.38, h * 0.4, 0, 0, Math.PI * 2); fill(g, "#5A2A22"); outline(g, w); }, 0.01);
    mouthClosed.position.set(0, 0.07, 0.01); mouthO.position.set(0, 0.07, 0.01); head.add(mouthClosed, mouthO);
    // arms (pivot at the shoulder), hands drawn at the end
    const arm = () => part(0.15, 0.7, 0.5, 0.05, (g, w, h) => {
      g.beginPath(); g.moveTo(w * 0.18, h * 0.03); g.lineTo(w * 0.82, h * 0.03); g.lineTo(w * 0.76, h * 0.8); g.lineTo(w * 0.24, h * 0.8); g.closePath(); fill(g, COAT); outline(g, w);
      g.beginPath(); g.arc(w * 0.5, h * 0.88, w * 0.3, 0, Math.PI * 2); fill(g, SKIN); outline(g, w);
    }, 0.012);
    const armL = arm(), armR = arm(); armL.position.set(-0.3, 1.6, 0.012); armR.position.set(0.3, 1.6, 0.014); body.add(armL, armR);
    root.userData = { body, head, legL, legR, armL, armR, eyeL, eyeR, pupL, pupR, browL, browR, mouthClosed, mouthO };
    return root;
  }

  // pose: everything that moves, in one call per frame
  // p: {t, walk (0/1 speed), lookUp (0..1), surprise (0..1), point (-1 left / 1 right, 0..1 amount), wave, turn}
  function pose(man, p) {
    const u = man.userData, t = p.t || 0;
    const w = p.walk || 0, ph = t * 7.5;
    u.legL.rotation.z = Math.sin(ph) * 0.42 * w; u.legR.rotation.z = -Math.sin(ph) * 0.42 * w;
    u.body.position.y = Math.abs(Math.cos(ph)) * 0.04 * w + Math.sin(t * 1.7) * 0.006;
    const swing = Math.sin(ph) * 0.35 * w;
    const pt = p.point || 0, ps = Math.sign(pt) || 1, pa = Math.abs(pt);
    // the pointing arm rises to the side and up; the other hangs
    const up = p.lookUp || 0;
    u.armR.rotation.z = (ps > 0 ? pa * 2.3 : 0) + swing + 0.08;
    u.armL.rotation.z = -(ps < 0 ? pa * 2.3 : 0) - swing - 0.08 - (p.wave ? (1.9 + Math.sin(t * 9) * 0.35) * p.wave : 0);
    u.head.rotation.z = -0.05 * (p.tilt || 0);
    u.head.position.y = 1.62 + up * 0.02;
    const blink = ((t + (p.seed || 0)) % 3.1) < 0.09 ? 0.12 : 1;
    const big = 1 + 0.35 * (p.surprise || 0);
    [u.eyeL, u.eyeR].forEach(e => e.scale.set(big, big * blink, 1));
    [u.pupL, u.pupR].forEach((e, i) => { e.scale.set(big * 0.9, blink * big * 0.9, 1);
      e.position.y = 0.18 + up * 0.035 - (1 - blink) * 0.01; e.position.x = (i ? 0.085 : -0.085) + (p.lookX || 0) * 0.025; });
    [u.browL, u.browR].forEach((b, i) => { b.position.y = 0.27 + 0.04 * (p.surprise || 0) + 0.015 * up; b.rotation.z = (i ? -1 : 1) * 0.15 * (p.surprise || 0); });
    const o = p.surprise || 0; u.mouthO.visible = o > 0.4; u.mouthClosed.visible = o <= 0.4;
  }

  // a newsreel camera on a tripod (a flat cut-out too)
  function tripod() {
    const g = new THREE.Group();
    const legs = part(0.7, 1.25, 0.5, 0.0, (c, w, h) => {
      c.strokeStyle = INK; c.lineWidth = w * 0.035;
      for (const x of [0.08, 0.5, 0.92]) { c.beginPath(); c.moveTo(w * 0.5, h * 0.03); c.lineTo(w * x, h * 0.98); c.stroke(); }
      c.strokeStyle = "#8a6a45"; c.lineWidth = w * 0.022;
      for (const x of [0.08, 0.5, 0.92]) { c.beginPath(); c.moveTo(w * 0.5, h * 0.05); c.lineTo(w * x, h * 0.96); c.stroke(); }
    });
    legs.position.set(0, 1.25, 0); g.add(legs);
    const box = part(0.75, 0.62, 0.5, 1.0, (c, w, h) => {
      c.beginPath(); c.roundRect(w * 0.12, h * 0.42, w * 0.62, h * 0.5, w * 0.04); fill(c, "#3A332B"); outline(c, w);
      c.beginPath(); c.roundRect(w * 0.74, h * 0.55, w * 0.22, h * 0.22, w * 0.03); fill(c, "#2A251F"); outline(c, w);
      for (const x of [0.28, 0.58]) { c.beginPath(); c.arc(w * x, h * 0.26, w * 0.17, 0, Math.PI * 2); fill(c, "#4A423A"); outline(c, w);
        c.beginPath(); c.arc(w * x, h * 0.26, w * 0.04, 0, Math.PI * 2); fill(c, "#8a7f70"); }
      c.beginPath(); c.moveTo(w * 0.14, h * 0.7); c.lineTo(w * 0.02, h * 0.82); c.strokeStyle = INK; c.lineWidth = w * 0.025; c.stroke();
    }, 0.01);
    box.position.set(0, 1.5, 0); g.add(box);
    return g;
  }

  // turn a flat cut-out to face the camera about the vertical only
  const face = (obj, camera) => { const d = camera.position.clone().sub(obj.getWorldPosition(new THREE.Vector3())); obj.rotation.y = Math.atan2(d.x, d.z); };

  return { cameraman, pose, tripod, face, tex, part };
}
