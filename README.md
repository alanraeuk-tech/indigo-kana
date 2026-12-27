# Indigo kana

A hiragana trainer that treats the characters as a system: every stroke has a job, lookalikes are overlaid to show the one real difference, and 46 characters plus three switches cover the rest.

![The map of characters](docs/map.png)

Plain HTML, CSS and JavaScript. No framework and no runtime dependencies apart from Google Fonts.

Try it at https://alanraeuk-tech.github.io/indigo-kana/

## Run it

    python3 -m http.server -d site

Then open http://localhost:8000. It needs a web server because the page fetches `sounds.mp3`. Any static host will do: deploy the `site` folder.

Progress is kept in the browser's local storage. When it runs as a Claude artifact it also syncs through the artifact's database. Elsewhere that step is skipped.

## Layout

- `src/app.html`: the whole app. Edit this one.
- `src/words.txt`: word list, as kana, usual spelling and meaning.
- `src/data.json`: generated stroke paths, audio offsets and words.
- `site/`: the built site.
- `site/mascot.svg`: the Highland cow, original artwork for this project.
- `tools/build_site.py`: builds `site/index.html` from `src`.
- `tools/build_audio.py`: regenerates the audio and `data.json`.
- `tests/smoke.py`: browser test, including drawing all 71 characters.

## Change something

Pushing to `main` builds and deploys the site to GitHub Pages.

After editing `src/app.html`:

    python3 tools/build_site.py

To run the test:

    pip install playwright && playwright install chromium
    python3 tests/smoke.py

Set `CHROME` to use a browser you already have.

To change the words or audio, you need ffmpeg and:

    pip install pyopenjtalk numpy praat-parselmouth
    git clone --depth 1 https://github.com/KanjiVG/kanjivg vendor/kanjivg
    git clone --depth 1 https://github.com/icn-lab/htsvoice-tohoku-f01 vendor/htsvoice-tohoku-f01
    python3 tools/build_audio.py
    python3 tools/build_site.py

## Pronunciation

Single characters are rendered from katakana, because text-to-speech reads は on its own as "wa". Syllables and pitch accents were checked by software. A Japanese speaker hasn't reviewed the audio yet.

## Credits and licences

- Stroke data: [KanjiVG](https://kanjivg.tagaini.net), copyright Ulrich Apel, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Only the stroke paths were extracted. The stroke data in `src/data.json` and `site/index.html` stays under that licence.
- Voice: [HTS voice tohoku-f01](https://github.com/icn-lab/htsvoice-tohoku-f01), copyright Intelligent Communication Network (Ito-Nose) Laboratory, Tohoku University, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `site/sounds.mp3` was synthesised with it using Open JTalk, then trimmed and levelled.

Everything else is under the [MIT licence](LICENSE). It doesn't cover the stroke data or the audio, which keep the licences above.
