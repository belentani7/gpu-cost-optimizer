const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const calc = fs.readFileSync(path.resolve(__dirname, '../docs/calculator.js'), 'utf8');
const site = fs.readFileSync(path.resolve(__dirname, '../docs/site.js'), 'utf8');
test('chosen GPU persists in draft and workflow export', () => {
  const elements = {}, saved = new Map(), downloads = [];
  function fake() { return { value: '', checked: false, dataset: {}, style: {}, handlers: {}, addEventListener(e, fn) { this.handlers[e] = fn; }, replaceChildren() {}, append() {}, removeAttribute() {}, setAttribute() {}, click() {}, hidden: false }; }
  const doc = { getElementById(id) { return elements[id] ??= fake(); }, createElement() { return fake(); } };
  const ctx = { document: doc, localStorage: { getItem: k => saved.get(k) ?? null, setItem: (k,v) => saved.set(k,v), removeItem: k => saved.delete(k) }, Blob: class { constructor(a) { downloads.push(JSON.parse(a[0])); } }, URL: { createObjectURL: () => 'blob:fake', revokeObjectURL() {} }, setTimeout: f => f(), console };
  vm.createContext(ctx);
  vm.runInContext(calc, ctx); vm.runInContext(site, ctx);
  elements['load-sample'].handlers.click();
  elements.gpu.value = 'h100'; elements['remember-draft'].checked = true;
  elements['estimate-form'].handlers.submit({ preventDefault() {} });
  elements['export-workflow'].handlers.click(); elements['export-result'].handlers.click();
  assert.equal(JSON.parse(saved.values().next().value).target_gpu, 'h100');
  assert.equal(downloads[0].target_gpu, 'h100');
  assert.equal(downloads[1].selected_gpu, 'h100');
});
