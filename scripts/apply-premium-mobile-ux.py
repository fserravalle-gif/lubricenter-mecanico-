from pathlib import Path
import re, sys
project=Path(sys.argv[1]); web=project/"app/src/main/assets/www"
app=web/"app.js"; css=web/"styles.css"; sw=web/"sw.js"
js=app.read_text()
old_views="const allowedViews=()=>isOwner()?['dashboard','vehicles','clients','services','inventory','wega','cash','mechanic']:isMechanic()?['mechanic','inventory','wega']:['inventory','wega'];"
new_views="const allowedViews=()=>isMechanic()?['home','mechanic','wega','inventory']:[];"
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
if "function mechanicHomeView()" not in js:
    anchor="function mechanicOrdersView(){"
    if anchor not in js: raise SystemExit("No se encontró el controlador de órdenes para crear Inicio")
    js=js.replace(anchor,"function mechanicHomeView(){\n shell('<section class=\"mechanic-home\"></section>');\n}\n\n"+anchor,1)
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

# Feedback háptico/sonoro y autocompletado local (sin llamadas de red).
feedback=r"""
(function(){
 if(window.__lcInputFeedbackInstalled)return;window.__lcInputFeedbackInstalled=true;
 var prefKey='lubricenter.mechanic.inputFeedback.v1';
 var prefs={vibration:true,sound:false};
 try{prefs=Object.assign(prefs,JSON.parse(localStorage.getItem(prefKey)||'{}'));}catch(e){}
 function savePrefs(){try{localStorage.setItem(prefKey,JSON.stringify(prefs));}catch(e){}}
 var lastBuzz=0,lastSound=0,audio=null;
 function buzz(){if(!prefs.vibration||!navigator.vibrate)return;var now=Date.now();if(now-lastBuzz<95)return;lastBuzz=now;try{navigator.vibrate(7);}catch(e){}}
 function clickSound(){if(!prefs.sound)return;var now=Date.now();if(now-lastSound<55)return;lastSound=now;try{var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;if(!audio)audio=new AC();if(audio.state==='suspended')audio.resume();var osc=audio.createOscillator(),gain=audio.createGain();osc.type='sine';osc.frequency.value=1050;gain.gain.setValueAtTime(.0001,audio.currentTime);gain.gain.exponentialRampToValueAtTime(.018,audio.currentTime+.004);gain.gain.exponentialRampToValueAtTime(.0001,audio.currentTime+.022);osc.connect(gain);gain.connect(audio.destination);osc.start();osc.stop(audio.currentTime+.024);}catch(e){}}
 function cachedValues(){
  var out={clients:[],vehicles:[],products:[],services:[],orders:[]};
  try{
   (db.clients||[]).forEach(function(x){['name','fullName','phone','email'].forEach(function(k){if(x&&x[k])out.clients.push(String(x[k]));});});
   (db.vehicles||[]).forEach(function(x){['brand','make','model','version','year','plate','patent','domain','clientName'].forEach(function(k){if(x&&x[k])out.vehicles.push(String(x[k]));});});
   (db.products||[]).forEach(function(x){['name','code','sku','brand','description'].forEach(function(k){if(x&&x[k])out.products.push(String(x[k]));});});
   (db.services||[]).forEach(function(x){['name','title','description'].forEach(function(k){if(x&&x[k])out.services.push(String(x[k]));});});
   (db.mechanicOrders||[]).forEach(function(x){['vehicle','vehicleName','clientName','description','work','diagnosis'].forEach(function(k){if(x&&x[k])out.orders.push(String(x[k]));});});
  }catch(e){}
  Object.keys(out).forEach(function(k){out[k]=Array.from(new Set(out[k].filter(Boolean))).slice(0,250);});
  return out;
 }
 function suggestFor(el){
  var meta=((el.name||'')+' '+(el.id||'')+' '+(el.placeholder||'')+' '+(el.getAttribute('aria-label')||'')).toLowerCase();
  var data=cachedValues(),keys=[];
  if(/cliente|nombre|tel[eé]fono|email|correo/.test(meta))keys.push('clients');
  if(/veh[ií]culo|marca|modelo|a[nñ]o|patente|dominio/.test(meta))keys.push('vehicles');
  if(/producto|c[oó]digo|filtro|aceite|repuesto|sku|wega/.test(meta))keys.push('products');
  if(/servicio|trabajo|diagn[oó]stico|reparaci[oó]n/.test(meta))keys.push('services','orders');
  if(!keys.length)return;
  var vals=Array.from(new Set(keys.reduce(function(a,k){return a.concat(data[k]||[]);},[]))).slice(0,120);
  if(!vals.length)return;
  var id=el.getAttribute('list');if(!id){id='lc-cache-suggest-'+Math.random().toString(36).slice(2,9);el.setAttribute('list',id);}
  var list=document.getElementById(id);if(!list){list=document.createElement('datalist');list.id=id;document.body.appendChild(list);}
  list.replaceChildren();vals.forEach(function(v){var opt=document.createElement('option');opt.value=v;list.appendChild(opt);});
  el.setAttribute('aria-autocomplete','list');
 }
 document.addEventListener('input',function(e){var el=e.target;if(!el||!el.matches('input:not([type=password]):not([type=hidden]),textarea'))return;buzz();clickSound();suggestFor(el);},{passive:true});
 document.addEventListener('focusin',function(e){var el=e.target;if(el&&el.matches('input:not([type=password]):not([type=hidden]),textarea'))suggestFor(el);});
 document.addEventListener('click',function(e){var b=e.target.closest('[data-lc-feedback-toggle]');if(!b)return;var key=b.getAttribute('data-lc-feedback-toggle');if(!Object.prototype.hasOwnProperty.call(prefs,key))return;prefs[key]=!prefs[key];savePrefs();b.setAttribute('aria-pressed',String(prefs[key]));b.textContent=(key==='vibration'?'Vibración ':'Sonido ')+(prefs[key]?'activada':'desactivada');if(key==='vibration'&&prefs[key]&&navigator.vibrate)navigator.vibrate(10);if(key==='sound'&&prefs[key])clickSound();});
 window.lubricenterInputFeedback={getPreferences:function(){return Object.assign({},prefs);},refreshSuggestions:suggestFor};
})();
"""
if "window.__lcInputFeedbackInstalled" not in js: js += "\n"+feedback+"\n"
# Controles accesibles de preferencias en el panel principal; guardados localmente.
if "data-lc-feedback-toggle" not in js:
 js=js.replace('<span class="mh-status">','<div class="mh-feedback-controls"><button type="button" data-lc-feedback-toggle="vibration" aria-pressed="true">Vibración activada</button><button type="button" data-lc-feedback-toggle="sound" aria-pressed="false">Sonido desactivado</button></div><span class="mh-status">',1)

if "function render()" not in js: raise SystemExit("No se encontró el render principal")
if "if(view==='home')mechanicHomeView()" not in js:
    js += "\n;(function(){var originalRender=render,originalShell=shell;render=function(){if(view==='home'){mechanicHomeView();return;}return originalRender();};shell=function(html){originalShell(html);document.body.classList.toggle('mechanic-home-mode',!!document.querySelector('#content .mechanic-home'));};if(typeof titles==='object')titles.home='Inicio';})();\n"

app.write_text(js)
css_text=css.read_text(); extra_css=Path(__file__).with_name("premium-mobile-ux.css").read_text()
if "Lubricenter Mecánico · tres mejoras UX móvil" not in css_text: css.write_text(css_text+"\n"+extra_css)
sw_text=sw.read_text()
sw_text,count=re.subn(r"const CACHE = '[^']+';","const CACHE = 'lubricenter-android-mecanico-v1-8-8-42-calidad';",sw_text,count=1)
if count!=1: raise SystemExit("No se pudo renovar la caché móvil")
sw.write_text(sw_text)
checks=["const allowedViews=()=>isMechanic()?['home','mechanic','wega','inventory']:[];","workshopTabs=[['home','⌂','Inicio']","PANEL DE CONTROL","mo-order-clear","view='home';render();updateConnectionStatus();","lubricenter-logo.svg"]
for item in checks:
    if item not in js: raise SystemExit("Falta una mejora UX: "+item)
if "Lubricenter Mecánico · tres mejoras UX móvil" not in (css_text+extra_css): raise SystemExit("No se aplicaron los estilos premium móviles")
print("Mejoras integradas: navegación por rol, pantalla aprobada Lubricenter, logo vectorial oficial y búsqueda con borrado.")
