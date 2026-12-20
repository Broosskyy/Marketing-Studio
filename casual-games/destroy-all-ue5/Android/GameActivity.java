package games.portazure.destroyall;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.media.AudioManager;

public final class GameActivity extends Activity {
    private WebView game;
    private static final String PAGE = "file:///android_asset/index.html";
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        game = new WebView(this);
        game.setBackgroundColor(0xff08131f);
        WebSettings settings = game.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setBlockNetworkLoads(true);
        settings.setDomStorageEnabled(true);
        game.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView w,String url) {
                return !PAGE.equals(url);
            }
        });
        setContentView(game);
        game.loadUrl(PAGE);
    }
    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if(focused) getWindow().getDecorView().setSystemUiVisibility(0x1706);
    }
    private void pauseGame() {
        game.loadUrl("javascript:if(typeof mode!=='undefined'&&mode==='play')show('pause');void(0)");
    }
    @Override protected void onPause() {
        pauseGame();
        game.onPause();
        super.onPause();
    }
    @Override protected void onResume() {
        super.onResume();
        game.onResume();
    }
    @Override public void onBackPressed() {
        game.loadUrl("javascript:if(mode==='play')show('pause');else if(mode==='pause')play(false);void(0)");
    }
    @Override protected void onDestroy() {
        game.destroy();
        super.onDestroy();
    }
}
