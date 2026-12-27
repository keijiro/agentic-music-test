"""Line starts are indices into the guide melody, counting from zero."""
from ..midi import PPQ

lines = [
    (0, 'あと五分だけ　雨よやまないで'),
    (14, '君の左肩が　まだここにある'),
    (31, '鞄の底を探すふり'),
    (42, '折りたたみの傘を'),
    (52, '見えないように　奥のほうへと押し込んだ'),
    (71, '「入ってく？」と君が笑う'),
    (82, 'たったそれだけなのに'),
    (91, 'なんでもない顔が　うまくできないよ'),
    (108, 'ビニール越しの街がにじんで'),
    (121, '近いほうの手を　どこに置こうか'),
    (137, '雨の音にまぎれて　そっと「ねえ」'),
    (151, 'あと五分だけ　雨よやまないで'),
    (165, '君の左肩が　まだここにある'),
    (182, '遠回りしよう　笑ってごまかして'),
    (199, '次の青も　ふたりで見送ろう'),
    (218, '「ねえ、ほんとはさ」と君が言いかけたとき'),
    (234, '鞄の中で　傘がことりと鳴って'),
    (249, 'ふたり笑ったんだ'),
    (256, 'あと五分だけ　雨がやんだって'),
    (270, 'あと五分だけ　傘を閉じたまま'),
    (286, '君の左手まで　あと数センチ'),
    (303, '「もう少しだけ　歩いていかない？」'),
    (320, '次の青で　君と手をつないだ'),
]


def export(score, name):
    notes = sorted((start,end) for (ch,p),seq in score.notes.items() if ch==0
                   for start,end,v in seq)
    def timestamp(tick):
        cs=round(score.seconds(tick/PPQ)*100)
        return f'[{cs//6000:02}:{cs//100%60:02}.{cs%100:02}]'
    result=['[ti:あと五分だけ]','[ar:Codex]']
    for (i,text),j in zip(lines,[k for k,_ in lines[1:]]+[len(notes)]):
        result.append(timestamp(notes[i][0])+text)
        if j==len(notes) or notes[j][0]-notes[j-1][1]>5*PPQ:
            result.append(timestamp(notes[j-1][1]))
    for suffix in ('','-offvocal'):
        with open(name+suffix+'.lrc','w',encoding='utf-8') as f:
            print(*result,sep='\n',file=f)
