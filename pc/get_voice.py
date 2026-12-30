"""Downloads the two listening models (Whisper): English, and one for other languages."""
import os, sys
from faster_whisper import WhisperModel
for name in ("base.en", "base"):
    WhisperModel(name, device="cpu", compute_type="int8", download_root=sys.argv[1])
open(os.path.join(sys.argv[1], ".multilingual-ok"), "w").close()
