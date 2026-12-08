from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'app/src/main/assets/www/mechanic-data.mjs'
s=p.read_text()
old="""function stripSensitivePrices(record) {
  return Object.fromEntries(Object.entries(record).filter(([key]) => !SENSITIVE_PRICE_FIELDS.has(key)));
}"""
new="""const SENSITIVE_PRICE_FIELDS_NORMALIZED = new Set([
  ...Array.from(SENSITIVE_PRICE_FIELDS, key => key.toLowerCase().replace(/[^a-z0-9]/g, '')),
  'costo', 'costocompra', 'costounitario', 'costopromedio', 'ultimopreciocompra',
  'preciocompra', 'preciodecompra', 'preciocosto', 'precioproveedor',
  'preciomayorista', 'margen', 'margenbruto', 'margenporcentaje',
  'ganancia', 'rentabilidad', 'costoproveedor'
]);

function stripSensitivePrices(record) {
  return Object.fromEntries(Object.entries(record).filter(([key]) =>
    !SENSITIVE_PRICE_FIELDS_NORMALIZED.has(String(key).toLowerCase().replace(/[^a-z0-9]/g, ''))
  ));
}"""
if old not in s:
    raise SystemExit("Sensitive price sanitizer anchor missing")
p.write_text(s.replace(old,new,1))
print("Normalized English/Spanish cost and margin aliases before mechanic data is exposed.")
