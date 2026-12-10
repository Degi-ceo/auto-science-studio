import '@fontsource/inter/500.css';
import '@fontsource/inter/800.css';
import '@fontsource/inter-tight/900.css';
import '@fontsource/source-serif-4/500.css';
import '@fontsource/caveat/700.css';
import {useEffect, useState} from 'react';
import {continueRender, delayRender} from 'remotion';

const FACES = [
  '500 28px Inter',
  '800 68px Inter',
  '900 96px "Inter Tight"',
  '500 60px "Source Serif 4"',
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
