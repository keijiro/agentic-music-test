"""Tune, words and changes, all written as if in C. Every block is transposed when it is placed in the song.

Verse and chorus sit in B flat (-2), the last chorus in D flat (+1). One kana per note; the parser counts them.
The kana are spelt as they are sung (particles わ and え, long お); WORDS holds the proper text.
"""

# ---- changes ---------------------------------------------------------------------------------------------------------
# Chorus: the royal road IV-V-iii-vi, then ii-V-I. G aug over D flat is the "blackadder" chord sliding into the tonic.
CHORUS_1 = "Fmaj9 | G9 | Em7 | Am7:2 D9:2 | Dm9 | G7sus:2 Gaug/Db:2 | C6 | Gm9:2 C13:2"
CHORUS_2 = "Fmaj9 | G9 | E7/G# | Am7:2 D9:2 | F#m7b5:2 Fmin6:2 | Em7:2 A7b9:2 | Dm9:2 G13sus:2 | C6"
CHORUS_1X = "Fmaj9 | G9 | Em7:2 E7b9/G#:2 | Am7:2 D9:2 | Dm9 | G7sus:2 Gaug/Db:2 | C6 | Gm9:2 C13:2"     # last time
CHORUS_1D = "Fmaj9 | G9 | Em7 | Am7:2 D9:2 | Dm9 | G7sus:2 Gaug/Db:2 | C6 | Bbm9:2 Eb13:2"             # into the key change
# Riff: the "Marunouchi" changes IV-III7-vi-v-I7
RIFF_A = "Fmaj9 | E7alt | Am7 | Gm9:2 C13:2"
RIFF_B = "Fmaj9 | E7alt | Am7:2 D13:2 | Dm9:1 Em7:1 Fmaj9:1 G13sus:1"
VERSE_1 = "Cmaj9 | Bm7b5:2 E7b9:2 | Am9 | Gm9:2 C13:2 | Fmaj9 | Em7:2 A7b9:2 | Dm9:2 G7b9:2 | Cmaj9:3 Bbmaj7#11:1"
VERSE_2 = "Cmaj9 | Bm7b5:2 E7b9:2 | Am9:2 D13:2 | Gm9:2 C7alt:2 | Fmaj9:2 F#dim7:2 | Em7/G:2 Ebdim7:2 | Dm7:2 G7sus:2 | Cmaj9:2 C6:2"
VERSE_1E = VERSE_1.replace("Cmaj9:3 Bbmaj7#11:1", "Cmaj9:2 E7alt:2")                                        # turns towards A major
BRIDGE = "Abmaj9 | Bb13 | Gm7 | C7b9 | Fm9 | Dbmaj9 | Dm7b5:2 G7alt:2 | G7sus"                              # pre-chorus, a minor third up
SOLO = "Fmaj9 | E7alt | Am9:2 Ab13:2 | Gm9:2 C13:2 | F#m7b5:2 B7b9:2 | Em7:2 A7b9:2 | Dm7:2 G7b9:2 | Abmaj7:2 Dbmaj7:2"
MIDDLE = "Amaj9 | G#m7:2 C#7b9:2 | F#m9 | B13sus:2 B7b9:2 | Emaj9 | D#m7b5:2 G#7:2 | C#m9 | Dm9:2 G13sus:2"   # E major
OUTRO = "Fmaj9 | E7alt | Am7 | Gm9:2 C13:2 | F#m7b5:2 Fmin6:2 | Em7:2 A7b9:2 | Dm9:2 G13sus:1 Bb13:1 | C6"

# ---- the singer ----------------------------------------------------------------------------------------------------------
PICKUP = "r:2.5 E4:.5 G4 A4 |"
C1 = "C5:.75 B4 G4:.5 r:.5 E4:.5 G4 A4 |"
C2 = "B4:.75 C5 D5:.5 r:.5 G4:.5 A4 B4 |"
C3 = "D5:.75 B4 G4:.5 r:.5 E4:.5 G4 A4 |"
C4 = "C5:.75 E5:1.25 r:.5 A4:.5 B4 C5 |"
C5 = "E5:.5 D5 C5:1 r:.5 A4:.5 B4 C5 |"
C6 = "D5:.75 C5 A4:.5 r:.5 G4:.5 A4 B4 |"
C7 = "C5:.75 G4 E4:.5 r:.5 D4:.5 E4 G4 |"
C8 = "A4:.75 G4:1.25 r:.5 E4:.5 G4 A4 |"
C10 = "B4:.75 C5 D5:.5 r:.5 D5:.5 C5 B4 |"
C11 = "E5:.75 D5 B4:.5 r:.5 G#4:.5 A4 B4 |"
C12 = "C5:.75 D5:.25 E5:1 r:.5 C5:.5 C5 D5 |"
C13 = "E5:.75 D5 C5:.5 Ab4:.5 G4 Ab4 C5 |"
C14 = "B4:.75 G4:1.25 r:.5 G4:.5 A4:.25 A4 Bb4:.5 |"
C15 = "A4:.75 C5 D5:.5 r:1 D5:.5 C5 |"
C16 = "_:2.5 r:1.5 |"
C4B = "C5:.75 E5:1.25 r:.5 C5:.5 C5 D5 |"                 # bar 4 of the opening jumps to the closing phrase
C8D = "C5:.75 Bb4:1.25 r:.5 G4:.5 Bb4 C5 |"               # the same pickup, already in the new key

OPENING = PICKUP + C1 + C2 + C3 + C4B + C13 + C14 + C15 + C16
OPENING_L = "とおり あめに おどら されて きみと ふたり かけだ した もおす こしだけ このま まで ステップ ふんで いこ"
CHORUS = C1 + C2 + C3 + C4 + C5 + C6 + C7 + C8 + C1 + C10 + C11 + C12 + C13 + C14 + C15 + C16
CHORUS_L = ("あめに おどら されて きみと ふたり かけだ した ぬれた ままの スニー カーで みずた まりを とびこ えて とおり"
            " すぎた かなし みさえ なない ろえと かわる からー もおす こしだけ このま まで ステップ ふんで いこ")
SOFT = PICKUP + C1 + C2 + C3 + C4 + C5 + C6 + C7 + C8D
SOFT_L = ("とおり あめに おどら されて きみと ふたり わらっ てた ぬれた ままの スニー カーが いまも ふたり はずん でる とおり")
LAST_L = ("あめに おどら されて きみと ふたり かけだ した ぬれた ままの スニー カーで みずた まりを とびこ えて とおり"
          " すぎた あめの あとに なない ろえと つづく みちー もおす こしだけ このま まで ステップ ふんで いこ")
TAG = "r:2.5 C5:.5 C5 D5 |" + C13 + C14 + C15 + "_:3 r:1 |"
TAG_L = "もおす こしだけ このま まで ステップ ふんで いこ"

V1 = ("r:.5 E4:.25 G4 A4:.5 G4:.25 E4:.5 D4:.25 E4:.5 r:1 | r:.5 D4:.25 F4 A4:.5 B4:.25 G#4:.5 F4:.25 E4:.5 r:1 |"
      " r:.5 C4:.25 E4 G4:.5 B4:.25 A4:.5 G4:.25 E4:.5 r:1 | r:.5 Bb4:.5 A4 G4 E4:.5 G4:1.5 |"
      " r:.5 A4:.25 C5 B4:.5 A4:.25 G4:.5 E4:.25 G4:.5 r:1 | r:.5 G4:.25 B4 A4:.5 G4:.25 E4:.5 C#4:.25 E4:.5 r:1 |"
      " r:.5 F4:.25 A4 C5:.5 A4:.25 B4:.5 Ab4:.25 G4:.5 r:1 | r:.5 E4:.5 D4 E4 G4 E4:1.5 |")
V1_L = "かさをもたない ぼくのことなど そらわしらずに なきだした しんごおわまだ あかをともして ぼくらをせかす こともない"
V2 = ("r:.5 E4:.25 G4 C5:.5 B4:.25 G4:.5 D4:.25 E4:.5 r:1 | r:.5 D4:.25 F4 A4:.5 B4:.25 G#4:.5 F4:.25 E4:.5 r:1 |"
      " r:.5 C4:.25 E4 G4:.5 B4:.25 A4:.5 F#4:.25 E4:.5 r:1 | r:.5 Bb4:.5 A4 G4 E4:.5 Ab4:1.5 |"
      " r:.5 A4:.25 C5 B4:.5 A4:.25 A4:.5 C5:.25 A4:.5 r:1 | r:.5 G4:.25 B4 D5:.5 B4:.25 A4:.5 C5:.25 A4:.5 r:1 |"
      " r:.5 F4:.25 A4 C5:.5 A4:.25 C5:.5 D5:.25 D5:.5 r:1 | r:.5 E4:.5 G4 B4 D5 C5:1.5 |")
V2_L = "どこかでなった ピアノのおとが あめのしずくと かさなって きみがちいさく くちずさむから まちじゅうがもお はねていた"
V3_L = "みずたまりにわ さかさまのまち ネオンがゆれて わらってる おとなのふりに あきたふたりわ こどもみたいに とびこんだ"

PRE = ("C5:.75 C5:.25 Bb4:.5 G4 Eb4 G4:1.5 | r:.5 F4:.5 G4 Bb4 C5 D5 C5 Bb4 | D5:.75 D5:.25 C5:.5 Bb4 G4 Bb4:1.5 | r:.5 G4:.5 Bb4 C5 Db5 C5 Bb4:1 |"
       " Ab4:.75 G4:.25 Ab4:.5 C5 Eb5 C5:1.5 | r:.5 Ab4:.5 Ab4 Bb4 C5 Eb5 C5:1 | D5:2 Eb5:2 | D5:.5' D5' C5' G4' r:.5 E4:.5 G4 A4 |")
PRE_L = "むねのおとが はやまわりして あまつぶより はやいテンポ かくせないな かくさないよ いま せーので とおり"

MID = ("r:.5 E4:.5 G#4 B4 C#5 B4 G#4:1 | r:.5 B4:.5 D#5 B4 D5 C#5:1.5 | r:.5 C#5:.5 A4 G#4 A4 C#5 E5:1 | r:.5 E5:.25 E5 C#5:.5 B4 A4 C5 B4:1 |"
       " r:.5 G#4:.25 B4 D#5:.5 B4 F#4 G#4 B4:1 | r:.5 A4:.5 C#5 A4 C5 D#5:1.5 | E5:.75 D#5 B4:.5 G#4 B4 C#5:1 | E5:.5 D5:.25 C5:.5 D5:.25 A4:.5 r:2 |")
MID_L = "いつかあめが あがっても くつのおとが きえないよおに おぼえていてね このよるを なんどだって もおいちど"

WORDS = """
通り雨ステップ

[Chorus]
通り雨に 踊らされて / 君とふたり 駆け出した
もう少しだけ このままで / ステップ 踏んでいこう

[Verse 1]
傘を持たない 僕のことなど / 空は知らずに 泣き出した
信号はまだ 赤を灯して / 僕らを急かす こともない
どこかで鳴った ピアノの音が / 雨の雫と 重なって
君が小さく 口ずさむから / 街中がもう 跳ねていた

[Pre-chorus]
胸の音が 早回りして / 雨粒より 速いテンポ
隠せないな 隠さないよ / いま せーので

[Chorus]
通り雨に 踊らされて / 君とふたり 駆け出した
濡れたままの スニーカーで / 水たまりを 飛び越えて
通り過ぎた 悲しみさえ / 七色へと 変わるから
もう少しだけ このままで / ステップ 踏んでいこう

[Verse 2]
水たまりには 逆さまの街 / ネオンが揺れて 笑ってる
大人のふりに 飽きたふたりは / 子どもみたいに 飛び込んだ

[Bridge]
いつか雨が 上がっても / 靴の音が 消えないように
覚えていてね この夜を / 何度だって もう一度

[Quiet chorus]
通り雨に 踊らされて / 君とふたり 笑ってた
濡れたままの スニーカーが / 今もふたり 弾んでる

[Final chorus]
通り雨に 踊らされて / 君とふたり 駆け出した
濡れたままの スニーカーで / 水たまりを 飛び越えて
通り過ぎた 雨のあとに / 七色へと 続く道
もう少しだけ このままで / ステップ 踏んでいこう
もう少しだけ このままで / ステップ 踏んでいこう
"""

# ---- instrumental tunes -----------------------------------------------------------------------------------------------------
HOOK_A = ("C6:.75 B5 G5:.5 A5:.25 G5 E5:.5 D5:.25 E5:.75 | r:.25 E5:.25 G#5 B5 D6:.75 C6:.25 B5:.5 G#5 E5:1 |"
          " C6:.75 B5 A5:.5 G5:.25 E5 D5:.5 E5:.25 G5:.75 | r:.25 Bb5:.25 A5 G5 F5:.5 D5 E5:.25 G5 Bb5 A5 D6:1 |")
HOOK_B = ("E6:.75 D6 B5:.5 C6:.25 B5 G5:.5 E5:.25 G5:.75 | r:.25 G#5:.25 B5 D6 F6:.75 E6:.25 D6:.5 B5 G#5:1 |"
          " E6:.75 C6 B5:.5 A5:.25 F#5 E5:.5 F#5:.25 A5:.75 | E6:.5 C6:.25 E6 D6:.5 B5:.25 D6 E6:.5 C6:.25 E6 F6:.5 D6 |")
PIANO_SOLO = ("r:.25 C5 E5 G5 B5:.5 A5:.25 G5 E5:.5 C5:.25 D5 E5 G5 A5 C6 | D6:.5 C6:.25 B5 G#5:.5 F5:.25 E5 r E5 G5 G#5 B5 C6 D6 F6 |"
              " E6:.75 D6:.25 C6 B5 A5 G5 F5 Ab5 Bb5 C6 Eb6:.5 F6 | D6:.25 Bb5 A5 F5 D5:.5 F5:.25 A5 Bb5 A5 G5 E5 D5 E5 G5 A5 |")
STRING_SOLI = ("C6:.75 A5:.25 E5:.5 F#5:.25 A5 D#6:.75 B5:.25 G5:.5 A5 | B5:.75 G5:.25 D5:.5 E5:.25 G5 C#6:.75 Bb5:.25 F5:.5 G5 |"
               " A5:.75 F5:.25 C5:.5 D5:.25 F5 B5:.75 Ab5:.25 Eb5:.5 F5 | G5:.5 C6 Eb6 G6 F6 C6 Ab5 F5 |")
# violins over the chorus: long notes while the singer moves, runs while the singer breathes
OBBLIGATO_1 = ("A5:2.5 r:.25 E5:.25 G5:.5 B5 | D6:2.5 C6:.5 B5 G5 | B5:2 D6:2 | C6:2 A5:.25 B5 C6 D6 E6 F#6 A6:.5 |"
               " E6:2.5 D6:.5 C6 A5 | D6:2 B5:.5 D#6 G6:1 | E6:2.5 D6:.5 B5 G5 | D6:2 E5:.25 G5 A5 Bb5 C6 D6 E6 G6 |")
OBBLIGATO_2 = ("E6:2.5 r:.25 C6:.25 B5:.5 G5 | D6:2 B5:1 D6 | E6:2 D6:1 B5 | C6:2 F#6:1 E6:.5 D6 | E6:2 D6:1 C6:.5 Ab5 |"
               " B5:2 C#6:.5 Bb5 G5 E5 | F5:.25 A5 C6 D6 E6:1 D6 G6 | E6:2.5 r:1.5 |")
