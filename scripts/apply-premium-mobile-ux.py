from pathlib import Path
import re, sys
project=Path(sys.argv[1]); web=project/"app/src/main/assets/www"
app=web/"app.js"; css=web/"styles.css"; sw=web/"sw.js"
js=app.read_text()
old_views="var onlyWorkshopViews=['mechanic','inventory'];"
new_views="var onlyWorkshopViews=['home','mechanic','wega','inventory'];"
if old_views not in js: raise SystemExit("No se encontró la lista de vistas limitadas al mecánico")
js=js.replace(old_views,new_views,1)
nav_setup=r'''
  var workshopNav=document.getElementById('nav');
  if(workshopNav){
    var workshopTabs=[['home','⌂','Inicio'],['mechanic','▣','Órdenes'],['wega','◈','WEGA'],['inventory','▤','Stock']];
    workshopTabs.forEach(function(tab){
      var button=workshopNav.querySelector('[data-view="'+tab[0]+'"]');
      if(!button){button=document.createElement('button');button.type='button';button.className='nav-item';button.dataset.view=tab[0];button.innerHTML='<span class="nav-icon" aria-hidden="true">'+tab[1]+'</span><span class="nav-label">'+tab[2]+'</span>';}
      workshopNav.appendChild(button);
    });
  }
'''
js=js.replace(new_views,new_views+nav_setup,1)
landing="view='mechanic';render();updateConnectionStatus();"
if landing not in js: raise SystemExit("No se encontró el inicio de sesión Mecánico")
js=js.replace(landing,"view='home';render();updateConnectionStatus();",1)
home=r'''function mechanicHomeView(){
 const orders=(db.mechanicOrders||[]).filter(o=>!o.mechanicUserId||o.mechanicUserId===currentUser?.id||currentUser?.id==='mechanic-local');
 const empty=orders.length===0;
 shell(`<section class="mechanic-home">
  <header class="mh-header">
   <div class="mh-brand"><img src="/assets/lubricenter-logo.svg" alt="Logotipo oficial Lubricenter"><div><b>LUBRICENTER</b><small>HERRAMIENTA DE TALLER</small></div></div>
   <span class="mh-status">● ${navigator.onLine?'EN LÍNEA · DATOS LOCALES':'OFFLINE · DATOS LOCALES'}</span>
  </header>
  <section class="mh-control">
   <div class="mh-control-top"><span class="mh-eyebrow">PANEL DE CONTROL</span><button type="button" class="mh-lock" data-lock-app>Bloquear</button></div>
   <h1>Lubricenter <span>•</span> Órdenes de reparación</h1>
   <p>Órdenes de reparación, inspección y diagnóstico. Acceso de consulta a catálogos y stock, sin costos ni finanzas.</p>
   <div class="mh-actions">
    <button type="button" class="mh-new-order" data-mo-new>＋ NUEVA ORDEN</button>
    <button type="button" class="mh-load-test" data-load-test-base>Cargar base de prueba</button>
   </div>
  </section>
  <section class="mh-orders-panel">
   <div class="mh-orders-heading"><div><b>LUBRICENTER <span>•</span> TALLER</b><h2>Órdenes de trabajo</h2></div><span class="mh-order-count">${orders.length} ${orders.length===1?'ORDEN':'ÓRDENES'}</span></div>
   <p class="mh-orders-subtitle">Órdenes de reparación, inspección y diagnóstico</p>
   ${empty?'<div class="mh-empty"><span class="mh-empty-icon">▤</span><b>Todavía no hay órdenes</b><p>Creá la primera para iniciar una inspección.</p></div>':'<div class="mh-order-list" data-home-order-list></div>'}
  </section>
  <footer class="mh-footer">Powered by Netlify <span>·</span> Herramienta de taller</footer>
 </section>`);
 const lock=document.querySelector('[data-lock-app]');
 if(lock)lock.addEventListener('click',function(){var existing=document.querySelector('#lock-mobile')||document.querySelector('#logout');if(existing)existing.click();});
 const load=document.querySelector('[data-load-test-base]');
 if(load)load.addEventListener('click',function(){if(typeof toast==='function')toast('La base de prueba se carga desde el perfil administrador.');});
 const list=document.querySelector('[data-home-order-list]');
 if(list)list.innerHTML=orders.slice(0,5).map(o=>'<article class="mh-order-row"><b>'+String(o.vehicle||o.vehicleName||'Vehículo').replace(/[<>]/g,'')+'</b><span>'+String(o.status||'En curso').replace(/[<>]/g,'')+'</span></article>').join('');
}'''
js,count=re.subn(r'function mechanicHomeView\(\)\{.*?\n\}\n\nfunction mechanicOrdersView\(',home+'\n\nfunction mechanicOrdersView(',js,count=1,flags=re.S)
if count!=1: raise SystemExit("No se pudo actualizar la pantalla de inicio Mecánico")
needle='autocomplete="off"></label><div class="mo-order-filters"'
replacement='autocomplete="off"><button type="button" id="mo-order-clear" aria-label="Limpiar búsqueda" title="Limpiar búsqueda">×</button></label><div class="mo-order-filters"'
if needle not in js: raise SystemExit("No se encontró el buscador de órdenes")
js=js.replace(needle,replacement,1)
clear_listener="\ndocument.addEventListener('click',function(e){var clear=e.target.closest('#mo-order-clear');if(!clear)return;mechanicOrderQuery='';mechanicOrdersView();var input=document.querySelector('#mo-order-search');if(input)input.focus();});\n"
if "closest('#mo-order-clear')" not in js: js += clear_listener
app.write_text(js)
css_text=css.read_text(); extra_css=Path(__file__).with_name("premium-mobile-ux.css").read_text()
if "Lubricenter Mecánico · tres mejoras UX móvil" not in css_text: css.write_text(css_text+"\n"+extra_css)
sw_text=sw.read_text()
sw_text,count=re.subn(r"const CACHE = '[^']+';","const CACHE = 'lubricenter-android-mecanico-v1-8-8-41-productividad';",sw_text,count=1)
if count!=1: raise SystemExit("No se pudo renovar la caché móvil")
sw.write_text(sw_text)
checks=["var onlyWorkshopViews=['home','mechanic','wega','inventory'];","workshopTabs=[","PANEL DE CONTROL","mo-order-clear","view='home';render();updateConnectionStatus();","lubricenter-logo.svg"]
for item in checks:
    if item not in js: raise SystemExit("Falta una mejora UX: "+item)
if "Lubricenter Mecánico · tres mejoras UX móvil" not in (css_text+extra_css): raise SystemExit("No se aplicaron los estilos premium móviles")
print("Mejoras integradas: navegación por rol, pantalla aprobada Lubricenter, logo vectorial oficial y búsqueda con borrado.")
