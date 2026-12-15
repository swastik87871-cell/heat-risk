// node --test tests/   (Node 18+). Checks the JS engine against the shared vectors.
const test = require("node:test");
const assert = require("node:assert");
const E = require("../web/engine.js");
const V = require("./vectors.json");

test("hourly vectors match Python", () => {
  for (const c of V.hours) {
    assert.ok(Math.abs(E.heatIndexC(c.t, c.rh) - c.hi) < 1e-3, `hi ${c.t}/${c.rh}`);
    assert.ok(Math.abs(E.wetBulbC(c.t, c.rh) - c.tw) < 1e-3, `tw ${c.t}/${c.rh}`);
    assert.strictEqual(E.hourLevel(c.t, c.rh), c.level);
  }
});

test("day summary matches Python", () => {
  const d = V.day, s = E.summarizeDay(d.hours, d.temps, d.rhs);
  for (const k of ["level", "imd", "danger_hours", "safer_windows", "hourly_levels"])
    assert.deepStrictEqual(s[k], d.expect[k], k);
});

test("groupByDay skips missing values", () => {
  const g = E.groupByDay(["2025-05-01T00:00", "2025-05-01T01:00"], [30, null], [50, 50]);
  assert.deepStrictEqual(g.get("2025-05-01"), [[0], [30], [50]]);
});
