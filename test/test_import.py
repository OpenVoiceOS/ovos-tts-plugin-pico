import importlib
import sys
import unittest
from unittest.mock import patch

import ovos_tts_plugin_pico


class TestImport(unittest.TestCase):
    def test_import_without_distutils(self):
        """Python 3.12 has no distutils."""
        with patch.dict(sys.modules, {"distutils": None, "distutils.spawn": None}):
            importlib.reload(ovos_tts_plugin_pico)


if __name__ == "__main__":
    unittest.main()
