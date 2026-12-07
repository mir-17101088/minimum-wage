// Node test for the pure part of the sketch player: site/js/sketch/sun.js (Task 3). The DOM parts are tested by sketch_player.py.
// Run: node site/tools/tests/sketch_player.mjs
import assert from 'node:assert/strict';
import { sunFor } from '../../js/sketch/sun.js';

var n = 0;
function t(name, fn) { fn(); n++; console.log('PASS ' + name); }

t('phases follow the spec table (G1)', function () {
  var want = ['dawn', 'morning', 'morning', 'noon', 'afternoon', 'afternoon', 'dusk', 'night'];
  want.forEach(function (p, i) { assert.equal(sunFor('g1', i + 1).phase, p, 'g1 stop ' + (i + 1)); });
});
t('phases follow the spec table (G2)', function () {
  ['morning', 'afternoon', 'dusk', 'night'].forEach(function (p, i) { assert.equal(sunFor('g2', i + 1).phase, p, 'g2 stop ' + (i + 1)); });
});
t('named stops: g1 1 dawn, g1 8 night, g2 3 dusk', function () {
  assert.equal(sunFor('g1', 1).phase, 'dawn');
  assert.equal(sunFor('g1', 8).phase, 'night');
  assert.equal(sunFor('g2', 3).phase, 'dusk');
});
t('the sun x rises monotonically across G1 stops 1-7 (and G2 1-3)', function () {
  for (var s = 2; s <= 7; s++) assert.ok(sunFor('g1', s).x > sunFor('g1', s - 1).x, 'g1 stop ' + s);
  for (s = 2; s <= 3; s++) assert.ok(sunFor('g2', s).x > sunFor('g2', s - 1).x, 'g2 stop ' + s);
});
t('every position is inside the 1440x900 slice', function () {
  ['g1', 'g2'].forEach(function (g) {
    for (var s = 1; s <= (g === 'g1' ? 8 : 4); s++) {
      var p = sunFor(g, s);
      assert.ok(p.x > 0 && p.x < 1440 && p.y > 0 && p.y < 900, g + ' stop ' + s);
    }
  });
});
t('returns a fresh object each call; clamps out-of-range stops; unknown game throws', function () {
  var a = sunFor('g1', 2);
  a.x = -1;
  assert.notEqual(sunFor('g1', 2).x, -1);
  assert.equal(sunFor('g2', 99).phase, 'night');
  assert.equal(sunFor('g1', 0).phase, 'dawn');
  assert.throws(function () { sunFor('g3', 1); });
});
console.log('sketch_player.mjs: ' + n + ' passed');
