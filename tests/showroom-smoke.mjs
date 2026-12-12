// VitoCanvas non-destructive showroom smoke checks. Node 20+; no dependencies.
// Run: node tests/showroom-smoke.mjs
// Live checks: node tests/showroom-smoke.mjs --live
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
const target = 'https://vitocanvas-studio.uppercoil6.chatgpt.site/shop';
const legacy = 'https://vitocanvas-updates.roarvvd.workers.dev/';
const root = new URL('../cloud-showroom/', import.meta.url);
const redirects = await readFile(new URL('_redirects', root), 'utf8');
const rules = redirects.split(/\r?\n/).map(line => line.trim().split(/\s+/));
for (const route of ['/', '/index.html']) {
  assert.ok(rules.some(([from, to, status]) => from === route && to === target && status === '302'), 'Missing canonical storefront redirect: ' + route);
}
const html = await readFile(new URL('index.html', root), 'utf8');
for (const id of ['grid','sidebarCollections','publicInspector','inspectorImage','viewArt','viewMock']) {
  assert.ok(html.includes('id="' + id + '"'), 'Local preview missing: ' + id);
}
console.log('PASS: redirect configuration and preserved local preview controls.');
if (process.argv.includes('--live')) {
  for (const path of ['/', '/index.html']) {
    const response = await fetch(new URL(path, legacy), { redirect: 'manual', signal: AbortSignal.timeout(15000) });
    assert.ok([301,302,303,307,308].includes(response.status), 'Expected redirect for ' + path + ', got ' + response.status);
    const location = response.headers.get('location');
    assert.ok(location, 'Redirect has no Location header');
    assert.equal(new URL(location, legacy).href, target);
    await response.body?.cancel();
  }
  const response = await fetch(target, { redirect: 'follow', signal: AbortSignal.timeout(15000) });
  assert.ok(response.ok, 'Canonical storefront unavailable: ' + response.status);
  assert.ok(response.url.startsWith(target), 'Unexpected storefront destination: ' + response.url);
  assert.match(response.headers.get('content-type') || '', /text\/html/i);
  const body = await response.text();
  assert.match(body, /VitoCanvas/i, 'Expected storefront brand not found');
  console.log('PASS: live public redirect and storefront HTML.');
} else {
  console.log('SKIP: live HTTP checks; use --live on a network-enabled host.');
}
console.log('NOTE: browser interactions, authenticated owner access and inventory synchronization require separate end-to-end testing.');
