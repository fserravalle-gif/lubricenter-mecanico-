from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
checks={
 "WEGA URL": 'https://app.wega.com.ar/catalogo/' in s,
 "loading progress": 'onProgressChanged' in s and 'wegaProgress.setProgress(progress)' in s,
 "retry action": 'Reintentar conexión' in s and 'wegaView.reload()' in s,
 "network error state": 'onReceivedError' in s and 'showWegaError' in s,
 "HTTP error state": 'onReceivedHttpError' in s,
 "HTTPS allowlist": 'isAllowedWegaUri' in s and '"www.wega.com.ar"' in s,
 "no native bridge in remote view": 'wegaView = createWebView(false)' in s,
 "toolbar back": 'wegaView.canGoBack()' in s,
 "toolbar refresh": 'Actualizar catálogo WEGA' in s,
}
for k,v in checks.items():
 print(('PASS' if v else 'FAIL')+' '+k)
if not all(checks.values()): raise SystemExit(1)
print(f'WEGA native screen: {len(checks)} checks passed.')
