# Мясорубка → APK

Игра — один самодостаточный файл `myasorubka/index.html` (движок и физика уже внутри, интернет не нужен),
поэтому в APK попадают **все функции**: главы, глава 4, звук, сохранения, админка.
Упаковка — через [Capacitor](https://capacitorjs.com) (обычный Android WebView).

## Способ 1 — без установки чего-либо (рекомендуется): GitHub Actions
1. Откройте репозиторий на GitHub → вкладка **Actions** → **Сборка APK** → **Run workflow**
   (она же запускается сама при изменении `myasorubka/index.html`).
2. Через ~5–8 минут готовый файл `Myasorubka.apk` появится:
   - в **Releases → «Мясорубка — последний APK»** (скачать прямо с телефона),
   - или в завершённом запуске → **Artifacts → Myasorubka-apk**.
3. На телефоне откройте файл, разрешите «установку из неизвестных источников» и установите.

## Способ 2 — на своём компьютере (нужны Node 20+, Java 17 и Android SDK / Android Studio)
```bash
cd apk
npm install
python3 build_www.py            # копирует ../myasorubka/index.html в www/
npx cap add android             # создаёт папку android/
python3 patch_android.py        # альбомная ориентация, полный экран, экран не гаснет, звук, вырез
npx cap sync android
python3 patch_android.py
cd android && ./gradlew assembleDebug
```
APK: `android/app/build/outputs/apk/debug/app-debug.apk`.
Для Play Market нужна подписанная release-сборка (`./gradlew bundleRelease` + ваш keystore).

## Голоса героев в APK
Озвучка в игре идёт через браузерный синтез речи (`speechSynthesis`), а в Android WebView он не работает.
Поэтому при сборке в `index.html` вставляется `tts-shim.js`, который подменяет его на **нативный синтез речи Android**
(плагин `@capacitor-community/text-to-speech`). В обычном браузере подмена не включается.
На телефоне должен быть установлен движок синтеза речи с русским языком (обычно «Google Синтез речи», Настройки → Язык → Синтез речи).

## Что настроено
- Альбомная ориентация, полный экран, экран не гаснет, звук играет без «первого касания».
- Вырез экрана (камера) не перекрывает игру.
- Сохранения лежат в `localStorage` WebView и переживают перезапуск приложения (при удалении приложения — пропадают).
- Обновление игры: поменяли `myasorubka/index.html` → запустили сборку заново.

> Проверено: Android-проект генерируется и донастраивается скриптами. Саму сборку APK в окружении разработки проверить не удалось
> (нет Android SDK), её выполняет GitHub Actions.
