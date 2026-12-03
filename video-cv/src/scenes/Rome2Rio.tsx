import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {Highlight} from '@remotion/rough-notation';
import {BrushTitle, Cutout, Label, Panel, Swoosh, Txt, VoxBg} from '../vox';
import {C, clamp, hand, serif} from '../theme';

const MODES = [
  {src: 'pd/plane.png', x: 760, y: 40, w: 560, rot: -6, d: 2, from: 'left' as const, label: 'by plane', lx: 800, ly: 70},
  {src: 'pd/train.png', x: 1180, y: 60, w: 700, rot: 3, d: 6, from: 'top' as const, label: 'by train', lx: 1650, ly: 120},
  {src: 'pd/bus.png', x: 1340, y: 560, w: 540, rot: -4, d: 10, from: 'right' as const, label: 'by bus', lx: 1640, ly: 980},
];

export const Rome2Rio: React.FC = () => {
  const frame = useCurrentFrame();
  const dot = interpolate(frame, [58, 100], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const route = (t: number) => [180 + t * 700, 930 - Math.sin(t * Math.PI * 2.2) * 50] as const;
  return (
    <VoxBg>
      {MODES.map((m) => <Panel key={m.src} src={m.src} x={m.x} y={m.y} w={m.w} rot={m.rot} delay={m.d} from={m.from} />)}
      <Panel src="pd/sheet_blue.png" x={980} y={430} w={470} rot={-8} delay={12} from="bottom" shadow={false} />
      <Swoosh d="M 900 520 C 1100 380, 1400 420, 1700 300" delay={14} />
      <Swoosh d="M 960 900 C 1180 760, 1500 820, 1800 700" delay={18} color={C.red} />
      <Cutout name="me_autumn_w" x={930} y={260} h={820} delay={10} from="bottom" />
      {MODES.map((m) => (
        <div key={m.label} style={{position: 'absolute', left: m.lx, top: m.ly, fontFamily: hand, fontWeight: 700, fontSize: 52, color: '#fff', background: C.ink, padding: '0 14px', transform: 'rotate(-3deg)', opacity: interpolate(frame, [m.d + 16, m.d + 22], [0, 1], clamp)}}>{m.label}</div>
      ))}
      <Label x={110} y={140} delay={2} bg={C.red}>2016 – today</Label>
      <BrushTitle text="Rome2Rio" x={110} y={210} size={130} delay={4} width={620} />
      <div style={{position: 'absolute', left: 115, top: 400, whiteSpace: 'nowrap', fontFamily: serif, fontSize: 68, lineHeight: 1.05, color: C.ink, opacity: interpolate(frame, [10, 18], [0, 1], clamp)}}>
        <Highlight color="rgba(156,196,236,0.95)" progress={interpolate(frame, [18, 30], [0, 1], clamp)}>10 years</Highlight> of travel data
      </div>
      <Txt x={115} y={500} delay={20} size={38} w={800}>Data quality for a global trip planner, covering the Balkans and Central Europe</Txt>
      <Label x={115} y={608} delay={30} bg={C.blue} size={28} rot={1}>Freelancer in an international team</Label>
      {/* A to B */}
      <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
        <defs><clipPath id="abclip"><rect x={0} y={0} width={180 + dot * 700} height={1080} /></clipPath></defs>
        <path d={Array.from({length: 61}, (_, i) => { const [x, y] = route(i / 60); return `${i ? 'L' : 'M'}${x},${y}`; }).join(' ')} fill="none" stroke={C.ink} strokeWidth={6} strokeDasharray="16 13" clipPath="url(#abclip)" />
      </svg>
      {[{t: 'A', at: 0, d: 52, bg: C.sky}, {t: 'B', at: 1, d: 98, bg: C.red}].map((p) => {
        const [x, y] = route(p.at);
        return <div key={p.t} style={{position: 'absolute', left: x - 50, top: y - 50, width: 100, height: 100, borderRadius: '50%', background: p.bg, border: `6px solid ${C.ink}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: serif, fontSize: 62, color: C.ink, transform: `scale(${interpolate(frame, [p.d, p.d + 10], [0, 1], {...clamp, easing: Easing.out(Easing.back(3))})})`}}>{p.t}</div>;
      })}
      <Txt x={130} y={730} delay={56} font="hand" size={66} w={800} rot={-2}>helping passengers get from A to B</Txt>
    </VoxBg>
  );
};
