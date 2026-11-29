#!/usr/bin/env python3
"""Копирует игру (один самодостаточный HTML, все библиотеки внутри) в www/ для Capacitor."""
import os, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, '..', 'myasorubka', 'index.html')
if not os.path.exists(src):
    sys.exit('Не найден ' + src)
www = os.path.join(here, 'www')
shutil.rmtree(www, ignore_errors=True); os.makedirs(www)
html = open(src, encoding='utf-8').read()
# viewport под телефон: без масштабирования, под вырез экрана
if 'viewport-fit=cover' not in html:
    print('предупреждение: в index.html нет viewport-fit=cover (вырез экрана может перекрывать HUD)')
# голоса: в Android WebView нет рабочего speechSynthesis — подключаем нативный синтез речи (tts-shim.js)
shim = open(os.path.join(here, 'tts-shim.js'), encoding='utf-8').read()
tag = '<head>'
if tag not in html:
    sys.exit('в index.html нет <head>')
html = html.replace(tag, tag + '\n<script>\n' + shim + '\n</script>', 1)
open(os.path.join(www, 'index.html'), 'w', encoding='utf-8').write(html)
print('www/index.html готов:', round(len(html) / 1e6, 1), 'МБ')
