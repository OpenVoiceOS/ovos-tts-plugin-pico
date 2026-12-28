import os
import tempfile
import unittest
import wave
from unittest.mock import patch

from ovos_bus_client.message import Message

from ovos_tts_plugin_pico import PicoTTS, get_voice_from_lang


class TestVoiceMapping(unittest.TestCase):
    def test_lang_to_voice(self):
        self.assertEqual(get_voice_from_lang("de-de"), "de-DE")
        self.assertEqual(get_voice_from_lang("es-es"), "es-ES")
        self.assertEqual(get_voice_from_lang("fr-fr"), "fr-FR")
        self.assertEqual(get_voice_from_lang("it-it"), "it-IT")
        self.assertEqual(get_voice_from_lang("en-us"), "en-US")
        self.assertEqual(get_voice_from_lang("en-gb"), "en-GB")
        self.assertEqual(get_voice_from_lang("en-uk"), "en-GB")


class TestSynthVoice(unittest.TestCase):
    @patch("ovos_tts_plugin_pico.find_executable",
           side_effect=lambda name: name if name == "pico2wave" else None)
    @patch("ovos_tts_plugin_pico.subprocess.call")
    def test_synth_voice_selection(self, call, find):
        tts = PicoTTS(config={"lang": "it-IT"})
        tts.enable_cache = False
        message = Message("speak", context={
            "session": {"session_id": "pico-test", "lang": "fr-FR"}
        })
        for kwargs, expected in [
            ({"message": message}, "fr-FR"),
            ({"message": message, "lang": "de-DE"}, "de-DE"),
            ({"lang": "de-DE"}, "de-DE"),
            ({"lang": "de-DE", "voice": "fr-FR"}, "fr-FR"),
            ({"lang": "es-ES", "voice": "default"}, "es-ES"),
            ({"lang": "en-uk"}, "en-GB"),
            ({"lang": "pt-PT"}, "it-IT"),
            ({}, "it-IT"),
        ]:
            with self.subTest(kwargs=kwargs):
                call.reset_mock()
                tts.synth("Hallo Welt", **kwargs)
                call.assert_called_once()
                self.assertEqual(call.call_args.args[0][:3],
                                 ["pico2wave", "-l", expected])
                self.assertEqual(tts._get_ctxt(kwargs).voice, expected)


class TestPicoTTS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tts = PicoTTS(config={"lang": "en-us"})

    def test_available_languages(self):
        langs = self.tts.available_languages
        self.assertIn("en", langs)
        self.assertIn("de", langs)

    def test_get_tts_creates_valid_wav(self):
        path = os.path.join(tempfile.mkdtemp(), "pico_out.wav")
        wav_file, _ = self.tts.get_tts("Hello world", path)
        self.assertTrue(os.path.isfile(wav_file))
        self.assertGreater(os.path.getsize(wav_file), 0)
        # ensure it is a parseable WAV with audio frames
        with wave.open(wav_file, "rb") as f:
            self.assertGreater(f.getnframes(), 0)
            self.assertGreater(f.getframerate(), 0)

    def test_get_tts_per_lang(self):
        path = os.path.join(tempfile.mkdtemp(), "pico_de.wav")
        wav_file, _ = self.tts.get_tts("Hallo Welt", path, lang="de-de")
        self.assertTrue(os.path.isfile(wav_file))
        self.assertGreater(os.path.getsize(wav_file), 0)


if __name__ == "__main__":
    unittest.main()
