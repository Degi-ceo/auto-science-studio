import React from 'react';
import {AbsoluteFill} from 'remotion';
import {color, font, layout, size} from '../theme';

export const TitleCard: React.FC<{text: string}> = ({text}) => (
  <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: layout.margin, paddingBottom: 300}}>
    <div style={{width: 160, height: 6, background: color.accent, marginBottom: 36}} />
    <div
      style={{
        fontFamily: font.display,
        fontWeight: 900,
        fontSize: size.headline,
        lineHeight: 1.05,
        textAlign: 'center',
        textTransform: 'uppercase',
        color: color.text,
      }}
    >
      {text}
    </div>
  </AbsoluteFill>
);
