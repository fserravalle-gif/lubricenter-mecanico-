import assert from 'node:assert/strict';
import { sanitizeForMechanic } from './mechanic-data.mjs';
const base={clients:[],vehicles:[],services:[],products:[
 {id:'a',productName:'Filtro A',code:'A-1',brand:'WEGA',currentStock:7,pvp:12500,cost:4000},
 {id:'b',name:'Filtro B',sku:'B-2',stock:3,price:9000,unitCost:2000},
 {id:'c',description:'Filtro C',quantityInStock:11,salePrice:17500,margin:20}
],cash:[],purchases:[],sales:[],stockMovements:[],wegaApplications:[],mechanicOrders:[]};
const clean=sanitizeForMechanic(base);
assert.deepEqual(clean.products.map(p=>p.stock),[7,3,11]);
assert.deepEqual(clean.products.map(p=>p.price),[12500,9000,17500]);
assert.equal(clean.products[0].name,'Filtro A');
assert.equal(clean.products[0].sku,'A-1');
assert.equal('cost' in clean.products[0],false);
assert.equal('unitCost' in clean.products[1],false);
assert.equal('margin' in clean.products[2],false);
console.log('Mechanic product normalization: 8 assertions passed.');
