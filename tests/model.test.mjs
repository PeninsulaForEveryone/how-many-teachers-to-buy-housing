import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { afford, monthlyMortgage, rank } from '../docs/model.js';

const D = JSON.parse(readFileSync(new URL('../docs/data/viz_data.json', import.meta.url)));
const G = JSON.parse(readFileSync(new URL('../docs/data/boundaries.json', import.meta.url)));

test('mortgage payment matches a published amortization example', () => {
  assert.equal(monthlyMortgage(200000, 0.065, 30).toFixed(2), '1264.14');
  assert.equal(monthlyMortgage(36000, 0, 30), 100);
});

test('affordability by hand', () => {
  const r = afford(1200, 10, { down: 0, rate: 0, term_years: 1, property_tax: 0.1, insurance: 80, share: 0.5 });
  assert.equal(r.monthly, 100 + 10 + 80 / 12);
  assert.ok(Math.abs(r.teachers - 280) < 1e-9);
  assert.equal(afford(null, 1, D.assumptions), null);
  assert.equal(afford(1, null, D.assumptions), null);
});

test('rank puts the most affordable first and skips missing values', () => {
  const m = rank([{ name: 'a', v: 1 }, { name: 'b', v: null }, { name: 'c', v: 3 }], r => r.v);
  assert.deepEqual([...m], [['a', 1], ['c', 2]]);
});

test('data is complete and in range', () => {
  assert.equal(D.cities.length, 20);
  assert.equal(D.counties.length, 58);
  for (const r of [...D.cities, ...D.counties]) {
    assert.ok(r.house > 100000 && r.house < 2e7, r.name);
    if (r.condo != null) assert.ok(r.condo > 100000 && r.condo < r.house * 1.5, r.name);
  }
  for (const c of D.counties) {
    if (c.pay != null) assert.ok(c.pay > 40000 && c.pay < 110000, c.name);
    assert.ok(c.reporting <= c.districts, c.name);
  }
  assert.ok(D.counties.filter(c => c.pay == null).length <= 2);
  assert.ok(D.assumptions.rate > 0.02 && D.assumptions.rate < 0.15);
});

test('every city has local pay and known districts', () => {
  const names = new Set(D.districts.map(d => d.name));
  for (const c of D.cities) {
    assert.ok(c.pay > 50000 && c.pay < 90000, c.name);
    assert.ok(c.districts.length && c.districts.every(d => names.has(d)), c.name);
    const pays = c.districts.map(d => D.districts.find(x => x.name === d).pay);
    assert.ok(c.pay >= Math.min(...pays) && c.pay <= Math.max(...pays), c.name);
  }
});

test('share and search tags are complete', () => {
  const site = 'https://peninsulaforeveryone.github.io/how-many-teachers-to-buy-housing/';
  for (const [file, url] of [['index.html', site], ['calculator.html', site + 'calculator.html']]) {
    const html = readFileSync(new URL('../docs/' + file, import.meta.url), 'utf8');
    assert.ok(html.includes(`rel="canonical" href="${url}"`), file);
    assert.ok(html.includes(`property="og:url" content="${url}"`), file);
    assert.ok(html.includes(`property="og:image" content="${site}img.png`), file);
    assert.ok(!html.includes('noindex'), file);
    JSON.parse(html.match(/application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
  }
  const png = readFileSync(new URL('../docs/img.png', import.meta.url));
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [1200, 630]);
});

test('zoning shares support what the main page says', () => {
  const Z = JSON.parse(readFileSync(new URL('../docs/data/zoning.json', import.meta.url)));
  const html = readFileSync(new URL('../docs/index.html', import.meta.url), 'utf8');
  assert.deepEqual(Object.keys(Z.single_family_share), D.cities.map(c => c.name));
  const sum = k => Object.values(Z.km2).reduce((t, c) => t + c[k], 0);
  const single = sum('single_family_only');
  assert.ok(Math.abs(single / (single + sum('multifamily')) - Z.all_cities) < 0.002);
  assert.ok(html.includes(`<b>${Math.round(Z.all_cities * 100)}%</b> of residential land`));
  // "The four most expensive towns allowed nothing but houses", with too few condos to price
  const top = [...D.cities].sort((a, b) => b.house - a.house).slice(0, 4);
  assert.deepEqual(top.map(c => c.name).sort(), Object.keys(Z.single_family_share).filter(n => Z.single_family_share[n] === 1).sort());
  assert.ok(top.every(c => c.condo == null));
});

test('every place has a boundary', () => {
  assert.deepEqual(G.cities.map(f => f.name), D.cities.map(c => c.name));
  assert.deepEqual(new Set(G.counties.map(f => f.name)), new Set(D.counties.map(c => c.name)));
});
