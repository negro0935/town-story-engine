# Third-party notices

This skill ships its own code (MIT, see LICENSE) and one font. Python packages are installed by pip from the
package index at run time; they are not included in the zip.

| component | how it is used | licence |
|---|---|---|
| Poppins ExtraBold (`blockyphone/fonts/Poppins-ExtraBold.ttf`) | captions and text on props; included | SIL Open Font License 1.1 (`blockyphone/fonts/OFL-Poppins.txt`) |
| skia-python | drawing (installed by pip) | BSD-3-Clause (skia-python) and BSD-3-Clause (Skia) |
| numpy | maths and per-pixel light (installed by pip) | BSD-3-Clause |
| imageio-ffmpeg | provides the ffmpeg binary used for encoding (installed by pip; the binary is inside the pip wheel, nothing is downloaded at run time) | BSD-2-Clause (imageio-ffmpeg); the bundled FFmpeg executable is a GPL build (configured with --enable-gpl --enable-version3 and libx264/libx265; this skill uses libx264 for H.264), so it is under GPL-3.0-or-later (checked on the Windows build; the other platforms' builds come from the same project). It comes from the imageio-ffmpeg wheel and is not part of this zip. |
| faster-whisper (optional) | word timings from a voice, only if the user installs it (`pip install faster-whisper`) | MIT. On first use it downloads the `small.en` model (Systran/faster-whisper-small.en, converted from OpenAI Whisper, MIT; about 490 MB) from Hugging Face into `PROJECT/.models`. If that download is blocked, `words` falls back to the built-in aligner. |

Downloads: the skill itself downloads nothing except that optional Whisper model. pip downloads the packages above
from the package index when `python blocky.py doctor --install` is run.

No third-party images, textures, models, sounds or music are included. All characters, sets, props and stories are
original.
