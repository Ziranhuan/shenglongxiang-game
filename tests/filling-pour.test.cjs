const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

// Exercise the pose actually used by the bottle and liquid renderers.
for (const file of ['docs/filling-minigame.js', '调馅试玩-完整替换版.html']) {
  const source = fs.readFileSync(path.join(__dirname, '..', file), 'utf8');
  const geometry = source.match(/(function geometry\(\).*?)\s*function resize/s)[1];
  const pose = source.match(/(function bottlePose\(kind\).*?)\s*function drawBottle/s)[1];
  for (const [W, H] of [[1280, 720], [1440, 1000], [390, 640], [320, 560], [300, 560]]) {
    const context = vm.createContext({W, H, bottleTilt: {soy: 1, wine: 1},
      bottleApproach: {soy: 1, wine: 1}, lerp: (a, b, t) => a + (b - a) * t});
    vm.runInContext(`${geometry}; const L=geometry(); ${pose};`, context);
    for (const kind of ['soy', 'wine']) {
      const p = vm.runInContext(`bottlePose('${kind}')`, context);
      const mouth = p.point(0, -66), base = p.point(0, 0);
      assert(mouth.x < base.x, `${file}: ${kind} must tilt toward the bowl at ${W}px`);
      assert(mouth.x > p.landing.x, `${file}: ${kind} liquid must continue inward`);
      assert(mouth.y < p.landing.y, `${file}: ${kind} liquid must fall downward`);
      for (const x of [-36, 36]) for (const y of [-77, 63]) {
        const edge = p.point(x, y);
        assert(edge.x >= 0 && edge.x <= W, `${file}: ${kind} bottle must fit the ${W}px canvas`);
      }
    }
  }
}
console.log('PASS: both browser builds pour inward and downward, with bottles visible at five canvas sizes');
