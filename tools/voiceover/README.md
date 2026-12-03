# tools/voiceover
03 Dec 2026 v2

v2 - Voice now Chloe (ElevenLabs library voice KXlCX4WPwUZLtxuuZWcu, Multilingual v2, stability 0.7, similarity 0.75, style 0, speed 0.95), for Move and Home (Graeme, 3 Dec).

How the website videos get their voice-over (Alongside coach voice, ElevenLabs Multilingual v2, stability 0.8, similarity 0.75, style 0, speed 0.9; one take per video, lines joined with 1 s breaks).

- `script.json`: what the coach says, one entry per caption.
- `cues.json`: each video's file, length and caption times (the short words in the picture).
- `build2.py`: makes the video. The voice is never cut or sped up; each screen is held on a clean frame until the coach has finished with it. Also writes the caption track with every spoken word.

Run from the website folder, using the videos without voice-over as input: `python3 tools/voiceover/build2.py <name> <take.mp3> tools/voiceover/cues.json tools/voiceover/script.json <out>`.
