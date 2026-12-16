import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/inter/800.css';
import '@fontsource/inter/900.css';
import '@fontsource/inter-tight/500.css';
import '@fontsource/inter-tight/600.css';
import '@fontsource/inter-tight/700.css';
import '@fontsource/inter-tight/800.css';
import '@fontsource/inter-tight/900.css';
import '@fontsource/source-serif-4/500.css';
import '@fontsource/source-serif-4/500-italic.css';
import '@fontsource/source-serif-4/600.css';
import '@fontsource/source-serif-4/700.css';
import '@fontsource/caveat/700.css';
import {useEffect, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import {font} from './theme';
import {Font} from './stage/types';

// A world names its fonts by role (worlds/<id>.json, schemas/world.schema.json definitions.font).
export const fontFamily = (f: Font): string => (f === 'serif' ? font.serif : f === 'display' ? font.display : font.body);

const WEIGHTS = [500, 600, 700, 800, 900];
const FACES = [
  ...WEIGHTS.map((w) => `${w} 40px Inter`),
  ...WEIGHTS.map((w) => `${w} 40px "Inter Tight"`),
  ...[500, 600, 700].map((w) => `${w} 40px "Source Serif 4"`),
  'italic 500 40px "Source Serif 4"',
  '700 64px Caveat',
];

// Hold the render until every face is loaded, so no frame falls back to a system font.
export const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all(FACES.map((f) => document.fonts.load(f)))
      .then(() => document.fonts.ready)
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};
