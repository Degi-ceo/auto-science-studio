// What every element looks like at a given moment, folded from the timeline's event list.
import {Easing} from 'remotion';
import {Beat, CameraKey, CastMember, Focus, Place, Point, StageEvent, World} from './types';

const smooth = Easing.inOut(Easing.cubic);
export const out = Easing.out(Easing.cubic);

// The world's motion.easing (studio/storyboard.py EASINGS holds the same move curves):
// `move` eases moves, state changes, drawing and the camera; `appear` eases an element onto the table.
export type EasingName = World['motion']['easing'];
type Curve = (p: number) => number;
export const EASE: Record<EasingName, {move: Curve; appear: Curve}> = {
  smooth_cubic: {move: smooth, appear: out},
  editorial_snap: {move: Easing.out(Easing.poly(4)), appear: Easing.out(Easing.poly(5))},
};

export const progress = (ms: number, at: number, dur: number): number =>
  dur <= 0 ? (ms >= at ? 1 : 0) : Math.min(1, Math.max(0, (ms - at) / dur));

const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

type Cam = {x: number; y: number; scale: number};

// Camera drift (PLAN_v5 5.3): while a beat with camera_drift 'subtle' runs, the camera creeps closer,
// at most DRIFT (1.5%), easing in over DRIFT_MS. It is continuous: it restarts from 1 after a cut,
// eases back to 1 during a camera move (so the move lands exactly), and stands still during a still.
const DRIFT = 0.015;
const DRIFT_MS = 5000;
// 'glide' keeps moving at an even pace instead of settling, so a long shot on plain paper never stands still
const GLIDE_PER_MS = 0.006 / 1000;
const GLIDE_MAX = 0.1;

const overlap = (a0: number, a1: number, b0: number, b1: number) => Math.max(0, Math.min(a1, b1) - Math.max(a0, b0));

// how long, between a and b, a drifting beat was on screen outside the stills
const drifting = (beats: Beat[], drops: [number, number][], a: number, b: number, mode = 'subtle'): number => {
  let total = 0;
  for (const beat of beats) {
    if (beat.camera_drift !== mode) continue;
    const s = Math.max(a, beat.start_ms);
    const e = Math.min(b, beat.end_ms);
    if (e <= s) continue;
    total += e - s - drops.reduce((acc, [d0, d1]) => acc + overlap(s, e, d0, d1), 0);
  }
  return Math.max(0, total);
};

export const driftAt = (keys: CameraKey[], beats: Beat[], drops: [number, number][], ms: number): number => {
  const at = (t: number, upto: number): number => {
    let i = -1;
    for (let j = 0; j < upto && keys[j].at_ms <= t; j++) i = j;
    if (i < 0) return 1;
    const k = keys[i];
    const moving = !k.cut && k.dur_ms > 0;
    if (moving && t < k.at_ms + k.dur_ms) return lerp(at(k.at_ms, i), 1, smooth(progress(t, k.at_ms, k.dur_ms)));
    const since = moving ? k.at_ms + k.dur_ms : k.at_ms;
    const settle = 1 + DRIFT * (1 - Math.exp(-drifting(beats, drops, since, t) / DRIFT_MS));
    return settle * (1 + Math.min(GLIDE_MAX, GLIDE_PER_MS * drifting(beats, drops, since, t, 'glide')));
  };
  return at(ms, keys.length);
};

// The camera at `ms`: each move starts from wherever the camera was when the move began.
// where each move starts (the camera at its at_ms, from the keys before it), worked out once per key list:
// a recursion per move would grow as 2^moves and a word-locked edit has dozens of them
const moveStarts = new WeakMap<CameraKey[], Cam[]>();

export const cameraAt = (keys: CameraKey[], ms: number, easing: EasingName = 'smooth_cubic'): Cam => {
  const ease = EASE[easing].move;
  const at = (t: number, upto: number, starts: Cam[]): Cam => {
    let v: Cam = keys[0];
    for (let i = 1; i < upto; i++) {
      const k = keys[i];
      if (k.at_ms > t) break;
      if (k.cut || k.dur_ms <= 0) {
        v = k;
        continue;
      }
      const start = starts[i];
      const p = ease(progress(t, k.at_ms, k.dur_ms));
      v = {
        x: lerp(start.x, k.x, p),
        y: lerp(start.y, k.y, p),
        scale: Math.exp(lerp(Math.log(start.scale), Math.log(k.scale), p)),
      };
    }
    return v;
  };
  let starts = moveStarts.get(keys);
  if (!starts) {
    starts = [];
    for (let i = 0; i < keys.length; i++) starts.push(i ? at(keys[i].at_ms, i, starts) : keys[0]);
    moveStarts.set(keys, starts);
  }
  return at(ms, keys.length, starts);
};

export const beatAt = (beats: Beat[], ms: number): Beat =>
  beats.find((b) => ms >= b.start_ms && ms < b.end_ms) ?? beats[beats.length - 1];

export interface ElState {
  visible: boolean;
  appear: number; // 0..1 while entering, then 1
  leave: number; // 0..1 while leaving
  from: string;
  place: Place;
  label?: {text: string; p: number};
  stamp?: {text: string; sinceMs: number};
  marks: {shape: string; point: Point; size?: number; p: number}[];
  count?: {from: number; to: number; p: number; highlight: number; hp: number};
  state?: {from: string; to: string; p: number};
  draw: number;
  background: number; // 0 sharp .. 1 in the background (backgroundAt)
}

export const elementAt = (el: CastMember, events: StageEvent[], ms: number, beat: Beat,
  easing: EasingName = 'smooth_cubic'): ElState => {
  const {move, appear} = EASE[easing];
  const s: ElState = {
    visible: false,
    appear: 0,
    leave: 0,
    from: el.kind === 'print' || el.kind === 'footage' || el.kind === 'cutout' ? 'bottom' : 'fade',
    place: el.home,
    marks: [],
    draw: 0,
    background: 0,
  };
  let lastState = el.state;
  let lastCount = 0;
  for (const e of events) {
    if (e.on !== el.id || e.at_ms > ms) continue;
    const p = progress(ms, e.at_ms, e.dur_ms);
    switch (e.do) {
      case 'enter':
        if (!s.visible) {
          s.label = undefined;
          s.stamp = undefined;
        }
        s.visible = true;
        s.appear = appear(p);
        s.leave = 0;
        if (e.from) s.from = e.from;
        break;
      case 'exit':
        s.leave = p;
        if (p >= 1) s.visible = false;
        break;
      case 'move': {
        const to = e.to as Place;
        const q = move(p);
        s.place = {x: lerp(s.place.x, to.x, q), y: lerp(s.place.y, to.y, q), w: lerp(s.place.w, to.w, q)};
        break;
      }
      case 'label':
        s.label = {text: e.text!, p};
        break;
      case 'stamp':
        s.stamp = {text: e.text!, sinceMs: ms - e.at_ms};
        break;
      case 'mark':
        if (e.beat === beat.id) s.marks.push({shape: e.shape!, point: e.point!, size: e.size, p});
        break;
      case 'count':
        s.count = {from: lastCount, to: e.to as number, p: out(p), highlight: e.highlight ?? 0, hp: progress(ms, e.at_ms + e.dur_ms, 500)};
        lastCount = e.to as number;
        break;
      case 'state':
        s.state = {from: lastState ?? '', to: e.to as string, p: move(p)};
        lastState = e.to as string;
        break;
      case 'draw':
        s.draw = move(p);
        break;
      default:
        break;
    }
  }
  if (!s.state && el.state) s.state = {from: el.state, to: el.state, p: 1};
  return s;
};

// How far an element has stepped into the background at `ms`: 0 sharp (active or normal), 1 background.
// Each focus change eases from where the element was over the world's depth.ms (studio/storyboard.py focus_track).
export const backgroundAt = (focus: Focus[], id: string, ms: number, depthMs: number): number => {
  let v = 0;
  for (const f of focus) {
    if (f.on !== id) continue;
    if (f.at_ms > ms) break;
    const target = f.state === 'background' ? 1 : 0;
    v = lerp(v, target, smooth(progress(ms, f.at_ms, depthMs)));
  }
  return v;
};
