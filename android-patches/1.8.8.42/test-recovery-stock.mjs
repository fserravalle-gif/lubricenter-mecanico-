import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { sanitizeForMechanic } from './mechanic-data.mjs';
const dir=dirname(fileURLToPath(import.meta.url));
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
const app=readFileSync(join(dir,'app.js'),'utf8');
assert.ok(app.includes("await saveLocal();await createAutomaticBackup(next,true);localStorage.setItem('lubricenter.mechanic.last-import'"));
console.log('Mechanic stock and import-backup tests: 9 assertions passed.');
