# KLEVRO Microlearning: Understanding Graham's Law of Effusion (V2.0.1 Bilingual)

SAAT Chemistry | Grade 12 | English 90 s, Arabic about 100 s (natural-speed narration) | English / Arabic.
Learning objective: calculate and compare gas effusion rates using molar masses under identical conditions.

Standalone KLEVRO resource. Open `index.html` over HTTP(S); GitHub Pages works as is. All paths are relative and there are no external requests.

## Controls
| Control | Options |
|---|---|
| Visuals (on-screen language) | EN / AR (Arabic switches to a right-to-left layout; equations and chemical symbols stay left-to-right) |
| Voice | EN / AR / OFF (`assets/audio/narration-en.mp3`, `assets/audio/narration-ar.mp3`) |
| Captions | EN / AR / OFF |
| Transport | Play / Pause, Restart, Seek bar (tap, drag, arrow keys), Mute + volume, Fullscreen, Retry sound, Open MP3 |

The three selectors are independent (for example English voice + Arabic captions + English visuals). Switching never restarts the lesson: the same point of the lesson is kept (the Arabic timeline is longer, so the position is mapped cue by cue), and one single audio element is used, so the two voice tracks can never overlap. Keyboard: Space/K play, R restart, F fullscreen, M mute, V voice, C captions, L visual language, arrows seek.

Narration is the master clock. If a track cannot load or is blocked, the lesson stops and shows Retry sound / Open MP3; it never advances silently. Only the student's explicit Voice OFF runs the lesson on its own clock.

## Embedding in the KLEVRO Course Module
```html
<iframe src="https://YOUR-HOST/index.html?lang=ar" title="Graham's Law of Effusion"
        style="width:100%;aspect-ratio:16/10;border:0" allow="autoplay; fullscreen" allowfullscreen></iframe>
```
Optional URL parameters: `lang=en|ar` (sets all three) or individually `vl=en|ar`, `voice=en|ar|off`, `cc=en|ar|off`. Without `allowfullscreen` the Fullscreen button fills the frame instead. Playback starts only after the student taps Play (browser autoplay rules). JavaScript API: `KlevroPlayer.setVisual('ar')`, `.setVoice('en')`, `.setCC('off')`, `.seek(sec)`, `.play()`, `.pause()`, `.restart()`, `.state()`.

## Package contents
- `index.html` (player, scenes, molecular simulation, timeline)
- `assets/audio/` the two prerecorded narration tracks (MP3, mono, 44.1 kHz, 96 kbps, English 90.04 s, Arabic about 99.7 s)
- `assets/captions/en.vtt`, `ar.vtt` caption files (each timed to its own narration track)
- `assets/fonts/`, `assets/img/logo.webp` local fonts and KLEVRO logo (from V1.1.1)
- `docs/narration-script-en.txt`, `docs/narration-script-ar.txt` timestamped scripts (the Arabic one includes the vocalised text sent to the voice engine)
- `source/` build scripts (narration text, synthesis, page template)

## How the narration was made
- English: Kokoro-82M (voice `af_heart`), generated offline at build time (Apache-2.0). Unchanged from V2.0.
- Arabic (V2.0.1): human-quality recording generated externally with ElevenLabs (voice "Ahmed Nabil"). `tools/build_ar_el.py` only trims silences and places the 47 recorded segments on the lesson timeline; the speech itself is not sped up or altered. Scene windows, the 5-second think window, laboratory gates, captions and visual cues have their own Arabic timing in `TIMELINE`.

Check that your ElevenLabs plan covers your intended use of the Arabic recording, and have a native Arabic-speaking teacher review it before release. The Arabic caption wording was transcribed from the recording; correct `tools/narration_ar.py` if it differs from your script, and rebuild.

## Hosting note
Host on a server that supports HTTP Range requests (GitHub Pages and standard CDNs do). Without Range support, a voice switch before the other track is buffered may fall back to the start of that track.
