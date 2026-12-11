import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame} from 'remotion';
import {color, font} from '../../theme';
import {useFonts} from '../../fonts';
import {TracedHost} from '../traced/TracedHost';
import {HostPose, Mouth, mouthPath} from '../rig/HostRig';
import {alive, blinkAt, Key, poseAt} from '../rig/motion';
import audio from './seg_audio.json';
import map from './atlantic.json';

// Axolotl pilot, blocks 1-3 (docs/shotlist_axolotl_0-22s.md): real sources and data carry the picture,
// the host comes in for the question, the asides and to point at a source.
const FPS = 30;
const A = 5; // frame on which the voice starts
// Every time literal below is in seconds of the first recording (its word starts are audio.ref);
// warp() moves it to the same place in the recording that is actually used.
const REF = audio.ref as number[];
const NOW = (audio.words as [string, number, number][]).map((w) => w[1]);
const warp = (s: number) => {
  if (s <= REF[0]) return s - REF[0] + NOW[0];
  for (let i = 1; i < REF.length; i++) {
    if (s <= REF[i]) return NOW[i - 1] + ((s - REF[i - 1]) / (REF[i] - REF[i - 1])) * (NOW[i] - NOW[i - 1]);
  }
  return NOW[NOW.length - 1] + (s - REF[REF.length - 1]);
};
const fr = (s: number) => Math.round(warp(s) * FPS) + A;
export const SEG_FRAMES = fr(23.15);
const CUT_REF = [0, 2.3, 3.55, 8.1, 10.25, 11.55, 13.05, 15.2, 17.45, 18.92, 21.25];
const CUT_S = CUT_REF.map(warp);
const CUTS = CUT_REF.map((s, i) => (i === 0 ? 0 : fr(s)));
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.33, 0, 0.2, 1);
const sp = (f: number, cfg: {damping?: number; stiffness?: number; mass?: number} = {}) =>
  spring({frame: f, fps: FPS, config: {damping: 14, stiffness: 170, mass: 0.8, ...cfg}});
const RED = '#C8321E';

// ---------- voice: mouth shapes and loudness ----------
const CUES = audio.cues as [number, number, string][];
const OPEN = audio.open as number[];
const WORDS = audio.words as [string, number, number][];
const env = (t: number) => {
  const i = Math.round(t * audio.rate);
  const g = (k: number) => OPEN[Math.max(0, Math.min(OPEN.length - 1, k))] ?? 0;
  return (g(i - 2) + 2 * g(i) + g(i + 2)) / 4;
};
const speaking = (t: number) => WORDS.some(([, s, e]) => t > s - 0.3 && t < e + 0.3);
// the picture leads the sound by two frames
const mouthNow = (abs: number): {m: Mouth; k: number} => {
  const t = (abs - A + 2) / FPS;
  if (t < 0 || !speaking(t)) return {m: 'smile', k: 1};
  const c = CUES.find((q) => t >= q[0] && t < q[1]);
  const v = !c ? 'X' : c[2] === 'H' ? 'C' : c[2];
  return {m: v as Mouth, k: 0.78 + 0.5 * env(t)};
};

// ---------- captions: 1-3 words, never repeating a stamp that is on screen ----------
type Page = {words: [string, number, number][]; start: number; end: number};
const SOLO = new Set(['34', 'Larvae.']);
const MUTE: [number, number][] = ([[3.55, 5.3], [8.1, 8.7], [15.85, 17.4], [20.5, 21.25]] as [number, number][]).map(([a, b]) => [warp(a), warp(b)]);
const MUTE_NOHOST: [number, number] = [warp(13.05), warp(15.2)];
const PAGES: Page[] = (() => {
  const pages: Page[] = [];
  let cur: [string, number, number][] = [];
  const flush = () => { if (cur.length) pages.push({words: cur, start: cur[0][1], end: cur[cur.length - 1][2]}); cur = []; };
  for (const w of WORDS) {
    const prev = cur[cur.length - 1];
    const txt = cur.map((x) => x[0]).join(' ');
    if (prev && (CUT_S.some((c) => prev[1] < c && c <= w[1] + 0.08) || (txt + ' ' + w[0]).length > 16 || SOLO.has(w[0]))) flush();
    cur.push(w);
    if (/[.,?!]$/.test(w[0]) || cur.length >= 3 || SOLO.has(w[0])) flush();
  }
  flush();
  return pages;
})();
const CAP_Y = [940, 1330, 1420, 1290, 1290, 1330, 1150, 1340, 1290, 1400, 1420];

const Captions: React.FC<{host: boolean}> = ({host}) => {
  const frame = useCurrentFrame();
  const t = (frame - A) / FPS;
  const i = PAGES.findIndex((p, k) => t >= p.start - 0.04 && t < Math.min(p.end + 0.45, PAGES[k + 1]?.start ?? 1e9) - 0.04);
  if (i < 0) return null;
  const page = PAGES[i];
  if (MUTE.some(([a, b]) => page.start >= a && page.start < b)) return null;
  // a caption never hangs over a cut
  if (CUT_S.some((c) => page.start < c - 0.1 && t >= c)) return null;
  if (!host && page.start >= MUTE_NOHOST[0] && page.start < MUTE_NOHOST[1]) return null;
  const shot = CUTS.reduce((acc, c, k) => (frame >= c ? k : acc), 0);
  const p = sp(frame - fr(page.start - 0.04), {damping: 13, stiffness: 220, mass: 0.6});
  return (
    <div style={{position: 'absolute', left: 64, right: 64, top: CAP_Y[shot] - 60, textAlign: 'center', scale: String(0.82 + 0.18 * p)}}>
      {page.words.map((w, k) => (
        <span key={k} style={{fontFamily: font.display, fontWeight: 900, fontSize: 92, letterSpacing: -1, marginRight: k < page.words.length - 1 ? 22 : 0,
          color: t >= w[1] - 0.04 && t < w[2] + 0.1 ? color.accent : color.text, WebkitTextStroke: `14px ${color.bg}`, paintOrder: 'stroke fill'}}>
          {w[0].replace(/[.,]$/, '')}
        </span>
      ))}
    </div>
  );
};

// ---------- shared pieces ----------
const Credit: React.FC<{text: string; y?: number}> = ({text, y = 1448}) => (
  <div style={{position: 'absolute', left: 64, top: y, fontFamily: font.body, fontWeight: 500, fontSize: 24, color: color.text, opacity: 0.7, textShadow: '0 1px 6px rgba(0,0,0,0.95)'}}>{text}</div>
);

// every cut lands a touch too close and settles
const Punch: React.FC<{children: React.ReactNode; amount?: number; drift?: number; dur: number; origin?: string}> = ({children, amount = 0.05, drift = 0.04, dur, origin = '50% 45%'}) => {
  const f = useCurrentFrame();
  const s = 1 + amount * (1 - sp(f, {damping: 20, stiffness: 190})) + drift * (f / dur);
  return <AbsoluteFill style={{scale: String(s), transformOrigin: origin}}>{children}</AbsoluteFill>;
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width="100%" height="100%" style={{position: 'absolute', mixBlendMode: 'overlay', opacity: 0.14}}>
      <filter id="sg"><feTurbulence type="fractalNoise" baseFrequency={0.9} numOctaves={2} seed={Math.floor(f / 2)} /><feColorMatrix type="saturate" values="0" /></filter>
      <rect width="100%" height="100%" filter="url(#sg)" />
    </svg>
  );
};

const Study: React.FC<{dim?: number; blur?: number}> = ({dim = 0.6, blur = 5}) => (
  <>
    <Img src={staticFile('assets/bg/study.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: `blur(${blur}px) brightness(${dim}) saturate(0.9)`, scale: '1.08'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 45% at 12% 48%, rgba(255,170,90,0.28), rgba(255,170,90,0) 70%)'}} />
  </>
);
const Vignette: React.FC = () => <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 75% at 50% 45%, rgba(0,0,0,0) 55%, rgba(3,5,16,0.6) 100%)'}} />;

const Stamp: React.FC<{text: string; at: number; size: number; style?: React.CSSProperties; rot?: number}> = ({text, at, size, style, rot = -5}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const s = interpolate(f, [0, 4], [1.7, 1], {...clamp, easing: Easing.in(Easing.quad)});
  return (
    <div style={{position: 'absolute', fontFamily: font.display, fontWeight: 900, fontSize: size, lineHeight: 1, color: RED, border: `${Math.round(size / 11)}px solid ${RED}`, borderRadius: size / 7,
      padding: `${size * 0.1}px ${size * 0.24}px ${size * 0.06}px`, background: 'rgba(244,241,234,0.93)', letterSpacing: 2, rotate: `${rot}deg`, scale: String(s), opacity: interpolate(f, [0, 2], [0.4, 1], clamp), boxShadow: '0 10px 30px rgba(0,0,0,0.35)', ...style}}>
      {text}
    </div>
  );
};

// ---------- the host ----------
const tracedPose = (keys: Key[], local: number, abs: number, blinks: number[]) => {
  const {m, k} = mouthNow(abs);
  const base = alive(poseAt(keys, local, FPS), abs);
  return {pose: {...base, blink: blinkAt(local, blinks), mouth: m} as HostPose, k};
};

// the traced figure; `height` = drawing pixels the 1920 frame shows, (cx, top) = where the frame sits on the drawing
const Traced: React.FC<{pose: HostPose; k: number; cx: number; top: number; height: number; x?: number; rise?: number}> = ({pose, k: mk, cx, top, height, x = 540, rise = 0}) => {
  const k = 1920 / height;
  return (
    <div style={{position: 'absolute', left: x - cx * k, top: -top * k + rise, width: 751 * k, height: 1700 * k}}>
      <svg viewBox="0 0 751 1700" width={751 * k} height={1700 * k} style={{position: 'absolute', overflow: 'visible', filter: `drop-shadow(${-3 * k}px ${-1 * k}px ${1.5 * k}px rgba(255,190,130,0.55)) drop-shadow(0 ${10 * k}px ${14 * k}px rgba(0,0,0,0.35))`}}>
        <TracedHost pose={pose} mouthScale={mk} />
      </svg>
    </div>
  );
};

// other approved drawings of the host, used whole: blink and mouth are drawn over the art
type Face = {src: string; w: number; h: number; eyes: {cx: number; cy: number; rx: number; ry: number}[]; mouth: {x: number; y: number; s: number; rx: number; ry: number; rot?: number}; skin: string; openArt?: boolean};
const PRESENT: Face = {src: 'assets/host/present.png', w: 1408, h: 1700, skin: '#f8b186',
  eyes: [{cx: 524, cy: 508, rx: 100, ry: 116}, {cx: 822, cy: 503, rx: 80, ry: 110}], mouth: {x: 650, y: 700, s: 1.5, rx: 142, ry: 54}};
const POINT: Face = {src: 'assets/host/point.png', w: 960, h: 1700, skin: '#f9b088', openArt: true,
  eyes: [{cx: 365, cy: 335, rx: 70, ry: 78}, {cx: 578, cy: 335, rx: 60, ry: 74}], mouth: {x: 463, y: 486, s: 1.12, rx: 100, ry: 64}};
const SMUG: Face = {src: 'assets/host/smug.png', w: 916, h: 1700, skin: '#fcad82',
  eyes: [{cx: 208, cy: 508, rx: 84, ry: 72}, {cx: 496, cy: 508, rx: 100, ry: 76}], mouth: {x: 392, y: 660, s: 1.45, rx: 150, ry: 60, rot: -12}};
const IDEA: Face = {src: 'assets/host/idea.png', w: 1297, h: 1700, skin: '#f8ab7d', openArt: true,
  eyes: [{cx: 537, cy: 510, rx: 104, ry: 116}, {cx: 845, cy: 505, rx: 86, ry: 112}], mouth: {x: 668, y: 722, s: 1.6, rx: 138, ry: 78}};
const LINE = '#141a33';

const Drawn: React.FC<{face: Face; scale: number; left: number; top: number; blink: number; abs: number; style?: React.CSSProperties}> = ({face, scale, left, top, blink: b, abs, style}) => {
  const {m, k} = mouthNow(abs);
  const useArt = m === 'smile' || (face.openArt && ['B', 'C', 'D', 'E'].includes(m));
  const mp = useArt ? null : mouthPath(m);
  const id = React.useId().replace(/:/g, '');
  return (
    <div style={{position: 'absolute', left, top, width: face.w * scale, height: face.h * scale, transformOrigin: '50% 100%', filter: `drop-shadow(${-3 * scale}px ${-1 * scale}px ${2 * scale}px rgba(255,190,130,0.55)) drop-shadow(0 ${12 * scale}px ${16 * scale}px rgba(0,0,0,0.35))`, ...style}}>
      <Img src={staticFile(face.src)} style={{position: 'absolute', width: '100%', height: '100%'}} />
      <svg viewBox={`0 0 ${face.w} ${face.h}`} style={{position: 'absolute', width: '100%', height: '100%'}}>
        {b > 0.3 && face.eyes.map((e, i) => (
          <g key={i}>
            <ellipse cx={e.cx} cy={e.cy} rx={e.rx} ry={e.ry} fill={face.skin} />
            <path d={`M ${e.cx - e.rx + 12} ${e.cy + 20} Q ${e.cx} ${e.cy + 62} ${e.cx + e.rx - 12} ${e.cy + 20}`} stroke={LINE} strokeWidth={e.rx * 0.17} strokeLinecap="round" fill="none" />
          </g>
        ))}
        {mp && (
          <g>
            <ellipse cx={face.mouth.x} cy={face.mouth.y} rx={face.mouth.rx} ry={face.mouth.ry} fill={face.skin} />
            <g transform={`translate(${face.mouth.x} ${face.mouth.y}) rotate(${face.mouth.rot ?? 0}) scale(${face.mouth.s} ${face.mouth.s * (mp.open ? k : 1)}) translate(-288 -495)`}>
              {mp.open ? (
                <g>
                  <clipPath id={`${id}m`}><path d={mp.d} /></clipPath>
                  <path d={mp.d} fill="#5b1b26" />
                  <g clipPath={`url(#${id}m)`}>
                    {mp.teeth && <rect x={200} y={440} width={180} height={50} fill="#fff" />}
                    {mp.tongue && <ellipse cx={288} cy={mp.tongue} rx={48} ry={26} fill="#e8736b" />}
                  </g>
                  <path d={mp.d} fill="none" stroke={LINE} strokeWidth={11} strokeLinejoin="round" />
                </g>
              ) : (
                <path d={mp.d} fill="none" stroke={LINE} strokeWidth={12} strokeLinecap="round" />
              )}
            </g>
          </g>
        )}
      </svg>
    </div>
  );
};

// ---------- 1. hook: the animal, then the host with the question ----------
const S1: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const dur = CUTS[1];
  const keys: Key[] = [
    {f: 0, pose: {head: -7, look: [8, -14], turn: 0.3}},
    {f: fr(0.8) - 3, antic: true, pose: {head: 5, look: [0, 0], turn: 0, torso: 1.5}},
    {f: fr(1.75), soft: true, pose: {head: -3, torso: 0}},
  ];
  const {pose, k} = tracedPose(keys, f, g + f, [fr(1.45)]);
  const up = sp(f - fr(0.25), {damping: 13, stiffness: 150});
  const q = sp(f - fr(1.3), {damping: 9, stiffness: 200, mass: 0.6});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Img src={staticFile('assets/b01.jpg')} style={{position: 'absolute', width: '100%', height: '112%', objectFit: 'cover', objectPosition: '48% 0%', transformOrigin: '50% 30%', filter: 'brightness(1.16) contrast(1.06) saturate(1.1)',
        scale: String(interpolate(f, [0, dur], [1.02, 1.14], {...clamp, easing: Easing.out(Easing.quad)})), translate: '0px -150px'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,18,0) 40%, rgba(5,10,18,0.72) 74%, rgba(5,10,18,0.9) 100%)'}} />
      {host && <Traced pose={pose} k={k} cx={375} top={-1060 / (1920 / 2500)} height={2500} x={300} rise={(1 - up) * 1100} />}
      {f >= fr(1.3) && (
        <div style={{position: 'absolute', left: host ? 610 : 400, top: host ? 1010 : 1060, fontFamily: font.display, fontWeight: 900, fontSize: host ? 330 : 420, lineHeight: 1, color: color.accent, WebkitTextStroke: `26px ${color.bg}`, paintOrder: 'stroke fill', rotate: `${12 - 4 * q}deg`, scale: String(q)}}>?</div>
      )}
      <Credit text="Photo: Уткина Дарья / CC BY-SA 4.0" y={170} />
    </AbsoluteFill>
  );
};

// ---------- 2. host aside ----------
const S2: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const nod = Math.sin(Math.PI * Math.min(1, Math.max(0, (f - (fr(2.58) - g) + 2) / 9)));
  const lean = sp(f - (fr(2.93) - g), {damping: 16});
  if (!host) {
    // no host: the same animal, much closer; a new picture from the same source
    const d = CUTS[2] - CUTS[1];
    return (
      <AbsoluteFill style={{background: '#000'}}>
        <Img src={staticFile('assets/b01.jpg')} style={{position: 'absolute', width: '100%', height: '112%', objectFit: 'cover', objectPosition: '48% 0%', transformOrigin: '36% 24%', filter: 'brightness(1.16) contrast(1.06) saturate(1.1)',
          scale: String(2.5 + 0.2 * (1 - sp(f, {damping: 20, stiffness: 190})) + 0.25 * (f / d)), rotate: `${-3 + 2 * (f / d)}deg`, translate: '0px -150px'}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,18,0) 50%, rgba(5,10,18,0.7) 78%, rgba(5,10,18,0.9) 100%)'}} />
        <Credit text="Photo: Уткина Дарья / CC BY-SA 4.0" y={170} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <Punch dur={CUTS[2] - CUTS[1]} amount={0.06} drift={0.05}>
        <Study />
        <Drawn face={PRESENT} scale={0.9} left={-200} top={400} blink={blinkAt(f, [22])} abs={g + f}
          style={{translate: `0px ${16 * nod}px`, rotate: `${-1.2 + 2 * lean + 0.4 * Math.sin((g + f) / 13)}deg`, scale: `${1 + 0.012 * nod} ${1 - 0.016 * nod + 0.004 * Math.sin((g + f) / 14)}`}} />
        <Vignette />
      </Punch>
    </AbsoluteFill>
  );
};

// ---------- 3-5. Paris print, the host points at it, the year rolls back ----------
const S3: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const inn = sp(f, {damping: 17, stiffness: 150});
  const pin = sp(f - L(5.3), {damping: 15, stiffness: 120});
  const zoom = sp(f - L(7.25), {damping: 18, stiffness: 140});
  const roll = sp(f - L(7.72), {damping: 12, stiffness: 180});
  const hostIn = sp(f - L(5.32), {damping: 13, stiffness: 140});
  const nod = Math.sin(Math.PI * Math.min(1, Math.max(0, (f - L(6.26) + 2) / 10)));
  const hk = host ? 1 : 0.35;
  const cx = 540 + 20 * pin * hk, cy = 760 - 170 * pin * hk, sc = 1 - 0.27 * pin * hk;
  const sway = Math.exp(-Math.max(0, f - L(5.3)) / 14) * Math.sin((f - L(5.3)) / 3) * 2.2 * pin;
  const PW = 900, PH = 889 + 250;
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <AbsoluteFill style={{scale: String(1 + 0.55 * zoom), transformOrigin: host ? '60% 42%' : '62% 70%'}}>
        <Study dim={0.42} blur={8} />
        <div style={{position: 'absolute', left: cx - PW / 2, top: cy - PH / 2, width: PW, height: PH, scale: String(sc * (1.5 - 0.5 * inn)), rotate: `${-2 - 2 * pin + sway + 14 * (1 - inn)}deg`, translate: `${(1 - inn) * 900}px 0px`,
          transformOrigin: '50% 0%', background: color.paper, boxShadow: '0 30px 70px rgba(0,0,0,0.6)', filter: `blur(${(1 - inn) * 10}px)`}}>
          <Img src={staticFile('assets/b01s2.jpg')} style={{position: 'absolute', left: 26, top: 26, width: PW - 52, height: 838, objectFit: 'cover', filter: 'sepia(0.25) contrast(1.06)'}} />
          <div style={{position: 'absolute', left: 30, top: 874, fontFamily: font.serif, fontSize: 34, color: color.ink}}>Jardin des Plantes, Paris. Undated 19th-century photograph</div>
          <div style={{position: 'absolute', left: 30, top: 922, fontFamily: font.body, fontWeight: 500, fontSize: 24, color: color.muted}}>Photo: anonymous, Musée Carnavalet / CC0</div>
          <div style={{position: 'absolute', left: PW / 2 - 90, top: -34, width: 180, height: 62, background: 'rgba(233,220,170,0.86)', rotate: '-3deg', boxShadow: '0 4px 10px rgba(0,0,0,0.25)'}} />
          <Stamp text="PARIS" at={L(3.62)} size={118} rot={-5} style={{left: 24, top: 985}} />
          {f >= L(4.42) && (
            <div style={{position: 'absolute', left: 430, top: 975, display: 'flex', rotate: '3deg', fontFamily: font.display, fontWeight: 900, fontSize: 128, lineHeight: '150px', height: 150, color: RED, letterSpacing: 2,
              border: `12px solid ${RED}`, borderRadius: 20, padding: '8px 30px 2px', background: 'rgba(244,241,234,0.95)', boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
              scale: String(interpolate(f - L(4.42), [0, 4], [1.7, 1], {...clamp, easing: Easing.in(Easing.quad)}))}}>
              <span>186</span>
              <span style={{display: 'inline-block', height: 150, overflow: 'hidden'}}><span style={{display: 'block', translate: `0px ${-150 * roll}px`}}>5<br />4</span></span>
            </div>
          )}
        </div>
        {host && <Drawn face={POINT} scale={0.66} left={-70} top={930 + (1 - hostIn) * 1200 + zoom * 1300} blink={blinkAt(f, [L(5.9), L(7.5)])} abs={g + f}
          style={{translate: `0px ${14 * nod}px`, rotate: `${0.5 * Math.sin((g + f) / 12) + 1.5 * nod}deg`, scale: `1 ${1 + 0.004 * Math.sin((g + f) / 14)}`}} />}
        <Vignette />
      </AbsoluteFill>
      {!host && f >= L(5.33) && f < L(7.22) && (
        <AbsoluteFill style={{background: '#000'}}>
          <Img src={staticFile('assets/b01.jpg')} style={{position: 'absolute', width: '100%', height: '112%', objectFit: 'cover', objectPosition: '48% 0%', transformOrigin: '50% 26%', filter: 'brightness(1.16) contrast(1.06) saturate(1.1)',
            scale: String(1.5 + 0.08 * (1 - sp(f - L(5.33), {damping: 20, stiffness: 190})) + 0.12 * ((f - L(5.33)) / (L(7.22) - L(5.33)))), translate: '0px -150px'}} />
          <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,18,0) 50%, rgba(5,10,18,0.7) 78%, rgba(5,10,18,0.9) 100%)'}} />
          <Credit text="Photo: Уткина Дарья / CC BY-SA 4.0" y={170} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

// ---------- 6. the crossing, on a real map ----------
const S6: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const p = interpolate(f, [L(8.35), L(10.0)], [0, 1], {...clamp, easing: ease});
  const n = Math.max(1, Math.round(p * 60));
  const pts = (map.route as number[][]).slice(0, n + 1);
  const head = pts[pts.length - 1];
  const count = Math.round(interpolate(f, [L(8.16), L(8.16) + 15], [0, 34], clamp));
  const pop = sp(f - L(8.16), {damping: 11, stiffness: 200, mass: 0.6});
  const lab = (at: number) => interpolate(f, [at, at + 6], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: '#07121c'}}>
      <Punch dur={CUTS[4] - CUTS[3]} amount={0.07} drift={0.06} origin="50% 42%">
        <svg viewBox="-540 -830 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
          <defs>
            <radialGradient id="oc" cx="40%" cy="35%" r="75%"><stop offset="0" stopColor="#1d4868" /><stop offset="1" stopColor="#0c2236" /></radialGradient>
          </defs>
          <circle r={map.r} fill="url(#oc)" />
          <path d={map.grid} fill="none" stroke="#fff" strokeOpacity={0.07} strokeWidth={1.5} />
          <path d={map.land} fill="#E6DCC3" stroke="#0c2236" strokeWidth={2} strokeLinejoin="round" />
          <circle r={map.r} fill="none" stroke="#fff" strokeOpacity={0.18} strokeWidth={3} />
          <path d={'M ' + pts.map((q) => q.join(' ')).join(' L ')} fill="none" stroke={color.bg} strokeWidth={16} strokeLinecap="round" />
          <path d={'M ' + pts.map((q) => q.join(' ')).join(' L ')} fill="none" stroke={color.accent} strokeWidth={8} strokeLinecap="round" strokeDasharray="20 14" />
          <circle cx={map.mex[0]} cy={map.mex[1]} r={15} fill={color.accent} stroke={color.bg} strokeWidth={6} />
          {p > 0 && <circle cx={head[0]} cy={head[1]} r={13 + 3 * Math.sin(f / 2)} fill="#fff" stroke={color.bg} strokeWidth={5} />}
          {p >= 1 && <circle cx={map.par[0]} cy={map.par[1]} r={15 * sp(f - L(10.0), {damping: 9})} fill={color.accent} stroke={color.bg} strokeWidth={6} />}
          <g fontFamily={font.display} fontWeight={900} fontSize={40} fill="#fff" stroke={color.bg} strokeWidth={10} paintOrder="stroke" letterSpacing={1}>
            <text x={map.mex[0] - 24} y={map.mex[1] + 74} opacity={lab(L(8.3))}>MEXICO CITY</text>
            <text x={map.par[0] - 60} y={map.par[1] - 34} opacity={lab(L(9.85))}>PARIS</text>
          </g>
        </svg>
      </Punch>
      <div style={{position: 'absolute', left: 64, top: 230, fontFamily: font.display, fontWeight: 900, fontSize: 250, lineHeight: 1, color: color.accent, WebkitTextStroke: `22px ${color.bg}`, paintOrder: 'stroke fill', scale: String(0.6 + 0.4 * pop), transformOrigin: '0% 50%', opacity: count > 0 ? 1 : 0, fontVariantNumeric: 'tabular-nums'}}>{count}</div>
      <div style={{position: 'absolute', left: 76, top: 480, fontFamily: font.display, fontWeight: 900, fontSize: 60, color: color.text, WebkitTextStroke: `12px ${color.bg}`, paintOrder: 'stroke fill', opacity: lab(L(7.9) + 8)}}>1864</div>
      <Credit text="Map data: Natural Earth (public domain)" />
    </AbsoluteFill>
  );
};

// ---------- full-frame photograph ----------
const Photo: React.FC<{src: string; pos: string; dur: number; credit: string; pan?: number; children?: React.ReactNode; zoom?: number; filter?: string}> = ({src, pos, dur, credit, pan = 0, children, zoom = 0.08, filter}) => {
  const f = useCurrentFrame();
  const s = 1 + 0.05 * (1 - sp(f, {damping: 20, stiffness: 190})) + zoom * (f / dur);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{scale: String(s * 1.06), translate: `${pan * (f / dur - 0.5)}px 0px`}}>
        <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, filter}} />
        {children}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,10,18,0.5) 0%, rgba(5,10,18,0) 22%, rgba(5,10,18,0) 52%, rgba(5,10,18,0.62) 70%, rgba(5,10,18,0.3) 100%)'}} />
      <Credit text={credit} />
    </AbsoluteFill>
  );
};

const Chip: React.FC<{text: string; at: number; top?: number}> = ({text, at, top = 270}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const p = sp(f, {damping: 13, stiffness: 200, mass: 0.6});
  return (
    <div style={{position: 'absolute', left: 64, top, fontFamily: font.display, fontWeight: 900, fontSize: 64, letterSpacing: 2, color: color.ink, background: color.paper, padding: '10px 26px 6px', rotate: '-2deg', scale: String(p), transformOrigin: '0% 50%', boxShadow: '0 10px 30px rgba(0,0,0,0.4)'}}>{text}</div>
  );
};

const S7: React.FC = () => (
  <>
    <Photo src="assets/b02s2.jpg" pos="40% 50%" dur={CUTS[5] - CUTS[4]} credit="Photo: Fer Seelbach / CC BY 2.0" pan={-70} />
    <Chip text="XOCHIMILCO, TODAY" at={4} />
  </>
);

// ---------- 8. period caricature as a paper card ----------
const S8: React.FC = () => {
  const f = useCurrentFrame();
  const inn = sp(f, {damping: 13, stiffness: 160});
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <Study dim={0.3} blur={12} />
      <div style={{position: 'absolute', left: 64, top: 300, width: 952, background: color.paper, padding: '26px 26px 20px', boxShadow: '0 30px 70px rgba(0,0,0,0.6)', rotate: `${1.4 + 5 * (1 - inn)}deg`, translate: `0px ${(1 - inn) * 500}px`, scale: String(1 + 0.04 * (f / 45))}}>
        <div style={{height: 800, overflow: 'hidden'}}>
          <Img src={staticFile('assets/b02s3.jpg')} style={{width: 900, mixBlendMode: 'multiply', scale: String(1.02 + 0.06 * (f / 45)), transformOrigin: '50% 30%'}} />
        </div>
        <div style={{fontFamily: font.serif, fontSize: 34, color: color.ink, marginTop: 14}}>At the Paris zoo. Cartoon by Cham, <i>Le Charivari</i></div>
        <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 24, color: color.muted, marginTop: 4}}>Amédée de Noé / public domain</div>
      </div>
      <Vignette />
    </AbsoluteFill>
  );
};

// ---------- 9. host: nobody was planning any science ----------
const S9: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const beat = (at: number) => Math.sin(Math.PI * Math.min(1, Math.max(0, (f - at + 2) / 9)));
  const nod = beat(L(13.1)) + 0.7 * beat(L(14.23));
  const tilt = sp(f - L(13.58), {damping: 16, stiffness: 90});
  if (!host) {
    const line = (at: number) => sp(f - at + 1, {damping: 13, stiffness: 210, mass: 0.6});
    const strike = interpolate(f, [L(14.23) + 7, L(14.23) + 15], [0, 1], {...clamp, easing: ease});
    const big: React.CSSProperties = {fontFamily: font.display, fontWeight: 900, lineHeight: 0.98, letterSpacing: -2, transformOrigin: '0% 60%'};
    return (
      <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 70% at 40% 45%, #1a2f42, ${color.bg})`}}>
        <Punch dur={CUTS[7] - CUTS[6]} amount={0.06} drift={0.05} origin="30% 45%">
          <div style={{position: 'absolute', left: 70, top: 520}}>
            <div style={{...big, fontSize: 170, color: color.text, scale: String(line(L(13.1))), opacity: f >= L(13.1) - 1 ? 1 : 0}}>NOBODY</div>
            <div style={{...big, fontSize: 96, color: '#94A3B8', marginTop: 16, scale: String(line(L(13.42))), opacity: f >= L(13.42) - 1 ? 1 : 0}}>WAS PLANNING ANY</div>
            <div style={{position: 'relative', display: 'inline-block', marginTop: 18, scale: String(line(L(14.23))), opacity: f >= L(14.23) - 1 ? 1 : 0, transformOrigin: '0% 60%'}}>
              <div style={{...big, fontSize: 200, color: color.accent}}>SCIENCE</div>
              <div style={{position: 'absolute', left: -14, top: '46%', height: 22, width: `${strike * 104}%`, background: RED, rotate: '-3deg', transformOrigin: '0% 50%', borderRadius: 6}} />
            </div>
          </div>
        </Punch>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <Punch dur={CUTS[7] - CUTS[6]} amount={0.05} drift={0.06}>
        <Study />
        <Drawn face={SMUG} scale={1} left={82} top={250} blink={blinkAt(f, [L(13.8), L(14.9)])} abs={g + f}
          style={{translate: `0px ${14 * nod}px`, rotate: `${-1.5 + 3 * tilt + 0.4 * Math.sin((g + f) / 13)}deg`, scale: `${1 + 0.01 * nod} ${1 - 0.014 * nod + 0.004 * Math.sin((g + f) / 14)}`}} />
        <Vignette />
      </Punch>
    </AbsoluteFill>
  );
};

// ---------- 10. six of the thirty-four go to Dumeril ----------
const DOTS = Array.from({length: 34}, (_, i) => ({x: 118 + (i % 9) * 82, y: 340 + Math.floor(i / 9) * 82}));
const SIX = [2, 7, 13, 19, 24, 30];
const S10: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const card = sp(f - L(15.62), {damping: 15, stiffness: 130});
  const name = sp(f - L(15.89), {damping: 14, stiffness: 180});
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 70% at 40% 40%, #14283a, ${color.bg})`}}>
      <div style={{position: 'absolute', left: 92, top: 236, fontFamily: font.display, fontWeight: 900, fontSize: 44, letterSpacing: 2, color: '#94A3B8'}}>34 AXOLOTLS</div>
      <div style={{position: 'absolute', left: 330, top: 690, width: 580, height: 540, background: color.paper, boxShadow: '0 30px 70px rgba(0,0,0,0.6)', rotate: `${2 + 8 * (1 - card)}deg`, translate: `${(1 - card) * 900}px 0px`}}>
        <div style={{position: 'absolute', left: 18, top: 18, width: 544, height: 504, overflow: 'hidden'}}>
          <Img src={staticFile('assets/b03.jpg')} style={{position: 'absolute', width: 1500, left: -470, top: -330, scale: String(1 + 0.05 * (f / 68)), transformOrigin: '52% 22%', filter: 'contrast(1.05)'}} />
        </div>
      </div>
      {DOTS.map((d, i) => {
        const k = SIX.indexOf(i);
        const inn = sp(f - 1 - (i % 9) - Math.floor(i / 9), {damping: 12, stiffness: 220, mass: 0.5});
        const hot = k >= 0 ? interpolate(f, [L(15.26) + k, L(15.26) + k + 3], [0, 1], clamp) : 0;
        const go = k >= 0 ? sp(f - L(15.58) - k * 2, {damping: 15, stiffness: 110}) : 0;
        const tx = 150 + (k % 2) * 86, ty = 800 + Math.floor(k / 2) * 86;
        const x = d.x + (tx - d.x) * go - 120 * Math.sin(Math.PI * Math.min(1, go)), y = d.y + (ty - d.y) * go;
        return <div key={i} style={{position: 'absolute', left: x - 29, top: y - 29, width: 58, height: 58, borderRadius: 29, background: hot ? color.accent : '#5d7286', scale: String(inn * (1 + 0.25 * hot * (1 - go))), boxShadow: hot ? '0 0 0 6px rgba(245,158,11,0.25)' : undefined}} />;
      })}
      <div style={{position: 'absolute', left: 64, top: 1300, width: 880, opacity: name, translate: `0px ${(1 - name) * 30}px`}}>
        <div style={{fontFamily: font.display, fontWeight: 900, fontSize: 84, color: color.text, letterSpacing: 0.5, lineHeight: 1.05}}>AUGUSTE DUMÉRIL</div>
        <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 34, color: '#94A3B8', marginTop: 6}}>Natural History Museum, Paris</div>
      </div>
      {f >= L(15.9) && <Credit text="Portrait: A.-A.-E. Disdéri, Musée Carnavalet / CC0" y={1452} />}
    </AbsoluteFill>
  );
};

// ---------- 11. the gills ----------
const S11: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [fr(18.15) - g, fr(18.15) - g + 12], [1, 0], {...clamp, easing: ease});
  const z = 1 + 0.05 * (1 - sp(f, {damping: 20, stiffness: 190})) + 0.09 * (f / (CUTS[9] - CUTS[8]));
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <AbsoluteFill style={{scale: String(z), transformOrigin: '47% 50%'}}>
        <Img src={staticFile('assets/b03s2.jpg')} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1250, objectFit: 'cover', objectPosition: '55% 50%', filter: 'brightness(1.12) contrast(1.05)'}} />
        <div style={{position: 'absolute', left: 0, top: 1000, width: 1080, height: 252, background: `linear-gradient(180deg, rgba(11,21,30,0), ${color.bg})`}} />
        <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}>
          <path d="M 120 900 C 160 700 760 640 940 800 C 1060 940 900 1180 560 1190 C 240 1200 60 1090 126 884" pathLength={1} strokeDasharray={1} strokeDashoffset={t} fill="none" stroke={color.accent} strokeWidth={16} strokeLinecap="round" />
        </svg>
      </AbsoluteFill>
      <Credit text="Photo: Andrea Massagli / CC BY-SA 4.0" />
    </AbsoluteFill>
  );
};

// ---------- 12-13. the textbook plate, stamped ----------
const S12: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const inn = sp(f, {damping: 12, stiffness: 150});
  const hit = f - L(20.55);
  const shake = hit >= 0 && hit < 8 ? 7 * Math.exp(-hit / 2.5) * Math.cos(hit * 2.4) : 0;
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <Study dim={0.3} blur={12} />
      <AbsoluteFill style={{translate: `${shake}px ${-shake * 0.6}px`, scale: String(1 + 0.03 * (f / 70) + (hit >= 0 ? 0.03 : 0))}}>
        <div style={{position: 'absolute', left: 64, top: 320, width: 952, background: color.paper, padding: '40px 30px 26px', boxShadow: '0 30px 70px rgba(0,0,0,0.6)', rotate: `${-1.6 - 7 * (1 - inn)}deg`, translate: `0px ${-(1 - inn) * 700}px`}}>
          <Img src={staticFile('assets/b02.jpg')} style={{width: 892, mixBlendMode: 'multiply'}} />
          <div style={{fontFamily: font.serif, fontSize: 38, color: color.ink, marginTop: 12, textAlign: 'center', fontStyle: 'italic'}}>Siredon pisciforme, or Mexican axolotl</div>
          <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 24, color: color.muted, marginTop: 8, textAlign: 'center'}}>Later engraving: Popular Science Monthly, vol. 20 (1881–82) / public domain</div>
          <Stamp text="LARVA" at={L(20.55)} size={170} rot={-9} style={{left: 130, top: 300}} />
        </div>
      </AbsoluteFill>
      <Vignette />
    </AbsoluteFill>
  );
};

// ---------- 14. host: think tadpoles ----------
const S14: React.FC<{g: number; host: boolean}> = ({g, host}) => {
  const f = useCurrentFrame();
  const L = (s: number) => fr(s) - g;
  const nod = Math.sin(Math.PI * Math.min(1, Math.max(0, (f - L(21.57) + 2) / 9)));
  const draw = interpolate(f, [L(21.57), L(21.57) + 9], [1, 0], {...clamp, easing: ease});
  const wig = Math.sin(f / 2.2) * 14;
  if (!host) {
    const dr = interpolate(f, [L(21.3), L(21.3) + 12], [1, 0], {...clamp, easing: ease});
    const sw = Math.sin(f / 2.4) * 16;
    return (
      <AbsoluteFill style={{background: '#16261f'}}>
        <Punch dur={SEG_FRAMES - CUTS[10]} amount={0.06} drift={0.05}>
          <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 60% at 50% 42%, #24402f, #101c16)'}} />
          <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}>
            <g transform={`translate(${650 + 30 * Math.sin(f / 9)} 800) rotate(${-8 + 3 * Math.sin(f / 7)}) scale(2.6)`} fill="none" stroke="#f1efe6" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round">
              <path d={`M -56 0 C -110 ${-sw} -150 ${sw} -205 ${-sw * 0.7}`} pathLength={1} strokeDasharray={1} strokeDashoffset={dr} />
              <path d="M 60 0 C 60 -52 -40 -52 -60 0 C -40 52 60 52 60 0 Z" fill="#f1efe6" fillOpacity={1 - dr} pathLength={1} strokeDasharray={1} strokeDashoffset={dr} />
              {dr < 0.3 && <circle cx={28} cy={-10} r={8} fill="#16261f" stroke="none" />}
            </g>
          </svg>
          <div style={{position: 'absolute', left: 64, top: 1120, fontFamily: font.hand, fontWeight: 700, fontSize: 64, color: '#f1efe6', opacity: interpolate(f, [L(21.57), L(21.57) + 6], [0, 0.85], clamp), rotate: '-3deg'}}>sketch, not to scale</div>
          <Vignette />
        </Punch>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <Punch dur={SEG_FRAMES - CUTS[10]} amount={0.05} drift={0.04}>
        <Study />
        <Drawn face={IDEA} scale={0.85} left={-170} top={480} blink={blinkAt(f, [L(22.25)])} abs={g + f}
          style={{translate: `0px ${14 * nod}px`, rotate: `${0.5 * Math.sin((g + f) / 12) - 1.2 * nod}deg`, scale: `${1 + 0.01 * nod} ${1 - 0.014 * nod + 0.004 * Math.sin((g + f) / 14)}`}} />
        {f >= L(21.57) && (
          <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}>
            <g transform={`translate(770 ${770 - 14 * sp(f - L(21.57), {damping: 8})}) rotate(12) scale(-1.25 1.25)`} fill="none" stroke="#fff" strokeWidth={13} strokeLinecap="round" strokeLinejoin="round">
              <path d={`M -56 0 C -110 ${-wig} -150 ${wig} -200 ${-wig * 0.6}`} pathLength={1} strokeDasharray={1} strokeDashoffset={draw} />
              <path d="M 60 0 C 60 -52 -40 -52 -60 0 C -40 52 60 52 60 0 Z" fill="#fff" pathLength={1} strokeDasharray={1} strokeDashoffset={draw} fillOpacity={1 - draw} />
              {draw < 0.3 && <circle cx={26} cy={-10} r={9} fill={color.bg} stroke="none" />}
            </g>
          </svg>
        )}
        <Vignette />
      </Punch>
    </AbsoluteFill>
  );
};

// ---------- the cut ----------
const SHOTS: React.FC<{g: number; host: boolean}>[] = [S1, S2, S3, S6, S7 as React.FC<{g: number; host: boolean}>, S8 as React.FC<{g: number; host: boolean}>, S9, S10, S11, S12, S14];
const SFX: [number, string, number][] = [
  [fr(0.25), 'pop', 0.3], [fr(3.62), 'hit', 0.2], [fr(4.42), 'hit', 0.14], [fr(7.72), 'pop', 0.25], [CUTS[3], 'whoosh', 0.22],
  [fr(15.26), 'pop', 0.22], [CUTS[9], 'whoosh', 0.16], [fr(20.55), 'hit', 0.26], [fr(21.57), 'pop', 0.25],
];

export const AxolotlSeg: React.FC<{host?: boolean}> = ({host = true}) => {
  useFonts();
  return (
    <AbsoluteFill style={{background: color.bg, overflow: 'hidden'}}>
      {SHOTS.map((S, i) => (
        <Sequence key={i} from={CUTS[i]} durationInFrames={(CUTS[i + 1] ?? SEG_FRAMES) - CUTS[i]} premountFor={15}>
          <S g={CUTS[i]} host={host} />
        </Sequence>
      ))}
      <Captions host={host} />
      <Grain />
      <Sequence from={A} premountFor={FPS}><Audio src={staticFile(audio.file)} /></Sequence>
      {SFX.map(([at, name, vol], i) => (
        <Sequence key={i} from={at} premountFor={FPS}><Audio src={staticFile(`audio/sfx/${name}.wav`)} volume={vol} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
