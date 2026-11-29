import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const sandbox = {
  window: {},
  document: { createElement() { return {}; }, body: { appendChild() {} }, addEventListener() {} },
  addEventListener() {},
};
for (const file of ["charts.js", "app.js"]) {
  runInNewContext(readFileSync(new URL(`../web/${file}`, import.meta.url), "utf8"), sandbox);
}
const { st, VIEWS } = sandbox.window.Cage;
st.data = {
  profile: { name: "Demo", currency: "USD" },
  settings: { ai: { endpoint: "http://127.0.0.1:11434", model: "custom" }, idle_minutes: 2 },
  audit: [],
};

st.aiStatus = { ok: true, models: ["local-model", 'model "name" & label'] };
const html = VIEWS.cuenta();
assert.match(html, /id="aiModel"[^>]+list="aiModelsList"/);
assert.match(html, /id="aiModel"[^>]+value="custom"/);
assert.ok(html.includes('<option value="local-model"></option>'));
assert.ok(html.includes(`<option value="${sandbox.window.Charts.esc('model "name" & label')}"></option>`));

for (const status of [{ ok: true, models: [] }, { ok: false, models: ["old"] }, null]) {
  st.aiStatus = status;
  assert.doesNotMatch(VIEWS.cuenta(), /aiModelsList/);
}
