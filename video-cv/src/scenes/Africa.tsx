import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {Arrow, BrushTitle, Clip, Count, Label, Pin, Txt, VoxBg} from '../vox';
import {InkMap, LL, makeProjection} from '../maps';
import {C, clamp, sans, serif} from '../theme';

const proj = makeProjection([[-6, -6], [44, 50]], [[880, 40], [1880, 1050]]);
const P = (c: string) => proj(LL[c]) as [number, number];

const arc = (a: [number, number], b: [number, number], bend = 0.25) => {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
  const dx = b[0] - a[0], dy = b[1] - a[1];
  return `M${a[0]},${a[1]} Q${mx + dy * bend},${my - dx * bend} ${b[0]},${b[1]}`;
};

const DEST = [
  {c: 'Podgorica', label: 'Montenegro', d: 30, side: 'left' as const},
  {c: 'Lagos', label: 'Nigeria', d: 44, side: 'left' as const},
  {c: 'Nairobi', label: 'Kenya', d: 58, side: 'right' as const},
];

export const Africa: React.FC = () => {
  const frame = useCurrentFrame();
  const bg = P('Belgrade');
  return (
    <VoxBg drift={0.5}>
      <div style={{position: 'absolute', inset: 0, opacity: interpolate(frame, [0, 10], [0, 1], clamp)}}>
        <InkMap proj={proj} fills={{Serbia: C.sky, Kenya: C.pink, Nigeria: C.pink, Montenegro: C.pink}} />
      </div>
      {DEST.map(({c, d}) => <Arrow key={c} d={arc(bg, P(c), c === 'Podgorica' ? 0.6 : 0.22)} delay={d - 16} dur={16} dashed color={C.red} />)}
      <Arrow d={arc(P('Barcelona'), bg, 0.25)} delay={4} dur={14} dashed color={C.blue} head={false} />
      <Pin x={P('Barcelona')[0]} y={P('Barcelona')[1]} delay={4} size={52} color={C.blue} label="Glovo HQ, Barcelona" labelSide="left" />
      <Pin x={bg[0]} y={bg[1]} delay={8} size={48} color={C.blue} label="Belgrade" labelSide="right" />
      {DEST.map(({c, label, d, side}) => {
        const [x, y] = P(c);
        return <Pin key={c} x={x} y={y} delay={d} size={48} label={label} labelSide={side} />;
      })}
      <Clip name="p16" x={100} y={800} w={400} rot={-4} delay={76} />
      <Clip name="p22" x={540} y={790} w={250} rot={5} delay={86} />
      <Label x={110} y={120} delay={2}>2023 – 2024 · Senior Category Manager</Label>
      <BrushTitle text="Going global" x={110} y={190} size={120} delay={6} width={680} brushColor={C.red} />
      <Txt x={115} y={370} delay={20} size={44} w={720}>Wrote the onboarding playbook and trained new category managers in</Txt>
      <Txt x={115} y={510} delay={30} size={56} font="serif" w={760}>Kenya · Nigeria · Montenegro</Txt>
      <div style={{position: 'absolute', left: 115, top: 610, display: 'flex', gap: 60}}>
        {[
          {n: <Count to={100} start={70} suffix="+" />, t: 'suppliers signed', d: 66},
          {n: <Count to={3} start={80} dur={10} />, t: 'people in my team', d: 76},
          {n: <Count to={80} start={90} prefix="€" suffix="K+" />, t: 'brand ad revenue', d: 86},
        ].map((s, i) => (
          <div key={i} style={{opacity: interpolate(frame, [s.d, s.d + 8], [0, 1], clamp)}}>
            <div style={{fontFamily: serif, fontSize: 100, lineHeight: 1, color: C.ink}}>{s.n}</div>
            <div style={{fontFamily: sans, fontWeight: 700, fontSize: 26, color: C.muted, marginTop: 8, width: 200}}>{s.t.toUpperCase()}</div>
          </div>
        ))}
      </div>
    </VoxBg>
  );
};
