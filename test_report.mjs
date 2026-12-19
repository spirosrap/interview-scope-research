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
const within = JSON.parse(
  readFileSync(new URL('./within_results.json', import.meta.url)),
)
data.within = Object.fromEntries(
  Object.entries(within).map(([k, x]) => [
    k,
    Object.fromEntries(
      Object.entries(x.models).map(([m, v]) => [
        m,
        { ...v, n: x.n, actual_false: x.actual_false },
      ]),
    ),
  ]),
)
const errors = []
let comparisons = 0
try {
  const page = await browser.newPage({ viewport: { width: 1040, height: 900 } })
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('request', (r) => {
    if (!r.url().startsWith('file:')) errors.push(r.url())
  })
  await page.goto(new URL('./report.html', import.meta.url).href)
  assert.equal(await page.locator('#correct').textContent(), '7 / 16')
  assert.equal(await page.locator('#sample').inputValue(), 'within.later')
  for (const lang of ['en', 'el']) {
    if (lang === 'el') {
      await page.setViewportSize({ width: 375, height: 812 })
      await page.click('#lang')
    }
    assert.equal(await page.locator('html').getAttribute('lang'), lang)
    await page.selectOption('#sample', 'within.later')
    await page.locator('#forced').click()
    await page.locator('[data-pick=personal_direction]').click()
    assert.equal(await page.locator('#correct').textContent(), '8 / 16')
    await page.locator('[data-pick=paired]').click()
    await page.locator('#forced').click()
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
          if (src === 'within') {
            const row = await page.locator('#ranking .on td').allTextContents()
            const r = stats.ranking
            assert.equal(
              row[1],
              new Intl.NumberFormat(lang).format(r.credit) + ' / ' + r.pairs,
            )
            assert.equal(row[2], stats.forced.hits + ' / ' + stats.n)
            assert.equal(
              row[3],
              stats.forced.false.calls
                ? stats.forced.false.hits + ' / ' + stats.forced.false.calls
                : '—',
            )
            assert.equal(await page.locator('#rules button').count(), 2)
          }
          for (const rule of src === 'within'
            ? ['forced', 'agreement']
            : ['forced', 'agreement', 'agree80', 'agree90']) {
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
