import React from 'react';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world50 from 'world-atlas/countries-50m.json';
import world110 from 'world-atlas/countries-110m.json';
import {C} from './theme';

const countries50 = (feature(world50 as any, (world50 as any).objects.countries) as any).features as any[];
const countries110 = (feature(world110 as any, (world110 as any).objects.countries) as any).features as any[];

export type Bounds = [[number, number], [number, number]];
export const makeProjection = (b: Bounds, extent: [[number, number], [number, number]]) =>
  geoMercator().fitExtent(extent, {type: 'Feature', geometry: {type: 'MultiPoint', coordinates: b}} as any);

export const InkMap: React.FC<{proj: ReturnType<typeof makeProjection>; fills?: Record<string, string>; clipBox?: [number, number, number, number]; children?: React.ReactNode; strokeW?: number}> = ({proj, fills = {}, children, strokeW = 1.6}) => {
  const paths = React.useMemo(() => {
    const path = geoPath(proj);
    // Pick detail by zoom: wide views use the light 110m dataset. Only keep shapes that touch the frame.
    const wide = proj.scale() < 1500;
    const src = wide ? countries110 : countries50;
    return src
      .filter((f) => {
        const [[x0, y0], [x1, y1]] = path.bounds(f);
        return x1 > -50 && x0 < 1970 && y1 > -50 && y0 < 1130;
      })
      .map((f) => ({name: f.properties.name as string, d: path(f) as string | null}));
  }, [proj]);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      <defs>
        <pattern id="hatchm" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="9" stroke="rgba(40,35,30,0.13)" strokeWidth="2.5" />
        </pattern>
      </defs>
      {paths.map(({name, d}, i) => {
        if (!d) return null;
        const fill = fills[name];
        return (
          <g key={i}>
            <path d={d} fill={fill ?? 'rgba(255,255,255,0.55)'} stroke={C.ink} strokeOpacity={0.6} strokeWidth={strokeW} strokeLinejoin="round" />
            {fill ? null : <path d={d} fill="url(#hatchm)" />}
          </g>
        );
      })}
      {children}
    </svg>
  );
};

export const LL: Record<string, [number, number]> = {
  Belgrade: [20.46, 44.82], Barcelona: [2.17, 41.39], Zagreb: [15.98, 45.81], Sarajevo: [18.41, 43.86], Ljubljana: [14.51, 46.06], Podgorica: [19.26, 42.44],
  Nairobi: [36.82, -1.29], Lagos: [3.38, 6.52], Skopje: [21.43, 42.0], Split: [16.44, 43.51], 'Niš': [21.9, 43.32], 'Novi Sad': [19.84, 45.27],
};
