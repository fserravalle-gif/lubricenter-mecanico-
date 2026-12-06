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
 const active=orders.filter(o=>!['finalizada','finalizado','anulado'].includes(String(o.status||'').trim().toLocaleLowerCase('es-AR'))).length;
 const products=(db.products||[]).length;
 shell(`<section class="mechanic-home">
  <header class="mh-header">
   <div class="mh-brand"><img src="/assets/lubricenter-logo.svg" alt="Logotipo oficial Lubricenter"><div><b>LUBRICENTER</b><small>HERRAMIENTA DE TALLER</small></div></div>
   <span class="mh-status">● ${navigator.onLine?'EN LÍNEA':'MODO OFFLINE'}</span>
  </header>
  <section class="mh-welcome">
   <span class="mh-eyebrow">TU JORNADA, BAJO CONTROL</span>
   <h2>Hola, Mecánico</h2>
   <p>Todo lo que necesitás para trabajar, en un solo lugar.</p>
   <button type="button" class="mh-new-order" data-mo-new>＋ NUEVA ORDEN DE TRABAJO</button>
  </section>
  <section class="mh-quick-grid" aria-label="Accesos rápidos">
   <button type="button" class="mh-quick-card" data-view="mechanic"><span class="mh-quick-icon">▣</span><span class="mh-quick-copy"><b>Órdenes</b><small>Ver y continuar trabajos</small></span><strong>${active}</strong></button>
   <button type="button" class="mh-quick-card" data-view="wega"><span class="mh-quick-icon">◈</span><span class="mh-quick-copy"><b>Catálogo WEGA</b><small>Buscar códigos y aplicaciones</small></span><span class="mh-iquck-arrow">›</span></button>
   <button type="button" class="mh-quick-card" data-view="inventory"><span class="mh-quick-icon">▤</span><span class="mh-quick-copy"><b>Consulta de stock</b><small>Disponibilidad de productos</small></span><strong>${products}</strong></button>
   <button type="button" class="mh-quick-card" data-mo-new><span class="mh-quick-icon">＋</span><span class="mh-quick-copy"><b>Nueva inspección</b><small>Iniciar una orden rápidamente</small></span><span class="mh-quick-arrow">›</span></button>
  </section>
  <p class="mh-home-note">Información local protegida · Sin acceso a costos ni administración</p>
 </section>`);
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
checks=["var onlyWorkshopViews=['home','mechanic','wega','inventory'];",'data-view="wega"',"mh-quick-grid","mo-order-clear","view='home';render();updateConnectionStatus();"]
for item in checks:
    if item not in js: raise SystemExit("Falta una mejora UX: "+item)
if "Lubricenter Mecánico · tres mejoras UX móvil" not in (css_text+extra_css): raise SystemExit("No se aplicaron los estilos premium móviles")
print("Tres mejoras integradas: navegación inferior segura, inicio compacto 2x2 y búsqueda con borrado.")
