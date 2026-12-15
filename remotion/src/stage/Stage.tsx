// One continuous set for the whole film (PLAN.md 4.4). Elements live on a table at fixed places;
// the camera moves over the table; every change comes from the event list the storyboard compiled.
import React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './components/Captions';
import {Grain} from './components/Grain';
import {useFonts} from '../fonts';
import {font} from '../theme';
import {AxolotlSide, Bulb, Drop, Eggs, Ink, Tadpole, Tank, Tulip} from './figures';
import {ElState, beatAt, cameraAt, driftAt, elementAt} from './state';
import {CastMember, StageTimeline, World, WorldSet} from './types';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

interface Ctx {
  W: number;
  H: number;
  safe: [number, number, number, number];
  world: World;
  set: WorldSet;
  ink: Ink;
  fps: number;
  ms: number;
}

const labelFont = (w: World) => (w.label.font === 'serif' ? font.serif : font.body);
const cased = (w: World, t: string) => (w.label.case === 'upper' ? t.toUpperCase() : t);

// --- pieces shared by all kinds ------------------------------------------------------------------

const Written: React.FC<{text: string; p: number; ctx: Ctx; size?: number; color?: string}> = ({text, p, ctx, size, color}) => (
  <div
    style={{
      fontFamily: labelFont(ctx.world),
      fontWeight: 500,
      fontSize: size ?? ctx.world.label.size,
      letterSpacing: ctx.world.label.case === 'upper' ? 3 : 0,
      color: color ?? ctx.set.ink,
      whiteSpace: 'nowrap',
      clipPath: `inset(-20% ${(1 - p) * 100}% -20% 0)`,
      textAlign: 'center',
    }}
  >
    {cased(ctx.world, text)}
  </div>
);

// a label fills its box (the layout gave it room), never smaller than the world's label size:
// spaced capitals take about 0.78 em a letter, the letters about 0.75 of the box height
const labelSize = (text: string, w: number, h: number, ctx: Ctx) =>
  Math.min(ctx.world.label.size * 2.2, Math.max(ctx.world.label.size, Math.min(h * 0.75, (w * 0.9) / (text.length * 0.78))));

const StampMark: React.FC<{text: string; sinceMs: number; ctx: Ctx; w: number}> = ({text, sinceMs, ctx, w}) => {
  const f = (sinceMs / 1000) * ctx.fps;
  const size = Math.min(120, (w * 0.62) / (0.62 * text.length + 0.7));
  const land = interpolate(f, [0, 4], [1.6, 1], clamp);
  return (
    <div
      style={{
        fontFamily: font.display,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1,
        whiteSpace: 'nowrap',
        textTransform: 'uppercase',
        letterSpacing: 2,
        color: ctx.world.stamp,
        border: `${Math.round(size / 11)}px solid ${ctx.world.stamp}`,
        borderRadius: size / 7,
        padding: `${size * 0.1}px ${size * 0.24}px ${size * 0.06}px`,
        rotate: '-7deg',
        scale: String(land),
        opacity: interpolate(f, [0, 2], [0.3, 0.92], clamp),
        mixBlendMode: 'multiply',
      }}
    >
      {text}
    </div>
  );
};

// evidence marks in the accent colour, over the element's box (point = fractions of the box)
const Marks: React.FC<{st: ElState; w: number; h: number; ctx: Ctx}> = ({st, w, h, ctx}) => (
  <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
    {st.marks.map((m, i) => {
      const x = m.point.x * w;
      const y = m.point.y * h;
      const r = Math.max(60, Math.min(w, h) * 0.16);
      const stroke = {stroke: ctx.world.accent, strokeWidth: 11, strokeLinecap: 'round' as const, fill: 'none', pathLength: 1,
        strokeDasharray: 1, strokeDashoffset: 1 - m.p};
      if (m.shape === 'circle')
        return <path key={i} d={`M ${x + r} ${y} A ${r} ${r * 0.8} 0 1 1 ${x + r * 0.96} ${y - r * 0.25}`} {...stroke} />;
      if (m.shape === 'underline') return <path key={i} d={`M ${x - r * 1.6} ${y} q ${r * 1.6} 10 ${r * 3.2} -4`} {...stroke} />;
      if (m.shape === 'cross')
        return <path key={i} d={`M ${x - r} ${y - r * 0.6} L ${x + r} ${y + r * 0.6} M ${x + r} ${y - r * 0.6} L ${x - r} ${y + r * 0.6}`} {...stroke} />;
      // arrow: comes in from the side with more room
      const dir = x > w / 2 ? -1 : 1;
      const sx = x - dir * r * 2.4;
      const sy = y - r * 1.6;
      const ang = Math.atan2(y - sy, x - sx);
      const hx = (a: number) => x - Math.cos(ang + a) * 44;
      const hy = (a: number) => y - Math.sin(ang + a) * 44;
      return (
        <g key={i}>
          <path d={`M ${sx} ${sy} Q ${(sx + x) / 2} ${sy} ${x} ${y}`} {...stroke} />
          {m.p > 0.9 && <path d={`M ${hx(0.5)} ${hy(0.5)} L ${x} ${y} L ${hx(-0.5)} ${hy(-0.5)}`} {...stroke} strokeDashoffset={0} />}
        </g>
      );
    })}
  </svg>
);

// --- kinds ---------------------------------------------------------------------------------------

const Footage: React.FC<{el: CastMember; w: number; h: number}> = ({el, w, h}) => {
  const {fps} = useVideoConfig();
  const clips = el.clips ?? [];
  const fr = (ms: number) => Math.round((ms / 1000) * fps);
  return (
    <>
      {clips.map((c, i) => {
        const from = fr(c.at_ms);
        const next = clips[i + 1] ? fr(clips[i + 1].at_ms) : from + 100000;
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, next - from)} layout="none">
            <ClipPlayer src={el.src!} trim={fr(c.from_ms)} len={Math.max(1, fr(c.to_ms - c.from_ms))} w={w} h={h} />
          </Sequence>
        );
      })}
    </>
  );
};

// plays a clip from its start, then holds its last frame
const ClipPlayer: React.FC<{src: string; trim: number; len: number; w: number; h: number}> = ({src, trim, len, w, h}) => {
  const f = useCurrentFrame();
  const video = (
    <OffthreadVideo src={staticFile(src)} muted trimBefore={trim}
      style={{position: 'absolute', width: w, height: h, objectFit: 'cover'}} />
  );
  return f < len ? video : <Freeze frame={len - 1}>{video}</Freeze>;
};

const Tally: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const total = el.count ?? 1;
  const c = st.count;
  const shown = c ? Math.round(c.from + (c.to - c.from) * c.p) : 0;
  const cols = Math.ceil(Math.sqrt(total * (w / h)));
  const rows = Math.ceil(total / cols);
  const cw = w / cols;
  const rh = (h * 0.72) / rows;
  return (
    <>
      <svg width={w} height={h * 0.72} style={{position: 'absolute', left: 0, top: 0}}>
        {Array.from({length: total}, (_, i) => {
          const cx = (i % cols) * cw + cw / 2;
          const cy = Math.floor(i / cols) * rh + rh / 2;
          const on = i < shown;
          const lit = c && i < c.highlight ? c.hp : 0;
          const col = lit > 0 ? ctx.world.accent : ctx.set.ink;
          return (
            <g key={i} opacity={on ? 1 : 0.12} transform={`translate(${cx} ${cy}) scale(${Math.min(cw, rh * 2) / 120})`}>
              <ellipse cx={-10} cy={0} rx={28} ry={14} fill={col} opacity={0.8} />
              <path d="M 14 0 Q 34 -6 48 2" stroke={col} strokeWidth={8} strokeLinecap="round" fill="none" />
            </g>
          );
        })}
      </svg>
      {c && (
        <div style={{position: 'absolute', left: 0, width: w, top: h * 0.74, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontFamily: font.display, fontWeight: 900, fontSize: h * 0.24, lineHeight: 1, color: c.highlight ? ctx.world.accent : ctx.set.ink}}>
            {c.highlight && c.hp > 0.5 ? c.highlight : shown}
          </div>
        </div>
      )}
    </>
  );
};

const Route: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const y = h * 0.62;
  const a = [w * 0.1, y];
  const b = [w * 0.9, y];
  const d = `M ${a[0]} ${a[1]} Q ${w / 2} ${h * 0.05} ${b[0]} ${b[1]}`;
  const size = Math.min(ctx.world.label.size, w / 14);
  return (
    <>
      <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <path d={d} stroke={ctx.set.ink_soft} strokeWidth={6} strokeDasharray="22 16" fill="none" opacity={0.25} />
        <path d={d} stroke={ctx.set.ink} strokeWidth={7} strokeLinecap="round" fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - st.draw} />
        {[a, b].map(([x, yy], i) => (
          <circle key={i} cx={x} cy={yy} r={16} fill={i === 1 && st.draw < 1 ? 'none' : ctx.set.ink} stroke={ctx.set.ink} strokeWidth={5} />
        ))}
      </svg>
      {[[a[0], el.from!], [b[0], el.to!]].map(([x, t], i) => (
        <div key={i} style={{position: 'absolute', left: (x as number) - 300, width: 600, top: y + 34, display: 'flex', justifyContent: 'center'}}>
          <Written text={t as string} p={1} ctx={ctx} size={size} />
        </div>
      ))}
    </>
  );
};

const Chain: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const items = el.items ?? [];
  const n = items.length;
  const slot = w / n;
  const size = Math.min(ctx.world.label.size, slot / 7);
  return (
    <>
      {items.map((t, i) => {
        const p = Math.min(1, Math.max(0, st.draw * n - i));
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: i * slot, width: slot, top: h / 2 - size, display: 'flex', justifyContent: 'center'}}>
              <Written text={t} p={p} ctx={ctx} size={size} />
            </div>
            {i > 0 && (
              <svg width={60} height={40} style={{position: 'absolute', left: i * slot - 30, top: h / 2 - size * 0.6, opacity: p > 0 ? 1 : 0}}>
                <path d="M 4 20 L 52 20 M 38 8 L 52 20 L 38 32" stroke={ctx.world.accent} strokeWidth={6} fill="none" strokeLinecap="round" />
              </svg>
            )}
          </React.Fragment>
        );
      })}
    </>
  );
};

// --- drawn data: the compiler (studio/storyboard.py _figure, studio/geo.py) did the sums ---------------
// Undrawn, each shows a faint guide; `draw` inks it in, the way Route does.

const share = (draw: number, i: number, n: number) => Math.min(1, Math.max(0, draw * n - i));

const MapRoute: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const vh = 1000 * el.aspect;
  const px = 1000 / w; // box units per pixel
  const stops = el.stops ?? [];
  const size = w / 24; // studio/geo.py LABEL_EM: the label sides were chosen for this size
  return (
    <div style={{position: 'absolute', inset: 0, background: ctx.set.surface, boxShadow: `inset 0 0 0 ${2}px ${ctx.set.ink_soft}`, overflow: 'hidden'}}>
      <svg width={w} height={h} viewBox={`0 0 1000 ${vh}`} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={el.land} fill={ctx.set.surface_edge} stroke={ctx.set.ink_soft} strokeWidth={1.6 * px} strokeLinejoin="round" />
        <path d={el.route} stroke={ctx.set.ink_soft} strokeWidth={4 * px} strokeDasharray={`${14 * px} ${10 * px}`} fill="none" opacity={0.35} />
        <path d={el.route} stroke={ctx.world.accent} strokeWidth={7 * px} strokeLinecap="round" fill="none"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - st.draw} />
        {stops.map((s, i) => {
          const reached = i === 0 || st.draw >= i / (stops.length - 1) - 0.001;
          return <circle key={i} cx={s.x} cy={s.y} r={11 * px} fill={reached ? ctx.world.stamp : ctx.set.surface} stroke={ctx.world.stamp} strokeWidth={4 * px} />;
        })}
      </svg>
      {stops.map((s, i) => {
        const x = (s.x / 1000) * w;
        const y = (s.y / vh) * h;
        const gap = size * 0.6; // studio/geo.py LABEL_GAP
        // the side was chosen in studio/geo.py place_labels so that names do not cover each other
        const pos: React.CSSProperties =
          s.side === 'above' ? {left: x - 300, width: 600, top: y - gap - size * 1.2, justifyContent: 'center'}
          : s.side === 'below' ? {left: x - 300, width: 600, top: y + gap, justifyContent: 'center'}
          : s.side === 'right' ? {left: x + gap, width: 600, top: y - size * 0.6, justifyContent: 'flex-start'}
          : {left: x - gap - 600, width: 600, top: y - size * 0.6, justifyContent: 'flex-end'};
        return (
          <div key={i} style={{position: 'absolute', display: 'flex', height: size * 1.2, alignItems: 'center', ...pos,
            textShadow: [0, 90, 180, 270].map((d) => `${Math.round(Math.cos((d * Math.PI) / 180) * 3)}px ${Math.round(Math.sin((d * Math.PI) / 180) * 3)}px 2px ${ctx.set.surface}`).join(', ')}}>
            <Written text={s.place} p={i === 0 ? 1 : share(st.draw, i - 1, stops.length - 1)} ctx={ctx} size={size} />
          </div>
        );
      })}
    </div>
  );
};

const TimelineBar: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const dates = el.dates ?? [];
  const x0 = w * 0.06;
  const x1 = w * 0.94;
  const y = h * 0.42;
  // names sit under their dots (the first starts at its dot, the last ends at it, the rest are centred):
  // two neighbours must share the gap between them; spaced capitals take about 0.95 em a letter
  const n = dates.length;
  const reach = (i: number) => (i === 0 || i === n - 1 ? 1 : 0.5);
  const pairs = dates.slice(1).map((d, k) => ({gap: (d.at - dates[k].at) * (x1 - x0),
    letters: dates[k].text.length * reach(k) + d.text.length * reach(k + 1),
    digits: 4 * reach(k) + 4 * reach(k + 1)}));
  const size = Math.min(ctx.world.label.size * 0.8, (w / Math.max(n, 2)) / 9,
    ...pairs.map((q) => (q.gap * 0.9) / (q.letters * 0.95)));
  const yearSize = Math.min(size * 1.35, ...pairs.map((q) => (q.gap * 0.9) / (q.digits * 0.62)));
  return (
    <>
      <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <line x1={x0} y1={y} x2={x1} y2={y} stroke={ctx.set.ink_soft} strokeWidth={4} opacity={0.3} />
        <line x1={x0} y1={y} x2={x0 + (x1 - x0) * st.draw} y2={y} stroke={ctx.set.ink} strokeWidth={6} strokeLinecap="round" />
        {dates.map((d, i) => {
          const on = st.draw >= d.at - 0.001;
          return <circle key={i} cx={x0 + (x1 - x0) * d.at} cy={y} r={13} fill={on ? ctx.world.accent : ctx.set.surface} stroke={on ? ctx.world.accent : ctx.set.ink_soft} strokeWidth={4} />;
        })}
      </svg>
      {dates.map((d, i) => {
        const x = x0 + (x1 - x0) * d.at;
        const p = Math.min(1, Math.max(0, (st.draw - d.at) * 8 + 1)) * (st.draw > 0 ? 1 : 0);
        const align = i === 0 ? 'flex-start' : i === dates.length - 1 ? 'flex-end' : 'center';
        const left = i === 0 ? x - 20 : i === dates.length - 1 ? x - 580 : x - 300;
        return (
          <div key={i} style={{position: 'absolute', left, width: 600, display: 'flex', flexDirection: 'column', alignItems: align, opacity: p}}>
            <div style={{position: 'absolute', top: y - yearSize * 1.75, fontFamily: font.display, fontWeight: 800, fontSize: yearSize, color: ctx.world.accent, ...(align === 'flex-end' ? {right: 0} : align === 'center' ? {left: 0, right: 0, textAlign: 'center'} : {left: 0})}}>{d.year}</div>
            <div style={{position: 'absolute', top: y + 30, ...(align === 'flex-end' ? {right: 0} : align === 'center' ? {left: 0, right: 0, display: 'flex', justifyContent: 'center'} : {left: 0})}}>
              <Written text={d.text} p={p} ctx={ctx} size={size} />
            </div>
          </div>
        );
      })}
    </>
  );
};

const QuoteCard: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const text = el.quote ?? '';
  // the largest size at which the wrapped quote and its citation fit inside the card's padding
  // (italic serif: about 0.5 em per character, 15% lost to wrapping at word ends)
  const fits = (s: number) => {
    const inner = w * 0.84;
    const lines = Math.ceil((text.length * 0.5 * s * 1.15) / inner);
    const cite = Math.max(ctx.world.source_strip.size, s * 0.5);
    const citeLines = Math.ceil(((el.citation ?? '').length + 2) * 0.62 * cite / inner);
    return lines * 1.35 * s + s * 0.7 + citeLines * 1.25 * cite <= h * 0.8;
  };
  let size = ctx.world.label.size * 1.7;
  while (size > 8 && !fits(size)) size -= 1;
  return (
    <div style={{position: 'absolute', inset: 0, background: ctx.world.print.border_color, boxShadow: ctx.world.print.shadow,
      padding: `${h * 0.1}px ${w * 0.08}px`, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
      <div style={{position: 'absolute', left: w * 0.03, top: -size * 0.35, fontFamily: font.serif, fontSize: size * 3, lineHeight: 1, color: ctx.world.accent}}>“</div>
      <div style={{fontFamily: font.serif, fontStyle: 'italic', fontSize: size, lineHeight: 1.35, color: '#2B2620'}}>
        <span style={{backgroundImage: `linear-gradient(${ctx.world.accent}55, ${ctx.world.accent}55)`, backgroundRepeat: 'no-repeat',
          backgroundSize: `${st.draw * 100}% 0.32em`, backgroundPosition: '0 88%', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
          {text}
        </span>
      </div>
      <div style={{marginTop: size * 0.7, fontFamily: font.body, fontWeight: 600, fontSize: Math.max(ctx.world.source_strip.size, size * 0.5), color: '#6B6256', letterSpacing: 1}}>
        — {el.citation}
      </div>
    </div>
  );
};

const Chart: React.FC<{el: CastMember; st: ElState; w: number; h: number; ctx: Ctx}> = ({el, st, w, h, ctx}) => {
  const c = el.chart!;
  const n = c.points.length;
  const size = Math.min(ctx.world.label.size * 0.75, (w / n) / 6.5);
  const top = h * 0.16;
  const base = h * 0.8;
  const slot = (w * 0.92) / n;
  const left0 = w * 0.04;
  const fmt = (v: number) => (Number.isInteger(v) ? String(v) : String(v));
  const xs = c.points.map((_, i) => left0 + slot * (i + 0.5));
  const ys = c.points.map((p) => base - (base - top) * p.share);
  const line = xs.map((x, i) => `${i ? 'L' : 'M'} ${x} ${ys[i]}`).join(' ');
  return (
    <>
      {c.unit && (
        <div style={{position: 'absolute', left: left0, top: 0, fontFamily: font.body, fontWeight: 600, fontSize: size * 0.8, color: ctx.set.ink_soft}}>{c.unit}</div>
      )}
      <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <line x1={left0} y1={base} x2={w - left0} y2={base} stroke={ctx.set.ink} strokeWidth={4} />
        {c.type === 'bar' && c.points.map((p, i) => {
          const g = share(st.draw, i, n);
          const bh = (base - top) * p.share;
          return (
            <React.Fragment key={i}>
              <rect x={xs[i] - slot * 0.3} y={base - bh} width={slot * 0.6} height={bh} fill="none" stroke={ctx.set.ink_soft} strokeWidth={3} strokeDasharray="10 8" opacity={0.35 * (1 - g)} />
              <rect x={xs[i] - slot * 0.3} y={base - bh * g} width={slot * 0.6} height={bh * g} fill={i === n - 1 ? ctx.world.accent : ctx.set.ink} opacity={0.9} />
            </React.Fragment>
          );
        })}
        {c.type === 'line' && (
          <>
            <path d={line} stroke={ctx.set.ink_soft} strokeWidth={4} strokeDasharray="12 9" fill="none" opacity={0.35} />
            <path d={line} stroke={ctx.world.accent} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - st.draw} />
            {c.points.map((_, i) => (
              <circle key={i} cx={xs[i]} cy={ys[i]} r={11} fill={st.draw >= i / Math.max(n - 1, 1) - 0.001 ? ctx.world.accent : ctx.set.surface} stroke={ctx.world.accent} strokeWidth={4} />
            ))}
          </>
        )}
      </svg>
      {c.points.map((p, i) => {
        const done = c.type === 'bar' ? share(st.draw, i, n) : st.draw >= i / Math.max(n - 1, 1) - 0.001 ? 1 : 0;
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: xs[i] - slot / 2, width: slot, top: ys[i] - size * 1.55, textAlign: 'center',
              fontFamily: font.display, fontWeight: 800, fontSize: size * 1.1, color: ctx.set.ink, opacity: done >= 1 ? 1 : 0}}>{fmt(p.value)}</div>
            <div style={{position: 'absolute', left: xs[i] - slot / 2, width: slot, top: base + size * 0.5, display: 'flex', justifyContent: 'center'}}>
              <Written text={p.label} p={1} ctx={ctx} size={size * 0.8} />
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

const Figure: React.FC<{el: CastMember; st: ElState; ctx: Ctx}> = ({el, st, ctx}) => {
  if (el.figure === 'axolotl') {
    const s = st.state ?? {from: 'gilled', to: 'gilled', p: 1};
    return <AxolotlSide from={s.from} to={s.to} p={s.p} ink={ctx.ink} />;
  }
  if (el.figure === 'tulip') {
    const s = st.state ?? {from: 'plain', to: 'plain', p: 1};
    return <Tulip from={s.from} to={s.to} p={s.p} ink={ctx.ink} />;
  }
  if (el.figure === 'bulb') return <Bulb ink={ctx.ink} />;
  if (el.figure === 'tadpole') return <Tadpole ink={ctx.ink} />;
  if (el.figure === 'eggs') return <Eggs ink={ctx.ink} />;
  if (el.figure === 'tank') return <Tank ink={ctx.ink} />;
  if (el.figure === 'drop') return <Drop ink={ctx.ink} accent={ctx.world.accent} />;
  return null;
};

const Element: React.FC<{el: CastMember; st: ElState; ctx: Ctx}> = ({el, st, ctx}) => {
  const {W, H, safe} = ctx;
  const w = st.place.w * W;
  const real = el.kind === 'print' || el.kind === 'footage';
  const b = real ? ctx.world.print.border : 0;
  const h = real ? (w - 2 * b) * el.aspect + 2 * b : w * el.aspect;
  const cx = st.place.x * W;
  const cy = st.place.y * H;
  const slide = 1 - st.appear;
  const dx = st.from === 'left' ? -900 * slide : st.from === 'right' ? 900 * slide : 0;
  const dy = st.from === 'bottom' ? 700 * slide : st.from === 'top' ? -700 * slide : 0;
  const opacity = (st.from === 'fade' ? st.appear : Math.min(1, st.appear * 3)) * (1 - st.leave);
  // credit is "licence" or "author · licence" (studio/storyboard.py short_credit): the licence is the last part
  // and never breaks across lines (no lone "4.0" on its own line)
  const creditParts = (el.credit ?? '').split(' · ').filter(Boolean);
  const licence = creditParts.pop();
  const stripText = [el.caption, ...creditParts].filter(Boolean).join(' · ');
  const strip = real && (stripText || licence) ? {text: stripText, licence} : null;
  const stripSize = ctx.world.source_strip.size;
  // the strip and label sit under the element, kept inside the safe frame (studio/layout.py text_block);
  // small elements get them beside
  const beside = w < 200;
  const onRight = cx > W / 2;
  const stripW = Math.min(w + 300, safe[2] - safe[0]);
  const stripLeft = Math.min(Math.max(cx - stripW / 2, safe[0]), safe[2] - stripW) - (cx - w / 2);
  return (
    <div style={{position: 'absolute', left: cx - w / 2 + dx, top: cy - h / 2 + dy + 40 * st.leave, width: w, height: h, opacity}}>
      <div
        style={{
          position: 'absolute', inset: 0, rotate: `${el.rotate ?? 0}deg`,
          ...(real ? {background: ctx.world.print.border_color, padding: b, boxShadow: ctx.world.print.shadow, boxSizing: 'border-box'} : {}),
        }}
      >
        <div style={{position: 'relative', width: '100%', height: '100%', overflow: real ? 'hidden' : 'visible'}}>
          {el.kind === 'print' && <img src={staticFile(el.src!)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block'}} />}
          {el.kind === 'footage' && <Footage el={el} w={w - 2 * b} h={h - 2 * b} />}
          {el.kind === 'drawing' && <Figure el={el} st={st} ctx={ctx} />}
          {el.kind === 'tally' && <Tally el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'route' && <Route el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'chain' && <Chain el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'map_route' && <MapRoute el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'timeline_bar' && <TimelineBar el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'quote_card' && <QuoteCard el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'chart' && <Chart el={el} st={st} w={w} h={h} ctx={ctx} />}
          {el.kind === 'label' && (
            <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Written text={el.text!} p={st.appear} ctx={ctx} size={el.style === 'source' ? stripSize : labelSize(el.text!, w, h, ctx)}
                color={el.style === 'source' ? ctx.set.ink_soft : undefined} />
            </div>
          )}
        </div>
        <Marks st={st} w={w} h={h} ctx={ctx} />
        {st.stamp && (
          <div style={{position: 'absolute', left: w * 0.5, top: h * 0.12, translate: '-50% 0'}}>
            <StampMark text={st.stamp.text} sinceMs={st.stamp.sinceMs} ctx={ctx} w={w} />
          </div>
        )}
      </div>
      <div style={{position: 'absolute', top: beside ? h / 2 - ctx.world.label.size * 0.6 : h + 14, left: beside ? (onRight ? -724 : w + 24) : stripLeft, width: beside ? 700 : stripW,
        display: 'flex', flexDirection: 'column', alignItems: beside ? (onRight ? 'flex-end' : 'flex-start') : 'center', gap: 10}}>
        {strip && (
          <div style={{fontFamily: font.body, fontWeight: 500, fontSize: stripSize, color: ctx.set.ink_soft, textAlign: 'center'}}>
            {strip.text}
            {strip.licence && (
              <span style={{whiteSpace: 'nowrap'}}>{strip.text ? ' · ' : ''}{strip.licence}</span>
            )}
          </div>
        )}
        {st.label && <Written text={st.label.text} p={st.label.p} ctx={ctx} />}
      </div>
    </div>
  );
};

// --- the stage -----------------------------------------------------------------------------------

const Surface: React.FC<{set: WorldSet; world: World}> = ({set, world}) => {
  const side = world.light_from === 'left' ? 'to right' : world.light_from === 'right' ? 'to left' : 'to bottom';
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `linear-gradient(${side}, rgba(255,255,255,0.10), rgba(0,0,0,0.10))`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 65% at 50% 45%, ${set.surface}00 50%, ${set.surface_edge} 100%)`}} />
    </AbsoluteFill>
  );
};

export const Stage: React.FC<{timeline: StageTimeline}> = ({timeline}) => {
  useFonts();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const tl = timeline;
  if (!tl.camera?.length) return <AbsoluteFill style={{background: '#000'}} />;
  const setName = [...tl.sets].reverse().find((s) => s.at_ms <= ms)?.set ?? tl.sets[0].set;
  const set = tl.world.sets[setName];
  const dark = setName !== 'light';
  const W = tl.width;
  const H = tl.height;
  const ctx: Ctx = {
    W,
    H,
    safe: tl.safe,
    world: tl.world,
    set,
    fps,
    ms,
    ink: {ink: set.ink, soft: set.ink_soft, wash: dark ? '#3E5566' : '#CDB99A', gill: dark ? '#C98A80' : '#B5655A'},
  };
  const cam0 = cameraAt(tl.camera, ms);
  const cam = {...cam0, scale: cam0.scale * driftAt(tl.camera, tl.beats, tl.audio.drops, ms)};
  const beat = beatAt(tl.beats, ms);
  return (
    <AbsoluteFill style={{background: set.surface, overflow: 'hidden'}}>
      <Surface set={set} world={tl.world} />
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0',
          transform: `translate(${W / 2}px, ${H / 2}px) scale(${cam.scale}) translate(${-cam.x}px, ${-cam.y}px)`,
        }}
      >
        {tl.cast.map((el) => {
          const st = elementAt(el, tl.events, ms, beat);
          return st.visible ? <Element key={el.id} el={el} st={st} ctx={ctx} /> : null;
        })}
      </div>
      <Grain amount={set.grain} vignette={0.18} />
      {tl.captions_mode === 'burned' && <Captions pages={tl.captions} />}
      {tl.draft && (
        <div style={{position: 'absolute', top: 40, right: 40, fontFamily: font.body, fontSize: 26, color: set.ink_soft, opacity: 0.6}}>
          DRAFT · {beat.id}
        </div>
      )}
    </AbsoluteFill>
  );
};
