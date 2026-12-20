import test from 'node:test';
import assert from 'node:assert/strict';
import { periods, junctionsMatching, comparisonBars } from '../web/model.mjs';
test('construction year is excluded and zero stays distinct from an empty period',()=>{
  assert.deepEqual(periods([2022,2023,2024],[[0,0],[8,1],[6,4]],2023,1),[{years:1,mean:0},{years:1,mean:4}]);
  assert.equal(periods([2024],[[5,1]],2024,0)[0].mean,null);
});
test('road searches accept full names and either order without merging labels', ()=>{
  const labels = ['208 ST & 88 AVE', '208 ST & 88 AVE & TURNING LANE', '208 ST & 90 AVE'];
  for (const query of ['88 Avenue at 208 Street', '88 Ave. & 208 St.', '208 & 88']) {
    assert.deepEqual(junctionsMatching(labels, query), labels.slice(0,2));
  }
  assert.deepEqual(junctionsMatching(labels, labels[1]), [labels[1]]);
  assert.deepEqual(junctionsMatching(labels, ' > '), []);
  assert.deepEqual(junctionsMatching(labels, '   '), labels);
});
test('annual bars include the reference and visibly distinguish unmatched years', ()=>{
  const annual = new Map([[2021,[10,0]], [2022,[12,1]], [2023,[17,2]], [2020,[1,0]]]);
  const bars = comparisonBars(annual,[2021,2023],2022,1);
  assert.deepEqual(bars.map(bar=>bar.year),[2020,2021,2022,2023]);
  assert.deepEqual(bars.map(bar=>bar.period),['outside','before','excluded','after']);
  assert.deepEqual(bars.map(bar=>bar.fraction),[0,0,.5,1]);
  assert.deepEqual(bars.map(bar=>bar.count),[0,0,1,2]);
  assert.equal(comparisonBars(new Map([[2020,[0,0]]]),[2020],2020,0)[0].fraction,0);
});
