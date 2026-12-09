import test from 'node:test';
import assert from 'node:assert/strict';
import {product,quantityOf,restoreCart,orderMessage,whatsappUrl,WHATSAPP_NUMBER} from '../src/data/commerce.js';

test('the approved product is a 250 g canister at 25 USD',()=>{
  assert.equal(product.price,25);assert.equal(product.grams,250);
});
test('cart quantities are bounded integers and malformed or demo carts are not priced as live stock',()=>{
  assert.equal(quantityOf(2.9),2);assert.equal(quantityOf(500),99);
  assert.equal(quantityOf(-4),1);assert.equal(quantityOf('bad',true),0);
  for(const raw of [null,'invalid','[]','[{"price":42,"qty":4}]'])assert.equal(restoreCart(raw).quantity,0);
  assert.deepEqual(restoreCart('{"version":2,"quantity":2,"preference":"espresso"}'),{version:2,quantity:2,preference:'espresso'});
  assert.equal(restoreCart('{"version":2,"quantity":999,"preference":"invalid"}').quantity,99);
});
test('WhatsApp order contains the live quantity, price, method and correct recipient',()=>{
  const message=orderMessage(3,'Prensa francesa','es');
  assert.match(message,/3 frasco/);assert.match(message,/250 g/);assert.match(message,/\$75\.00 USD/);assert.match(message,/Prensa francesa/);
  const link=new URL(whatsappUrl(message));
  assert.equal(link.hostname,'wa.me');assert.equal(link.pathname,`/${WHATSAPP_NUMBER}`);assert.equal(link.searchParams.get('text'),message);
  assert.match(orderMessage(2,'Espresso','en'),/\$50\.00 USD/);
});
