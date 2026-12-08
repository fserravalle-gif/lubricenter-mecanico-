from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "app/src/main/java/com/lubricenter/mecanico/MainActivity.java"
s = p.read_text()

def replace_once(old, new, label):
    global s
    if old not in s:
        raise SystemExit("WEGA native patch anchor missing: " + label)
    s = s.replace(old, new, 1)

replace_once("import android.widget.LinearLayout;\n", "import android.widget.LinearLayout;\nimport android.widget.ProgressBar;\n", "progress import")
replace_once("    private LinearLayout wegaScreen;\n    private FrameLayout root;", "    private LinearLayout wegaScreen;\n    private FrameLayout wegaContent, wegaErrorView;\n    private ProgressBar wegaProgress;\n    private FrameLayout root;", "WEGA view fields")

start = s.index("    @SuppressLint(\"SetJavaScriptEnabled\")\n    private void showWega() {")
end = s.index("\n\n    @SuppressLint(\"SetJavaScriptEnabled\")\n    private void createAndSharePdf", start)
new_func = """    @SuppressLint("SetJavaScriptEnabled")
    private void showWega() {
        if (wegaScreen != null) { wegaScreen.setVisibility(View.VISIBLE); if (wegaView != null) wegaView.onResume(); return; }
        wegaScreen = new LinearLayout(this);
        wegaScreen.setOrientation(LinearLayout.VERTICAL);
        wegaScreen.setBackgroundColor(Color.WHITE);

        LinearLayout toolbar = new LinearLayout(this);
        toolbar.setOrientation(LinearLayout.HORIZONTAL);
        toolbar.setGravity(Gravity.CENTER_VERTICAL);
        toolbar.setPadding(dp(10), dp(6), dp(10), dp(6));
        toolbar.setBackgroundColor(NAVY);

        Button back = new Button(this);
        back.setText("← Taller");
        back.setAllCaps(false);
        back.setTextColor(Color.WHITE);
        back.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(28, 45, 65)));
        back.setOnClickListener(v -> {
            if (wegaView != null && wegaView.canGoBack()) wegaView.goBack();
            else closeWega();
        });
        toolbar.addView(back, new LinearLayout.LayoutParams(-2, dp(46)));

        TextView title = new TextView(this);
        title.setText("Catálogo oficial WEGA");
        title.setTextColor(Color.WHITE);
        title.setTextSize(15);
        title.setPadding(dp(10), 0, dp(6), 0);
        toolbar.addView(title, new LinearLayout.LayoutParams(0, dp(46), 1));

        Button refresh = new Button(this);
        refresh.setText("↻");
        refresh.setTextSize(20);
        refresh.setAllCaps(false);
        refresh.setContentDescription("Actualizar catálogo WEGA");
        refresh.setTextColor(Color.WHITE);
        refresh.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(28, 45, 65)));
        refresh.setOnClickListener(v -> { if (wegaView != null) wegaView.reload(); });
        toolbar.addView(refresh, new LinearLayout.LayoutParams(dp(48), dp(46)));
        wegaScreen.addView(toolbar, new LinearLayout.LayoutParams(-1, dp(60)));

        wegaProgress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        wegaProgress.setMax(100);
        wegaProgress.setProgress(0);
        wegaProgress.setVisibility(View.VISIBLE);
        wegaScreen.addView(wegaProgress, new LinearLayout.LayoutParams(-1, dp(3)));

        wegaContent = new FrameLayout(this);
        wegaContent.setBackgroundColor(Color.WHITE);
        wegaView = createWebView(false);
        wegaView.getSettings().setJavaScriptEnabled(true);
        wegaView.getSettings().setDomStorageEnabled(true);
        wegaView.getSettings().setLoadsImagesAutomatically(true);
        wegaView.getSettings().setCacheMode(android.webkit.WebSettings.LOAD_DEFAULT);
        wegaView.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView view, int progress) {
                if (wegaProgress != null) {
                    wegaProgress.setProgress(progress);
                    wegaProgress.setVisibility(progress >= 100 ? View.GONE : View.VISIBLE);
                }
            }
        });
        wegaView.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                if (!request.isForMainFrame()) return false;
                return !isAllowedWegaUri(request.getUrl());
            }
            @Override public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                if (wegaErrorView != null) { wegaContent.removeView(wegaErrorView); wegaErrorView = null; }
                if (wegaProgress != null) { wegaProgress.setProgress(0); wegaProgress.setVisibility(View.VISIBLE); }
            }
            @Override public void onPageFinished(WebView view, String url) {
                if (wegaProgress != null) wegaProgress.setVisibility(View.GONE);
            }
            @Override public void onReceivedError(WebView view, WebResourceRequest request, android.webkit.WebResourceError error) {
                if (request.isForMainFrame()) showWegaError("No se pudo conectar con el catálogo WEGA. Revisá internet y reintentá.");
            }
            @Override public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse response) {
                if (request.isForMainFrame() && response.getStatusCode() >= 400)
                    showWegaError("WEGA respondió con un error (" + response.getStatusCode() + "). Podés volver a intentar.");
            }
        });
        wegaContent.addView(wegaView, new FrameLayout.LayoutParams(-1, -1));
        wegaScreen.addView(wegaContent, new LinearLayout.LayoutParams(-1, 0, 1));
        root.addView(wegaScreen, new FrameLayout.LayoutParams(-1, -1));
        wegaScreen.setVisibility(View.VISIBLE);
        wegaView.loadUrl(WEGA_URL);
    }

    private boolean isAllowedWegaUri(Uri uri) {
        if (uri == null || !"https".equalsIgnoreCase(uri.getScheme())) return false;
        String host = uri.getHost();
        return "app.wega.com.ar".equalsIgnoreCase(host)
            || "wega.com.ar".equalsIgnoreCase(host)
            || "www.wega.com.ar".equalsIgnoreCase(host);
    }

    private void showWegaError(String message) {
        if (wegaContent == null) return;
        runOnUiThread(() -> {
            if (wegaErrorView != null) wegaContent.removeView(wegaErrorView);
            wegaErrorView = new FrameLayout(this);
            wegaErrorView.setBackgroundColor(Color.WHITE);
            LinearLayout card = new LinearLayout(this);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setGravity(Gravity.CENTER);
            card.setPadding(dp(28), dp(24), dp(28), dp(24));
            TextView title = new TextView(this);
            title.setText("Catálogo WEGA no disponible");
            title.setTextColor(NAVY);
            title.setTextSize(19);
            title.setGravity(Gravity.CENTER);
            TextView detail = new TextView(this);
            detail.setText(message);
            detail.setTextColor(Color.DKGRAY);
            detail.setTextSize(14);
            detail.setGravity(Gravity.CENTER);
            detail.setPadding(0, dp(12), 0, dp(18));
            Button retry = new Button(this);
            retry.setText("Reintentar conexión");
            retry.setAllCaps(false);
            retry.setOnClickListener(v -> { if (wegaView != null) wegaView.reload(); });
            card.addView(title, new LinearLayout.LayoutParams(-1, -2));
            card.addView(detail, new LinearLayout.LayoutParams(-1, -2));
            card.addView(retry, new LinearLayout.LayoutParams(-2, dp(48)));
            wegaErrorView.addView(card, new FrameLayout.LayoutParams(-1, -1));
            wegaContent.addView(wegaErrorView, new FrameLayout.LayoutParams(-1, -1));
            if (wegaProgress != null) wegaProgress.setVisibility(View.GONE);
        });
    }"""
s = s[:start] + new_func + s[end:]

# Release native views and references when closing the external catalog.
replace_once("        if (wegaScreen != null) {\n            if (root != null) root.removeView(wegaScreen);\n            wegaScreen = null;\n        }",
"""        if (wegaScreen != null) {
            if (root != null) root.removeView(wegaScreen);
            wegaScreen = null;
        }
        wegaContent = null;
        wegaErrorView = null;
        wegaProgress = null;""", "WEGA cleanup")

p.write_text(s)
print("Added a native WEGA catalog screen with loading progress, refresh, retry/error states, back navigation and HTTPS domain allowlist.")
