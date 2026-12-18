import { createRequire } from 'node:module'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtemp, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
const { chromium, webkit } = createRequire(import.meta.url)('playwright')
const url = new URL('./study.html', import.meta.url).href
const dir = await mkdtemp(join(tmpdir(), 'pilot-synthetic-'))
const errors = []
async function session(browser, fake, language) {
  const page = await browser.newPage({ viewport: { width: 375, height: 812 } })
  page.setDefaultTimeout(12000)
  page.on('request', (r) => {
    if (!r.url().startsWith('file:') && !r.url().startsWith('blob:'))
      errors.push(r.url())
  })
  page.on('pageerror', (e) => errors.push(e.message))
  await page.addInitScript((capture) => {
    const timer = window.setTimeout
    // Only the synthetic media run uses full-length real-time recording.
    window.setTimeout = (fn, ms, ...args) =>
      timer(fn, capture && ms === 5000 ? 5000 : Math.min(ms, 25), ...args)
    if (!capture)
      Object.defineProperty(navigator, 'mediaDevices', {
        value: {
          getUserMedia: () => {
            throw Error('No devices')
          },
        },
      })
  }, fake)
  await page.goto(url)
  if (language === 'en') await page.click('#lang')
  assert.equal(await page.locator('html').getAttribute('lang'), language)
  assert(await page.locator('#setup').isDisabled())
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  )
  if (process.env.PREVIEW && !fake)
    await page.screenshot({
      path: join(process.env.PREVIEW, language + '.png'),
      fullPage: true,
    })
  await page.click('#practice')
  await page.click('#next')
  await page.click('#stop')
  assert(await page.locator('#intro').isVisible())
  if (fake) {
    await page.check('#consent')
    await page.click('#setup')
    await page.waitForSelector('#next')
    await page.evaluate(() => {
      window.testTracks = document.querySelector('video').srcObject.getTracks()
    })
    assert.deepEqual(
      await page.evaluate(() => testTracks.map((t) => t.kind).sort()),
      ['audio', 'video'],
    )
  } else await page.click('#practice')
  for (let i = 1; i <= 20; i++) {
    await page.waitForSelector('#next')
    assert((await page.textContent('#counter')).endsWith(' ' + i + ' / 20'))
    await page.click('#next')
  }
  await page.waitForSelector('#done')
  assert.equal(await page.locator('#save').isVisible(), fake)
  if (fake) {
    assert(
      await page.evaluate(() =>
        testTracks.every((t) => t.readyState === 'ended'),
      ),
    )
    const download = page.waitForEvent('download')
    await page.click('#save')
    await (await download).saveAs(join(dir, 'synthetic.zip'))
    execFileSync(process.env.PYTHON || 'python3', [
      '-c',
      `
import json,zipfile,sys
from collections import Counter
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.testzip() is None and len(z.namelist())==22
    rows=json.loads(z.read('key.json'))['rows']
    assert len(rows)==len(set(r['clip'] for r in rows))==20
    assert len(z.read('review.csv').splitlines())==21
    for r in rows:
        assert z.getinfo(r['clip']+'.webm').file_size>1000
    for b in range(5):
        pairs=Counter((r['seen'],r['other']) for r in rows if r['block']==b)
        assert pairs==Counter((k%2+1,b>0 and k>1) for k in range(4))
`,
      join(dir, 'synthetic.zip'),
    ])
  }
  await page.click('#stop')
  assert(await page.locator('#intro').isVisible())
  assert(await page.locator('#setup').isDisabled())
  await page.close()
  console.log(
    language,
    fake ? 'synthetic capture and ZIP verified' : 'rehearsal passed',
  )
}
try {
  const web = await webkit.launch({
    executablePath: process.env.WEBKIT_BIN || undefined,
  })
  try {
    await session(web, false, 'el')
    await session(web, false, 'en')
  } finally {
    await web.close()
  }
  const chrome = await chromium.launch({
    executablePath: process.env.CHROME_BIN || undefined,
    args: [
      '--use-fake-device-for-media-stream',
      '--use-fake-ui-for-media-stream',
    ],
  })
  try {
    await session(chrome, true, 'el')
  } finally {
    await chrome.close()
  }
  assert.deepEqual(errors, [])
} finally {
  await rm(dir, { force: true, recursive: true })
}
