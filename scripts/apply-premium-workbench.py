from pathlib import Path
import re, sys

project = Path(sys.argv[1])
web = project / 'app/src/main/assets/www'
app = web / 'app.js'
css = web / 'styles.css'
sw = web / 'sw.js'
js = app.read_text()

state = "let mechanicOrderQuery='';\nlet mechanicOrderFilter='Todas';\nconst MECHANIC_BACKUP_STAMP='lubricenter.mechanic.backup.last';\n"
if 'const MECHANIC_BACKUP_STAMP=' not in js:
    anchor = "let db={clients:[],vehicles:[],services:[],products:[],cash:[],purchases:[],sales:[],stockMovements:[],wegaApplications:[],mechanicOrders:[]}, view='dashboard', search='', inventorySort='name', inventoryCategory='Todos', inventoryLayout='grid';"
    if anchor not in js:
        raise SystemExit('No se encontró el estado principal de la aplicación')
    js = js.replace(anchor, anchor+'\n'+state, 1)

renderer = Path(__file__).with_name('premium-workbench-renderer.js').read_text().rstrip()
pattern = r'function mechanicOrdersView\(\)\{.*?\n\}\nfunction openMechanicOrder\('
replacement = renderer + '\nfunction openMechanicOrder('
js, count = re.subn(pattern, replacement, js, count=1, flags=re.S)
if count != 1:
    raise SystemExit('No se pudo integrar el Centro de trabajo')

if "const moFilter=e.target.closest('[data-mo-filter]')" not in js:
    needle = "const moEdit=e.target.closest('[data-mo-edit]');"
    if needle not in js:
        raise SystemExit('No se encontró el controlador de edición de órdenes')
    js = js.replace(needle, "const moFilter=e.target.closest('[data-mo-filter]');if(moFilter);mechanicOrderFilter=moFilter.dataset.moFilter;render();return;}"+needle, 1)

if 'localStorage.setItem(MECHANIC_BACKUP_STAMP' not in js:
    needle = "a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500);toast('Copia del Mecánico descargada."
    replacement = "a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500);localStorage.setItem(MECHANIC_BACKUP_STAMP,new Date().toISOString());const stamp=$('#mo-backup-stamp');if(stamp)stamp.textContent='Última copia generada: '+new Intl.DateTimeFormat('es-AR',{dateStyle:'medium',timeStyle:'short'}).format(new Date());toast('Copia del Mecánico descargada."
    if needle not in js:
        raise SystemExit('No se encontró el flujo de exportación de respaldo')
    js = js.replace(needle, replacement, 1)

app.write_text(js)
css_text = css.read_text()
if 'Centro de trabajo premium' not in css_text:
    css.write_text(css_text + '\n' + Path(__file__).with_name('premium-workbench.css').read_text())

sw_text = sw.read_text()
sw_text, count = re.subn(r"const CACHE = '[^']+';", "const CACHE = 'lubricenter-android-mecanico-v1-8-8-39-premium-workbench';", sw_text, count=1)
if count != 1:
    raise SystemExit('No se pudo actualizar la caché de la app')
sw.write_text(sw_text)

# Fail closed if any requested part is missing.
checks = ['Centro de trabajo', 'mo-work-stats', 'mo-order-search', 'data-mo-filter', 'MECHANIC_BACKUP_STAMP']
for check in checks:
    if check not in js and check not in css_text:
        raise SystemExit('Falta una mejora esperada: ' + check)
print('Centro de trabajo, búsqueda/filtros, respaldo visible y caché nueva integrados.')
