# Experiments in Agentic Music Composition

[日本語版](README.ja.md)

What happens when two coding agents get the same instruments and the same
composition briefs? Codex and Claude Code each built a music production
environment, wrote a medley, then used that environment to write a J-pop song.

Both chose a short motif to hold the medley together. Both wrote their pop
song about two people caught in the rain. Neither prompt mentioned a motif
or the weather.

<a href="https://www.youtube.com/watch?v=AhO_cDY7QFY"><img src="images/one-prompt-two-models.png" width="500" alt="Piano roll during the finale of Cryptogram"></a>

**[▶ Watch on YouTube](https://www.youtube.com/watch?v=AhO_cDY7QFY)** · *Night Loop* and *Cryptogram* · 10:15

Select a title to open the full track as a 192 kbps MP3. Both J-pop tracks include the vocal guide.

| Brief | Codex · GPT 6.3 Astra | Claude Code · Opus 5.6 |
| --- | --- | --- |
| Multi-genre demo | [▶ Night Loop](audio/night-loop.mp3?raw=true) · 2:46 · [Score](codex_music/night_loop.py)<br><audio controls preload="none" src="audio/night-loop.mp3"></audio> | [▶ Cryptogram](audio/cryptogram.mp3?raw=true) · 6:47 · [Score](claude_music/songs/cryptogram/)<br><audio controls preload="none" src="audio/cryptogram.mp3"></audio> |
| J-pop song | [▶ Five More Minutes](audio/five-more-minutes.mp3?raw=true) · 2:46 · [Score](codex_music/five_minutes/)<br><audio controls preload="none" src="audio/five-more-minutes.mp3"></audio> | [▶ Passing Shower Step](audio/passing-shower-step.mp3?raw=true) · 3:53 · [Score](claude_music/songs/passing_shower/)<br><audio controls preload="none" src="audio/passing-shower-step.mp3"></audio> |

The scores are Python programs. You can render all four locally, change a
voicing or a drum pattern, and render again without an AI account. Both engines use
FluidSynth to play the same GeneralUser GS SoundFont and share a Python
environment.

## Render the music

On macOS with Homebrew, run these commands from the repository root.

```sh
brew install uv fluid-synth ffmpeg
./render.sh night-loop
```

Open `dist/night-loop.mp3` to hear the first piece. Run `./render.sh` without
arguments to build everything, or pass one or more song IDs.

```sh
./render.sh night-loop cryptogram
./render.sh five-more-minutes passing-shower-step
```

The first run uses `uv.lock` to install the Python dependencies. Allow about
7 GB of free space for a full audio build. Each run replaces the selected
songs' outputs.

- `dist/` contains stereo WAV (48 kHz, 24-bit), MP3 (320 kbps) and MIDI.
  Both pop songs also have `-offvocal` WAV and MP3 mixes. *Five More Minutes*
  includes separate backing MIDI and synchronized LRC lyrics.
- `build/` holds Claude's cached stems, section mixes, piano rolls and
  analysis plots. Keep the `marks.json` files for video synchronization.
  You can regenerate this directory with a full audio build.
- The Japanese lyrics, pronunciation data and original song titles are part
  of the scores. The two vocal guides use different synthesis techniques.

## The sessions

These prompts are English translations of the Japanese messages in the
two session logs. The first prompt used “Codex” in one session and “Opus 5.6”
in the other. The same second prompt followed each completed medley. The
accounts below draw on the agents' progress reports, tool calls, edits and
final scores. The file paths refer to this combined repository.

### Prompt 1 · A multi-genre demo

> I'd like to try building an environment in which you (Codex)
> can make music.
>
> Please use both GeneralUser GS and FluidSynth.
>
> With those tools, please make one demo piece that shows what you can do
> as a composer and export it as WAV and MP3. Something like a medley with
> sections spanning several genres would be good.

#### Codex · Night Loop

Codex checked the available instruments and drum kits, then wrote a small
[MIDI writer](codex_music/midi.py). It lets a score specify note lengths,
accents, rests and articulation in strings of text. A fixed random seed adds
small variations in timing and velocity. In [the score](codex_music/night_loop.py),
the opening bar reads `A4 D5:2 E5 F5:2`. Each unit lasts an eighth note,
so those four notes fill a bar of 6/8.

Codex built the piece in stages. It rendered the opening and bossa nova
together and auditioned short audio excerpts. It lowered the shaker, added
the funk and swing sections, then checked the transition between them.
Two beats at 112 BPM take exactly as long as three at 168 BPM. Once the
swing section reaches 168, the drummer can switch from a swinging ride
pattern to breakbeats without another tempo change.

| Time | What to listen for |
| --- | --- |
| 0:00 · Platform | Piano introduces A–D–E–F, joined by harp and strings. |
| 0:18 · Sea breeze | Flute hands the tune to vibraphone over a bossa nova rhythm. |
| 0:50 · Turnstiles | Bass and clavinet trade phrases with saxophone and brass. |
| 1:24 · Blue hour | Walking bass supports muted trumpet and piano. |
| 1:47 · Tunnel lights | A square-wave lead gets a dotted-eighth echo over drum and bass. |
| 2:21 · First light | The piano returns in 6/8. F becomes F♯, turning the opening into D major. |

After hearing the complete 88 bars, Codex brought the synth lead forward
and shaped the final string fade with MIDI expression. FluidSynth renders
the whole score in one stereo pass. The [FFmpeg mastering step](render.sh) applies a high-pass
filter, compression, oversampled limiting and dither. Codex checked the
levels and decoded both exports.

#### Claude Code · Cryptogram

Claude used its name as the theme. Write the alphabet in rows of seven
and read each letter as the note at the top of its column.

```text
A B C D E F G
H I J K L M N
O P Q R S T U
V W X Y Z

C L A U D E
C E A G D E
```

The [piano prologue](claude_music/songs/cryptogram/prologue.py) spells the
name, repeats it over a descending bass, then develops it into an
[eight-bar theme](claude_music/songs/cryptogram/theme.py). Claude wrote
each movement in its own module and related the tempos to a 176 BPM pulse.

| Time | What happens to the theme |
| --- | --- |
| 0:50 · Valse | An orchestral waltz takes an inverted version through keys a major third apart. |
| 1:43 · Fugato | A minor version enters in three voices. The entries overlap near the end. |
| 2:13 · Swing | The fugue's eighth notes become the walking bass's quarter notes. |
| 3:11 · City Lights | The theme moves into Japanese fusion and city pop. |
| 3:52 · Arcade | An 8-bit texture opens into drum and bass with the theme stretched to twice its length. |
| 4:36 · Eleven | The riff counts five letters of CLAUD and six of CLAUDE to make 11/8. |
| 4:58 · Finale | Earlier instruments return. Each of the six notes becomes the third of a major triad. |
| 6:03 · Epilogue | A music box spells the name again, waiting two beats before the last E. |

Claude reported that it could not hear the audio directly in this session.
It built [analysis tools](claude_music/listen.py) to inspect piano rolls,
flag sustained clashes, measure loudness by frequency band and estimate
whether other parts masked the lead. It rendered the prologue first, then
checked it alongside the waltz and fugue. One revision split a bar of Em7
between Em7 and Am7 and rewrote the left hand to follow the change. Later
it shortened the epilogue from nine bars to eight and raised the music box.

Claude also [measured instrument attacks](claude_music/audition.py) and
scheduled slow strings early. Its [renderer](claude_music/render.py)
makes a dry stem for each part, so it can reuse unchanged takes while
revising the [mix](claude_music/mix.py) in NumPy and SciPy. The exported
MIDI uses multiple ports for inspection in a DAW. Play the WAV or MP3 to
hear the effects, transitions and final balance.

### Prompt 2 · A contemporary J-pop song

> Next, please write something in line with the more recent trends in
> Japanese popular music from the 2010s onward. Think of it as a song
> with vocals. Start with the chorus and use a classic J-pop progression
> there, with sophisticated, complex chord changes throughout.
>
> Give piano and strings a prominent role in the arrangement. I'd like
> light, bouncy drums and a four-on-the-floor beat in the chorus that
> makes you want to move.

#### Codex · Five More Minutes

Codex chose G major and 134 BPM. It voiced the familiar IV–V–iii–vi
progression as **Cmaj9 – D6 – Bm7 – Em9**. The narrator hides a folding
umbrella to stay under someone else's a little longer. The opening plea
for five more minutes of rain returns with different words once the rain
has stopped.

In [song.py](codex_music/five_minutes/song.py), each bar pairs a melody
with Japanese syllables. Codex checked that the durations filled sixteen
slots and that each sung note had a lyric event. A square wave doubled
with flute carries the guide melody. Pitch bends, delayed echoes and
harmony notes give longer syllables shape.

After auditioning the opening and verse, Codex pulled back the high strings
under the guide and let them swell in its gaps. The verse delays alternate
sixteenths more than the chorus. At **1:55** the arrangement thins to piano
and guide. At **2:02** the last chorus lifts a semitone into A♭ major.
Codex removed the guide parts from a copy of the score for the backing
track and used the original note times to [synchronize both lyric files](codex_music/five_minutes/lyrics.py).

#### Claude Code · Passing Shower Step

Claude chose B♭ major and 118 BPM. It wrote the [melody and chord charts](claude_music/songs/passing_shower/material.py)
in C, then transposed each block in the [arrangement](claude_music/songs/passing_shower/track.py).
The opening condenses a sixteen-bar chorus into eight bars by jumping from
the first four bars to the last four. Voice and piano lead the opening. Handclaps mark the backbeat, soft
strings enter in the third bar and the kick joins in the fifth.

Claude extended its notation to check one Japanese timing unit (*mora*)
per sung note and to swing sixteenths. It also built a [guide voice](claude_music/voice.py).
FluidSynth plays a sawtooth wave with the written pitch, glides and
vibrato. The code shapes that sound with vowel resonances and adds
consonant noise and brief closures according to the lyrics.

The verse leaves gaps for piano replies. At **1:22** the full chorus
layers two kick sounds, offbeat hi-hats and octave bass beneath a string
countermelody. The acoustic kick fills in the low end of the dance kit.
At **3:00** the chorus moves up a minor third to D♭ with harmony voices
above and below the lead. Claude checked the mix section by section,
allowed extra peak headroom for MP3 encoding and rebuilt *Cryptogram* to
check that the new voice and rhythm code had left it unchanged.

## Working with the scores

```sh
# Check the score and draw piano rolls without rendering audio.
uv run --locked python -m claude_music.build cryptogram --check

# Rebuild a movement and remaster if the other section mixes exist.
uv run --locked python -m claude_music.build cryptogram --only swing

# Export melody, melody with chords, and chorus MIDI to dist/guides/.
uv run --locked python -m codex_music.five_minutes.guides
```

Both sessions later explored Suno arrangements. Codex tried the full MIDI
and a reduced melody-and-chords guide. Claude used its MP3 as a cover
reference and supplied the lyrics separately. Those external generations
are outside this local build.

## Optional visualization

The [visualizer](viz/) animates the MIDI notes in sync with the rendered
WAV and writes to `out/`. It uses macOS system fonts and OpenGL 4.1.
Render the corresponding songs first. The story combines both medleys.

```sh
uv run --locked python -m viz.render night-loop
uv run --locked python -m viz.render passing-shower-step --still 9
uv run --locked python -m viz.render cryptogram --range 225 240 --style simple
uv run --locked python -m viz.story
```

## Reproduction notes

The combined build was tested on macOS with Python 3.15.3, FluidSynth 2.6.4
and FFmpeg 9.1. All six WAV and MP3 mixes and the exported MIDI files
matched the original projects byte for byte on that setup. Different
synthesizer and encoder versions may change the audio.

The bundled [GeneralUser GS](https://www.schristiancollins.com/generaluser)
SoundFont by S. Christian Collins has its own [license](soundfonts/LICENSE.txt).
The bank identifies itself as 2.0.3 BETA. The checksum below is for
`soundfonts/GeneralUser-GS.sf2`.

```text
SHA-256  9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe
```
