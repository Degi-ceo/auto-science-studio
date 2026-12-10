import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {color, font, size} from '../theme';

export interface AnnotationSpec {
  at: number; // frame, relative to the block
  shape: 'arrow' | 'circle' | 'underline';
  x: number; // 0..1 inside the box
  y: number;
  label: string | null;
}

const DRAW_FRAMES = 10;

// Slightly irregular paths so the mark reads as hand-drawn rather than geometric.
const paths = (shape: AnnotationSpec['shape'], cx: number, cy: number, r: number, side: number) => {
  if (shape === 'circle') {
    return [
      `M ${cx - r} ${cy + 6} C ${cx - r - 8} ${cy - r * 0.85}, ${cx + r * 0.9} ${cy - r * 0.8}, ${cx + r + 4} ${cy - 4} ` +
        `C ${cx + r + 10} ${cy + r * 0.8}, ${cx - r * 0.7} ${cy + r * 0.78}, ${cx - r + 14} ${cy - 18}`,
    ];
  }
  if (shape === 'underline') {
    return [`M ${cx - r} ${cy + 4} C ${cx - r / 3} ${cy - 8}, ${cx + r / 3} ${cy + 12}, ${cx + r} ${cy - 2}`];
  }
  const sx = cx + side * r * 1.5;
  const sy = cy - r * 1.3;
  return [
    `M ${sx} ${sy} C ${sx - side * r * 0.2} ${cy - r * 0.2}, ${cx + side * r * 0.9} ${cy - r * 0.5}, ${cx + side * 14} ${cy - 10}`,
    `M ${cx + side * 52} ${cy - 22} L ${cx + side * 14} ${cy - 10} L ${cx + side * 34} ${cy - 46}`,
  ];
};

export const Annotations: React.FC<{items: AnnotationSpec[]; width: number; height: number}> = ({
  items,
  width,
  height,
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width, height, pointerEvents: 'none'}}>
      {items.map((a, i) => {
        if (frame < a.at) return null;
        const cx = a.x * width;
        const cy = a.y * height;
        const small = Math.min(width, height) < 420;
        const r = a.shape === 'circle' ? Math.min(Math.min(width, height) * 0.17, 200) : small ? 70 : 110;
        const side = a.x > 0.5 ? -1 : 1; // arrows and labels sit toward the roomier side
        const drawn = interpolate(frame - a.at, [0, DRAW_FRAMES], [0, 1], {extrapolateRight: 'clamp'});
        const labelIn = interpolate(frame - a.at, [DRAW_FRAMES - 2, DRAW_FRAMES + 4], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        const labelX = a.shape === 'arrow' ? cx + side * r * 1.5 : cx;
        const labelY = a.shape === 'arrow' ? cy - r * 1.3 - 18 : a.shape === 'circle' ? cy - r - 26 : cy - 40;
        return (
          <React.Fragment key={i}>
            <svg width={width} height={height} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
              {paths(a.shape, cx, cy, r, side).map((d, j) => (
                <path
                  key={j}
                  d={d}
                  fill="none"
                  stroke={color.accent}
                  strokeWidth={small ? 6 : 8}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  pathLength={1}
                  strokeDasharray={1}
                  strokeDashoffset={1 - drawn}
                />
              ))}
            </svg>
            {a.label && (
              <div
                style={{
                  position: 'absolute',
                  left: labelX,
                  top: labelY,
                  transform: 'translate(-50%, -100%) rotate(-3deg)',
                  whiteSpace: 'nowrap',
                  fontFamily: font.hand,
                  fontWeight: 700,
                  fontSize: small ? 46 : size.hand,
                  lineHeight: 1,
                  color: color.accent,
                  opacity: labelIn,
                  WebkitTextStroke: `7px ${color.bg}`,
                  paintOrder: 'stroke fill',
                }}
              >
                {a.label}
              </div>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};
