from pathlib import Path
import runpy,sys
root=Path(sys.argv[1])
sys.argv=[sys.argv[0],str(root)]
runpy.run_path('android-patches/1.8.8.40/apply-backup-patch.py',run_name='__main__')
app=root/'app/src/main/assets/www/app.js'
s=app.read_text()
old="await idbWrite(snapshot);createAutomaticBackup(snapshot).catch(error=>console.warn('Respaldo automático:',error));"
new="await idbWrite(snapshot);await createAutomaticBackup(snapshot);"
if old not in s: raise SystemExit('Automatic backup await anchor missing')
app.write_text(s.replace(old,new,1))
p=root/'app/src/main/assets/www/mechanic-data.mjs'
s=p.read_text()
old="  next.products = (next.products || []).map(stripSensitivePrices);"
new="""  next.products = (next.products || []).map(product => {
    const clean = stripSensitivePrices(product);
    const stockValue = product.stock ?? product.currentStock ?? product.quantityInStock ?? 0;
    const priceValue = product.price ?? product.pvp ?? product.salePrice ?? 0;
    const stock = Number(stockValue), price = Number(priceValue);
    return {
      ...clean,
      name: product.name || product.productName || product.description || 'Producto sin nombre',
      sku: product.sku || product.code || product.reference || '',
      brand: product.brand || product.manufacturer || '',
      stock: Number.isFinite(stock) ? stock : 0,
      price: Number.isFinite(price) ? price : 0
    };
  });"""
if old not in s: raise SystemExit('Product normalization anchor missing')
p.write_text(s.replace(old,new,1))
print('Applied local backup durability and product stock normalization.')
