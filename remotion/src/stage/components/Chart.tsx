import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {color, font, layout, size} from '../../theme';

// Kept from the v3 renderer for the Stage `chart` kind (PLAN_v5.md 5.2, Etap 5); not used by Stage yet.
export interface ChartPoint {
  label: string;
  value: number;
  display?: string;
}

export interface ChartSpec {
  kind: 'bar' | 'line' | 'stat';
  title?: string | null;
  unit?: string | null;
  points: ChartPoint[];
  source: string;
}

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const fmt = (v: number) => (Number.isInteger(v) ? v.toLocaleString('en-US') : String(v));

const Source: React.FC<{text: string}> = ({text}) => (
  <div style={{fontFamily: font.body, fontWeight: 500, fontSize: size.citation, color: color.text, opacity: 0.6}}>
    Source: {text}
  </div>
);

export const Chart: React.FC<{chart: ChartSpec; revealAt: number; frames: number}> = ({chart, revealAt, frames}) => {
  const frame = useCurrentFrame();
  const c = chart;
  const t = frame - revealAt;
  const max = Math.max(...c.points.map((p) => p.value), 1);

  if (c.kind === 'stat') {
    const p = c.points[0];
    const count = interpolate(t, [0, 15], [0, 1], clamp);
    const shown = t < 0 ? 0 : p.value * count;
    const [, ...rest] = (p.display ?? fmt(p.value)).split(' ');
    const digits = Number.isInteger(p.value) ? Math.round(shown).toLocaleString('en-US') : shown.toFixed(1);
    return (
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 430}}>
        <div style={{fontFamily: font.body, fontWeight: 800, fontSize: 34, letterSpacing: 5, textTransform: 'uppercase', color: color.text, opacity: 0.7}}>
          {p.label}
        </div>
        <div style={{fontFamily: font.display, fontWeight: 900, fontSize: 380, lineHeight: 1, color: color.accent, marginTop: 10, opacity: t < 0 ? 0.15 : 1}}>
          {digits}
        </div>
        {rest.length > 0 && (
          <div style={{fontFamily: font.display, fontWeight: 900, fontSize: 130, lineHeight: 1, textTransform: 'uppercase', color: color.text}}>
            {rest.join(' ')}
          </div>
        )}
        {c.unit && (
          <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 44, color: color.text, marginTop: 28}}>{c.unit}</div>
        )}
        <div style={{marginTop: 70}}>
          <Source text={c.source} />
        </div>
      </AbsoluteFill>
    );
  }

  const W = layout.width - layout.margin * 2;
  const H = 760;
  const header = (
    <>
      {c.title && (
        <div style={{fontFamily: font.display, fontWeight: 900, fontSize: 72, lineHeight: 1.05, textTransform: 'uppercase', color: color.text}}>
          {c.title}
        </div>
      )}
      {c.unit && <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 34, color: color.text, opacity: 0.7, marginTop: 8}}>{c.unit}</div>}
    </>
  );

  if (c.kind === 'bar') {
    const gap = 28;
    const bw = (W - gap * (c.points.length - 1)) / c.points.length;
    return (
      <AbsoluteFill style={{padding: `300px ${layout.margin}px 0`}}>
        {header}
        <div style={{position: 'relative', width: W, height: H, marginTop: 40}}>
          {c.points.map((p, i) => {
            const g = interpolate(t - i * 8, [0, 12], [0, 1], clamp);
            const h = Math.max(6, (p.value / max) * (H - 150) * g);
            return (
              <div key={i} style={{position: 'absolute', left: i * (bw + gap), bottom: 0, width: bw, textAlign: 'center'}}>
                <div style={{fontFamily: font.display, fontWeight: 900, fontSize: 56, color: color.text, opacity: g}}>
                  {p.display ?? fmt(Math.round(p.value * g * 10) / 10)}
                </div>
                <div style={{height: h, background: i === c.points.length - 1 ? color.accent : color.accent2, borderRadius: 6, marginTop: 10}} />
                <div style={{fontFamily: font.body, fontWeight: 500, fontSize: 30, color: color.text, marginTop: 14, height: 40}}>{p.label}</div>
              </div>
            );
          })}
        </div>
        <div style={{marginTop: 30}}>
          <Source text={c.source} />
        </div>
      </AbsoluteFill>
    );
  }

  // line
  const drawFrames = Math.min(45, Math.max(frames - revealAt - 10, 12));
  const d = interpolate(t, [0, drawFrames], [0, 1], clamp);
  const n = c.points.length;
  const xy = c.points.map((p, i) => ({
    x: n === 1 ? W / 2 : 40 + (i / (n - 1)) * (W - 80),
    y: 110 + (1 - p.value / max) * (H - 220),
  }));
  const path = xy.map((p, i) => `${i ? 'L' : 'M'} ${p.x} ${p.y}`).join(' ');
  return (
    <AbsoluteFill style={{padding: `300px ${layout.margin}px 0`}}>
      {header}
      <div style={{position: 'relative', width: W, height: H, marginTop: 40}}>
        <svg width={W} height={H} style={{position: 'absolute', overflow: 'visible'}}>
          <path d={path} fill="none" stroke={color.accent} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
        </svg>
        {xy.map((p, i) => {
          const on = d >= (n === 1 ? 0 : i / (n - 1)) - 0.001 && t >= 0;
          return (
            <div key={i} style={{position: 'absolute', left: p.x, top: p.y, opacity: on ? 1 : 0}}>
              <div style={{position: 'absolute', left: -11, top: -11, width: 22, height: 22, borderRadius: 11, background: color.text}} />
              <div style={{position: 'absolute', left: -150, width: 300, top: -84, textAlign: 'center', fontFamily: font.display, fontWeight: 900, fontSize: 50, color: color.text}}>
                {c.points[i].display ?? fmt(c.points[i].value)}
              </div>
              <div style={{position: 'absolute', left: -150, width: 300, top: H - p.y - 50, textAlign: 'center', fontFamily: font.body, fontWeight: 500, fontSize: 30, color: color.text, opacity: 0.8}}>
                {c.points[i].label}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{marginTop: 30}}>
        <Source text={c.source} />
      </div>
    </AbsoluteFill>
  );
};
