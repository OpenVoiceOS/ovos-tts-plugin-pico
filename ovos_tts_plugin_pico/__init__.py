import subprocess
import wave
from distutils.spawn import find_executable

from ovos_plugin_manager.templates.tts import TTS, TTSValidator
from ovos_utils import classproperty


def get_voice_from_lang(lang):
    if lang.startswith("de"):
        return "de-DE"
    if lang.startswith("es"):
        return "es-ES"
    if lang.startswith("fr"):
        return "fr-FR"
    if lang.startswith("it"):
        return "it-IT"
    if lang.startswith("en"):
        if "gb" in lang.lower() or "uk" in lang.lower():
            return "en-GB"
        else:
            return "en-US"


class PicoTTS(TTS):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, audio_ext="wav",
                         validator=PicoTTSValidator(self))
        # the TTS base class defaults voice to the literal "default", which is
        # not a valid pico language; derive the real voice from lang in that case
        if not self.voice or self.voice == "default":
            self.voice = get_voice_from_lang(self.lang)

        # TODO support speed and pitch for nanotts
        self.nanotts = find_executable("nanotts")
        self.pico2wave = find_executable("pico2wave")
        self.picotts = find_executable("pico-tts")
        if not self.nanotts and not self.pico2wave and not self.picotts:
            raise RuntimeError("pico2wave/pico-tts executable not found")

    def _get_ctxt(self, kwargs=None):
        # The base class fills in the configured voice before calling get_tts.
        # Remember whether the caller actually requested a specific voice.
        voice = (kwargs or {}).get("voice")
        ctxt = super()._get_ctxt(dict(kwargs or {}))
        if not voice or voice == "default":
            lang = ctxt.synth_kwargs.get("lang")
            # Keep the cache key and the synthesis program in sync.
            ctxt.voice = get_voice_from_lang(lang or "") or self.voice
            ctxt.synth_kwargs["voice"] = ctxt.voice
        return ctxt

    def get_nanotts(self, sentence, wav_file, voice):
        subprocess.call(
            [self.nanotts, '-v', voice, "-o", wav_file, sentence])
        return wav_file

    def get_pico2wave(self, sentence, wav_file, voice):
        subprocess.call(
            [self.pico2wave, '-l', voice, "-w", wav_file, sentence])
        return wav_file

    def get_picotts(self, sentence, wav_file, voice):
        # uncompressed PCM over stdout. PCM_U8
        # Pipe to aplay -q -f S16_LE -r 16 to listen to it, or redirect to a file
        p = subprocess.Popen([self.picotts, '-l', voice],
                             stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE)
        pcmdata, _ = p.communicate(sentence.encode("utf-8"))

        with wave.open(wav_file, 'wb') as f:
            f.setparams((1, 2, 16000, 0, 'NONE', 'NONE'))
            f.writeframes(pcmdata)

        return wav_file

    def get_tts(self, sentence, wav_file, lang=None, voice=None, **kwargs):
        if voice and voice != "default":
            pass  # caller-supplied pico voice wins
        elif lang:
            voice = get_voice_from_lang(lang) or self.voice
        else:
            voice = self.voice
        if self.nanotts:
            wav_file = self.get_nanotts(sentence, wav_file, voice)
        elif self.pico2wave:
            wav_file = self.get_pico2wave(sentence, wav_file, voice)
        else:
            wav_file = self.get_picotts(sentence, wav_file, voice)
        return wav_file, None

    @classproperty
    def available_languages(cls) -> set:
        """Return languages supported by this TTS implementation in this state
        This property should be overridden by the derived class to advertise
        what languages that engine supports.
        Returns:
            set: supported languages
        """
        return set(PicoTTSPluginConfig.keys())


class PicoTTSValidator(TTSValidator):
    def __init__(self, tts):
        super().__init__(tts)

    def validate_lang(self):
        voices = ['de-DE', 'en-GB', 'en-US', 'es-ES', 'fr-FR', 'it-IT']
        lang = self.tts.lang.split("-")[0].lower().strip()
        supported = [v.split("-")[0].lower().strip() for v in voices]
        if lang not in supported:
            raise ValueError('PicoTTS only supports ' + str(voices))

    def validate_connection(self):
        if not find_executable("pico2wave") and \
                not find_executable("pico-tts") and \
                not find_executable("nanotts"):
            raise RuntimeError(
                'PicoTTS is not installed. Run: '
                '\nsudo apt-get install libttspico0\n'
                'sudo apt-get install  libttspico-utils')

    def get_tts_class(self):
        return PicoTTS


PicoTTSPluginConfig = {
    lang: [
        {"lang": lang, "meta": {"gender": "female", "display_name": f"Pico ({lang})", "offline": True, "priority": 60}}
    ] for lang in ["de", "es", "fr", "en", "it"]
}

if __name__ == "__main__":
    e = PicoTTS()

    ssml = """Hello world"""
    e.get_tts(ssml, "pico.wav")
