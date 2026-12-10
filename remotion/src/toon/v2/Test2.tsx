import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Grain} from '../../components/Grain';
import {INK, LW} from './style';
import {FACES, HostActor, NEUTRAL, POSES, STAND} from './Host';
import {SCHOLAR} from './looks';
import {Axolotl} from './Axolotl';
import {Board, Desk, Lab, Water} from './sets';

// Rebuilt 12 s hybrid test from v2 parts. Same sentences as the old test:
// "Six went to Auguste Duméril. He looked at those feathery gills and agreed with the textbooks. Larvae. Think tadpoles."
export const TEST2_FRAMES = 360;

const CUTS = [0, 78, 150, 208, 268, 312, TEST2_FRAMES];

type Word = {t: string; from: number; to: number; hot?: boolean};
const PAGES: Word[][] = [
  [{t: 'Six', from: 6, to: 16}, {t: 'went', from: 16, to: 24}, {t: 'to', from: 24, to: 30}],
  [{t: 'Auguste', from: 32, to: 48, hot: true}, {t: 'Duméril.', from: 48, to: 74, hot: true}],
  [{t: 'He', from: 84, to: 92}, {t: 'looked', from: 92, to: 106}, {t: 'at', from: 106, to: 114}],
  [{t: 'those', from: 118, to: 130}, {t: 'feathery', from: 130, to: 152}, {t: 'gills', from: 152, to: 176, hot: true}],
  [{t: 'and', from: 182, to: 192}, {t: 'agreed', from: 192, to: 210}],
  [{t: 'with', from: 212, to: 222}, {t: 'the', from: 222, to: 230}, {t: 'textbooks.', from: 230, to: 262, hot: true}],
  [{t: 'Larvae.', from: 272, to: 306, hot: true}],
  [{t: 'Think', from: 316, to: 330}, {t: 'tadpoles.', from: 330, to: 358, hot: true}],
];
const TALK = PAGES.flat().map((w) => ({from: w.from, to: w.to - 3}));

// One caption system: 2-3 word pages, spring in, the key word in yellow.
const Captions: React.FC<{frame: number; fps: number; y?: number}> = ({frame, fps, y = 1392}) => {
  const page = PAGES.find((p) => frame >= p[0].from - 2 && frame < p[p.length - 1].to + 4);
  if (!page) return null;
  const size = page.map((w) => w.t).join(' ').length > 17 ? 78 : 92;
  const inS = spring({frame: frame - (page[0].from - 2), fps, config: {damping: 13, stiffness: 260}});
  return (
    <div style={{position: 'absolute', left: 0, width: 1080, top: y, display: 'flex', justifyContent: 'center', gap: 22, transform: `scale(${0.8 + 0.2 * inS})`, opacity: Math.min(1, inS * 2)}}>
      {page.map((w, i) => {
        const on = frame >= w.from;
        const pop = spring({frame: frame - w.from, fps, config: {damping: 10, stiffness: 300}});
        return (
          <span key={i} style={{
            fontFamily: 'Inter Tight', fontWeight: 900, fontSize: size, letterSpacing: -1, textTransform: 'uppercase',
            color: on ? (w.hot ? '#ffd23f' : '#fff') : 'rgba(255,255,255,0.55)',
            WebkitTextStroke: `16px ${INK}`, paintOrder: 'stroke fill', textShadow: `0 8px 0 ${INK}`,
            display: 'inline-block', transform: `translateY(${on ? -8 * (1 - pop) : 0}px) scale(${on ? 1 + 0.12 * (1 - pop) : 1})`,
          }}>{w.t}</span>
        );
      })}
    </div>
  );
};

// Drawn in the hand frame: x runs along the forearm, so the lens continues the arm.
const Magnifier: React.FC = () => (
  <g>
    <path d="M -6 0 L 84 0" stroke={INK} strokeWidth={30} strokeLinecap="round" />
    <path d="M -6 0 L 84 0" stroke="#6b452b" strokeWidth={16} strokeLinecap="round" />
    <circle cx={150} cy={0} r={66} fill="#bfe6e6" fillOpacity={0.45} stroke={INK} strokeWidth={26} />
    <circle cx={150} cy={0} r={66} fill="none" stroke="#c9a24a" strokeWidth={12} />
    <path d="M 112 -30 Q 126 -50 156 -50" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" opacity={0.9} />
  </g>
);

const Svg: React.FC<{children: React.ReactNode}> = ({children}) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>{children}</svg>
);

export const Test2: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const shot = CUTS.findIndex((c, i) => frame >= c && frame < CUTS[i + 1]);
  const t = frame - CUTS[shot];
  const dur = CUTS[shot + 1] - CUTS[shot];
  const u = t / dur;
  // punch-in on every cut instead of a flash
  const punch = 1 + 0.07 * (1 - spring({frame: t, fps, config: {damping: 18, stiffness: 220}}));
  let scene: React.ReactNode = null;

  if (shot === 0) {
    // SOURCE: the real portrait on the board, host points at it
    const camX = interpolate(u, [0, 1], [-250, -300]);
    scene = (
      <>
        <div style={{position: 'absolute', transform: `translate(${camX}px, ${-30 + u * 14}px) scale(1.04)`, transformOrigin: '700px 700px'}}><Board /></div>
        <Svg>
          <HostActor x={930} y={1780} s={1.05} frame={t} fps={fps}
            basePose={{...POSES.hips}} baseFace={FACES.wry}
            poseKeys={[
              {at: 22, to: {...STAND, hipY: 12, squash: 0.95, lean: 4}, damping: 16, stiffness: 240},
              {at: 27, to: {...STAND, handL: [-250, -90], bendL: -1, gripL: 'point', handRotL: 0, turn: -0.6, lean: -6, hipX: -12, handR: [98, 150], bendR: -1, gripR: 'fist'}, damping: 9},
            ]}
            faceKeys={[{at: 27, to: {...NEUTRAL, ...FACES.happy, open: 0, gaze: [-0.8, -0.3]}}, {at: 56, to: {...NEUTRAL, ...FACES.wry, gaze: [0, 0]}}]}
            talk={TALK.filter((w) => w.from < 78)}
          />
        </Svg>
        <Desk />
      </>
    );
  } else if (shot === 1) {
    // STORY: the scholar walks to the tank and raises his magnifier
    const push = interpolate(u, [0, 1], [1.22, 1.32]);
    scene = (
      <Svg>
        <g transform={`translate(540 1000) scale(${push}) translate(-500 -1330)`}>
          <Lab tank={<Axolotl x={180} y={1190} s={0.42} phase={t / 50} swim={0.35} frame={t} variant="wild" />} />
          <HostActor x={730} y={1720} s={0.95} frame={t} fps={fps} look={SCHOLAR}
            walk={{until: 30, dir: -1, fromX: 1200}}
            basePose={{turn: -0.7, lean: -5}}
            baseFace={{...FACES.set, lidL: 0.1, lidR: 0.1, gaze: [-0.8, 0.2]}}
            poseKeys={[
              {at: 30, to: {...STAND, turn: -0.7, hipY: 12, squash: 0.95}, damping: 15},
              {at: 36, to: {...STAND, turn: -0.75, lean: -12, hipX: -18, nod: 0.3, handL: [-176, -96], bendL: -1, gripL: 'fist', handRotL: 0, handR: [60, 140], bendR: -1, gripR: 'fist'}, damping: 10},
            ]}
            faceKeys={[{at: 40, to: {...NEUTRAL, browLy: -14, browRy: -4, browRa: 8, lidL: 0, lidR: 0.3, eye: 1.12, gaze: [-0.9, 0.2], mouthW: 16, open: 0.25, smile: -0.1}}]}
            propL={<Magnifier />}
          />
        </g>
      </Svg>
    );
  } else if (shot === 2) {
    // STORY: what he sees through the lens
    const R = 510;
    const cy = 980;
    const drift = interpolate(u, [0, 1], [40, -30]);
    const ring = spring({frame: t - 26, fps, config: {damping: 12}});
    scene = (
      <Svg>
        <rect width={1080} height={1920} fill="#1d1410" />
        <defs><clipPath id="lensClip"><circle cx={540} cy={cy} r={R} /></clipPath></defs>
        <g clipPath="url(#lensClip)">
          <Water frame={t} />
          <Axolotl x={690 + drift} y={1020} s={1.5} phase={t / 44} swim={0.5} frame={t} variant="wild" expr="alert" />
        </g>
        <circle cx={540} cy={cy} r={R} fill="none" stroke={INK} strokeWidth={54} />
        <circle cx={540} cy={cy} r={R} fill="none" stroke="#c9a24a" strokeWidth={30} />
        <circle cx={540} cy={cy} r={R - 16} fill="none" stroke="#f1d98a" strokeWidth={5} />
        <path d="M 250 640 Q 330 540 460 510" fill="none" stroke="#fff" strokeWidth={16} strokeLinecap="round" opacity={0.55} />
        <g opacity={ring}>
          <ellipse cx={0} cy={0} rx={170} ry={250} transform={`translate(${GILL[0] + drift} ${GILL[1]}) rotate(8)`} fill="none" stroke="#ffd23f" strokeWidth={12} strokeDasharray={`${1400 * ring} 1400`} strokeLinecap="round" />
        </g>
      </Svg>
    );
  } else if (shot === 3) {
    // SOURCE: the book plate on the board, circled
    const camX = interpolate(u, [0, 1], [-1090, -1150]);
    const draw = interpolate(t, [14, 34], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    scene = (
      <>
        <div style={{position: 'absolute', transform: `translate(${camX}px, 150px)`}}>
          <Board over={<ellipse cx={1885} cy={672} rx={120} ry={84} fill="none" stroke="#d2382c" strokeWidth={14} strokeLinecap="round" strokeDasharray={`${700 * draw} 700`} transform="rotate(-6 1885 672)" />} />
        </div>
        <Svg>
          <HostActor x={190} y={1800} s={1.02} frame={t} fps={fps}
            basePose={{...POSES.chin}} baseFace={{...FACES.think, gaze: [0.7, -0.6]}}
            poseKeys={[{at: 30, to: {...STAND, ...POSES.pointUp, handR: [210, -150], turn: 0.5}, damping: 9}]}
            faceKeys={[{at: 30, to: {...NEUTRAL, ...FACES.wry, gaze: [0.6, -0.4]}}]}
            talk={TALK.filter((w) => w.from >= 208 && w.from < 268)}
          />
        </Svg>
        <Desk />
      </>
    );
  } else if (shot === 4) {
    // STORY: the verdict
    const st = spring({frame: t - 12, fps, config: {damping: 9, stiffness: 320}});
    scene = (
      <Svg>
        <g transform="translate(540 1000) scale(1.5) translate(-760 -1000)">
          <Lab dim={0.25} />
          <HostActor x={760} y={1720} s={0.95} frame={t} fps={fps} look={SCHOLAR}
            basePose={{turn: -0.3, handL: [-120, 80], bendL: -1, gripL: 'fist'}} baseFace={FACES.set}
            poseKeys={[
              {at: 2, to: {...STAND, hipY: 16, squash: 0.93, nod: 0.4}, damping: 16, stiffness: 260},
              {at: 8, to: {...STAND, ...POSES.pointUp, hipY: -10, turn: -0.2}, damping: 8, stiffness: 240},
              {at: 16, to: {hipY: 0}},
            ]}
            faceKeys={[{at: 8, to: {...NEUTRAL, ...FACES.set, open: 0.6, browLy: -8, browRy: -8}}]}
            talk={[{from: 6, to: 30}]}
          />
        </g>
        {t >= 12 && (
          <g transform={`translate(330 560) rotate(-11) scale(${3.2 - 2.2 * st})`} opacity={Math.min(1, st * 3)}>
            <rect x={-262} y={-98} width={540} height={212} rx={20} fill="#000" opacity={0.3} />
            <rect x={-270} y={-106} width={540} height={212} rx={20} fill="#f7efd9" stroke={INK} strokeWidth={LW.inner} />
            <rect x={-246} y={-82} width={492} height={164} rx={12} fill="none" stroke="#d2382c" strokeWidth={12} />
            <text x={0} y={50} textAnchor="middle" fontFamily="Inter Tight" fontWeight={900} fontSize={138} fill="#d2382c" letterSpacing={6}>LARVA</text>
          </g>
        )}
      </Svg>
    );
  } else {
    // HOST: to camera, with the comparison
    const card = spring({frame: t - 10, fps, config: {damping: 10, stiffness: 200}});
    const zoom = interpolate(t, [0, dur], [1.25, 1.34]);
    scene = (
      <>
        <div style={{position: 'absolute', transform: `translate(-560px, -260px) scale(1.3)`, transformOrigin: '0 0', filter: 'blur(5px) brightness(0.8)'}}><Board /></div>
        <Svg>
          <g transform={`translate(540 1100) scale(${zoom}) translate(-540 -1100)`}>
            <HostActor x={500} y={1760} s={1} frame={t} fps={fps}
              basePose={{...POSES.hips}} baseFace={FACES.wry}
              poseKeys={[
                {at: 6, to: {...STAND, hipY: 10, squash: 0.96}, damping: 16, stiffness: 260},
                {at: 10, to: {...STAND, handR: [190, -40], bendR: 1, gripR: 'fist', handRotR: -10, handL: [-98, 150], bendL: 1, gripL: 'fist', headTilt: 6, lean: 3}, damping: 9},
              ]}
              faceKeys={[{at: 10, to: {...NEUTRAL, ...FACES.happy, open: 0}}]}
              talk={[{from: 4, to: 16}, {from: 18, to: 40}]}
            />
            <g transform={`translate(760 880) rotate(${8 - 14 * (1 - card)}) scale(${card})`}>
              <rect x={-124} y={-164} width={260} height={200} fill="#000" opacity={0.25} />
              <rect x={-130} y={-170} width={260} height={200} fill="#f7efd9" stroke={INK} strokeWidth={LW.inner} />
              {[[-50, -100, 0], [40, -50, 1]].map(([tx, ty, k]) => {
                const wag = Math.sin(t / 3 + k * 2) * 14;
                return (
                  <g key={k} transform={`translate(${tx} ${ty})`}>
                    <path d={`M 26 0 Q 60 ${wag} 92 ${-wag}`} fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" />
                    <path d={`M 26 0 Q 60 ${wag} 92 ${-wag}`} fill="none" stroke="#5a6a4a" strokeWidth={10} strokeLinecap="round" />
                    <ellipse rx={36} ry={28} fill="#5a6a4a" stroke={INK} strokeWidth={LW.inner} />
                    <circle cx={-16} cy={-8} r={7} fill="#fff" stroke={INK} strokeWidth={3} />
                    <circle cx={-17} cy={-8} r={3} fill={INK} />
                  </g>
                );
              })}
            </g>
          </g>
        </Svg>
      </>
    );
  }

  return (
    <AbsoluteFill style={{background: '#1d1410'}}>
      <AbsoluteFill style={{transform: `scale(${punch})`}}>{scene}</AbsoluteFill>
      <Captions frame={frame} fps={fps} />
      <Grain amount={0.09} vignette={0.35} />
    </AbsoluteFill>
  );
};

const GILL: [number, number] = [520, 980];
