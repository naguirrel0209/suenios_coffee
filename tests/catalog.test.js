import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {coffees, coffeeBySlug, coffeeInquiry} from '../src/data/catalog.js';
import {product} from '../src/data/commerce.js';

test('seven supplied photos belong to five entries without duplicate product cards',()=>{
  assert.equal(coffees.length,5);
  assert.equal(new Set(coffees.map(coffee=>coffee.slug)).size,5);
  const photos=coffees.flatMap(coffee=>coffee.sourcePhotos).sort();
  assert.deepEqual(photos,['b1.jpeg','b2.jpeg','b3.jpeg','b4.jpeg','b5.jpeg','b6.jpeg','b7.jpeg']);
  for(const pair of [['b1.jpeg','b5.jpeg'],['b2.jpeg','b6.jpeg']]) {
    assert.equal(coffees.find(coffee=>coffee.sourcePhotos.includes(pair[0])),coffees.find(coffee=>coffee.sourcePhotos.includes(pair[1])));
  }
  for(const coffee of coffees)for(const image of coffee.images) {
    assert.ok(existsSync(new URL(`../public${image}`,import.meta.url)),`Missing catalog image: ${image}`);
  }
});

test('Acatenango formats keep their distinct weight and process; both Antigua labels remain distinct',()=>{
  const acatenango=coffees.filter(coffee=>coffee.region==='Acatenango');
  assert.deepEqual(acatenango.map(coffee=>[coffee.grams,coffee.process[0]]),[[250,'Lavado'],[125,'Natural']]);
  const antigua=coffees.filter(coffee=>coffee.region==='Antigua');
  assert.deepEqual(antigua.map(coffee=>coffee.altitude),[1750,1600]);
  assert.notDeepEqual(antigua[0].notes,antigua[1].notes);
});

test('only the original purchasable product has a price; each inquiry identifies its own coffee',()=>{
  assert.deepEqual(coffees.filter(coffee=>coffee.price!==null).map(coffee=>coffee.slug),[product.slug]);
  assert.equal(coffeeBySlug(product.slug).price,25);
  assert.equal(coffeeBySlug('missing'),undefined);
  assert.equal(new Set(coffees.map(coffeeInquiry)).size,coffees.length);
});
