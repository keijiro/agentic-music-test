# Experiments in Agentic Music Composition

[English](README.md)

同じ音源を用意して、2 つのコーディングエージェントに同じお題で作曲を頼んだら、どんな曲ができるでしょうか。Codex と Claude Code に、それぞれ音楽制作環境を構築してメドレーを 1 曲作り、続いてその環境で J-POP の曲を作ってもらいました。

どちらも短いモチーフを繰り返し使って、メドレーに一体感を持たせました。さらに、どちらの J-POP も、雨に降られたふたりの歌になりました。モチーフについても天気についても、プロンプトでは何も指定していません。

<a href="https://www.youtube.com/watch?v=AhO_cDY7QFY"><img src="images/one-prompt-two-models.png" width="500" alt="「Cryptogram」のフィナーレを演奏中のピアノロール"></a>

**[▶ YouTube で見る](https://www.youtube.com/watch?v=AhO_cDY7QFY)** · 「夜行環状線」と「Cryptogram」 · 10:15

曲名をクリックすると、フル尺の MP3（192 kbps）が開きます。歌もの 2 曲はどちらも歌のガイド入りです。

| お題 | Codex · GPT 6.3 Astra | Claude Code · Opus 5.6 |
| --- | --- | --- |
| 複数のジャンルをまたぐデモ曲 | [▶ 夜行環状線（Night Loop）](audio/night-loop.mp3?raw=true) · 2:46 · [楽譜](codex_music/night_loop.py)<br><audio controls preload="none" src="audio/night-loop.mp3"></audio> | [▶ Cryptogram](audio/cryptogram.mp3?raw=true) · 6:47 · [楽譜](claude_music/songs/cryptogram/)<br><audio controls preload="none" src="audio/cryptogram.mp3"></audio> |
| J-POP の歌もの | [▶ あと五分だけ（Five More Minutes）](audio/five-more-minutes.mp3?raw=true) · 2:46 · [楽譜](codex_music/five_minutes/)<br><audio controls preload="none" src="audio/five-more-minutes.mp3"></audio> | [▶ 通り雨ステップ（Passing Shower Step）](audio/passing-shower-step.mp3?raw=true) · 3:53 · [楽譜](claude_music/songs/passing_shower/)<br><audio controls preload="none" src="audio/passing-shower-step.mp3"></audio> |

楽譜にあたるのは Python のプログラムです。AI サービスのアカウントがなくても、手元の環境で全 4 曲を音声に書き出せます。コードのボイシングやドラムパターンを変えて、何度でも演奏し直せます。両者のプログラムは Python 環境と SoundFont「GeneralUser GS」を共有し、演奏には FluidSynth を使います。

## 曲を書き出す

Homebrew を導入済みの macOS では、リポジトリのルートで次のコマンドを実行してください。

```sh
brew install uv fluid-synth ffmpeg
./render.sh night-loop
```

`dist/night-loop.mp3` を開くと、最初の曲を聴けます。引数なしで `./render.sh` を実行すると全曲を書き出します。曲の ID を指定して、1 曲ずつ、あるいは数曲まとめて書き出すこともできます。

```sh
./render.sh night-loop cryptogram
./render.sh five-more-minutes passing-shower-step
```

初回実行時に `uv.lock` に従って Python の依存パッケージをインストールします。全曲の書き出しには約 7 GB の空き容量が必要です。再実行すると、指定した曲の出力ファイルを上書きします。

- `dist/` にステレオ WAV（48 kHz、24 ビット）、MP3（320 kbps）、MIDI ができます。歌もの 2 曲には伴奏のみの WAV と MP3（`-offvocal`）もあります。「あと五分だけ」には伴奏のみの MIDI と、再生に合わせて歌詞を表示できる LRC ファイルもあります。
- `build/` には Claude がパート別に書き出した音声（ステム）のキャッシュ、セクションごとのミックス、ピアノロール、分析グラフが入ります。`marks.json` は映像と音声の同期に使うので残しておいてください。このディレクトリは全曲を書き出せば再生成できます。
- 日本語の歌詞、発音用のかな、原題も楽譜に含まれています。歌のガイドには、2 曲でそれぞれ異なる合成方法を使っています。

## 作曲の過程

以下のプロンプトは、両セッションのログに残っている日本語の原文です。最初のプロンプトでは、相手に応じて「Codex」の部分を「Opus 5.6」に替えました。メドレーが完成したところで、両者に同じ 2 つ目のプロンプトを送りました。

作曲の過程は、エージェントの進捗報告、ツールの実行記録、編集履歴、完成した楽譜をもとにまとめました。ファイルのパスは統合後のリポジトリに合わせています。

### プロンプト 1 · 複数のジャンルをまたぐデモ曲

> あなた (Codex) が音楽を制作する環境というのを実験的に構築してみたいと思います。
>
> 以下の要素を利用することを前提にしてください。
>
> - GeneralUser GS
> - FluidSynth
>
> これらを用いて、１曲、あなたの作曲能力をうまく表現できるようなデモ曲（複数のジャンルのセクションをまたぐようなメドレーのような曲が良いでしょう）を .wav/.mp3 で出力してみてください。

#### Codex · 夜行環状線（Night Loop）

Codex はまず、使える楽器とドラムキットを確認し、小さな [MIDI 書き出し用ライブラリ](codex_music/midi.py)を作りました。音の長さ、アクセント、休符、音の切り方などを文字列で指定できます。発音のタイミングと強弱には、乱数のシードを固定して、毎回同じ微妙な揺らぎを加えます。[楽譜](codex_music/night_loop.py)の冒頭は `A4 D5:2 E5 F5:2`。八分音符を 1 単位として、この 4 音で 6/8 拍子の 1 小節になります。

作曲は少しずつ進みました。まず冒頭とボサノヴァをつなげて書き出し、短く切り出した音声を試聴。シェイカーの音量を下げ、ファンクとスウィングを書き足して、そのつなぎ目を確認しました。112 BPM の 2 拍と 168 BPM の 3 拍はちょうど同じ長さです。スウィングで 168 BPM に上げておけば、次はテンポを変えずに、跳ねるライドシンバルからブレイクビーツへ移れます。

| 開始時刻とセクション | 聴きどころ |
| --- | --- |
| 0:00 · Platform | ピアノが「ラ・レ・ミ・ファ」を奏で、ハープと弦が加わる。 |
| 0:18 · Sea breeze | ボサノヴァのリズムに乗って、フルートからヴィブラフォンへ旋律を受け渡す。 |
| 0:50 · Turnstiles | ベースとクラビネットに、サックスとブラスが応える。 |
| 1:24 · Blue hour | ウォーキングベースの上でミュートトランペットとピアノが奏でる。 |
| 1:47 · Tunnel lights | ドラムンベースに乗せた矩形波の主旋律に、付点八分音符のエコーがかかる。 |
| 2:21 · First light | 6/8 拍子のピアノが戻る。冒頭の「ファ」が「ファ♯」に変わり、ニ長調で着地する。 |

全 88 小節を通して試聴した後、Codex はシンセの主旋律を少し前に出し、最後の弦が自然に消えるよう MIDI のエクスプレッションを調整しました。FluidSynth で全パートを一度にステレオに書き出し、[FFmpeg でのマスタリング](render.sh)でハイパスフィルター、コンプレッション、オーバーサンプリングによるピーク制御、ディザをかけています。最後に音量を確認し、WAV と MP3 の両方を最後までデコードできることを確かめました。

#### Claude Code · Cryptogram

Claude は自分の名前を主題にしました。アルファベットを 7 文字ずつ並べ、各文字を同じ列の一番上にある音名に読み替えます。

```text
A B C D E F G
H I J K L M N
O P Q R S T U
V W X Y Z

C L A U D E
C E A G D E
```

[ピアノ独奏の序章](claude_music/songs/cryptogram/prologue.py)では、名前を 1 音ずつ綴り、次に下降するベースの上で同じ 6 音を繰り返し、そこから [8 小節の主題](claude_music/songs/cryptogram/theme.py)を作り上げます。Claude は楽章ごとにモジュールを分け、176 BPM を基準に各楽章のテンポを決めました。

| 開始時刻とセクション | 主題の展開 |
| --- | --- |
| 0:50 · Valse | 管弦楽のワルツ。音の上がり下がりを逆にしたモチーフが、長 3 度ずつ転調していく。 |
| 1:43 · Fugato | 短調にしたモチーフが 3 声で順に現れ、終盤では前の声部が弾き終わる前に次の声部が入る。 |
| 2:13 · Swing | フーガの八分音符が、そのままウォーキングベースの四分音符になる。 |
| 3:11 · City Lights | 日本のフュージョンやシティポップ風に主題を展開する。 |
| 3:52 · Arcade | 8 ビット音源風のサウンドから、主題を倍の長さに引き伸ばしたドラムンベースへ。 |
| 4:36 · Eleven | CLAUD の 5 文字と CLAUDE の 6 文字を足して、11/8 拍子のリフを刻む。 |
| 4:58 · Finale | これまでの楽器が再登場。名前の 6 音が、それぞれ長三和音の第 3 音になる。 |
| 6:03 · Epilogue | オルゴールがもう一度名前を綴り、最後の「ミ」だけ 2 拍待ってから鳴らす。 |

Claude は、このセッションでは音声を直接聴けないと報告しています。そこで[分析ツール](claude_music/listen.py)を作り、ピアノロールを画像で確認し、長く続く不協和を検出し、帯域ごとの音量や、主旋律が他のパートに埋もれていないかを調べました。

まず序章を書き出し、次にワルツとフーガも合わせて確認しました。例えば、もともと Em7 だけだった小節を前半は Em7、後半は Am7 に分け、それに合わせてピアノの左手を書き直しています。仕上げの段階では、終章を 9 小節から 8 小節に縮め、オルゴールの音量を上げました。

さらに[楽器ごとの音の立ち上がりを測定](claude_music/audition.py)し、発音の遅い弦は早めに鳴らしています。[レンダラー](claude_music/render.py)はパートごとにエフェクトをかけずに音声を書き出します。NumPy と SciPy で[ミックス](claude_music/mix.py)を調整する際には、演奏に変更のないパートの音声を再利用できます。MIDI は DAW での確認用に複数のポートに分けてあります。エフェクトや楽章間のつなぎ、最終的な音量バランスは WAV または MP3 で聴いてください。

### プロンプト 2 · 近年の J-POP

> 次に、2010 年代以降の比較的新しい日本のポピュラーミュージックのトレンドに合わせた楽曲を作ってみてください。歌の入ったボーカル曲を意識しつつ、サビから始まる構成で、サビにはJ-POPの定番のコード進行を用いつつ、全体的に洒落た感じの複雑なコード進行を用いてください。アレンジとしてはピアノやストリングスを重視しつつ、跳ねた感じの軽快なドラム、そしてサビでは４つ打ちでノレる感じを出す、というような方向性でお願いします。

#### Codex · あと五分だけ（Five More Minutes）

Codex が選んだのはト長調、134 BPM。サビの王道進行（IV–V–iii–vi）を **Cmaj9 – D6 – Bm7 – Em9** としました。歌の主人公は、もう少しだけ相合傘でいたくて、自分の折りたたみ傘を鞄の奥に隠します。冒頭の「あと五分だけ　雨よやまないで」は、雨がやんだ後、同じ旋律で「あと五分だけ　傘を閉じたまま」に変わります。

[song.py](codex_music/five_minutes/song.py) では、小節ごとに旋律と発音用のかなを対にして書いています。Codex は各小節の長さが十六分音符 16 個分になることと、歌メロの各音符に歌詞が対応することをチェックしました。歌のガイドは矩形波にフルートを重ねた音で、長く伸ばす音にはピッチベンドやエコー、ハモリを加えています。

冒頭から A メロまでを試聴し、歌メロと高い弦が重なるところでは弦を抑え、歌の合間に弦が膨らむよう調整しました。A メロではサビよりも十六分音符の裏を遅らせ、跳ねを強めています。**1:55** の落ちサビではピアノとガイドだけを残し、**2:02** のラストサビで半音上の変イ長調へ転調します。伴奏版は楽譜を複製してガイドのパートを取り除き、元の歌メロの発音時刻を使って[両バージョンの同期歌詞](codex_music/five_minutes/lyrics.py)を作りました。

#### Claude Code · 通り雨ステップ（Passing Shower Step）

Claude が選んだのは変ロ長調、118 BPM。[旋律とコード譜](claude_music/songs/passing_shower/material.py)をいったんハ長調で書き、[編曲](claude_music/songs/passing_shower/track.py)の段階でブロックごとに移調しました。冒頭のサビは、16 小節あるサビの最初の 4 小節から最後の 4 小節へ飛ぶことで、8 小節に凝縮しています。歌とピアノを中心に、手拍子が 2 拍目と 4 拍目を刻み、3 小節目から柔らかな弦、5 小節目からキックが入ります。

Claude は記譜の仕組みを拡張し、歌メロの 1 音に日本語の 1 モーラ（拍）が対応するかをチェックできるようにしました。十六分音符のスウィングにも対応させ、さらに[仮歌用の音声合成プログラム](claude_music/voice.py)を作りました。まず FluidSynth で、楽譜どおりの音程、グライド、ビブラートをつけた鋸歯状波を鳴らします。その音に歌詞に合わせて母音の共鳴を与え、子音のノイズや、発音のために一瞬音を止める区間を加えます。

A メロでは歌の合間にピアノが応えます。**1:22** からのサビでは、弦の対旋律の下で 2 種類のキックを重ね、裏拍のハイハットとオクターブで動くベースを組み合わせています。ダンスキットのキックに足りない低域は、アコースティックキットのキックで補いました。**3:00** からの大サビでは短 3 度上の変ニ長調に転調し、主旋律の上下にハモリが加わります。

Claude はブロックごとにミックスを確認し、MP3 への変換でピークが上がる分の余裕を持たせました。最後に「Cryptogram」も再度書き出し、歌声やリズムの処理を追加しても、前の曲の音声が変わっていないことを確かめました。

## 楽譜を編集するときに

```sh
# 音声を書き出さずに楽譜をチェックし、ピアノロールを描く
uv run --locked python -m claude_music.build cryptogram --check

# 1 楽章だけ書き出し直す。他の楽章のミックスが揃っていれば全曲を再マスタリングする
uv run --locked python -m claude_music.build cryptogram --only swing

# 歌メロのみ、歌メロとコード、サビのみの 3 種類の MIDI を dist/guides/ に書き出す
uv run --locked python -m codex_music.five_minutes.guides
```

その後、どちらのセッションでも Suno に編曲を任せる実験を行いました。Codex は全パート入りの MIDI と、歌メロとコードだけに絞った MIDI を試しました。Claude は MP3 をカバーの元音源として渡し、歌詞を別途指定しました。Suno での生成は、ここで紹介したローカルの実行手順には含まれません。

## おまけのビジュアライゼーション

[ビジュアライザー](viz/)は、書き出した WAV に合わせて MIDI の音符をアニメーションで表示し、結果を `out/` に保存します。macOS のシステムフォントと OpenGL 4.1 を使います。先に対象の曲を書き出しておいてください。`viz.story` は 2 曲のメドレーを 1 本の動画にまとめます。

```sh
uv run --locked python -m viz.render night-loop
uv run --locked python -m viz.render passing-shower-step --still 9
uv run --locked python -m viz.render cryptogram --range 225 240 --style simple
uv run --locked python -m viz.story
```

## 再現性と音源について

統合後の動作確認には macOS、Python 3.15.3、FluidSynth 2.6.4、FFmpeg 9.1 を使用しました。この環境では、伴奏版を含む全 6 ミックスの WAV と MP3、および書き出した MIDI が、元のプロジェクトのファイルとバイト単位で一致しました。シンセサイザーやエンコーダーのバージョンによっては、出力される音声に違いが生じることがあります。

同梱の SoundFont [GeneralUser GS](https://www.schristiancollins.com/generaluser) は S. Christian Collins 氏の作品で、[専用のライセンス](soundfonts/LICENSE.txt)が適用されます。バンク内部のバージョン表記は 2.0.3 BETA です。`soundfonts/GeneralUser-GS.sf2` のチェックサムは以下のとおりです。

```text
SHA-256  9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe
```
