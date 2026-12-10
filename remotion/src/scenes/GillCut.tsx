import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {layout} from '../theme';
import type {SceneProps} from './index';
import {Axolotl, GILL} from './parts/Axolotl';
import {clamp, Label, Plate, PlateDefs, RED, WATER} from './parts/plate';

// Duméril's experiment as a naturalist's plate: an axolotl from above, in its tank.
// step 0: the gills are cut off
// step 1: the animal stays in the water (the experiment failed)
// step 2: the gills grow back
const CX = layout.width / 2;
const TOP = 380; // screen y of the snout
const S = 0.9; // drawing scale
const at = (x: number, y: number) => ({x: CX + x * S, y: TOP + y * S});
const SURFACE = 330;

export const GillCut: React.FC<SceneProps> = ({frames, steps, caption}) => {
  const frame = useCurrentFrame();
  const cutAt = steps[0] ?? Math.round(frames * 0.3);
  const failAt = steps[1] ?? Math.round(frames * 0.55);
  const growAt = steps[2] ?? Math.round(frames * 0.78);
  const draw = interpolate(frame, [0, 18], [0, 1], clamp);
  const cut = interpolate(frame, [cutAt, cutAt + 6], [0, 1], clamp);
  const drop = interpolate(frame, [cutAt + 4, cutAt + 24], [0, 1], clamp);
  const fail = interpolate(frame, [failAt, failAt + 14], [0, 1], clamp);
  const grow = interpolate(frame, [growAt, growAt + Math.max(30, frames - growAt - 20)], [0, 1], clamp);
  const sway = Math.sin(frame / 11);
  const bob = Math.sin(frame / 17) * 6;
  const blink = frame % 95 < 4;
  // Each label leaves before the next one is drawn.
  const cutLabel = Math.min(cut * 1.6, 1 - fail);
  const failLabel = Math.min(fail, 1 - grow * 3);
  const growLabel = interpolate(grow, [0.15, 0.5], [0, 1], clamp);
  const gillL = at(-150, 178);
  const gillR = at(150, 178);
  const tail = at(30, 780);

  return (
    <AbsoluteFill>
      <Plate title="Ambystoma mexicanum · from above" footer={`Schematic, not to scale · ${caption}`}>
        <svg width={layout.width} height={layout.height} style={{position: 'absolute'}}>
          <PlateDefs />
          {/* the tank: a wash of water and a wavering surface line */}
          <rect x={92} y={SURFACE} width={layout.width - 184} height={900} fill={WATER} opacity={0.32} filter="url(#wash)" />
          <path
            d={`M 92 ${SURFACE} Q ${CX / 2} ${SURFACE - 8 + bob} ${CX} ${SURFACE} T ${layout.width - 92} ${SURFACE}`}
            stroke="#4E8AA6"
            strokeWidth={4}
            fill="none"
            filter="url(#ink)"
          />
          {[0, 1, 2, 3].map((i) => {
            const t = ((frame + i * 29) % 120) / 120;
            return (
              <circle key={i} cx={190 + i * 230 + Math.sin(frame / 9 + i) * 8} cy={1180 - t * 820} r={7 + (i % 2) * 5}
                stroke="#4E8AA6" strokeWidth={3} fill="none" opacity={0.6 * (1 - t)} />
            );
          })}
          <g transform={`translate(${CX} ${TOP + bob}) scale(${S})`}>
            <Axolotl draw={draw} cut={cut} drop={drop} grow={grow} sway={sway} blink={blink} />
          </g>
        </svg>
        <Label x={235} y={820} tx={gillL.x} ty={gillL.y + 40} progress={cutLabel} tint={RED}>
          gills cut off
        </Label>
        <Label x={790} y={1060} tx={tail.x + 40} ty={tail.y + 60} progress={failLabel}>
          still in the water
        </Label>
        <Label x={850} y={700} tx={gillR.x + 30} ty={gillR.y - 10} progress={growLabel} tint={GILL}>
          growing back
        </Label>
      </Plate>
    </AbsoluteFill>
  );
};
