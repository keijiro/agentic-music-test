#!/bin/sh
# Render one or more scores, or all four when no titles are given.
set -eu
cd "$(dirname "$0")"
if [ "$#" -eq 0 ]; then
    set -- night-loop five-more-minutes cryptogram passing-shower-step
fi
for song do
    case "$song" in
        night-loop|five-more-minutes|cryptogram|passing-shower-step) ;;
        *) echo "Usage: ./render.sh [night-loop|five-more-minutes|cryptogram|passing-shower-step] ..." >&2; exit 2 ;;
    esac
done

export MPLCONFIGDIR="$PWD/build/mpl"
mkdir -p "$MPLCONFIGDIR"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/mix.wav"; rmdir "$tmp"' EXIT

# Both Codex scores use a stereo pass through FluidSynth, with different bus settings.
master() {
    fluidsynth -niq -F "$tmp/mix.wav" -T wav -O float -r 48000 -g 0.45 \
        -o synth.reverb.level=0.46 -o synth.polyphony=384 soundfonts/GeneralUser-GS.sf2 "dist/$1.mid"
    ffmpeg -v error -y -i "$tmp/mix.wav" \
        -af "$filters,aresample=48000:osf=s32:output_sample_bits=24:dither_method=triangular" \
        -metadata title="$2" -metadata artist=Codex -c:a pcm_s24le "dist/$1.wav"
    ffmpeg -v error -y -i "dist/$1.wav" -c:a libmp3lame -b:a 320k -id3v2_version 3 "dist/$1.mp3"
}

for song do
    echo "Rendering $song"
    case "$song" in
        night-loop)
            uv run --locked python -m codex_music.night_loop
            filters="highpass=f=29,acompressor=threshold=0.083:ratio=1.6:attack=24:release=160:knee=3:detection=rms,volume=8.5dB"
            filters="$filters,aresample=192000,alimiter=limit=0.83:attack=5:release=85:level=false:latency=true"
            master night-loop "Night Loop"
            ;;
        five-more-minutes)
            uv run --locked python -m codex_music.five_minutes.song
            filters="highpass=f=28,acompressor=threshold=0.095:ratio=1.55:attack=22:release=140:knee=3:detection=rms,volume=7.8dB"
            filters="$filters,aresample=192000,alimiter=limit=0.835:attack=5:release=78:level=false:latency=true"
            master five-more-minutes "あと五分だけ"
            master five-more-minutes-offvocal "あと五分だけ - Off Vocal"
            ;;
        *) uv run --locked python -m claude_music.build "$song" ;;
    esac
done
