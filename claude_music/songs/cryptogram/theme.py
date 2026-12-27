"""The material every section is made from."""
import re

MOTIF = "C5 E5 A5 G5 D5 E5"                       # C  L  A  U  D  E

# The full eight-bar theme in C. Bars 3 and 5 are the motif a third lower and a third higher; bar 7 is its
# own tail, so the melody ends where the motif begins.
THEME = ("C5:.5 E5:.5 A5:1.5 G5:.5 D5:1 | E5:3 C5:.5 D5:.5 | A4:.5 C5:.5 F5:1.5 E5:.5 B4:1 | C5:2 B4:1 D5:.5 G5:.5 |"
         " E5:.5 G5:.5 C6:1.5 B5:.5 F#5:1 | G5:3 C5:.5 E5:.5 | A5:1.5 G5:.5 D5:1 E5:1 | C5:4 |")


def stretch(text, k):
    """Augmentation or diminution: multiply every length by k (bar lines are dropped)."""
    return re.sub(r":([\d.]+)", lambda m: f":{float(m[1]) * k:g}", text.replace("|", " "))
