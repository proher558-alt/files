#!/usr/bin/env python3
"""Донастраивает сгенерированный Capacitor-проект: альбомная ориентация, полный экран, экран не гаснет,
звук без «первого касания», вырез экрана, аппаратное ускорение. Безопасно запускать повторно."""
import os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
main = os.path.join(here, 'android', 'app', 'src', 'main')
if not os.path.isdir(main):
    sys.exit('Нет папки android — сначала: npx cap add android')
# 1. манифест
mp = os.path.join(main, 'AndroidManifest.xml'); m = open(mp, encoding='utf-8').read()
if 'sensorLandscape' not in m:
    m = m.replace('android:launchMode="singleTask"', 'android:launchMode="singleTask"\n            android:screenOrientation="sensorLandscape"\n            android:hardwareAccelerated="true"')
    m = m.replace('android:allowBackup="true"', 'android:allowBackup="true"\n        android:largeHeap="true"\n        android:usesCleartextTraffic="false"')
    m = m.replace('<uses-permission android:name="android.permission.INTERNET" />', '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.VIBRATE" />\n    <uses-permission android:name="android.permission.WAKE_LOCK" />')
    open(mp, 'w', encoding='utf-8').write(m)
# 1b. видимость службы синтеза речи (Android 11+), иначе голоса молчат
m = open(mp, encoding='utf-8').read()
if 'TTS_SERVICE' not in m:
    m = m.replace('</manifest>', '    <queries>\n        <intent>\n            <action android:name="android.intent.action.TTS_SERVICE" />\n        </intent>\n    </queries>\n</manifest>')
    open(mp, 'w', encoding='utf-8').write(m)
# 2. полный экран + вырез
sp = os.path.join(main, 'res', 'values', 'styles.xml'); s = open(sp, encoding='utf-8').read()
if 'windowFullscreen' not in s:
    s = s.replace('<item name="android:background">@null</item>', '<item name="android:background">@null</item>\n        <item name="android:windowFullscreen">true</item>')
    open(sp, 'w', encoding='utf-8').write(s)
v28 = os.path.join(main, 'res', 'values-v28'); os.makedirs(v28, exist_ok=True)
open(os.path.join(v28, 'styles.xml'), 'w', encoding='utf-8').write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBar" parent="Theme.AppCompat.DayNight.NoActionBar">
        <item name="windowActionBar">false</item>
        <item name="windowNoTitle">true</item>
        <item name="android:background">@null</item>
        <item name="android:windowFullscreen">true</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
</resources>
''')
# 3. главная активность: immersive, экран не гаснет, звук без жеста
pkg_dir = os.path.join(main, 'java', 'com', 'myasorubka', 'game'); os.makedirs(pkg_dir, exist_ok=True)
open(os.path.join(pkg_dir, 'MainActivity.java'), 'w', encoding='utf-8').write('''package com.myasorubka.game;

import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.WebSettings;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        try {
            WebSettings st = getBridge().getWebView().getSettings();
            st.setMediaPlaybackRequiresUserGesture(false);
            st.setDomStorageEnabled(true);
        } catch (Exception e) { /* не критично */ }
        hideBars();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideBars();
    }

    private void hideBars() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat c = new WindowInsetsControllerCompat(getWindow(), getWindow().getDecorView());
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
    }
}
''')
# 4. название приложения
sx = os.path.join(main, 'res', 'values', 'strings.xml')
if os.path.exists(sx):
    t = open(sx, encoding='utf-8').read()
    t = re.sub(r'<string name="app_name">[^<]*</string>', '<string name="app_name">Мясорубка</string>', t)
    t = re.sub(r'<string name="title_activity_main">[^<]*</string>', '<string name="title_activity_main">Мясорубка</string>', t)
    if 'name="app_name"' not in t:
        t = t.replace('<resources>', '<resources>\n    <string name="app_name">Мясорубка</string>\n    <string name="title_activity_main">Мясорубка</string>')
    open(sx, 'w', encoding='utf-8').write(t)
print('android-проект донастроен')
