import { createRequire } from 'node:module'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import assert from 'node:assert/strict'
const { webkit } = createRequire(import.meta.url)('playwright')
const browser = await webkit.launch({
  executablePath: process.env.WEBKIT_BIN || undefined,
})
const data = JSON.parse(
  readFileSync(new URL('./results.json', import.meta.url)),
)
const fresh = JSON.parse(
  readFileSync(new URL('./replication.json', import.meta.url)),
)
data.replication = {
  new_games: { unlabelled: fresh.paired_games.eligible },
  new_all: { unlabelled: fresh.paired_games.all_later },
  new_complete: { unlabelled: fresh.paired_games.complete_rounds },
  expanded: { unlabelled: fresh.all_formats.eligible },
  earlier: { unlabelled: data.controlled.transfer.unlabelled },
}
const errors = []
let comparisons = 0
try {
  const page = await browser.newPage({ viewport: { width: 1040, height: 900 } })
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('request', (r) => {
    if (!r.url().startsWith('file:')) errors.push(r.url())
  })
  await page.goto(new URL('./report.html', import.meta.url).href)
  assert.equal(await page.locator('#correct').textContent(), '9 / 16')
  assert.equal(
    await page.locator('#sample').inputValue(),
    'replication.new_games',
  )
  for (const lang of ['en', 'el']) {
    if (lang === 'el') {
      await page.setViewportSize({ width: 375, height: 812 })
      await page.click('#lang')
    }
    assert.equal(await page.locator('html').getAttribute('lang'), lang)
    if (process.env.PREVIEW)
      await page.screenshot({
        path: join(process.env.PREVIEW, 'compare-' + lang + '.png'),
        fullPage: true,
      })
    for (const [src, groups] of Object.entries(data)) {
      for (const [subset, variants] of Object.entries(groups)) {
        await page.selectOption('#sample', src + '.' + subset)
        for (const [model, stats] of Object.entries(variants)) {
          await page.selectOption('#reference', model)
          for (const rule of ['forced', 'agreement', 'agree80', 'agree90']) {
            const result = stats[rule]
            const v = await page.evaluate((rule) => {
              document.getElementById(rule).click()
              return ['correct', 'silent', 'true', 'false', 'warning']
                .map((k) => document.getElementById(k).textContent)
                .concat([
                  document.documentElement.scrollWidth <= innerWidth,
                  document.body.textContent.includes('undefined') &&
                    document
                      .querySelector('main')
                      .textContent.includes('undefined'),
                ])
            }, rule)
            assert.equal(
              v[0],
              result.calls ? result.hits + ' / ' + result.calls : '—',
            )
            assert.equal(v[1], String(result.abstain))
            for (const [i, label] of ['true', 'false'].entries()) {
              const r = result[label]
              assert(
                v[2 + i].includes(r.calls ? r.hits + ' / ' + r.calls : '—'),
              )
            }
            assert(
              v[4].includes(
                result.false_alarms + ' / ' + (stats.n - stats.actual_false),
              ),
            )
            assert(v[5] && !v[6])
            comparisons++
          }
        }
      }
    }
  }
  assert.deepEqual(errors, [])
  console.log(comparisons, 'report views matched the published aggregates')
} finally {
  await browser.close()
}
