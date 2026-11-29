#!/usr/bin/env python3
"""Озвучивает реплики нейросетью Piper (русские голоса) и пишет клипы + index.json для APK.

  python3 apk/voices/gen_voices.py --out apk/www/voices --models voice_models
  python3 apk/voices/gen_voices.py --out /tmp/v --fake --limit 20      # проверка конвейера без нейросети

Голоса Piper: ru_RU-denis-medium, ru_RU-dmitri-medium, ru_RU-irina-medium, ru_RU-ruslan-medium
(*.onnx и *.onnx.json лежат в папке --models). Эффекты (эхо у Воскресителя, чуть ниже тон у Никодима)
запекаются ffmpeg-ом в клип.  Хеш реплики обязан совпадать с vbHash() в voicebank.js."""
import argparse, io, json, os, re, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))

# голос -> (модель Piper, фильтр ffmpeg)
VOICES = {
    'male':    ('ru_RU-denis-medium',  'loudnorm=I=-17'),
    'guard':   ('ru_RU-ruslan-medium', 'loudnorm=I=-17'),
    'makar':   ('ru_RU-ruslan-medium', 'asetrate=44100*1.06,aresample=44100,loudnorm=I=-17'),
    'nikodim': ('ru_RU-dmitri-medium', 'asetrate=44100*0.95,aresample=44100,loudnorm=I=-17'),
    'female':  ('ru_RU-irina-medium',  'loudnorm=I=-17'),
    'deep':    ('ru_RU-dmitri-medium', 'asetrate=44100*0.82,aresample=44100,aecho=0.8:0.86:70|140:0.35|0.2,loudnorm=I=-17'),
}


def norm(t):
    t = re.sub(r'[^a-zа-яё0-9 ]+', ' ', t.lower())
    return re.sub(r'\s+', ' ', t).strip()


def vb_hash(t):
    """FNV-1a + вторая 32-битная свёртка: то же, что vbHash() в voicebank.js"""
    h1 = 0x811c9dc5
    h2 = (0x01000193 ^ 0xdeadbeef) & 0xffffffff
    for b in norm(t).encode('utf-8'):
        h1 = ((h1 ^ b) * 0x01000193) & 0xffffffff
        h2 = ((h2 ^ b) * 0x85ebca6b) & 0xffffffff
        h2 = (h2 ^ (h2 >> 13)) & 0xffffffff
    return '%08x%08x' % (h1, h2)


def synth_piper(models_dir):
    from piper import PiperVoice
    cache = {}

    def run(model, text, path):
        if model not in cache:
            cache[model] = PiperVoice.load(os.path.join(models_dir, model + '.onnx'))
        v = cache[model]
        with wave.open(path, 'wb') as w:
            if hasattr(v, 'synthesize_wav'):
                v.synthesize_wav(text, w)
            else:
                v.synthesize(text, w)
    return run


def synth_fake(model, text, path):
    """Проверка конвейера: вместо голоса — тон нужной длины."""
    dur = max(0.6, min(6.0, len(text) * 0.06))
    f = {'ru_RU-denis-medium': 150, 'ru_RU-ruslan-medium': 130, 'ru_RU-dmitri-medium': 100, 'ru_RU-irina-medium': 240}.get(model, 180)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'sine=frequency={f}:duration={dur}', '-ar', '22050', '-ac', '1', path], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--models', default='voice_models')
    ap.add_argument('--phrases', default=os.path.join(HERE, 'phrases.json'))
    ap.add_argument('--fake', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    phrases = json.load(io.open(a.phrases, encoding='utf8'))
    if a.limit:
        phrases = phrases[:a.limit]
    os.makedirs(a.out, exist_ok=True)
    synth = synth_fake if a.fake else synth_piper(a.models)
    index, ok, fail = {}, 0, 0
    tmp = tempfile.mkdtemp()
    for i, p in enumerate(phrases):
        text, vkey = p['t'], p['v'] if p['v'] in VOICES else 'male'
        h = vb_hash(text)
        if h in index:
            continue
        model, flt = VOICES[vkey]
        wav = os.path.join(tmp, h + '.wav')
        out = os.path.join(a.out, h + '.m4a')
        try:
            spoken = re.sub(r'[«»—…]', ' ', text)
            synth(model, spoken, wav)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-af', flt, '-ac', '1', '-c:a', 'aac', '-b:a', '56k', out], check=True)
            index[h] = vkey
            ok += 1
        except Exception as e:  # одна реплика не должна ронять сборку
            fail += 1
            print('пропуск:', text[:40], '—', e, file=sys.stderr)
        if (i + 1) % 50 == 0:
            print(f'{i + 1}/{len(phrases)}')
    json.dump(index, io.open(os.path.join(a.out, 'index.json'), 'w', encoding='utf8'), ensure_ascii=False)
    size = sum(os.path.getsize(os.path.join(a.out, f)) for f in os.listdir(a.out)) / 1e6
    print(f'готово: {ok} реплик, ошибок {fail}, {size:.1f} МБ')


if __name__ == '__main__':
    main()
