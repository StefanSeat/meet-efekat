import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {Underline} from '@remotion/rough-notation';
import {Arrow, BrushTitle, Cutout, Panel, Pin, Swoosh, Txt, VoxBg} from '../vox';
import {InkMap, LL, makeProjection} from '../maps';
import {C, clamp, hand} from '../theme';

const proj = makeProjection([[18.6, 42.1], [23.2, 46.3]], [[1490, 640], [1760, 960]]);

export const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const [bx, by] = proj(LL.Belgrade) as [number, number];
  return (
    <VoxBg>
      {/* collage behind Stefan: impressionist sky + Belgrade 1900 postcard + paper */}
      <Panel src="pd/sky.png" x={880} y={40} w={760} rot={-3} delay={0} from="top" />
      <Panel src="pd/sheet_red.png" x={1300} y={380} w={420} rot={6} delay={4} from="right" shadow={false} />
      <Panel src="pd/terazije.png" x={760} y={560} w={560} rot={4} delay={6} from="left" />
      <Swoosh d="M 840 300 C 1000 120, 1350 160, 1560 330" delay={14} />
      <Cutout name="me_art_w" x={1020} y={150} h={930} delay={6} from="bottom" />
      <Txt x={130} y={190} delay={10} font="hand" size={64} color={C.muted} rot={-3}>hi there,</Txt>
      <BrushTitle text="I'm Stefan" x={130} y={270} size={150} delay={16} width={720} brushColor={C.ink} />
      <Txt x={135} y={490} delay={32} size={50} weight={700}>from Belgrade, Serbia</Txt>
      <div style={{opacity: interpolate(frame, [40, 52], [0, 1], clamp)}}>
        <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
          <circle cx={1625} cy={800} r={162} fill="#fff" stroke={C.ink} strokeWidth={6} />
        </svg>
        <div style={{position: 'absolute', inset: 0, clipPath: 'circle(155px at 1625px 800px)'}}>
          <InkMap proj={proj} fills={{Serbia: C.sky, Kosovo: C.sky}} strokeW={3} />
        </div>
        <Pin x={bx} y={by} delay={50} size={50} />
      </div>
      <Arrow d="M 620 560 C 900 700, 1150 880, 1450 830" delay={44} dashed color={C.red} />
      <div style={{position: 'absolute', left: 130, top: 640, width: 680, fontFamily: hand, fontWeight: 700, fontSize: 76, lineHeight: 1.1, color: C.ink, opacity: interpolate(frame, [64, 76], [0, 1], clamp), transform: 'rotate(-2deg)'}}>
        ...and I want to{' '}
        <Underline color={C.red} strokeWidth={5} progress={interpolate(frame, [84, 104], [0, 1], clamp)}>join your team!</Underline>
      </div>
    </VoxBg>
  );
};
