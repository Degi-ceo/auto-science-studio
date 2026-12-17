// Every visual constant lives here (docs/design_spec.md).
export const color = {
  bg: '#0B151E',
  accent: '#F59E0B',
  accent2: '#38BDF8',
  text: '#F8FAFC',
  paper: '#F4F1EA',
  ink: '#0F172A',
  muted: '#475569',
  highlight: 'rgba(255, 220, 0, 0.55)',
  dim: '#94A3B8',
  slate: '#5D7286',
  alert: '#C8321E',
  bgLift: '#1A2F42',
};

export const font = {
  body: 'Inter',
  display: 'Inter Tight',
  serif: 'Source Serif 4',
  hand: 'Caveat',
};

export const layout = {
  width: 1080,
  height: 1920,
  margin: 64,
  safeTop: 220,
  safeBottom: 420,
  safeRight: 140,
  captionY: 1290,
  headlineY: 420,
  creditY: 1470,
  cardWidth: 952,
  // Cards are centred in this band, between the top safe area and the captions.
  cardBandTop: 230,
  cardBandHeight: 960,
};

export const size = {
  caption: 88,
  headline: 96,
  headlineNumber: 150,
  quote: 80,
  citation: 32,
  credit: 22,
  hand: 64,
};

export const msToFrame = (ms: number, fps: number) => Math.round((ms / 1000) * fps);
