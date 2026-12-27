"""What is specific to each song: files, colours, scene per section and lyrics."""
import json
from pathlib import Path

from claude_music.score import LATENCY
from codex_music.five_minutes.lyrics import lines

ROOT = Path(__file__).resolve().parents[1]
# The MIDI reader reports program numbers without the bank.
DELAYS = {program: ms for (bank, program), ms in LATENCY.items() if bank == 0}

# family order: lead keys mallets strings voice guitar winds brass synth bass drums
THEMES = {
    "night": dict(light=False, top="#070b1a", bottom="#131a35", grid="#8fa3d8", ink="#eef1fb",
                  colors="#ffb547 #7fb2ff #b9e3f2 #5f7be0 #c79bf2 #57d0b2 #ffd98a #ff7a4f #ff5f8a #3f8fd8 #aeb8d6"),
    "rain": dict(light=True, top="#eef3f4", bottom="#d6e3e8", grid="#5d7f8c", ink="#20343e",
                 colors="#e5483f #2f7f9e #d99a1c #5a9a7c #e58aa0 #8a6fb5 #3c9fb5 #c9673a #6878c8 #31556b #6f8792"),
    "score": dict(light=False, top="#0f0c0b", bottom="#211914", grid="#c9b08a", ink="#f6ecdc",
                  colors="#ffcf5c #f3e3c3 #a8dcc8 #d9654f #c9a3d6 #7fb069 #7cc4d8 #f0943e #6f8ff0 #a9713f #b5a898"),
    "puddle": dict(light=False, top="#06141b", bottom="#0d2f3a", grid="#7fc4c9", ink="#effafa",
                   colors="#fff04d #4fd8ff #c9f7e6 #ff6fae #ffb3d1 #59e08f #9fe0ff #ff9148 #b08bff #2f9fe0 #a9cfd6"),
}


def shower_lyrics(kana):
    """Kana as sung, in order -> [(first mora, number of morae, proper text)]."""
    book = """
とおりあめに=通り雨に おどらされて=踊らされて きみとふたり=君とふたり かけだした=駆け出した もおすこしだけ=もう少しだけ
このままで=このままで ステップ=ステップ ふんでいこ=踏んでいこう かさをもたない=傘を持たない ぼくのことなど=僕のことなど
そらわしらずに=空は知らずに なきだした=泣き出した しんごおわまだ=信号はまだ あかをともして=赤を灯して ぼくらをせかす=僕らを急かす
こともない=こともない どこかでなった=どこかで鳴った ピアノのおとが=ピアノの音が あめのしずくと=雨の雫と かさなって=重なって
きみがちいさく=君が小さく くちずさむから=口ずさむから まちじゅうがもお=街中がもう はねていた=跳ねていた むねのおとが=胸の音が
はやまわりして=早回りして あまつぶより=雨粒より はやいテンポ=速いテンポ かくせないな=隠せないな かくさないよ=隠さないよ いま=いま
せーので=せーので ぬれたままの=濡れたままの スニーカーで=スニーカーで みずたまりを=水たまりを とびこえて=飛び越えて
とおりすぎた=通り過ぎた かなしみさえ=悲しみさえ なないろえと=七色へと かわるからー=変わるから みずたまりにわ=水たまりには
さかさまのまち=逆さまの街 ネオンがゆれて=ネオンが揺れて わらってる=笑ってる おとなのふりに=大人のふりに あきたふたりわ=飽きたふたりは
こどもみたいに=子どもみたいに とびこんだ=飛び込んだ いつかあめが=いつか雨が あがっても=上がっても くつのおとが=靴の音が
きえないよおに=消えないように おぼえていてね=覚えていてね このよるを=この夜を なんどだって=何度だって もおいちど=もう一度
わらってた=笑ってた スニーカーが=スニーカーが いまもふたり=今もふたり はずんでる=弾んでる あめのあとに=雨のあとに つづくみちー=続く道
"""
    book = [e.split("=") for e in book.split()]
    text, at, phrases = "".join(kana), 0, []
    starts = [0]
    for k in kana: starts.append(starts[-1] + len(k))
    while at < len(text):
        hit = max((b for b in book if text.startswith(b[0], at)), key=lambda b: len(b[0]), default=None)
        if not hit: raise ValueError(f"no words for {text[at:at + 12]}")
        a = starts.index(at)
        at += len(hit[0])
        phrases.append((a, starts.index(at) - a, hit[1]))
    return [(a[0], a[1] + b[1], a[2] + "　" + b[2]) for a, b in zip(phrases[::2], phrases[1::2])]


def five_lyrics(kana):
    ends = [a for a, _ in lines[1:]] + [len(kana)]
    return [(a, e - a, t) for (a, t), e in zip(lines, ends)]


SONGS = {
    "night-loop": dict(
        title="Night Loop", sub="Six scenes in 88 bars", artist="Codex", theme="night",
        leads={"Flute", "Alto sax", "Tenor sax", "Muted trumpet", "Square lead"},
        scenes=["disc", "flat", "highway", "oblique", "tunnel", "disc"]),
    "five-more-minutes": dict(
        title="Five More Minutes", sub="Instrumental vocal guide", artist="Codex", theme="rain", rain=True,
        leads={"Guide"}, drop={"Breath"}, names={"Guide": "Vocal guide"}, vocal="Guide", words=five_lyrics,
        scenes=["flat", "highway", "flat", "oblique", "flat", "highway", "disc", "oblique", "flat", "disc"]),
    "cryptogram": dict(
        title="Cryptogram", sub="Metamorphoses on C-L-A-U-D-E", artist="Claude Opus 5.6", theme="score", motif=True,
        leads={"tenor_sax", "muted_trumpet", "wind_synth", "saw_lead", "pulse1", "guest_sax", "guest_muted_tpt",
               "guest_wind_synth", "guest_chip"},
        drop={"wind_synth_body"}, latency=DELAYS,
        scenes=["flat", "disc", "oblique", "highway", "flat", "tunnel", "oblique", "flat", "disc"]),
    "passing-shower-step": dict(
        title="Passing Shower Step", sub="Synthesized guide vocal", artist="Claude Opus 5.6", theme="puddle", rain=True, puddle=True,
        leads={"vocal"}, drop={"vocal_air"}, family={"harmony_low": "voice", "harmony_high": "voice"},
        vocal="- vocal", words=shower_lyrics, latency=DELAYS,
        scenes=["flat", "highway", "flat", "oblique", "flat", "tunnel", "flat", "disc", "oblique", "flat", "disc"]),
}


def load_song(key, style):
    cfg = dict(SONGS[key], midi=ROOT / "dist" / f"{key}.mid", audio=ROOT / "dist" / f"{key}.wav")
    for path in (cfg["midi"], cfg["audio"]):
        if not path.exists():
            raise SystemExit(f"Missing {path.name}. Run ./render.sh {key} first.")
    if key in ("cryptogram", "passing-shower-step"):
        # Claude's mastered audio has different gaps from the exported MIDI.
        path = ROOT / "build" / key / "marks.json"
        if not path.exists():
            raise SystemExit(f"Missing timing data. Run ./render.sh {key} first.")
        marks = json.loads(path.read_text())
        if key == "cryptogram":
            cfg["offsets"] = [t for t, _ in marks]
        else:
            from claude_music.songs.passing_shower.track import BPM
            cfg.update(offsets=[marks[1][0] - 4 * 60 / BPM], sections=marks[1:])
    if style == "simple":
        cfg.update(theme="rain", puddle=False, scenes=["flat"] * len(cfg["scenes"]))
    return cfg
