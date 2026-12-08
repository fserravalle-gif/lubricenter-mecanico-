from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'app/src/main/assets/www/mechanic-data.mjs'
s=p.read_text()
old="""const SENSITIVE_PRICE_FIELDS = new Set([
  'cost', 'unitCost', 'averageCost', 'purchasePrice', 'wholesaleCost', 'margin', 'profit'
]);"""
new="""const SENSITIVE_PRICE_FIELDS = new Set([
  'cost', 'unitCost', 'averageCost', 'purchasePrice', 'wholesaleCost', 'margin', 'profit',
  'costPrice', 'purchaseCost', 'lastPurchasePrice', 'supplierPrice', 'wholesalePrice',
  'markup', 'grossMargin', 'profitMargin', 'marginPercent', 'costAmount', 'unitCostPrice'
]);"""
if(!s.includes(old)) throw new Error('Sensitive price fields anchor missing');
p.write_text(s.replace(old,new,1));
console.log('Expanded mechanic-only sensitive price field denylist.');
