// Builds remotion/src/toon/seg/atlantic.json: land outline (Natural Earth 110m via world-atlas, public domain)
// on an orthographic projection centred on the Atlantic, plus the Mexico City -> Paris great-circle route.
// Run from a folder that has d3-geo, topojson-client and world-atlas installed:
//   node tools/make_map.mjs <node_modules dir> <out.json>
import {createRequire} from 'module';
import fs from 'fs';
const [, , nm, out] = process.argv;
const require = createRequire(nm + '/');
const {geoOrthographic, geoPath, geoInterpolate, geoGraticule10} = await import(nm + '/d3-geo/src/index.js');
const topo = require('topojson-client');
const world = JSON.parse(fs.readFileSync(nm + '/world-atlas/land-110m.json', 'utf8'));
const land = topo.feature(world, world.objects.land);
const R = 640;
const proj = geoOrthographic().rotate([52, -30]).scale(R).translate([0, 0]).clipAngle(90).precision(0.3);
const path = geoPath(proj).digits(1);
const MEX = [-99.13, 19.43], PAR = [2.35, 48.86];
const ip = geoInterpolate(MEX, PAR);
const route = Array.from({length: 61}, (_, i) => proj(ip(i / 60)).map((v) => Math.round(v * 10) / 10));
fs.writeFileSync(out, JSON.stringify({r: R, land: path(land), grid: path(geoGraticule10()), route, mex: proj(MEX), par: proj(PAR)}));
console.log('ok', path(land).length);
