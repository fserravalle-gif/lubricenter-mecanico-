from pathlib import Path
import sys

project = Path(sys.argv[1])
web = project / "app/src/main/assets/www"
app = web / "app.js"
css = web / "styles.css"
js = app.read_text()

# Acceso visible al centro de configuración desde el panel principal.
home_anchor = '  </header>\n  <section class="mh-control">'
gear = '   <button type="button" class="mh-settings-open" data-lc-open-settings aria-label="Configuración" title="Configuración">⚙</button>\n'
if 'data-lc-open-settings' not in js:
    if home_anchor not in js:
        raise SystemExit("No se encontró el encabezado del panel Mecánico para agregar Configuración")
    js = js.replace(home_anchor, gear + '  </header>\n  <section class="mh-control">', 1)

feature = r"""
/* Lubricenter 1.8.8.44 · Visor de productos mejorado */
(function(){
 if(window.__lcPremiumSettingsViewer)return;window.__lcPremiumSettingsViewer=true;
 var KEY='lubricenter.mechanic.premiumSettings.v1';
 var prefs={text:'1',theme:'system',contrast:false,reducedMotion:false};
 try{prefs=Object.assign(prefs,JSON.parse(localStorage.getItem(KEY)||'{}'));}catch(e){}
 function save(){try{localStorage.setItem(KEY,JSON.stringify(prefs));}catch(e){}}
 function apply(){
  var root=document.documentElement;
  root.style.webkitTextSizeAdjust=(Number(prefs.text)||1)*100+'%';
  root.style.textSizeAdjust=(Number(prefs.text)||1)*100+'%';
  var theme=prefs.theme;
  if(theme==='system'){try{theme=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}catch(e){theme='dark';}}
  root.setAttribute('data-lc-theme',theme);
  document.body.classList.toggle('lc-high-contrast',!!prefs.contrast);
  document.body.classList.toggle('lc-reduced-motion',!!prefs.reducedMotion);
 }
 apply();
 try{window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change',function(){if(prefs.theme==='system')apply();});}catch(e){}
 function el(tag,cls,txt){var n=document.createElement(tag);if(cls)n.className=cls;if(txt!==undefined)n.textContent=txt;return n;}
 function openSettings(){
  var old=document.getElementById('lc-premium-settings');if(old){old.hidden=false;return;}
  var modal=el('section','lc-settings-overlay');modal.id='lc-premium-settings';modal.setAttribute('role','dialog');modal.setAttribute('aria-modal','true');modal.setAttribute('aria-labelledby','lc-settings-title');
  modal.innerHTML='<div class="lc-settings-panel"><header><div><small>LUBRICENTER · MECÁNICO</small><h2 id="lc-settings-title">Configuración</h2><p>Personalizá tu espacio de trabajo</p></div><button type="button" data-lc-close-settings aria-label="Cerrar">×</button></header><label class="lc-setting-row"><span><b>Tamaño del texto</b><small>Mejor lectura en cualquier pantalla</small></span><select data-lc-pref="text"><option value="0.9">Pequeño</option><option value="1">Normal</option><option value="1.15">Grande</option><option value="1.3">Extra grande</option></select></label><label class="lc-setting-row"><span><b>Apariencia</b><small>Elegí cómo se ve la aplicación</small></span><select data-lc-pref="theme"><option value="system">Automático</option><option value="dark">Modo noche</option><option value="light">Modo claro</option></select></label><label class="lc-setting-row"><span><b>Alto contraste</b><small>Más separación y claridad visual</small></span><input type="checkbox" data-lc-pref="contrast"></label><label class="lc-setting-row"><span><b>Reducir animaciones</b><small>Interfaz más tranquila</small></span><input type="checkbox" data-lc-pref="reducedMotion"></label><div class="lc-settings-section">Respuesta táctil</div><label class="lc-setting-row"><span><b>Vibración al escribir</b><small>Respuesta háptica breve</small></span><input type="checkbox" data-lc-pref="vibration"></label><label class="lc-setting-row"><span><b>Sonido de teclas</b><small>Toque sonoro suave de la aplicación</small></span><input type="checkbox" data-lc-pref="sound"></label><footer><span>Los ajustes se guardan en este dispositivo</span><button type="button" data-lc-close-settings>Listo</button></footer></div>';
  document.body.appendChild(modal);
  modal.querySelector('[data-lc-pref="text"]').value=prefs.text;
  modal.querySelector('[data-lc-pref="theme"]').value=prefs.theme;
  ['contrast','reducedMotion'].forEach(function(k){modal.querySelector('[data-lc-pref="'+k+'"]').checked=!!prefs[k];});
  var feedback=window.lubricenterInputFeedback?window.lubricenterInputFeedback.getPreferences():{vibration:true,sound:false};
  ['vibration','sound'].forEach(function(k){modal.querySelector('[data-lc-pref="'+k+'"]').checked=!!feedback[k];});
  modal.addEventListener('change',function(e){
   var k=e.target.getAttribute('data-lc-pref');if(!k)return;
   if(k==='vibration'||k==='sound'){
    var current=window.lubricenterInputFeedback?window.lubricenterInputFeedback.getPreferences()[k]:false;
    if(current!==e.target.checked){var toggle=document.querySelector('[data-lc-feedback-toggle="'+k+'"]');if(toggle)toggle.click();}
   }else{prefs[k]=e.target.type==='checkbox'?e.target.checked:e.target.value;save();apply();}
  });
  modal.addEventListener('click',function(e){if(e.target===modal||e.target.closest('[data-lc-close-settings]')){modal.remove();}});
 }
 document.addEventListener('click',function(e){if(e.target.closest('[data-lc-open-settings]'))openSettings();});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'){var m=document.getElementById('lc-premium-settings');if(m)m.remove();var v=document.getElementById('lc-product-viewer');if(v)v.remove();}});

 function safeText(s){return String(s||'').replace(/\s+/g,' ').trim();}
 function productImage(img){
  if(!img||!img.src)return;
  if(img.closest('.mh-brand,.vehicle-diagram,.inspection-sheet,.vehicle-inspection'))return;
  var currentView=(typeof view!=='undefined'?view:'');
  var card=img.closest('[data-product-id],[data-product-code],[data-product],.product-card,.product-item,.inventory-card,.product-tile,.catalog-product,.product,.inventory-item,.wega-product-card,.mo-stock-result,.mo-part-row,article');
  var context=(card||img.parentElement||img).innerText||img.alt||'';
  if(!card&&!/producto|filtro|aceite|repuesto|WEGA|MANN|MAHLE|FRAM/i.test((img.alt||'')+' '+context)&&currentView!=='inventory'&&currentView!=='wega')return;
  var title=img.alt||'Detalle del producto',code='',description='';
  if(card){
   var heading=card.querySelector('h1,h2,h3,h4,[data-product-name],strong,b');
   if(heading&&safeText(heading.textContent))title=safeText(heading.textContent);
   code=card.getAttribute('data-product-code')||card.getAttribute('data-product-id')||'';
   var addButton=card.querySelector('[data-mo-part-add]');
   if(!code&&addButton)code=addButton.getAttribute('data-mo-part-add')||'';
   var productRecord=null;
   try{if(code&&typeof db!=='undefined')productRecord=(db.products||[]).find(function(p){return String(p.id)===String(code);});}catch(e){}
   var codeNode=card.querySelector('[data-product-code],.product-code,.sku,.code,.wega-code');
   if(codeNode)code=codeNode.getAttribute('data-product-code')||safeText(codeNode.textContent);
   if(productRecord){code=productRecord.sku||productRecord.code||code;title=productRecord.name||productRecord.productName||productRecord.description||title;description=productRecord.description||'';}
   var p=card.querySelector('p,.description,[data-product-description]');
   if(!description&&p)description=safeText(p.textContent);
  }
  showViewer(img.currentSrc||img.src,title,code,description);
 }
 function showViewer(src,title,code,description){
  var previous=document.getElementById('lc-product-viewer');if(previous)previous.remove();
  var modal=el('section','lc-product-viewer');modal.id='lc-product-viewer';modal.setAttribute('role','dialog');modal.setAttribute('aria-modal','true');modal.setAttribute('aria-label','Imagen ampliada del producto');
  modal.innerHTML='<header><button type="button" data-lc-viewer-close aria-label="Volver">‹</button><div><b data-lc-viewer-title></b><small data-lc-viewer-code></small></div><span>DETALLE</span></header><div class="lc-viewer-stage" data-lc-viewer-stage><img draggable="false" alt="Imagen ampliada del producto"></div><div class="lc-viewer-description" data-lc-viewer-description></div><footer><button type="button" data-lc-zoom-out aria-label="Alejar">−</button><button type="button" data-lc-zoom-reset>Ajustar</button><button type="button" data-lc-zoom-in aria-label="Acercar">＋</button><small>Ampliá con dos dedos o desplazá la imagen</small></footer>';
  modal.querySelector('[data-lc-viewer-title]').textContent=safeText(title)||'Producto';
  modal.querySelector('[data-lc-viewer-code]').textContent=safeText(code);
  modal.querySelector('[data-lc-viewer-description]').textContent=safeText(description);
  var img=modal.querySelector('img');img.src=src;
  document.body.appendChild(modal);
  var stage=modal.querySelector('[data-lc-viewer-stage]'),scale=1,x=0,y=0,pointers=new Map(),startDist=0,startScale=1,startX=0,startY=0,baseX=0,baseY=0;
  function render(){img.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+scale+')';}
  function clamp(){scale=Math.max(1,Math.min(5,scale));if(scale===1){x=0;y=0;}}
  function zoom(delta){scale+=delta;clamp();render();}
  function reset(){scale=1;x=0;y=0;render();}
  modal.querySelector('[data-lc-zoom-in]').addEventListener('click',function(){zoom(.35);});
  modal.querySelector('[data-lc-zoom-out]').addEventListener('click',function(){zoom(-.35);});
  modal.querySelector('[data-lc-zoom-reset]').addEventListener('click',reset);
  modal.querySelector('[data-lc-viewer-close]').addEventListener('click',function(){modal.remove();});
  stage.addEventListener('wheel',function(e){e.preventDefault();zoom(e.deltaY<0?.2:-.2);},{passive:false});
  stage.addEventListener('pointerdown',function(e){stage.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===1){baseX=x;baseY=y;startX=e.clientX;startY=e.clientY;}if(pointers.size===2){var pts=Array.from(pointers.values());startDist=Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y);startScale=scale;}});
  stage.addEventListener('pointermove',function(e){if(!pointers.has(e.pointerId))return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2){var pts=Array.from(pointers.values()),dist=Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y);if(startDist)scale=Math.max(1,Math.min(5,startScale*dist/startDist));render();}else if(scale>1){x=baseX+e.clientX-startX;y=baseY+e.clientY-startY;render();}});
  function endPointer(e){pointers.delete(e.pointerId);if(pointers.size===1){var p=Array.from(pointers.values())[0];baseX=x;baseY=y;startX=p.x;startY=p.y;}if(!pointers.size)startDist=0;}
  stage.addEventListener('pointerup',endPointer);stage.addEventListener('pointercancel',endPointer);
 }
 document.addEventListener('click',function(e){
  if(e.target.closest('button,a,input,select,textarea,[data-mo-part-remove],[data-wega-app-add],[data-wega-app-edit],[data-wega-app-delete]'))return;
  var card=e.target.closest('.wega-product-card,.mo-stock-result,.mo-part-row');
  if(card){var cardImage=card.querySelector('.wega-product-photo img,.mo-product-thumb');if(cardImage){productImage(cardImage);return;}}
  var img=e.target.closest('.content img, .main img, [data-view="inventory"] img, [data-view="wega"] img');
  if(img)productImage(img);
 });
 window.lubricenterProductViewer={open:showViewer};
})();
"""
if "window.__lcPremiumSettingsViewer" not in js:
    js += "\n" + feature + "\n"
app.write_text(js)

extra = r"""
/* 1.8.8.44 · Tarjetas de producto ampliables */
.wega-product-photo img,.mo-product-thumb{cursor:zoom-in}
.mh-settings-open{display:grid;place-items:center;flex:0 0 42px;width:42px;height:42px;margin-left:8px;border:1px solid #37648a;border-radius:13px;background:linear-gradient(145deg,#153d60,#102b46);color:#a8dcff;font-size:22px;box-shadow:0 5px 14px #00152b70}
.mh-settings-open:active{transform:rotate(24deg) scale(.96)}
.mh-header{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.mh-header .mh-status{margin-left:auto}
.lc-settings-overlay{position:fixed;inset:0;z-index:1000;display:grid;place-items:center;padding:16px;background:rgba(1,9,19,.78);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.lc-settings-panel{width:min(100%,520px);max-height:min(88dvh,760px);overflow:auto;border:1px solid #315a7d;border-radius:23px;background:linear-gradient(155deg,#102b45,#091a2b);color:#edf7ff;box-shadow:0 24px 80px #000b;padding:20px}
.lc-settings-panel>header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:12px}
.lc-settings-panel>header small{color:#80ceff;font-size:9px;font-weight:850;letter-spacing:.15em}
.lc-settings-panel h2{margin:5px 0;color:#f5faff;font-size:24px}
.lc-settings-panel header p{margin:0;color:#9db7d1;font-size:12px}
.lc-settings-panel header button{width:38px;height:38px;border:1px solid #345a7c;border-radius:12px;background:#173653;color:#eaf6ff;font-size:24px}
.lc-setting-row{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:64px;padding:10px 2px;border-bottom:1px solid #27445e;cursor:pointer}
.lc-setting-row span{display:flex;flex-direction:column;gap:4px}
.lc-setting-row b{font-size:13px;color:#f0f7ff}
.lc-setting-row small{font-size:10px;color:#9ab3cc}
.lc-setting-row select{max-width:145px;min-height:38px;padding:0 9px;border:1px solid #3a6386;border-radius:10px;background:#102f4d;color:#eaf6ff;font-size:12px}
.lc-setting-row input{width:22px;height:22px;accent-color:#2697ff}
.lc-settings-section{padding:16px 0 4px;color:#8bd3ff;font-size:10px;font-weight:850;letter-spacing:.13em;text-transform:uppercase}
.lc-settings-panel>footer{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-top:16px}
.lc-settings-panel>footer span{font-size:10px;color:#8eaac4}
.lc-settings-panel>footer button{min-height:42px;padding:0 22px;border:0;border-radius:12px;background:linear-gradient(100deg,#1672ff,#1aa8ed);color:#fff;font-weight:850}
.lc-product-viewer{position:fixed;inset:0;z-index:1100;display:grid;grid-template-rows:auto minmax(0,1fr) auto auto;gap:10px;padding:calc(12px + env(safe-area-inset-top,0px)) 14px calc(12px + env(safe-area-inset-bottom,0px));background:radial-gradient(ellipse at 50% 35%,#173b5c 0,#071522 72%);color:#f4f9ff}
.lc-product-viewer>header{display:flex;align-items:center;gap:12px;min-height:48px}
.lc-product-viewer>header>button{width:42px;height:42px;border:1px solid #315a7b;border-radius:13px;background:#102c46;color:#eaf6ff;font-size:30px;line-height:1}
.lc-product-viewer>header>div{display:flex;flex:1;min-width:0;flex-direction:column;gap:3px}
.lc-product-viewer>header b{font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lc-product-viewer>header small{font-size:10px;color:#9acfff}
.lc-product-viewer>header>span{font-size:9px;letter-spacing:.14em;color:#8bd3ff;font-weight:850}
.lc-viewer-stage{position:relative;display:grid;place-items:center;min-height:0;overflow:hidden;border:1px solid #284b69;border-radius:20px;background:radial-gradient(ellipse,#f8fbff 0,#dce7f1 72%,#b8c9d8 100%);touch-action:none}
.lc-viewer-stage img{display:block;max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;transform-origin:center center;will-change:transform;user-select:none;-webkit-user-drag:none}
.lc-viewer-description{max-height:54px;overflow:auto;color:#a9c2da;font-size:11px;line-height:1.4}
.lc-product-viewer>footer{display:flex;align-items:center;justify-content:center;gap:9px;flex-wrap:wrap}
.lc-product-viewer>footer button{min-width:42px;min-height:40px;padding:0 13px;border:1px solid #3a668d;border-radius:12px;background:#123653;color:#eef8ff;font-weight:800}
.lc-product-viewer>footer button[data-lc-zoom-reset]{min-width:86px}
.lc-product-viewer>footer small{width:100%;text-align:center;color:#86a7c5;font-size:9px}
body.lc-high-contrast{filter:contrast(1.12)}
body.lc-reduced-motion *,body.lc-reduced-motion *::before,body.lc-reduced-motion *::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}
html[data-lc-theme="dark"] body{background:#071522!important;color:#edf6ff!important}
html[data-lc-theme="dark"] .content,html[data-lc-theme="dark"] .main,html[data-lc-theme="dark"] .app-shell{background:#071522!important;color:#edf6ff!important}
html[data-lc-theme="dark"] .panel,html[data-lc-theme="dark"] .card,html[data-lc-theme="dark"] .modal,html[data-lc-theme="dark"] .stat-card{background:#10263b!important;color:#edf6ff!important;border-color:#294a67!important}
html[data-lc-theme="dark"] input,html[data-lc-theme="dark"] textarea,html[data-lc-theme="dark"] select{background:#102a42!important;color:#f0f7ff!important;border-color:#3a5d7d!important}
html[data-lc-theme="light"] body{background:#f3f6fa!important;color:#172b43!important}
@media(max-width:520px){.lc-settings-panel{padding:16px;border-radius:19px}.lc-setting-row{min-height:60px}.lc-product-viewer{padding-left:10px;padding-right:10px}.mh-settings-open{width:38px;height:38px;flex-basis:38px}}
@media(prefers-reduced-motion:reduce){.mh-settings-open{transition:none}}
"""
css_text = css.read_text()
if "1.8.8.44 · Centro de configuración" not in css_text:
    css.write_text(css_text + "\n" + extra + "\n")

sw = web / "sw.js"
sw_text = sw.read_text()
import re
sw_text, count = re.subn(r"const CACHE = '[^']+';", "const CACHE = 'lubricenter-android-mecanico-v1-8-8-44-premium-settings-viewer';", sw_text, count=1)
if count != 1:
    raise SystemExit("No se pudo actualizar la caché de la beta 1.8.8.44")
sw.write_text(sw_text)
sw.write_text(sw.read_text() + "\n// Build marker: lubricenter-android-mecanico-v1-8-8-44-premium-settings-viewer\\n")


checks = ["data-lc-open-settings","window.__lcPremiumSettingsViewer","data-lc-zoom-in","dos dedos","premiumSettings.v1"]
for item in checks:
    if item not in js:
        raise SystemExit("Falta una función de configuración/visor: " + item)
print("Configuración premium, preferencias locales y apertura directa de tarjetas con zoom táctil 1.8.8.44 integrados.")
