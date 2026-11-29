#!/usr/bin/env python3
"""Достаёт из исходников игры все реплики, которые произносятся вслух, и сопоставляет им голос.
Результат: phrases.json = [{"t": "текст", "v": "голос"}].
Запуск из корня репозитория:  python3 apk/voices/extract_phrases.py"""
import glob, io, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC_DIRS = [os.path.join(ROOT, 'myasorubka', 'src')]  # исходники (если есть)

# какие файлы смотреть: по умолчанию — готовая игра (один HTML), из неё берутся все строки
HTML = os.path.join(ROOT, 'myasorubka', 'index.html')

LIT = re.compile(r"""(?:'((?:[^'\\\n]|\\.){6,260})'|"((?:[^"\\\n]|\\.){6,260})"|`((?:[^`\\\n$]|\\.){6,260})`)""")
RU = re.compile(r'[А-Яа-яЁё]{3,}')
CTX = re.compile(r"tsSay\(|speakAs\(|speakRU\(|makVoice\(|g4NikSay\(|\btxt:|MAK_BARK|G4_CALL_LINES|G4_DUO_TXT|\bsay\(|g4CallSay|Say\(")
SPK = re.compile(r"""(?:tsSay\(\s*['"]([^'"]+)['"]|who:\s*['"]([^'"]+)['"]|g4CallSay\(\s*['"]([^'"]+)['"])""")
BAD_START = ('🔧', '🚪', '💬', '📦', '🛢', '⛽', '🔑', '📋', '🦶', '🔢', '🚗', '🤏', '🫳')

FEMALE = ('свити', 'мелоди', 'ева', 'прохожая', 'сотрудница', 'кассирша', 'менеджер блога', 'продавщица', 'диктор')
DEEP = ('воскреситель', 'гагарин', 'счетовод', 'счётовод', 'гигант')
MAKAR = ('макар',)
GUARD = ('охранник', 'полицейский', 'коп', 'банкир', 'диспетчер', 'клиент', 'хулиган', 'продавец', 'кассир')


def voice_for(speaker, text):
    s = (speaker or '').strip().lower()
    if any(k in s for k in DEEP): return 'deep'
    if any(k in s for k in FEMALE): return 'female'
    if any(k in s for k in MAKAR): return 'makar'
    if 'никодим' in s: return 'nikodim'
    if any(k in s for k in GUARD): return 'guard'
    return 'male'


def main():
    if not os.path.exists(HTML):
        sys.exit('нет ' + HTML)
    seen = {}
    for ln in io.open(HTML, encoding='utf8', errors='ignore'):
        if not CTX.search(ln):
            continue
        m = SPK.search(ln)
        speaker = next((g for g in (m.groups() if m else ()) if g), None)
        for lm in LIT.finditer(ln):
            t = lm.group(1) or lm.group(2) or lm.group(3)
            t = t.replace("\\'", "'").replace('\\"', '"').replace('\\n', ' ').strip()
            if not RU.search(t) or ' ' not in t or t.startswith(BAD_START):
                continue
            if 'class=' in t or '<' in t or '${' in t:
                continue
            seen.setdefault(t, voice_for(speaker, t))
    out = [{'t': t, 'v': v} for t, v in seen.items()]
    p = os.path.join(os.path.dirname(__file__), 'phrases.json')
    io.open(p, 'w', encoding='utf8').write(json.dumps(out, ensure_ascii=False, indent=0))
    stats = {}
    for x in out: stats[x['v']] = stats.get(x['v'], 0) + 1
    print('реплик:', len(out), stats)


if __name__ == '__main__':
    main()
