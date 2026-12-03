// 使い方: node render.js '<タイトル（\nで改行）>' '<サブ>' '<カテゴリ>' <出力png>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [title, sub, cat, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'eyecatch.html'));
  await p.evaluate(([t, s, c]) => {
    const h = document.getElementById('title');
    h.innerHTML = t.split('\\n').map(x => x.replace(/&/g,'&amp;').replace(/</g,'&lt;')).join('<br>');
    document.getElementById('sub').textContent = s;
    document.getElementById('cat').textContent = c;
    if (!s) document.getElementById('sub').remove();
    let fs = 76; while (h.scrollWidth > h.clientWidth + 1 || h.getBoundingClientRect().height > 300) { fs -= 2; h.style.setProperty('--fs', fs + 'px'); if (fs < 48) break; }
  }, [title, sub || '', cat]);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out });
  await b.close();
})();
