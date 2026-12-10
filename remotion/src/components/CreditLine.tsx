import React from 'react';
import {color, font, layout, size} from '../theme';

export const CreditLine: React.FC<{text: string}> = ({text}) => (
  <div
    style={{
      position: 'absolute',
      left: layout.margin,
      top: layout.creditY,
      fontFamily: font.body,
      fontWeight: 500,
      fontSize: size.credit,
      color: color.text,
      opacity: 0.6,
      textShadow: '0 1px 6px rgba(0,0,0,0.9)',
    }}
  >
    {text}
  </div>
);
