import React, {useId} from 'react';

// Toon style kit: thick ink outline, two-tone cel shading clipped inside the shape,
// rim light on the side of the light source. Everything is drawn in a 1080x1920 SVG.

export const INK = '#17141f';
export const LW = 9;

type ShapeFn = (p: React.SVGProps<SVGElement>) => React.ReactElement;

export const useUid = (p = 'u') => p + useId().replace(/[^a-zA-Z0-9]/g, '');

// A filled shape with shading drawn inside its own outline, then the outline on top.
export const Inked: React.FC<{
  shape: ShapeFn;
  fill: string;
  lw?: number;
  children?: React.ReactNode;
}> = ({shape, fill, lw = LW, children}) => {
  const id = useUid('clip');
  return (
    <g>
      <defs>
        <clipPath id={id}>{shape({})}</clipPath>
      </defs>
      {shape({fill})}
      {children ? <g clipPath={`url(#${id})`}>{children}</g> : null}
      {shape({fill: 'none', stroke: INK, strokeWidth: lw, strokeLinejoin: 'round', strokeLinecap: 'round'} as any)}
    </g>
  );
};

// Soft blurred blob, for blush, glows and contact shadows.
export const Soft: React.FC<{cx: number; cy: number; rx: number; ry: number; fill: string; opacity?: number; blur?: number}> = ({
  cx, cy, rx, ry, fill, opacity = 1, blur = 8,
}) => {
  const id = useUid('soft');
  return (
    <g>
      <defs>
        <filter id={id} x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation={blur} />
        </filter>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={fill} opacity={opacity} filter={`url(#${id})`} />
    </g>
  );
};

// Radial light glow (lamp, moon, sun).
export const Glow: React.FC<{cx: number; cy: number; r: number; color: string; opacity?: number}> = ({cx, cy, r, color, opacity = 0.8}) => {
  const id = useUid('glow');
  return (
    <g>
      <defs>
        <radialGradient id={id}>
          <stop offset="0" stopColor={color} stopOpacity={opacity} />
          <stop offset="0.35" stopColor={color} stopOpacity={opacity * 0.45} />
          <stop offset="1" stopColor={color} stopOpacity={0} />
        </radialGradient>
      </defs>
      <circle cx={cx} cy={cy} r={r} fill={`url(#${id})`} />
    </g>
  );
};

// Blur wrapper for background layers (depth of field).
export const Blur: React.FC<{amount: number; children: React.ReactNode}> = ({amount, children}) => {
  const id = useUid('blur');
  return (
    <g>
      <defs>
        <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={amount} />
        </filter>
      </defs>
      <g filter={`url(#${id})`}>{children}</g>
    </g>
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.55}) => {
  const id = useUid('vig');
  return (
    <g>
      <defs>
        <radialGradient id={id} cx="0.5" cy="0.45" r="0.75">
          <stop offset="0.55" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={strength} />
        </radialGradient>
      </defs>
      <rect width={1080} height={1920} fill={`url(#${id})`} />
    </g>
  );
};

export const LinGrad: React.FC<{id: string; stops: [number, string][]; x2?: number; y2?: number}> = ({id, stops, x2 = 0, y2 = 1}) => (
  <linearGradient id={id} x1="0" y1="0" x2={x2} y2={y2}>
    {stops.map(([o, c], i) => (
      <stop key={i} offset={o} stopColor={c} />
    ))}
  </linearGradient>
);

// Muted documentary grade: lower saturation, warm paper tint and fine grain over the whole frame.
export const Graded: React.FC<{saturation?: number; tint?: string; grain?: number; children: React.ReactNode}> = ({
  saturation = 0.72, tint = '#d8b98a', grain = 0.16, children,
}) => {
  const sat = useUid('sat');
  const gr = useUid('grain');
  return (
    <g>
      <defs>
        <filter id={sat}>
          <feColorMatrix type="saturate" values={String(saturation)} />
        </filter>
        <filter id={gr} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={7} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.45  0 0 0 0 0.4  0 0 0 1.2 -0.35" />
        </filter>
      </defs>
      <g filter={`url(#${sat})`}>{children}</g>
      <rect width={1080} height={1920} fill={tint} opacity={0.14} style={{mixBlendMode: 'multiply'}} />
      <rect width={1080} height={1920} filter={`url(#${gr})`} opacity={grain} style={{mixBlendMode: 'overlay'}} />
    </g>
  );
};
