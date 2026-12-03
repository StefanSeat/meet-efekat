import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {Underline} from '@remotion/rough-notation';
import {Arrow, BrushTitle, Cutout, Panel, Swoosh, Txt, VoxBg} from '../vox';
import {C, clamp, hand, sans} from '../theme';

export const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <VoxBg>
      <Panel src="pd/sunrise.png" x={1000} y={120} w={820} rot={3} delay={0} from="top" />
      <Panel src="pd/sheet_blue.png" x={1560} y={560} w={330} rot={-7} delay={4} from="right" shadow={false} />
      <Swoosh d="M 1020 820 C 1200 700, 1500 760, 1860 600" delay={18} />
      <Cutout name="me_art_w" x={1230} y={150} h={940} delay={6} from="right" />
      <Txt x={130} y={200} delay={8} font="hand" size={66} color={C.muted} rot={-3}>so, what's next?</Txt>
      <BrushTitle text="Let's work" x={130} y={280} size={140} delay={14} width={680} brushColor={C.red} />
      <BrushTitle text="together." x={130} y={460} size={140} delay={22} width={600} brush={false} />
      <div style={{position: 'absolute', left: 135, top: 660, fontFamily: hand, fontWeight: 700, fontSize: 70, color: C.ink, transform: 'rotate(-2deg)', opacity: interpolate(frame, [36, 46], [0, 1], clamp)}}>
        I want to <Underline color={C.red} strokeWidth={5} progress={interpolate(frame, [50, 68], [0, 1], clamp)}>join your team!</Underline>
      </div>
      <div style={{position: 'absolute', left: 135, top: 820, fontFamily: sans, fontWeight: 700, fontSize: 38, color: C.ink, lineHeight: 1.5, opacity: interpolate(frame, [64, 76], [0, 1], clamp)}}>
        <div><span style={{background: C.ink, color: '#fff', padding: '2px 12px', marginRight: 16, fontWeight: 900}}>in</span>linkedin.com/in/stefan-seat</div>
        <div><span style={{background: C.red, color: '#fff', padding: '2px 12px', marginRight: 16, fontWeight: 900}}>@</span>stefanseat@gmail.com</div>
      </div>
      <Arrow d="M 960 700 C 1050 620, 1120 560, 1200 560" delay={60} dashed color={C.red} />
    </VoxBg>
  );
};
