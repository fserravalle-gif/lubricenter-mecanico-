package com.lubricenter.mecanico;
import android.annotation.SuppressLint;
import android.graphics.Color;
import android.graphics.pdf.PdfDocument;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.core.content.FileProvider;
import android.content.Intent;
import android.net.Uri;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.activity.OnBackPressedCallback;
import androidx.activity.ComponentActivity;
import androidx.webkit.WebViewAssetLoader;

public class MainActivity extends ComponentActivity {
    private static final String APP_ORIGIN = "https://appassets.androidplatform.net";
    private static final String WEGA_URL = "https://app.wega.com.ar/catalogo/";
    private static final String WEGA_HOST = "app.wega.com.ar";
    private static final int NAVY = Color.rgb(7, 17, 31);
    private WebView webView, wegaView, pdfRenderer;
    private LinearLayout wegaScreen;
    private FrameLayout root;
    private WebViewAssetLoader assetLoader;

    @SuppressLint("SetJavaScriptEnabled")
    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(NAVY);
        getWindow().setNavigationBarColor(NAVY);
        assetLoader = new WebViewAssetLoader.Builder().setDomain("appassets.androidplatform.net")
            .addPathHandler("/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
        root = new FrameLayout(this);
        webView = createWebView(true);
        root.addView(webView, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        webView.loadUrl(APP_ORIGIN + "/index.html");
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override public void handleOnBackPressed() {
                if (wegaScreen != null && wegaScreen.getVisibility() == View.VISIBLE) closeWega();
                else if (webView != null && webView.canGoBack()) webView.goBack();
                else finish();
            }
        });
    }

    @SuppressLint("SetJavaScriptEnabled")
    private WebView createWebView(boolean local) {
        WebView view = new WebView(this);
        view.setBackgroundColor(NAVY);
        view.getSettings().setJavaScriptEnabled(true);
        view.getSettings().setDomStorageEnabled(true);
        view.getSettings().setDatabaseEnabled(true);
        view.getSettings().setLoadsImagesAutomatically(true);
        view.getSettings().setAllowFileAccess(false);
        view.getSettings().setAllowContentAccess(false);
        view.getSettings().setSupportZoom(!local);
        view.getSettings().setBuiltInZoomControls(!local);
        view.getSettings().setDisplayZoomControls(false);
        view.getSettings().setSupportMultipleWindows(false);
        view.setWebChromeClient(new WebChromeClient());
        if (local) {
            view.addJavascriptInterface(new LocalAppBridge(), "lubricenterBridge");
            view.setWebViewClient(new WebViewClient() {
                @Override public WebResourceResponse shouldInterceptRequest(WebView source, WebResourceRequest request) {
                    return assetLoader.shouldInterceptRequest(request.getUrl());
                }
                @Override public boolean shouldOverrideUrlLoading(WebView source, WebResourceRequest request) {
                    return !"appassets.androidplatform.net".equals(request.getUrl().getHost());
                }
            });
        } else {
            view.setWebViewClient(new WebViewClient() {
                @Override public boolean shouldOverrideUrlLoading(WebView source, WebResourceRequest request) {
                    if (!request.isForMainFrame()) return false;
                    return !"https".equalsIgnoreCase(request.getUrl().getScheme())
                        || !WEGA_HOST.equalsIgnoreCase(request.getUrl().getHost());
                }
            });
        }
        return view;
    }

    public final class LocalAppBridge {
        @JavascriptInterface public void shareMechanicOrderPdf(String html, String filename) {
            runOnUiThread(() -> createAndSharePdf(html, filename));
        }
        @JavascriptInterface public void openWega() {
            runOnUiThread(() -> {
                if (webView == null || webView.getUrl() == null
                    || !webView.getUrl().startsWith(APP_ORIGIN + "/")) return;
                showWega();
            });
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void showWega() {
        if (wegaScreen != null) { wegaScreen.setVisibility(View.VISIBLE); return; }
        wegaScreen = new LinearLayout(this);
        wegaScreen.setOrientation(LinearLayout.VERTICAL);
        wegaScreen.setBackgroundColor(Color.WHITE);
        LinearLayout toolbar = new LinearLayout(this);
        toolbar.setOrientation(LinearLayout.HORIZONTAL);
        toolbar.setGravity(Gravity.CENTER_VERTICAL);
        toolbar.setPadding(dp(12), dp(8), dp(12), dp(8));
        toolbar.setBackgroundColor(NAVY);
        Button back = new Button(this);
        back.setText("← Volver al taller");
        back.setAllCaps(false);
        back.setTextColor(Color.WHITE);
        back.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(28, 45, 65)));
        back.setOnClickListener(v -> closeWega());
        toolbar.addView(back, new LinearLayout.LayoutParams(-2, dp(48)));
        TextView title = new TextView(this);
        title.setText("Catálogo oficial WEGA");
        title.setTextColor(Color.WHITE);
        title.setTextSize(15);
        title.setPadding(dp(12), 0, 0, 0);
        toolbar.addView(title, new LinearLayout.LayoutParams(0, dp(48), 1));
        wegaScreen.addView(toolbar, new LinearLayout.LayoutParams(-1, dp(64)));
        // La WebView externa deliberadamente no recibe ninguna interfaz JavaScript nativa.
        wegaView = createWebView(false);
        wegaScreen.addView(wegaView, new LinearLayout.LayoutParams(-1, 0, 1));
        root.addView(wegaScreen, new FrameLayout.LayoutParams(-1, -1));
        wegaScreen.setVisibility(View.VISIBLE);
        wegaView.loadUrl(WEGA_URL);
    }


    @SuppressLint("SetJavaScriptEnabled")
    @SuppressLint("SetJavaScriptEnabled")
    private void createAndSharePdf(String html, String filename) {
        if (html == null || html.length() > 2_000_000) { showPdfError(); return; }
        String clean = (filename == null ? "Orden-Lubricenter" : filename).replaceAll("[^A-Za-z0-9_-]", "_");
        if (pdfRenderer != null) { pdfRenderer.stopLoading(); pdfRenderer.destroy(); }
        pdfRenderer = new WebView(this);
        pdfRenderer.getSettings().setJavaScriptEnabled(false);
        pdfRenderer.getSettings().setAllowFileAccess(false);
        pdfRenderer.getSettings().setAllowContentAccess(false);
        pdfRenderer.setBackgroundColor(Color.WHITE);
        pdfRenderer.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return assetLoader.shouldInterceptRequest(request.getUrl());
            }
            @Override public void onPageFinished(WebView view, String url) {
                view.postDelayed(() -> renderAndSharePdf(view, clean), 900);
            }
        });
        pdfRenderer.loadDataWithBaseURL(APP_ORIGIN + "/", html, "text/html", "UTF-8", null);
    }

    private void renderAndSharePdf(WebView view, String filename) {
        PdfDocument document = new PdfDocument();
        FileOutputStream output = null;
        try {
            int pageWidth = 595, pageHeight = 842, renderWidth = 794;
            int contentHeight = Math.max(842, (int)(view.getContentHeight() * view.getScale()));
            view.measure(View.MeasureSpec.makeMeasureSpec(renderWidth, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(contentHeight, View.MeasureSpec.EXACTLY));
            view.layout(0, 0, renderWidth, contentHeight);
            float scale = (float) pageWidth / renderWidth;
            int totalPages = Math.max(1, (int)Math.ceil((contentHeight * scale) / pageHeight));
            for (int i = 0; i < totalPages; i++) {
                PdfDocument.PageInfo info = new PdfDocument.PageInfo.Builder(pageWidth, pageHeight, i + 1).create();
                PdfDocument.Page page = document.startPage(info);
                page.getCanvas().save();
                page.getCanvas().scale(scale, scale);
                page.getCanvas().translate(0, -((float)i * pageHeight / scale));
                view.draw(page.getCanvas());
                page.getCanvas().restore();
                document.finishPage(page);
            }
            File folder = new File(getCacheDir(), "orders");
            if (!folder.exists() && !folder.mkdirs()) throw new IOException("No se pudo crear carpeta de órdenes");
            File pdf = new File(folder, filename + "-" + System.currentTimeMillis() + ".pdf");
            output = new FileOutputStream(pdf);
            document.writeTo(output);
            output.flush();
            output.close();
            output = null;
            sharePdfFile(pdf);
        } catch (Exception e) {
            showPdfError();
        } finally {
            if (output != null) try { output.close(); } catch (IOException ignored) {}
            document.close();
            if (pdfRenderer != null) { pdfRenderer.stopLoading(); pdfRenderer.destroy(); pdfRenderer = null; }
        }
    }

    private void sharePdfFile(File pdf) {
        try {
            Uri uri = FileProvider.getUriForFile(this, getPackageName() + ".files", pdf);
            Intent send = new Intent(Intent.ACTION_SEND);
            send.setType("application/pdf");
            send.putExtra(Intent.EXTRA_STREAM, uri);
            send.putExtra(Intent.EXTRA_SUBJECT, "Orden de trabajo Lubricenter");
            send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivity(Intent.createChooser(send, "Compartir orden PDF"));
        } catch (Exception e) { showPdfError(); }
    }

    private void showPdfError() {
        runOnUiThread(() -> android.widget.Toast.makeText(this,
            "No se pudo generar el PDF. Conservá la orden e intentá nuevamente.",
            android.widget.Toast.LENGTH_LONG).show());
    }

    private void closeWega() {
        if (wegaView != null) {
            wegaView.stopLoading();
            wegaView.loadUrl("about:blank");
            wegaView.destroy();
            wegaView = null;
        }
        if (wegaScreen != null) {
            if (root != null) root.removeView(wegaScreen);
            wegaScreen = null;
        }
    }
    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }
    @Override protected void onDestroy() {
        closeWega();
        if (pdfRenderer != null) { pdfRenderer.stopLoading(); pdfRenderer.destroy(); pdfRenderer = null; }
        if (webView != null) {
            webView.removeJavascriptInterface("lubricenterBridge");
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}