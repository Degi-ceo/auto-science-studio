import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig, spring } from 'remotion';

interface Props {
  spec: string;
  headline?: string | null;
  isShort: boolean;
}

export const DataChart: React.FC<Props> = ({ spec, headline, isShort }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const grow = spring({ frame, fps, config: { damping: 15, stiffness: 100 } });

  const [mode, payload = ''] = spec.split(':');
  const pairs = payload
    .split(',')
    .filter(Boolean)
    .map((item) => {
      const [label, valStr] = item.split('=');
      return { label: label?.trim() || '', value: parseFloat(valStr || '0') || 0 };
    });

  const maxVal = Math.max(...pairs.map((p) => p.value), 1);

  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: isShort ? 56 : 120 }}>
      {headline && (
        <div
          style={{
            color: '#F8FAFC',
            fontFamily: 'system-ui, -apple-system, sans-serif',
            fontWeight: 900,
            fontSize: isShort ? 48 : 56,
            textAlign: 'center',
            marginBottom: 48,
            textTransform: 'uppercase',
            letterSpacing: 1,
          }}
        >
          {headline}
        </div>
      )}

      {(mode === 'bar_comparison' || mode === 'line_chart') && pairs.length > 0 ? (
        <div
          style={{
            display: 'flex',
            alignItems: 'flex-end',
            justifyContent: 'center',
            gap: isShort ? 36 : 72,
            height: isShort ? 520 : 440,
            width: '100%',
            maxWidth: 1100,
            padding: 36,
            backgroundColor: 'rgba(15, 29, 42, 0.85)',
            border: '2px solid rgba(56, 189, 248, 0.35)',
            borderRadius: 16,
          }}
        >
          {pairs.map((p, idx) => {
            const pct = (p.value / maxVal) * 100 * grow;
            const isPeak = p.value === maxVal;
            return (
              <div
                key={idx}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  flex: 1,
                  height: '100%',
                  justifyContent: 'flex-end',
                }}
              >
                <div
                  style={{
                    color: isPeak ? '#F59E0B' : '#38BDF8',
                    fontFamily: 'system-ui, sans-serif',
                    fontWeight: 900,
                    fontSize: isShort ? 34 : 38,
                    marginBottom: 12,
                  }}
                >
                  {p.value.toLocaleString()}
                </div>
                <div
                  style={{
                    width: '72%',
                    height: `${Math.max(4, pct * 0.72)}%`,
                    backgroundColor: isPeak ? '#F59E0B' : '#38BDF8',
                    borderRadius: '8px 8px 0 0',
                    boxShadow: isPeak ? '0 0 30px rgba(245, 158, 11, 0.45)' : 'none',
                  }}
                />
                <div
                  style={{
                    marginTop: 16,
                    color: '#CBD5E1',
                    fontFamily: 'system-ui, sans-serif',
                    fontWeight: 700,
                    fontSize: isShort ? 24 : 26,
                    textAlign: 'center',
                  }}
                >
                  {p.label}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div
          style={{
            transform: `scale(${0.85 + 0.15 * grow})`,
            padding: '44px 64px',
            borderRadius: 18,
            backgroundColor: 'rgba(15, 29, 42, 0.92)',
            border: '3px solid #F59E0B',
            color: '#F59E0B',
            fontFamily: 'system-ui, sans-serif',
            fontWeight: 900,
            fontSize: isShort ? 58 : 72,
            textAlign: 'center',
          }}
        >
          {payload || headline}
        </div>
      )}
    </AbsoluteFill>
  );
};
