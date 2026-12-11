import {spring} from 'remotion';
import {HostPose, Mouth, NEUTRAL} from './HostRig';

// Motion engine for the host rig. House rules (reports/Animacja postaci weryfikacja źródeł.md):
// head leads the body, forearm and hand trail the upper arm, anticipation before a big move,
// spring settle after it, asymmetric blink (2 close / 1 closed / 4 open), mouth leads audio by 2 frames,
// and a moving hold so the figure is never frozen.

export type Key = {
  f: number; // frame on which the move starts
  pose: Partial<HostPose>;
  antic?: boolean; // dip before the move
  soft?: boolean; // slower, no overshoot (returns, settles)
};

export type Cue = {start: number; end: number; value: string};

const NUM: (keyof HostPose)[] = ['lUpper', 'lFore', 'lHand', 'rUpper', 'rFore', 'rHand', 'head', 'headDx', 'headDy', 'torso', 'turn', 'bodyDy'];
// frames of delay per part: negative = leads
const LAG: Partial<Record<keyof HostPose, number>> = {
  head: -3, turn: -3, headDx: -3, headDy: -3, torso: -1,
  lUpper: 2, rUpper: 0, lFore: 5, rFore: 2, lHand: 7, rHand: 4, bodyDy: -2,
};

const prog = (frame: number, key: Key, lag: number, fps: number) =>
  spring({
    frame: frame - key.f - lag,
    fps,
    config: key.soft ? {mass: 1, damping: 200, stiffness: 90} : {mass: 0.9, damping: 14, stiffness: 130},
  });

const bump = (x: number) => (x <= 0 || x >= 1 ? 0 : Math.sin(Math.PI * x));

export const poseAt = (keys: Key[], frame: number, fps: number): HostPose => {
  const out: HostPose = {...NEUTRAL};
  const o = out as unknown as Record<string, unknown>;
  for (const k of NUM) {
    let v = NEUTRAL[k] as number;
    for (const key of keys) {
      const target = key.pose[k];
      if (target === undefined) continue;
      v += ((target as number) - v) * prog(frame, key, LAG[k] ?? 0, fps);
    }
    o[k] = v;
  }
  // pairs
  for (const k of ['look', 'brow'] as const) {
    let v: [number, number] = [...NEUTRAL[k]] as [number, number];
    for (const key of keys) {
      const t = key.pose[k];
      if (!t) continue;
      // eyes dart in 2 frames, brows in 4, both ahead of the body
      const p = Math.min(1, Math.max(0, (frame - key.f + 4) / (k === 'look' ? 2 : 4)));
      v = [v[0] + (t[0] - v[0]) * p, v[1] + (t[1] - v[1]) * p];
    }
    out[k] = v;
  }
  // discrete fields switch mid-move
  for (const key of keys) {
    if (frame < key.f + 2) continue;
    if (key.pose.lShape) out.lShape = key.pose.lShape;
    if (key.pose.rShape) out.rShape = key.pose.rShape;
    if (key.pose.armsFront !== undefined) out.armsFront = key.pose.armsFront;
    if (key.pose.mouth) out.mouth = key.pose.mouth;
  }
  // anticipation: short dip and counter-lean before a big move
  for (const key of keys) {
    if (!key.antic) continue;
    const a = bump((frame - (key.f - 5)) / 6);
    out.bodyDy += 26 * a;
    out.head += 2.5 * a;
  }
  return out;
};

// moving hold: breathing and slow drift, always on
export const alive = (pose: HostPose, frame: number): HostPose => {
  // sums of unrelated periods, so the idle never visibly loops
  const b = Math.sin(frame / 14);
  const d = 0.6 * Math.sin(frame / 37 + 1.3) + 0.4 * Math.sin(frame / 23.3 + 0.4);
  const e = 0.6 * Math.sin(frame / 51 + 2.1) + 0.4 * Math.sin(frame / 17.7);
  return {
    ...pose,
    bodyDy: pose.bodyDy + 3 * b,
    torso: pose.torso + 0.5 * e,
    headDy: pose.headDy - 2.5 * Math.sin(frame / 14 - 0.6),
    head: pose.head + 1.1 * d,
    lUpper: pose.lUpper - 1.2 * b, rUpper: pose.rUpper + 1.2 * b,
    lFore: pose.lFore + 1.8 * d, rFore: pose.rFore - 1.8 * e,
    lHand: pose.lHand + 2.5 * e, rHand: pose.rHand + 2.5 * d,
  };
};

// blink starting at each listed frame: 2 frames closing, 1 closed, 4 opening
export const blinkAt = (frame: number, starts: number[]): number => {
  for (const s of starts) {
    const t = frame - s;
    if (t < 0 || t > 6) continue;
    return [0.55, 1, 1, 0.6, 0.4, 0.2, 0.08][t];
  }
  return 0;
};

// Rhubarb cue lookup; the picture leads the sound by `lead` frames
export const mouthAt = (cues: Cue[], frame: number, audioStart: number, fps: number, lead = 2): Mouth | null => {
  const t = (frame - audioStart + lead) / fps;
  if (t < 0) return null;
  const c = cues.find((q) => t >= q.start && t < q.end);
  if (!c) return null;
  return c.value === 'H' ? 'C' : (c.value as Mouth);
};
