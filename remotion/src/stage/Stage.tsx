// One continuous set for the whole film (PLAN.md 4.4). Elements live on a table at fixed places;
// the camera moves over the table; every change comes from the event list the storyboard compiled.
import React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './components/Captions';
import {Grain} from './components/Grain';
import {useFonts} from '../fonts';
import {font} from '../theme';
import {AxolotlSide, Drop, Eggs, Ink, Tadpole, Tank} from './figures';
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

const Figure: React.FC<{el: CastMember; st: ElState; ctx: Ctx}> = ({el, st, ctx}) => {
  if (el.figure === 'axolotl') {
    const s = st.state ?? {from: 'gilled', to: 'gilled', p: 1};
    return <AxolotlSide from={s.from} to={s.to} p={s.p} ink={ctx.ink} />;
  }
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
          {el.kind === 'label' && (
            <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Written text={el.text!} p={st.appear} ctx={ctx} size={el.style === 'source' ? stripSize : undefined}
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
