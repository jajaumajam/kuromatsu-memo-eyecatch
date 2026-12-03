// 使い方: node render.js '<キーワード（\nで改行・2〜3行）>' '<トピック（省略可）>' <出力png>  ※中央720×720に全要素を収める（Instagram用に切り抜き可）
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [title, kicker, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'eyecatch.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(([t, k]) => {
    const h = document.getElementById('title');
    h.innerHTML = t.split('\\n').map(x => x.replace(/&/g,'&amp;').replace(/</g,'&lt;')).join('<br>');
    const kk = document.getElementById('kicker');
    if (k) kk.textContent = k; else kk.remove();
    let fs = 130; while (h.getBoundingClientRect().width > 620 || h.getBoundingClientRect().height > 370) { fs -= 2; h.style.setProperty('--fs', fs + 'px'); if (fs < 80) break; }
  }, [title, kicker || '']);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out });
  await b.close();
})();
