import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Circle} from '@remotion/rough-notation';
import {Arrow, BrushTitle, Clip, Panel, Count, Label, Txt, VoxBg} from '../vox';
import {C, clamp, sans, serif} from '../theme';

const CHECKS = ['Supporting the sales teams', 'CRM hygiene & clean data', 'Lead assignment & tracking', 'Donesi.com account migration'];

export const GlovoCRM: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <VoxBg>
      <Panel src="pd/manet.png" x={1040} y={150} w={460} rot={-5} delay={10} from="left" />
      <Clip name="p04" x={1450} y={40} w={400} rot={4} delay={6} />
      <Clip name="p18" x={1300} y={540} w={540} rot={-5} delay={14} />
      <Label x={130} y={120} delay={2}>2021 · Glovo · Market Intelligence</Label>
      <BrushTitle text="Joining Glovo" x={130} y={190} size={120} delay={6} width={760} brushColor={C.red} />
      {CHECKS.map((c, i) => {
        const d = 24 + i * 9;
        const p = interpolate(frame, [d, d + 10], [0, 1], {...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1)});
        return (
          <div key={c} style={{position: 'absolute', left: 140, top: 380 + i * 72, display: 'flex', alignItems: 'center', gap: 22, opacity: p, transform: `translateX(${(1 - p) * -30}px)`}}>
            <svg width={44} height={44} viewBox="0 0 44 44">
              <rect x={3} y={3} width={38} height={38} fill="#fff" stroke={C.ink} strokeWidth={4} />
              <path d="M 9 23 L 18 32 L 38 6" fill="none" stroke={C.red} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - interpolate(frame, [d + 6, d + 14], [0, 1], clamp)} />
            </svg>
            <span style={{fontFamily: sans, fontWeight: 700, fontSize: 42, color: C.ink}}>{c}</span>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 140, top: 700, fontFamily: serif, fontSize: 190, lineHeight: 1, color: C.ink}}>
        <Circle color={C.red} strokeWidth={6} padding={{left: 16, right: 16, top: 16, bottom: 16}} progress={interpolate(frame, [96, 116], [0, 1], clamp)}>
          <span style={{opacity: interpolate(frame, [66, 72], [0, 1], clamp)}}><Count to={20000} start={66} dur={30} suffix="+" /></span>
        </Circle>
      </div>
      <Txt x={960} y={760} delay={84} font="hand" size={60} w={300} rot={-4}>accounts in Salesforce</Txt>
      <Arrow d="M 980 860 C 960 900, 930 910, 900 890" delay={92} color={C.red} />
    </VoxBg>
  );
};
