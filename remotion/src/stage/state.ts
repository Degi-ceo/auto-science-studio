// What every element looks like at a given moment, folded from the timeline's event list.
import {Easing} from 'remotion';
import {Beat, CameraKey, CastMember, Place, Point, StageEvent} from './types';

export const W = 1080;
export const H = 1920;

const smooth = Easing.inOut(Easing.cubic);
export const out = Easing.out(Easing.cubic);

export const progress = (ms: number, at: number, dur: number): number =>
  dur <= 0 ? (ms >= at ? 1 : 0) : Math.min(1, Math.max(0, (ms - at) / dur));

const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

type Cam = {x: number; y: number; scale: number};

// The camera at `ms`: each move starts from wherever the camera was when the move began.
export const cameraAt = (keys: CameraKey[], ms: number): Cam => {
  const at = (t: number, upto: number): Cam => {
    let v: Cam = keys[0];
    for (let i = 1; i < upto; i++) {
      const k = keys[i];
      if (k.at_ms > t) break;
      if (k.cut || k.dur_ms <= 0) {
        v = k;
        continue;
      }
      const start = at(k.at_ms, i);
      const p = smooth(progress(t, k.at_ms, k.dur_ms));
      v = {
        x: lerp(start.x, k.x, p),
        y: lerp(start.y, k.y, p),
        scale: Math.exp(lerp(Math.log(start.scale), Math.log(k.scale), p)),
      };
    }
    return v;
  };
  return at(ms, keys.length);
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
  marks: {shape: string; point: Point; p: number}[];
  count?: {from: number; to: number; p: number; highlight: number; hp: number};
  state?: {from: string; to: string; p: number};
  draw: number;
}

export const elementAt = (el: CastMember, events: StageEvent[], ms: number, beat: Beat): ElState => {
  const s: ElState = {
    visible: false,
    appear: 0,
    leave: 0,
    from: el.kind === 'print' || el.kind === 'footage' ? 'bottom' : 'fade',
    place: el.home,
    marks: [],
    draw: 0,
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
        s.appear = out(p);
        s.leave = 0;
        if (e.from) s.from = e.from;
        break;
      case 'exit':
        s.leave = p;
        if (p >= 1) s.visible = false;
        break;
      case 'move': {
        const to = e.to as Place;
        const q = smooth(p);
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
        if (e.beat === beat.id) s.marks.push({shape: e.shape!, point: e.point!, p});
        break;
      case 'count':
        s.count = {from: lastCount, to: e.to as number, p: out(p), highlight: e.highlight ?? 0, hp: progress(ms, e.at_ms + e.dur_ms, 500)};
        lastCount = e.to as number;
        break;
      case 'state':
        s.state = {from: lastState ?? '', to: e.to as string, p: smooth(p)};
        lastState = e.to as string;
        break;
      case 'draw':
        s.draw = smooth(p);
        break;
      default:
        break;
    }
  }
  if (!s.state && el.state) s.state = {from: el.state, to: el.state, p: 1};
  return s;
};
