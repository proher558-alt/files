/* Мясорубка · APK: голоса.
   В Android WebView браузерный speechSynthesis обычно не работает (озвучка героев молчит).
   Здесь он подменяется на нативный синтез речи Android через плагин @capacitor-community/text-to-speech.
   В обычном браузере (не APK) скрипт ничего не делает. */
(function () {
  try {
    var C = window.Capacitor;
    if (!C || typeof C.isNativePlatform !== 'function' || !C.isNativePlatform()) return;
    var TTS = C.registerPlugin('TextToSpeech');
    var clamp = function (v, a, b) { v = +v; if (!isFinite(v)) v = 1; return Math.max(a, Math.min(b, v)); };
    function Utterance(text) {
      this.text = text === undefined ? '' : String(text);
      this.lang = 'ru-RU'; this.rate = 1; this.pitch = 1; this.volume = 1; this.voice = null;
      this.onstart = null; this.onend = null; this.onerror = null;
    }
    var voices = [
      { voiceURI: 'android-ru', name: 'Android TTS (русский)', lang: 'ru-RU', localService: true, default: true },
      { voiceURI: 'android-en', name: 'Android TTS (English)', lang: 'en-US', localService: true, default: false }
    ];
    var queue = [], busy = false, gen = 0;
    function pump() {
      if (busy || !queue.length) return;
      var u = queue.shift(), g = gen; busy = true;
      try { if (u.onstart) u.onstart({}); } catch (e) {}
      var finish = function (err) {
        if (g !== gen) return;
        busy = false;
        try { if (err && u.onerror) u.onerror({ error: String(err) }); else if (u.onend) u.onend({}); } catch (e) {}
        pump();
      };
      var lang = (u.voice && u.voice.lang) || u.lang || 'ru-RU';
      TTS.speak({ text: u.text, lang: lang, rate: clamp(u.rate, 0.1, 2), pitch: clamp(u.pitch, 0.1, 2), volume: clamp(u.volume, 0, 1), category: 'ambient' })
        .then(function () { finish(); }, function (e) { finish(e || 'tts-error'); });
    }
    var synth = {
      speaking: false, pending: false, paused: false, onvoiceschanged: null,
      speak: function (u) { queue.push(u); pump(); },
      cancel: function () { gen++; queue.length = 0; busy = false; try { TTS.stop().catch(function () {}); } catch (e) {} },
      pause: function () {}, resume: function () {},
      getVoices: function () { return voices.slice(); },
      addEventListener: function () {}, removeEventListener: function () {}
    };
    Object.defineProperty(synth, 'speaking', { get: function () { return busy; } });
    Object.defineProperty(synth, 'pending', { get: function () { return queue.length > 0; } });
    try { Object.defineProperty(window, 'speechSynthesis', { value: synth, configurable: true, writable: true }); } catch (e) { window.speechSynthesis = synth; }
    try { Object.defineProperty(window, 'SpeechSynthesisUtterance', { value: Utterance, configurable: true, writable: true }); } catch (e) { window.SpeechSynthesisUtterance = Utterance; }
    setTimeout(function () { try { if (typeof synth.onvoiceschanged === 'function') synth.onvoiceschanged(); } catch (e) {} }, 50);
    console.log('[APK] нативные голоса Android подключены');
  } catch (e) { console.warn('[APK] tts-shim:', e); }
})();
