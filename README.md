# The Blues Was Already There

Five narrated piano "genre journeys". Each one plays a classical theme straight, then walks it through other styles (Afro-Cuban 6/8, New Orleans blues, Delta blues, gospel, doo-wop, Motown, stride, boogie-woogie, second line, funk) while a narrator explains each move. The melody stays; the left hand and the rhythm section travel.

Listen: https://already-there.agent-alpha.workers.dev

| # | Track | Source | Route |
|---|-------|--------|-------|
| 1 | Elise Goes South | Für Elise, Beethoven | Vienna → Havana → New Orleans → home |
| 2 | 2 A.M. | Moonlight Sonata, Beethoven | can't sleep → Mississippi → sunrise |
| 3 | Eight Chords | Canon in D, Pachelbel | the wedding → a 1955 slow dance → Motown, 1967 |
| 4 | The Rent Party | Rondo alla Turca, Mozart | Mozart walks in → Harlem, 1928 → rent's due |
| 5 | Four Notes | Symphony No. 5, Beethoven | fate knocks → a New Orleans parade → the 1976 dance floor |

About ten minutes of audio in total. Nothing is recorded by a pianist and nothing comes from a music-generation model: the piano is performed by code from MIDI scores and hand-entered bars, rendered through sampled instruments. The narration is text-to-speech.

The project was made after Jon Batiste's piano shorts.

## How it works

The live site is built by `songs3.py` → `build2.py` → `site.py`. The steps, in order:

1. **Score to beats.** `score.py` loads a public-domain MIDI file from `scores/` with `mido` and returns notes as `(beat, duration, pitch, velocity, hand)`. It can slice, transpose, rescale, and pull out the top line as the melody.
2. **Theory.** `theory.py` parses chord symbols such as `F#m7b5/A` and produces voicings with voice leading.
3. **Arrangement.** `songs3.py` holds the five current arrangements. Each `build_*` function returns a list of `engine.Section` objects: a span of beats with a tempo, a feel, notes, percussion hits, pedalling, and narration cues pinned to beats. `songs2.py` is the earlier arrangement set and still supplies shared helpers plus the hand-entered Moonlight and Canon material. `songs.py` is version 1.
4. **Styles and licks.** `styles.py` generates accompaniment per genre (montuno, bossa, tango, ska, swing, second line, slow blues, gospel, stride, boogie, delta, funk, Motown). `licks.py` generates right-hand fills (blues licks, gospel runs, boogie riffs, a stochastic bebop line). `perc.py` has the percussion patterns. `perf.py` shapes the performance: phrase arcs, melody lift, articulation, grace notes, trills, runs.
5. **Performance engine.** `engine.py` turns sections into timed events. `assemble()` builds a tempo map per section (accelerando, ritardando), applies swing, staggers the hands by a few milliseconds, rolls chords, adds seeded timing and velocity jitter, writes pedal events, and converts narration cue beats to seconds. It also contains the first-generation left-hand generators (walking bass, slow blues, stride, boogie, gospel, second line), right-hand comping, tremolo, and General MIDI drum patterns used by version 1.
6. **Rendering.** `build2.py` writes the piano part to MIDI (`midi.py`) and renders it with `sfizz_render` and the Salamander Grand Piano SFZ. If sfizz is missing, or with `--own`, it uses the small SFZ sampler in `piano.py`. `sampler.py` renders the contrabass and percussion straight to audio from VSCO-2-CE samples, and synthesises a few one-shots the library lacks (clap, foot thump, hi-hat, shaker, cross-stick). Version 1 (`build.py`, `render.py`, part of `mix.py`) rendered piano and drums through FluidSynth with SF2 soundfonts.
7. **Mastering.** `master.py` levels each section toward a common loudness range, then applies EQ, a synthetic room impulse response, bus compression, soft saturation, and a lookahead limiter.
8. **Narration.** `narrate.py` sends each cue to the ElevenLabs text-to-speech endpoint that returns character timestamps, converts those to word timings, and caches audio and timings by a hash of voice, model, settings, and text. `xi.py` is the HTTP helper.
9. **Mix.** `mix.place_narration()` places each line at its cue (pushing it later if it would overlap the previous line), ducks the music under it with raised-cosine ramps, and runs the voice through EQ and light compression. `encode_mp3()` calls ffmpeg.
10. **Outputs.** For each song, `out/<slug>.mp3` (narrated), `out/<slug>-instrumental.mp3`, and `out/<slug>.json`: section markers, narration lines with word timings, every note and percussion hit, the beat grid, and a loudness envelope.
11. **Checks.** `audit.py` prints per-section RMS and writes a waveform and loudness plot to `out/<slug>-audit.png`. `clash_audit.py` flags sections where the accompaniment sits a semitone from the melody too often, and reports range and note density.
12. **Site.** `site.py` injects the JSON into `template.html` and copies the MP3s into `site/` and `deploy/public/`. The player has a route of stops as chapters, a seek bar, a narrated / music-only toggle, a narration line highlighted word by word, a piano roll drawn from the exported notes, keyboard shortcuts, and `#slug` deep links.
13. **Deploy.** `deploy/worker.js` is a Cloudflare Worker in front of static assets. It answers `Range` requests for MP3s with `206` responses, and serves `/option/N` as the same page advertising a different share card.

Other pieces:

- `audition.py` builds a page that compares narrator voices over real excerpts.
- `gen_narration.py` and `gen_narration2.py` pre-generate narration. They predate the final voice choice; `build2.py` generates and caches whatever it needs on its own.
- `serve.py` is a local static server with Range support. It injects `<base href="/blues/">`, so it expects to sit behind a reverse proxy that mounts it at `/blues/`.
- `probe/` holds the early experiments: music-generation API probes, voice and model tests, a FluidSynth render test.
- `cards/` generates the social share cards as HTML and screenshots them with headless Chrome (the shell scripts are macOS-specific: `sips`, Playwright's cached Chromium). `cards/gen.py` asks an external image-generation CLI for two background images.

## Requirements

- Python 3.12 (what it was built with) and `pip install numpy scipy mido soundfile matplotlib`. `matplotlib` is only needed by `audit.py`.
- `ffmpeg` built with `libmp3lame`.
- For the current pipeline: `sfizz_render` from [sfizz](https://github.com/sfztools/sfizz) (built from source here). Optional: without it the build falls back to `piano.py`.
- For version 1 only: `fluidsynth` (2.5 was used).
- For narration: an ElevenLabs API key. Without one, build with `--no-narration`.
- For deployment: Node and `wrangler`.

### Sample libraries

None are in the repo. All are free downloads. Put them under `soundfonts/` in the repo root, or point the environment variables at them.

| Library | Used for | Default path under `soundfonts/` | Where to get it |
|---------|----------|----------------------------------|-----------------|
| Salamander Grand Piano V3, SFZ, 44.1 kHz 16-bit (CC BY 3.0) | piano, current pipeline | `salamander-sfz/SalamanderGrandPianoV3_44.1khz16bit/SalamanderGrandPianoV3.sfz` | https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html or https://github.com/sfzinstruments/SalamanderGrandPiano |
| VSCO-2-CE, Versilian Studios Chamber Orchestra Community Edition (CC0) | contrabass, percussion | `VSCO-2-CE/` (needs `Percussion/`, `VSCO 1 Percussion/`, `Strings/Solo Contrabass/Pizz/`) | https://github.com/sgossner/VSCO-2-CE |
| Salamander Grand Piano V3, SF2 (CC BY 3.0) | piano, version 1 | `SalamanderGrandPiano-SF2-V3+20200602/SalamanderGrandPiano-V3+20200602.sf2` | https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html |
| GeneralUser GS (free; see its license) | drums, version 1 | `GeneralUser-GS/GeneralUser-GS.sf2` | https://schristiancollins.com/generaluser.php |

Archive folder names differ between download sources. If yours does not match the default path, set `SALAMANDER_SFZ` to the `.sfz` file.

### Environment variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `ELEVENLABS_API_KEY` | narration (text-to-speech) | none; required unless `--no-narration` |
| `SOUNDFONT_DIR` | folder holding the sample libraries | `./soundfonts` |
| `SALAMANDER_SFZ` | path to the Salamander `.sfz` | under `SOUNDFONT_DIR`, see table |
| `VSCO2_DIR` | path to the VSCO-2-CE checkout | `SOUNDFONT_DIR/VSCO-2-CE` |
| `SFIZZ_RENDER` | path to the `sfizz_render` binary | `sfizz_render` on `PATH` |
| `SALAMANDER_SF2`, `GENERALUSER_SF2` | version 1 soundfonts | under `SOUNDFONT_DIR`, see table |
| `CARD` | which share card `site.py` advertises (1–5) | `1` |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | `wrangler deploy` (or use `wrangler login`) | none |

No key is stored in the code. Do not commit a `.env` file.

## Build one piece

Run everything from the repo root.

```sh
# music only: no API key needed
python build2.py elise-goes-south --no-narration

# with narration (spends text-to-speech credits once; lines are cached in narration/)
export ELEVENLABS_API_KEY=...
python build2.py elise-goes-south

# use the built-in sampler instead of sfizz
python build2.py elise-goes-south --own

# checks
python clash_audit.py elise-goes-south
python audit.py elise-goes-south
```

Slugs: `elise-goes-south`, `two-am`, `eight-chords`, `rent-party`, `four-notes`. With no slug, `build2.py` builds all five. Output lands in `out/`.

To build the page and deploy:

```sh
python build2.py            # site.py needs out/<slug>.json for all five songs
python site.py              # writes site/index.html and deploy/public/
cd deploy && npx wrangler deploy
```

`site.py` writes Open Graph tags that point at the live URL; change `ORIGIN` there (and in `cards/gallery.py`) and the worker name in `deploy/wrangler.jsonc` for your own deployment.

Version 1 still runs: `python build.py elise-blues` (slugs in `songs.py`; needs FluidSynth and the two SF2 files).

## Scores

All files in `scores/` are unmodified downloads from the [Mutopia Project](https://www.mutopiaproject.org). The MIDI files carry no license text themselves; the licenses below come from each piece's Mutopia record, and each file was checked byte for byte against the Mutopia download.

| File | Piece | Mutopia record | License | Used by |
|------|-------|----------------|---------|---------|
| `fur_Elise_WoO59.mid` | Beethoven, Für Elise, WoO 59 (typeset by Stelios Samelis) | [Mutopia-2015/08/18-931](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=931) | Public Domain | `songs.py`, `songs2.py`, `songs3.py`, `cards/make2.py` |
| `KV331_3_RondoAllaTurca.mid` | Mozart, Sonata KV 331, Rondo alla Turca (Rune Zedeler and Chris Sawer) | [Mutopia-2015/08/13-108](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=108) | Public Domain | `songs.py`, `songs2.py`, `songs3.py` |
| `beethoven_fifth_op67.mid` | Beethoven, Symphony No. 5, piano reduction (Magnus Lewis-Smith) | [Mutopia-2015/01/17-497](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=497) | Public Domain | `songs3.py` |
| `wtk1-prelude1.mid` | Bach, Well-Tempered Clavier I, Prelude 1, BWV 846 (Tobias Erbsland) | [Mutopia-2011/09/12-5](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=5) | Public Domain | `songs.py`, `songs2.py` |
| `ode.mid` | Beethoven, Ode to Joy, hymn setting (Peter Chubb) | [Mutopia-2009/08/05-528](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=528) | Public Domain | `songs.py` |
| `Symphony5_1.mid` | Beethoven, Symphony No. 5, 1st movement, full score (Stelios Samelis, adapted by Johannes Heinecke) | [Mutopia-2017/11/05-941](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=941) | Public Domain | not used |
| `moonlight-guitar-duo.mid` | Beethoven, Moonlight Sonata, 1st movement, arranged for guitar duo by F. Tárrega and J. J. Olson (Jeffrey Olson) | [Mutopia-2016/01/21-2101](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=2101) | Public Domain | not used |
| `CanonInD.mid` | Pachelbel, Canon in D; source: Jim Paterson, www.mfiles.co.uk, with permission | [Mutopia-2009/09/07-1700](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=1700) | Creative Commons Attribution 3.0 | not used |

The Moonlight Sonata and Canon in D material that the arrangements actually play is entered by hand in `songs2.py` (`MOON_BARS`, `CANON`, `HALF`, `QUARTER`).

## What's not in the repo

- **Rendered audio.** No MP3 or WAV files. Listen on the live site or build them.
- **Narration cache.** `narration/` (generated speech and word timings) is rebuilt on demand with your own key.
- **Sample libraries and soundfonts.** Download them as described above.
- **Build outputs.** `out/`, `tmp/`, `site/`, and `deploy/public/` are generated by `build2.py` and `site.py`.
- **Share-card images** and the generated card HTML. `cards/` has only the generators. `cards/spectro.json` refers to a spectrogram image that is not included, and no script here regenerates it or `cards/figure.json`.
- **Probe outputs, logs, the virtualenv, and Wrangler state.**
- **The Cloudflare account ID.** Supply it through the environment.

## Lessons

1. **A music-generation API would not play named classics.** The first plan was to generate the piano. `probe/probe.py` sends a music-generation API a composition plan that names Für Elise and Rondo alla Turca; `probe/probe2.py` retries with the piece described note by note and no name. Per the project notes, the API rejected the named prompts as copyrighted material even though the pieces are long in the public domain. (The API responses were not kept; the probe scripts were.) That is why the piano is performed by code from MIDI scores.
2. **Cloudflare static assets ignore `Range`, and iOS Safari needs `206` to seek audio.** `deploy/worker.js` fetches the whole asset, slices the requested bytes, and returns `206` with `Content-Range`. It buffers the full file per request, which is fine for two-megabyte MP3s and would not be for large media.
3. **Version 1 sounded too much like MIDI.** It rendered a piano SF2 and General MIDI drums through FluidSynth (`build.py`, `render.py`). Version 2 moved to the Salamander SFZ through sfizz, a sampled contrabass and hand percussion with velocity layers and round-robins (`sampler.py`), a wider style library (`styles.py`, `licks.py`, `perc.py`), more humanization (`perf.py`: phrase arcs, melody lift, articulation, ornaments), and a mastering chain (`master.py`).
4. **Keep the narrator dry, and fade every edge.** A comment in `mix.place_narration()` records why the voice gets no room reverb: short reflections comb-filter speech and make it sound hollow. The voice gets body and presence EQ and light compression instead. Clicks were an edge problem: narration clips are now trimmed and faded at both ends so none starts or stops on a non-zero sample, ducking uses raised-cosine ramps, and the limiter in `master.py` ramps its attack instead of stepping the gain.
5. **Keep the pulse constant across a style change.** In `songs3.py`, Vienna runs at 104 quarter notes a minute (208 eighths) and Havana at 69 dotted quarters (207 eighths). The eighth-note pulse carries through, so the change of feel does not lurch.
6. **A free score is not always a usable score.** Mutopia's Moonlight Sonata is a guitar-duo arrangement and its Canon in D is a 1.4 KB file with a single part, so the bars these arrangements play were entered by hand in `songs2.py`.
