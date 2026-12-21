const { chromium } = require('playwright');
const [show, frames, fps, out, title, sub, sch] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('pageerror:', e.message));
  const u = `http://127.0.0.1:8765/page.html?show=${show}&title=${encodeURIComponent(title)}&sub=${encodeURIComponent(sub)}&sch=${encodeURIComponent(sch||'')}`;
  await p.goto(u); await p.waitForFunction('window.ready === true', null, { timeout: 30000 });
  for (let i = 0; i < +frames; i++) {
    await p.evaluate(t => window.frame(t), i / +fps);
    await p.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.png` });
  }
  await b.close();
})();
