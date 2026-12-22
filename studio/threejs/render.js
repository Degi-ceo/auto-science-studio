// Renders one threejs shot: node render.js job.json (written by studio/blender/threejs.py).
const fs = require('fs');
const { chromium } = require('playwright');
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const b = await chromium.launch({ executablePath: job.browser,
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: job.w, height: job.h }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') console.log('error: ' + m.text()); });
  await p.goto(job.url);
  await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
  await p.evaluate(j => window.setup(j), job);
  const frames = job.only || [...Array(job.frames).keys()];
  for (const f of frames) {
    await p.evaluate(t => window.frame(t), f / job.fps);
    await p.screenshot({ path: `${job.out}/${String(f).padStart(5, '0')}.png` });
  }
  await b.close();
})().catch(e => { console.log('Error: ' + e.message); process.exit(1); });
