package com.aether.rp;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;

public class MainActivity extends Activity {
    static final String URL = "http://127.0.0.1:8000/";
    private WebView web;
    private ValueCallback<Uri[]> upload;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setFitsSystemWindows(true);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (!r.isForMainFrame()) return;
                v.loadDataWithBaseURL(null, "<body style='background:#111;color:#eee;font:18px sans-serif;padding:32px'>"
                    + "<p>Server belum jalan. Buka Termux, jalankan <b>bash run.sh</b>.</p>"
                    + "<p><a style='color:#fc6' href='" + URL + "'>Coba lagi</a></p>", "text/html", "utf-8", null);
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (upload != null) upload.onReceiveValue(null);
                upload = cb;
                try { startActivityForResult(p.createIntent(), 1); }
                catch (Exception e) { upload = null; return false; }
                return true;
            }
        });
        setContentView(web);
        web.loadUrl(URL);
    }

    @Override protected void onActivityResult(int code, int result, Intent data) {
        if (code != 1 || upload == null) return;
        upload.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result, data));
        upload = null;
    }

    @Override public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }
}
