from pathlib import Path
import sys
root = Path(sys.argv[1])
p = root / "app/src/main/assets/www/mechanic-data.mjs"
s = p.read_text()
old = """const SENSITIVE_PRICE_FIELDS = new Set([
  'cost', 'unitCost', 'averageCost', 'purchasePrice', 'wholesaleCost', 'margin', 'profit'
]);"""
new = """const SENSITIVE_PRICE_FIELDS = new Set([
  'cost', 'unitCost', 'averageCost', 'purchasePrice', 'wholesaleCost', 'margin', 'profit',
  'costPrice', 'purchaseCost', 'lastPurchasePrice', 'supplierPrice', 'wholesalePrice',
  'markup', 'grossMargin', 'profitMargin', 'marginPercent', 'costAmount', 'unitCostPrice'
]);"""
if old not in s:
    raise SystemExit("Sensitive price fields anchor missing")
p.write_text(s.replace(old, new, 1))
print("Expanded mechanic-only sensitive price field denylist.")
