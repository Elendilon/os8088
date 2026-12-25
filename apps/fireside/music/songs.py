"""songs - the scores (arrange.py is what reads them). A tune is written once, in the key it is easiest to
proof-read in; `key(n)` moves what follows n semitones. Rows: 2 to a quarter, or 4 where the tune has 16ths."""
from arrange import Arr

MAJ = (0, 2, 4, 5, 7, 9, 11)


def major(tonic):
    return [(tonic + x) % 12 for x in MAJ]


F_, G_, C_, D_, A_, BB, E_ = major(5), major(7), major(0), major(2), major(9), major(10), major(4)


# ------------------------------------------------------------------ 1. Deck the Halls
def deck():
    a = Arr("deck", "Deck the Halls", [13, 12], 8, sharp=False, note="""
        The Welsh air Nos Galan (18th century). F major, then G; 131 to the quarter.
        Lute over tuba and harp; a flute, with the harp in broken chords; the whole band a tone up.""")
    A = "o5 c4. <b-8 a4 g4 | f4 g4 a4 f4 | g8 a8 b-8 g8 a4. g8 | f4 e4 f2 |"
    B = "o4 g4. a8 b-4 g4 | a4. b-8 >c4 <g4 | a8 b8 >c4 d8 e8 f4 | e4 d4 c2 |"
    Z = "o5 c4. <b-8 a4 g4 | f4 g4 a4 f4 | >d8 d8 d8 d8 c4. <b-8 | a4 g4 f2 |"
    H = "F | F | C7 . F . | F/C C7 F . | " * 2 + "C7 | F . C . | F . Bb . | G7 . C . | F | F | Bb . F . | F/C C7 F ."
    a.key(0, F_)
    a.harm(0, "Bb . F . | F/C C7 F . | F . . . | C7 . . .")
    a.lead(0, "o5 d8 d8 d8 d8 c4. <b-8 | a4 g4 f2 | r1 | r2 g8 a8 b-8 b8", "celes", 13, tr=12)
    a.bass(0, 2, "1 . . .", 2, "pizz", 11)
    a.bass(2, 4, "1 5 8 5", 2, "pizz", 11)
    a.comp(2, 4, "- X - X", 2, "harp", 9)
    a.drums(2, 4, "J12 j8 j10 j8", 1)

    def verse(b, lead, vol, z=Z):
        a.harm(b, H)
        a.lead(b, A + A + B + z, lead, vol, tune="deck")
        return b + 16
    v = 4
    e = verse(v, "lute", 14)
    a.bass(v, e, "1 . 5 .", 2, "tuba", 13)
    a.comp(v, e, "- X - X", 2, "harp", 9)
    a.drums(v, e, "J12 j8 j10 j8", 1)
    a.harm(e, "F . Dm . | Gm . C7 .")
    a.line("lead", e, "o5 f8 e8 d8 c8 <a8 >c8 d8 f8 | g8 f8 d8 <b-8 >c4 r4 |", "celes", 13)
    a.bass(e, e + 2, "1 . 5 .", 2, "pizz", 11)
    a.comp(e, e + 2, "- X - X", 2, "harp", 9)
    a.drums(e, e + 2, "J12 j8 j10 j8", 1)
    v = e + 2
    e = verse(v, "flute", 13)
    a.bass(v, e, "1 5 8 5", 2, "pizz", 11)
    a.comp(v, e, "a c b c", 1, "harp", 10)
    a.key(2, F_)
    v = e
    e = verse(v, "clar", 15)
    a.bass(v, e, "1 5 8 w", 2, "tuba", 13)
    a.under(v, e, "celes", 10, 2)
    a.drums(v, e, "J12 j8 j10 j8 J12 j8 j10 j10", 1)
    a.harm(e, "Bb . F . | F/C C7 F . | F")
    a.lead(e, "o5 d8 d8 d8 d8 c4. <b-8 | a4 g4 f2 | >f1", "bell", 14, tr=12, ring=60)
    a.bass(e, e + 2, "1 . 5 .", 2, "tuba", 13)
    a.under(e, e + 2, "celes", 10, 2)
    a.drums(e, e + 2, "J12 j8 j10 j8", 1)
    a.bass(e + 2, e + 3, "1 . . .", 2, "pizz", 13)
    a.comp(e + 2, e + 3, "X . . .", 2, "celes", 11, ring=80)
    a.drums(e + 2, e + 3, "J13 . . .", 2)
    a.at = e + 4
    return a


# ------------------------------------------------------------------ 2. O Tannenbaum
def tannen():
    a = Arr("tannen", "O Tannenbaum", [9, 8], 12, 4, sharp=False, note="""
        German folk tune (Melchior Franck's time; as sung to Anschuetz, 1824). F major, then G; 96.
        A clarinet by itself over a harp; the music box, with strings; clarinet and strings, a tone up.""")
    T = ("c8 | f8. f16 f4 g4 | a8. a16 a4. a8 | g8 a8 b-4 e4 | g4 f4 r8 >c8 | c8 <a8 >d4. c8 | c8 <b-8 b-4. b-8 |"
         "b-8 g8 >c4. <b-8 | b-8 a8 a4 r8 c8 | f8. f16 f4 g4 | a8. a16 a4. a8 | g8 a8 b-4 e4 | g4 f4")
    H = "F . C7 | F | Gm . C7 | C7 F . | F Bb . | C7 | C7 | F | F . C7 | F | Gm . C7 | C7 F ."
    a.key(0, F_)
    a.harm(0, "F | Dm | Gm | C7")
    a.lead(0, "o5 r4 a4 >c4 | <r4 a4 >d4 | r4 <b-4 >d4 | c2 r4", "mbox", 12, tr=0)
    a.bass(0, 4, "1 b c d c b", 2, "harp", 12, lo=41)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, "o4 " + T + " r4", lead, vol, tr=tr, pick=2, tune="tannen")
        return b + 12
    v = 4
    e = verse(v, "clar", 14)
    a.bass(v, e, "1 b c d c b", 2, "harp", 11, lo=41)
    v = e
    e = verse(v, "mbox", 15, 12)
    a.bass(v, e, "1 . b . c .", 2, "harp", 12, lo=41)
    a.comp(v, e, "X . .", 4, "strg", 9, 3, 53, 72, slur=True)
    a.harm(e, "F . Dm | Em7 . D7")
    a.lead(e, "o5 a4 >c4 d4 | e4 d4", "mbox", 14)
    a.bass(e, e + 2, "1 . b . c .", 2, "harp", 12, lo=41)
    a.comp(e, e + 2, "X . .", 4, "strg", 9, 3, 53, 72, slur=True)
    a.key(2, F_)
    v = e + 2
    e = verse(v, "clar", 15, 0)
    a.bass(v, e, "1 5 5", 4, "pizz", 12)
    a.under(v, e, "strg", 10, 2, pick=2)
    a.harm(e, "F . C7 | F | Gm . C7 | C7 F . | F")
    a.lead(e, "o4 c8 | f8. f16 f4 g4 | a8. a16 a4. a8 | g8 a8 b-4 e4 | g4 f4 r8 >c8 | f2.", "mbox", 14, pick=2, tr=12, ring=90)
    a.bass(e, e + 4, "1 b c d c b", 2, "harp", 11, lo=41)
    a.bass(e + 4, e + 5, "1 . . . . .", 2, "harp", 13, lo=41, ring=100)
    a.comp(e, e + 4, "- X x", 4, "strg", 8, 3, 55, 74)
    a.comp(e + 4, e + 5, "X . .", 4, "strg", 9, 3, 55, 74)
    a.at = e + 6
    return a


# ------------------------------------------------------------------ 3. Up on the Housetop
def housetop():
    a = Arr("housetop", "Up on the Housetop", [14, 11], 8, sharp=False, note="""
        Benjamin Hanby, 1864. C major, then D; 131, with a swing. Santa is on the roof: hooves
        on the shingles before the tune, three knocks for its `click, click, click`, and
        at the end somebody goes down the chimney.""")
    V = ("o5 g4 g8 a8 g4 e4 | c4 e4 g2 | a4 a4 g4 e4 | d4 g4 g2 | g4 g8 a8 g4 e8 d8 | c4 e4 g2 | a4 a8 a8 g8 g8 e4 | d4 g4 c2 |")
    R = ("o5 f4 f4 a2 | g4 g8 g8 e2 | d4 f4 f2 | e4 g8 g8 c4 e4 | g4 g8 a8 g4 e4 | f4 g4 a2 | g4 g8 a8 g8 g8 e4 | d4 g4 c2 |")
    H = "C | C | F . C . | G7 | C | C | F . C . | G7 . C . | F | C | Dm . G7 . | C | C . C7/E . | F C/E F#o7 . | C/G | G7 . C ."
    a.key(0, C_)
    a.harm(0, "C | C | C | G7")
    a.drums(0, 2, "w15 W13 . w12 W15 . w14 W12", 1)
    a.drums(2, 4, "J12 i7 j9 I6", 1)
    a.bass(2, 4, "1 . 5 .", 2, "tuba", 13)
    a.lead(2, "o5 r2 g8 e8 c8 <g8 | b8 >d8 f8 a8 g4 r4", "clar", 13)
    a.comp(2, 4, "- X - X", 2, "lute", 9)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, V + R, lead, vol, tr=tr, tune="housetop")
        return b + 16

    def hooves(v, e):
        a.drums(v, e, "J12 i7 j9 I6", 1)
        a.drums(v + 13, v + 14, "w12 . w12 . w12 . J12 .", 1)
    v = 4
    e = verse(v, "clar", 14)
    a.bass(v, e, "1 . 5 .", 2, "tuba", 13)
    a.comp(v, e, "- X - X", 2, "lute", 9)
    hooves(v, e)
    v = e
    e = verse(v, "mbox", 15, 0)
    a.bass(v, e, "1 5 8 5", 2, "pizz", 12)
    # a clarinet answers in the tune's long notes
    a.line("chord", v, "o4 r1 | r2 r8 e8 g8 e8 | f2 e2 | f8 g8 f8 d8 <b2 | >r1 | r2 r8 g8 e8 c8 | c2 c2 | <b4 >f4 e2 |"
           "o4 a8 g8 a8 >c8 c4 <a4 | r2 g8 a8 g8 e8 | f2 r8 d8 f8 g8 | g2 e4 g4 | e2 g2 | a4 g4 a2 | e1 | f2 e2 |", "clar", 10)
    a.drums(v, e, "- i7 - I6", 1)
    a.drums(v + 13, v + 14, "w12 . w12 . w12 . . .", 1)
    a.harm(e, "C . Am . | Em7 . A7 .")
    a.lead(e, "o5 c8 e8 g8 >c8 <a4 r4 | g8 b8 >d8 <b8 >c+4 r4", "mbox", 14)
    a.bass(e, e + 2, "1 . 5 .", 2, "tuba", 13)
    a.comp(e, e + 2, "- X - X", 2, "lute", 9)
    a.drums(e, e + 2, "J12 i7 j9 I6", 1)
    a.key(2, C_)
    v = e + 2
    e = verse(v, "lute", 15, 0)
    a.bass(v, e, "1 . 5 w", 2, "tuba", 14)
    a.under(v, e, "clar", 9, 2)
    hooves(v, e)
    a.harm(e, "C/G | G7 . C . | C | C")
    a.lead(e, "o5 g4 g8 a8 g8 g8 e4 | d4 g4 c4 r4 | r2 >c8 <b8 b-8 a8 | a-8 g8 e8 c8 <g4 >c4", "clar", 14)
    a.bass(e, e + 2, "1 . 5 .", 2, "tuba", 13)
    a.comp(e, e + 2, "- X - X", 2, "lute", 9)
    a.bass(e + 3, e + 4, "- - 5 1", 2, "tuba", 15)
    a.drums(e, e + 2, "J12 i7 j9 I6", 1)
    a.drumline(e + 2, "w12 . W12 .", 1)
    a.drumline(e + 3, ". . . . . . J15 .", 1)
    a.at = e + 4
    return a


# ------------------------------------------------------------------ 4. The First Noel
def noel():
    a = Arr("noel", "The First Noel", [15], 6, sharp=True, note="""
        English traditional (Sandys, 1833). D major; 109. A flute over a harp; then the
        horn and the strings, and for the refrain bells above them.""")
    V = "d4. e8 f+8 g8 | a2 b8 >c+8 | d4 c+4 <b4 | a2 b8 >c+8 | d4 c+4 <b4 | a4 b4 >c+4 | d4 <a4 g4 | "
    T = "f+8 e8 | " + V + "f+2 f+8 e8 | " + V + "f+2 f+8 e8 | "
    R = "d4. e8 f+8 g8 | a2 >d8 c+8 | <b2 b4 | a2. | >d4 c+4 <b4 | a4 b4 >c+4 | d4 <a4 g4 | f+2"
    h = "D . D/F# | D . A7 | Bm A/C# G | D . A7 | G | D/F# G A7 | D . A7 | D | "
    H = h + h + "D . D/F# | D . Bm | G . Em | D . D7 | G A Em | D/F# G A7 | D . A7 | D"
    a.key(0, D_)
    a.harm(0, "D . G | D . A7 | G . Em | A7")
    a.lead(0, "o5 f+4 a4 b4 | a4 f+4 e4 | d4 b4 g4 | e2 r4", "celes", 13, tr=0)
    a.bass(0, 4, "1 b c d c b", 1, "harp", 12, lo=38)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, "o4 " + T, lead, vol, tr=tr, pick=2, tune="noel")
        a.lead(b + 16, "o4 " + R + " r4", lead, vol, tr=tr)
        return b + 24
    v = 4
    e = verse(v, "flute", 14, 12)
    a.bass(v, e, "1 b c d c b", 1, "harp", 11, lo=38)
    a.comp(v + 16, e, "X . .", 2, "strg", 8, 2, 57, 74, slur=True)
    a.harm(e, "G . A7 | D . A7")
    a.lead(e, "o5 b4 >d4 c+4 | d2", "celes", 13)
    a.bass(e, e + 2, "1 b c d c b", 1, "harp", 12, lo=38)
    v = e + 2
    e = verse(v, "horn", 15, 0)
    a.bass(v, e, "1 . 5", 2, "tuba", 14)
    a.comp(v, v + 16, "X x x", 2, "celes", 9, 3, 50, 74, gap=3)
    a.lead(v + 16, "o4 " + R + " r4", "bell", 15, tr=12)
    a.bass(v + 16, e, "1 . . . 5 .", 1, "tuba", 14)
    a.comp(v + 16, e, "X . .", 2, "horn", 10, 3, 54, 74, slur=True)
    a.harm(e, "G | D/F# G A7 | D . A7 | D | D")
    a.lead(e, "o5 d4 c+4 <b4 | a4 b4 >c+4 | d4 <a4 g4 | f+2. | >d2.", "flute", 14, tr=12)
    a.bass(e, e + 3, "1 b c d c b", 1, "harp", 11, lo=38)
    a.comp(e, e + 3, "X . .", 2, "strg", 8, 2, 57, 74, slur=True)
    a.bass(e + 3, e + 5, "1 . .", 2, "harp", 13, lo=38, ring=80)
    a.comp(e + 3, e + 5, "X . .", 2, "strg", 9, 3, 57, 74, slur=True)
    a.at = e + 6
    return a


# ------------------------------------------------------------------ 5. Jingle Bells
def jingle():
    a = Arr("jingle", "Jingle Bells", [13, 11], 8, sharp=True, note="""
        James Lord Pierpont, 1857 (The One Horse Open Sleigh). G major, then A; 137.
        The verse on the lute as it was on the banjo; the chorus on bells; the
        verse again for the clarinet, and the chorus a tone up for everybody.""")
    V = ("o4 d4 b4 a4 g4 | d2. d8 d8 | d4 b4 a4 g4 | e2. r4 | e4 >c4 <b4 a4 | f+2. r4 | >d4 d4 c4 <a4 | b2. r4 |"
         "o4 d4 b4 a4 g4 | d2. d4 | d4 b4 a4 g4 | e2. e4 | e4 >c4 <b4 a4 | >d4 d4 d4 d4 | e4 d4 c4 <a4 | g2 >d2 |")
    c1 = "o4 b4 b4 b2 | b4 b4 b2 | b4 >d4 <g4. a8 | b2. r4 | >c4 c4 c4. c8 | c4 <b4 b4 b8 b8 | "
    R = c1 + "b4 a4 a4 b4 | a2 >d2 |" + c1 + ">d4 d4 c4 <a4 | g2. r4 |"
    HV = "G | G | G | C | Am | D7 | D7 | G | G | G | G | C | Am | G/D . D . | D7 | G . D7 ."
    HR = "G | G | G | G . G7 . | C | G | A7 | D7 | G | G | G | G . G7 . | C | G | D7 | G"
    a.key(0, G_)
    a.harm(0, "G | G | G | D7")
    a.drums(0, 2, "S14 j9 s11 j9", 1)
    a.drums(2, 4, "J14 j9 j11 j9", 1)
    a.bass(1, 4, "1 . 5 .", 2, "tuba", 13)
    a.comp(2, 4, "- X - X", 2, "harp", 9)

    def verse(b, lead, vol, tr=0):
        a.harm(b, HV)
        a.lead(b, V, lead, vol, tr=tr, tune="jingleV")
        return b + 16

    def chorus(b, lead, vol, tr=0):
        a.harm(b, HR)
        a.lead(b, R, lead, vol, tr=tr, tune="jingleR")
        return b + 16
    v = 4
    e = verse(v, "lute", 15, 0)
    a.bass(v, e, "1 . 5 .", 2, "tuba", 13)
    a.comp(v, e, "- X - X", 2, "harp", 9, lo=50)
    a.drums(v, e, "J11 . j9 .", 1)
    v = e
    e = chorus(v, "bell", 15, 12)
    a.bass(v, e, "1 5 8 5", 2, "tuba", 13)
    a.comp(v, e, "- X - X", 2, "lute", 9)
    a.drums(v, e, "J14 j9 j11 j9", 1)
    v = e
    a.harm(v, HV)
    # half a verse
    a.lead(v, V.split("|o4")[0] + "|", "clar", 14, tune="jingleV")
    a.bass(v, v + 8, "1 . 5 w", 2, "pizz", 12)
    a.comp(v, v + 8, "- c b c", 1, "harp", 10, lo=50)
    a.drums(v, v + 8, "J11 . j9 .", 1)
    a.harm(v + 7, "G . E7 .")
    a.key(2, G_)
    v = v + 8
    e = chorus(v, "clar", 15, 0)
    a.bass(v, e, "1 5 8 w", 2, "tuba", 14)
    a.under(v, e, "bell", 10, 2, top=12)
    a.drums(v, e, "J14 j9 j11 j9", 1)
    a.harm(e, "C | G | D7 | G | G")
    a.lead(e, "o5 c4 c4 c4. c8 | c4 <b4 b4 b8 b8 | >d4 d4 c4 <a4 | g4 >d4 g2 | r1", "bell", 15, tr=0, ring=50)
    a.under(e, e + 3, "lute", 10, 2)
    a.bass(e, e + 3, "1 . 5 .", 2, "tuba", 14)
    a.bass(e + 3, e + 4, "1 5 1 .", 2, "tuba", 15)
    a.drums(e, e + 3, "J14 j9 j11 j9", 1)
    a.drums(e + 3, e + 5, "J14 . J14 . S15 j12 s11 j10 s9 j8 s7 . . . . .", 1)
    a.at = e + 5
    return a


# ------------------------------------------------------------------ 6. What Child Is This
def child():
    a = Arr("child", "What Child Is This", [9], 12, 4, sharp=False, note="""
        Greensleeves, English, 16th century (W. C. Dix's words, 1865). A minor; a dotted quarter is 61.
        A lute alone; a flute with strings under it and the lute in broken chords; the last refrain
        for the clarinet. The verse has the plain sixth and the refrain the raised one, as the hymnals print it.""")
    V = "g4 a8 b8. >c16 <b8 | a4 f+8 d8. e16 f+8 | g4 e8 e8. d+16 e8 | f+4 d+8 <b4 >e8 | g4 a8 b8. >c16 <b8 | a4 f+8 d8. e16 f+8 | g8. f+16 e8 d+8. c+16 d+8 | e4. e4 r8 |"
    V0 = V.replace("f+4 d+8 <b4 >e8", "f+4. <b4 >e8")
    R = "o5 d4. d8. c+16 <b8 | a4 f+8 d8. e16 f+8 | g4 e8 e8. d+16 e8 | f+4 d+8 <b4. | >>d4. d8. c+16 <b8 | a4 f+8 d8. e16 f+8 | g8. f+16 e8 d+8. c+16 d+8 | e4. e4 r8 |"
    HV = "Em G | D | Em C | B7 | Em G | D | Em B7 | Em"
    HR = "G | D | Em C | B7 | G | D | Em B7 | Em"
    MIN = [4, 6, 7, 9, 11, 0, 2]
    a.key(5, MIN)
    a.harm(0, "Em C | Am6 B7")
    a.bass(0, 2, "1 b c d c b", 2, "harp", 13, lo=40)

    def verse(b, lead, vol, tr=0):
        a.harm(b, HV)
        a.lead(b, "o4 e8 | " + V0, lead, vol, pick=2, tr=tr, tune="childV")
        return b + 8

    def refrain(b, lead, vol, tr=0):
        a.harm(b, HR)
        a.lead(b, R, lead, vol, tr=tr, tune="childR")
        return b + 8
    e = verse(2, "lute", 15)
    e = refrain(e, "lute", 15)
    a.bass(2, e, "1 b c d c b", 2, "harp", 12, lo=40)
    v = e
    e = verse(v, "flute", 14, 12)
    e = refrain(e, "flute", 14, 12)
    a.bass(v, e, "1 b c d c b", 2, "harp", 12, lo=40)
    a.comp(v, e, "X . . . . .", 2, "strg", 10, 3, 55, 72, slur=True)
    v = e
    e = refrain(v, "clar", 15)
    a.bass(v, e, "1 . . b . .", 2, "pizz", 13, lo=33)
    a.comp(v, e, "a c d c b c", 2, "lute", 10, 3, 52, 72)
    a.harm(e, "Em C | B7 . . . Em . | Em")
    a.lead(e, "o4 g8. f+16 e8 e8. d+16 e8 | f+4 d+8 <b4. | >e2.", "clar", 13)
    a.bass(e, e + 2, "1 . . b . .", 2, "pizz", 13, lo=33)
    a.comp(e, e + 2, "a c d c b c", 2, "lute", 10, 3, 52, 72)
    a.bass(e + 2, e + 3, "1 b c d e .", 2, "harp", 12, lo=40)
    a.at = e + 4
    a.harm(e + 1, "B7 | Em | Em")
    return a


# ------------------------------------------------------------------ 7. Jolly Old Saint Nicholas
def jolly():
    a = Arr("jolly", "Jolly Old Saint Nicholas", [15, 11], 8, sharp=True, note="""
        American, 19th century (words after Emily Huntington Miller, 1865; the tune is given to J. R. Murray or to B. Hanby). G major, then A; 126, swung.
        Plucked strings, as if someone might hear; the clarinet with a music box running round
        it; plucked strings, bells and tuba. It is a secret, so it stops short.""")
    S = "o4 b4 b4 b4 b4 | a4 a4 a2 | g4 g4 g4 g4 | b1 | e4 e4 e4 e4 | d4 d4 g2 | "
    T = S + "f+4 g4 a4 b4 | a1 |" + S + "a4 g4 a4 b4 | g2. r4 |"
    H = "G | D7 | Em | Bm | C | G | D7 . . G | D7 | G | D7 | Em | Bm | C | G | D7 | G"
    a.key(0, G_)
    a.harm(0, "G . D7 . | G . D7 .")
    a.bass(0, 2, "1 5 8 5", 2, "pizz", 13)
    a.lead(0, "o5 r8 b8 r8 b8 r8 a8 r4 | r8 b8 r8 b8 a8 f+8 d8 r8", "lute", 13)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, T, lead, vol, tr=tr, tune="jolly")
        return b + 16
    v = 2
    e = verse(v, "lute", 15)
    a.bass(v, e, "1 5 8 5", 2, "pizz", 13)
    a.comp(v, e, "- x - x", 2, "harp", 10, lo=50)
    a.drums(v, e, "- b11 - b13", 2)
    for b, x in ((3, "o5 >d8 c+8 d8 r8 r2 |"), (7, "o5 r2 e8 d8 c8 <a8 |"), (11, "o5 >d8 c+8 d8 r8 r2 |")):
        a.line("chord", v + b, x, "mbox", 12, tr=0)
    v = e
    e = verse(v, "clar", 14)
    a.bass(v, e, "1 . 5 .", 2, "tuba", 14)
    a.comp(v, e, "a c b c d c b c", 1, "mbox", 12, 3, 72, 91, gap=-28)
    a.drums(v, e, "- b11 - b13", 2)
    a.harm(e, "G . E7 .")
    a.lead(e, "o5 r4 g8 f+8 e4 r4", "lute", 14)
    a.bass(e, e + 1, "1 5 1 w", 2, "tuba", 14)
    a.key(2, G_)
    v = e + 1
    e = verse(v, "lute", 15, 0)
    a.bass(v, e, "1 5 8 w", 2, "tuba", 14)
    a.under(v, e, "lute", 11, 2)
    a.drums(v, e, "- b12 b9 b14", 2)
    for b, x in ((3, "o5 [f+b]8 r8 [f+b]8 r8 r2 |"), (7, "o5 [f+a]8 r8 [f+a]8 r8 r2 |"), (11, "o5 [f+b]8 r8 [f+b]8 r8 r2 |")):
        a.line("chord", v + b, x, "bell", 12, tr=0)
    a.harm(e, "D7 | G | G . D7 . | G")
    a.lead(e, "o4 a4 g4 a4 b4 | g2 r2 | r8 >b8 r8 b8 r8 a8 r8 f+8 | g4 r2.", "lute", 14)
    a.bass(e, e + 1, "1 5 8 5", 2, "pizz", 13)
    a.bass(e + 1, e + 3, "1 5 8 5", 2, "pizz", 11)
    a.bass(e + 3, e + 4, "8 . 1 .", 1, "pizz", 14)
    a.at = e + 4
    return a


# ------------------------------------------------------------------ 8. God Rest Ye Merry, Gentlemen
def godrest():
    a = Arr("godrest", "God Rest Ye Merry, Gentlemen", [11], 8, sharp=True, note="""
        English traditional (the London tune, 18th century). E minor; 149. A low clarinet over a walking
        bass; the horn with the organ in parts and a drum; and once more in haste for the lute and bells.""")
    L = "e4 b4 b4 a4 | g4 f+4 e4 d4 | e4 f+4 g4 a4 | "
    T = ("o4 e4 | " + L + "b2. e4 | " + L + "b2. b4 | >c4 <a4 b4 >c4 | d4 e4 <b4 a4 | g4 e4 f+4 g4 | a2 g4 a4 |"
         "b2 >c4 <b4 | b4 a4 g4 f+4 | e2 g8 f+8 e4 | a2 g4 a4 | b4 >c4 d4 e4 | <b4 a4 g4 f+4 | e2.")
    h = "Em | Em Bm C G | C B7 Em Am | B7 | "
    H = h + h + "Am D G C | G C G B7 | Em A7 D G | D . Em D | G . C G | G D Em B7 | Em . . A7 | D . Em D7 | G C G C | G D Em B7 | Em"
    MIN = [4, 6, 7, 9, 11, 0, 2]
    a.key(0, MIN)
    a.harm(0, "Em | Em . B7 Em")
    a.line("bass", 0, "o2 e4 g4 f+4 d+4 | e4 b4 g4 <b4 |", "pizz", 13)
    a.comp(0, 2, "- x - x", 2, "harp", 9)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, T + " r4", lead, vol, tr=tr, pick=2, tune="godrest")
        return b + 19
    v = 2
    e = verse(v, "clar", 14)
    # the bass walks, a written line
    W = "o2 e4 d4 c+4 <b4 | >e4 d4 c4 <b4 | >c4 <b4 >e4 <a4 | b4 >c+4 d+4 <b4 |"
    a.line("bass", v, W + W + "o2 a4 f+4 g4 e4 | <b4 >c4 g4 d+4 | e4 c+4 d4 <b4 | >d4 f+4 e4 d4 | <g4 b4 >c4 g4 | d4 f+4 e4 <b4 |"
           "o2 e4 d4 c4 <a4 | >d4 c4 <b4 >d4 | <g4 a4 b4 >c4 | d4 f+4 e4 <b4 | >e2 <b2 |", "pizz", 13)
    a.comp(v, e, "- x - x", 2, "harp", 10, lo=50)
    a.harm(e, "Em")
    v = e
    e = verse(v, "horn", 15)
    a.parts(v, e, "organq", 12)
    a.bass(v, e, "1", 2, "tuba", 14, lo=35)
    a.drums(v, e, "k14 - k10 k11", 2)
    a.harm(e, "Em . B7 .")
    a.line("bass", e, "o2 e4 g4 f+4 <b4 |", "pizz", 13)
    a.lead(e, "o5 r2 b8 a8 g8 f+8", "lute", 14)
    a.key(0, MIN)
    v = e + 1
    e = verse(v, "lute", 15, 12)
    a.line("bass", v, W + W + "o2 a4 f+4 g4 e4 | <b4 >c4 g4 d+4 | e4 c+4 d4 <b4 | >d4 f+4 e4 d4 | <g4 b4 >c4 g4 | d4 f+4 e4 <b4 |"
           "o2 e4 d4 c4 <a4 | >d4 c4 <b4 >d4 | <g4 a4 b4 >c4 | d4 f+4 e4 <b4 | >e2 <b2 |", "pizz", 13)
    a.comp(v, e, "- c b c - c b d", 1, "celes", 10, 3, 57, 76)
    a.drums(v, e, "k14 - k10 k11", 2)
    a.harm(e - 1, "Em . . . | G C G C | G D Em B7 | Em | Em")
    a.lead(e, "o5 b4 >c4 d4 e4 | <b4 a4 g4 f+4 | e1 | e1", "horn", 14, tr=-12)
    a.line("bass", e, "o2 g4 a4 b4 >c4 | <b4 f+4 e4 <b4 | >e1 | <e1 |", "tuba", 15)
    a.comp(e, e + 2, "X", 2, "organq", 12, 3, 48, 70, slur=True)
    a.comp(e + 2, e + 4, "X . . .", 2, "organq", 12, 3, 48, 70, slur=True)
    a.drums(e, e + 2, "k14 - k10 k11", 2)
    a.lead(e + 2, "o4 e1 | r1", "horn", 14)
    a.at = e + 4
    return a


# ------------------------------------------------------------------ 9. Joy to the World
def joy():
    a = Arr("joy", "Joy to the World", [10], 8, 4, sharp=True, note="""
        Lowell Mason, 1839 (Antioch, after Handel). D major, then E; 82. Horn and organ with the drum;
        a music box that plays the tune while the lute runs in 16ths; everybody, higher.""")
    T = ("o5 c4 <b8. a16 | g4. f8 | e4 d4 | c4. g8 | a4. a8 | b4. b8 | >c2 | r4. c8 | c8 <b8 a8 g8 | g8. f16 e8 >c8 | c8 <b8 a8 g8 |"
         "g8. f16 e8 e8 | e8 e8 e8 e16 f16 | g4. f16 e16 | d8 d8 d8 d16 e16 | f4. e16 d16 | c8 >c4 <a8 | g8. f16 e8 f8 | e4 d4 | c2 |")
    H = ("C . G . | C . . Dm | C/G . G7 . | C | F | G7 | C | C . . . | C . F C | C | C . F C | C | C | C | G7 | G7 | C . . F | C . . F | C/G . G7 . | C")
    a.key(2, C_)
    a.harm(0, "C . G C | F . C . | C/G . G7 . | C . G7 .")
    a.lead(0, "o5 c8 c8 <b8 >c8 | <a8 >c8 <g4 | e8 g8 f8 d8 | c4 r4", "horn", 14)
    a.comp(0, 4, "X X X X", 2, "organq", 12, 3, 50, 74)
    a.bass(0, 4, "1", 2, "tuba", 15)
    a.drums(0, 4, "D14 - A12 -", 2)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, T, lead, vol, tr=tr, tune="joy")
        return b + 20
    v = 4
    e = verse(v, "horn", 15)
    a.bass(v, e, "1 . 5 .", 2, "tuba", 15)
    a.parts(v, e, "organq", 12, step=2)
    # Handel's answer: the lower parts sing it back
    a.line("chord", v + 7, "o4 [c e g]4. r8 |", "organq", 12)
    a.line("chord", v + 13, "o4 r8 [c e]8 [c e]8 [<g >c]8 | [<b >d]4 [<b >d]4 | r8 [<g b]8 [g b]8 [g b]16 [a >c]16 |", "organq", 14)
    a.drums(v, e, "D14 - - -  - - A11 -  D12 - A11 -  D14 - - -", 2)
    a.drums(v + 14, v + 16, "A13 - - -", 2)
    v = e
    e = verse(v, "mbox", 15, 12)
    a.bass(v, e, "1 b c b d b c b", 1, "harp", 14, lo=41)
    a.comp(v, e, "- X - X", 2, "lute", 10, 3, 60, 76)
    a.key(4, C_)
    v = e
    e = verse(v, "horn", 15)
    a.bass(v, e, "1 5 8 5", 2, "tuba", 15)
    a.under(v, e, "bell", 10, 2, top=12)
    a.drums(v, e, "E14 - - -  - - B11 -  E12 - B11 -  E14 - - -", 2)
    a.harm(e, "C . . F | C . . F | C/G . G7 . | C | C")
    a.lead(e, "o4 c8 >c4 <a8 | g8. f16 e8 f8 | e4 d4 | c2 | r2", "horn", 15)
    a.bass(e, e + 3, "1 5 8 5", 2, "tuba", 15)
    a.parts(e, e + 3, "organq", 12, step=2)
    a.bass(e + 3, e + 5, "1 . . . . . . .", 2, "tuba", 15)
    a.comp(e + 3, e + 4, "X . . .", 2, "organq", 12, 3, 50, 74, slur=True)
    a.drums(e, e + 4, "E14 - B12 -  E13 - B12 -  B12 - B13 -  E15 - - -", 2)
    a.at = e + 5
    return a


# ------------------------------------------------------------------ 10. Carol of the Bells
def bells():
    a = Arr("bells", "Carol of the Bells", [9], 6, sharp=False, note="""
        Mykola Leontovych's Shchedryk, 1916, on a Ukrainian New Year chant. G minor; 182.
        One small figure that never stops: a celesta by itself, a bass that walks down
        under it, a second bell above; the horn calls over it; it all comes again, and goes away up the hill.""")
    O = "b-4 a8 b-8 g4 | "
    M_ = "g4 g8 g8 f8 e-8 | d4 d8 d8 c8 <b-8 | >c4 c8 c8 d8 c8 | <g4 g8 g8 g4 | "
    N = "d8 e8 f+8 g8 a8 b-8 | >c8 d8 c4 <b-4 | "
    HB = "Gm | Gm/F | Eb | D7 | "
    a.key(0, [7, 9, 10, 0, 2, 3, 5])
    a.pats = (1, 2, 4)
    a.lead(0, "o4 " + O * 12, "celes", 14, tr=12, tune="bellsO")
    a.harm(0, "Gm | Gm | Gm | Gm | Gm | F | Eb | Dsus | Gm | F | Eb | Dsus")
    a.bass(4, 12, "1 . .", 2, "pizz", 12)
    a.comp(8, 12, "X . .", 2, "strg", 8, 2, 55, 72, slur=True)
    a.lead(12, "o5 d4 c8 d8 <b-4 | " * 8, "celes", 14, tr=12, tune="bellsU")
    a.harm(12, "Gm | Gm/F | Cm/Eb | Gm/D | " * 2)
    a.bass(12, 20, "1 . .", 2, "pizz", 13)
    a.line("chord", 12, "o4 " + O * 8, "mbox", 10, tr=12)

    def call(b, lead, vol, tr):
        a.harm(b, "Gm | Gm/D | Cm | Gm | " * 2)
        a.lead(b, "o5 " + M_ + "o5 " + M_, lead, vol, tr=tr, tune="bellsM")
        a.line("chord", b, "o4 " + O * 8, "celes", 11, tr=12)
        a.bass(b, b + 8, "1 . 5", 2, "tuba", 15)

    def run(b, lead, vol, tr):
        a.harm(b, "D | D7 | D | D7 | ")
        a.lead(b, "o4 " + N + "o4 " + N, lead, vol, tr=tr, tune="bellsN")
        a.bass(b, b + 4, "1 . .", 2, "tuba", 15)
    call(20, "horn", 15, 0)
    a.drums(20, 28, "G13 - - D11 - -", 1)
    run(28, "horn", 15, 0)
    a.comp(28, 32, "X . .", 2, "horn", 9, 2, 50, 66, slur=True)
    a.drums(28, 32, "D12 - - D12 - -", 1)
    a.lead(32, "o4 " + O * 8, "bell", 14, tr=12, tune="bellsO")
    a.harm(32, "Gm/F | Cm/Eb | Gm/D | Cm | Gm | Gm/F | Eb | D7")
    a.bass(32, 40, "1 . .", 2, "pizz", 13)
    a.comp(32, 40, "- X X", 2, "lute", 10, 3, 55, 74)
    # again: the figure in the tenor, a clarinet's long line over it
    a.harm(40, HB * 2)
    a.lead(40, "o5 g2 f4 | d2. | e-2 g4 | f+2. | g2 a4 | >d2. | e-2 c4 | <a2.", "clar", 13, tr=0)
    a.line("chord", 40, "o4 " + O * 8, "mbox", 13, tr=0)
    a.bass(40, 48, "1 . 5", 2, "pizz", 13)
    call(48, "bell", 15, 12)
    a.drums(48, 56, "G14 - - D12 - G12", 1)
    run(56, "bell", 15, 12)
    a.under(56, 60, "horn", 12, 1, near=12)
    a.drums(56, 60, "D13 - - D13 - D11", 1)
    a.lead(60, "o4 " + O * 14 + "o5 d4 c8 d8 <g4 | >g2.", "celes", 14, tr=12)
    a.harm(60, "Gm/F | Cm/Eb | Gm/D | Cm | Gm | F | Eb | Dsus | Gm | F | Eb | D | Gm | Gm | Gm | Gm | Gm")
    a.bass(60, 72, "1 . .", 2, "pizz", 12)
    a.comp(60, 64, "- X X", 2, "lute", 9, 3, 55, 74)
    a.comp(64, 72, "X . .", 2, "strg", 8, 2, 55, 72, slur=True)
    for i, v in enumerate((12, 10, 8, 7, 6)):       # it goes away
        for e in a.t["lead"]:
            if (72 + i) * 6 <= e[0] < (73 + i) * 6:
                e[5] = v
    a.bass(75, 76, "1 . .", 2, "pizz", 9)
    a.at = 77
    a.pats = (1,)
    return a


# ------------------------------------------------------------------ 11. Away in a Manger
def manger():
    a = Arr("manger", "Away in a Manger", [10, 9], 12, 4, sharp=False, note="""
        James R. Murray, 1887 (Mueller). F major; 86, a cradle's pace and no drums. A music box and
        nothing else; a flute, with the box beside it; the music box again, running down.""")
    T = ("o5 c4 | c4. <b-8 a4 | a4. g8 f4 | f4 e4 d4 | c2 c4 | c4. d8 c4 | c4 g4 e4 | d4 c4 f4 | a2 >c4 |"
         "c4. <b-8 a4 | a4. g8 f4 | f4 e4 d4 | c2 c4 | b-4. a8 g4 | a4 g4 f4 | g4 d4 e4 | f2")
    H = "F . . C7 F . | F | Bb | F | C7 | C7 | Bb F . | F | F . . C7 F . | F | Bb | F | C7 | F | Gm Bb C7 | F"
    a.key(0, F_)
    a.harm(0, "F | C7")
    a.bass(0, 2, "1 b c d c b", 2, "harp", 12, lo=41)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, T + " r4", lead, vol, tr=tr, pick=4, tune="manger")
        return b + 16
    v = 2
    e = verse(v, "mbox", 15, 12)
    a.bass(v, e, "1 b c d c b", 2, "harp", 11, lo=41)
    a.harm(e, "F | C7")
    a.bass(e, e + 2, "1 b c d c b", 2, "harp", 12, lo=41)
    a.lead(e, "o5 a4. >c8 <a4 | g4 e4", "mbox", 13, tr=12)
    v = e + 2
    e = verse(v, "flute", 14, 12)
    a.harm(e - 1, "F . C7")
    a.bass(v, e, "1 . b . c .", 2, "harp", 13, lo=41)
    a.comp(v, e, "X . .", 4, "strg", 10, 3, 53, 74, slur=True)
    a.lead(e - 1, "o5 f2 b-4", "flute", 13, tr=12)
    a.harm(e, "C7 | F | Gm . C7 | F | F")
    a.lead(e, "o5 b-4. a8 g4 | a4 g4 f4 | g4 d4 e4 | f2. | >f2.", "mbox", 13, tr=12)
    a.bass(e, e + 3, "1 b c d c b", 2, "harp", 11, lo=41)
    a.bass(e + 3, e + 4, "1 b c d e .", 2, "harp", 11, lo=41)
    a.at = e + 5
    return a


# ------------------------------------------------------------------ 12. Good King Wenceslas
def wences():
    a = Arr("wences", "Good King Wenceslas", [13], 8, sharp=True, note="""
        Tempus adest floridum, Piae Cantiones, 1582 (J. M. Neale's words, 1853). G major; 126.
        Footsteps in snow. The tune as written, for the band; then the talk between them: the page is
        the flute, up high, and the king the horn, down low; and home together a tone up.""")
    A = "g4 g4 g4 a4 | g4 g4 d2 | "
    B = "e4 d4 e4 f+4 | g2 g2 | "
    C = ">d4 c4 <b4 a4 | b4 a4 g2 | "
    D = "d4 d4 e4 f+4 | g4 g4 a2 | "
    E = ">d4 c4 <b4 a4 | g2 >c2 | <g1 |"
    H1 = "G . . D | G C G/D D | C G Am D7 | G | "
    H = H1 + H1 + "G Am G D | G D Em . | C G Am D7 | G | G . C D | Em . D . | G Am G D7 | Em . C . | G"
    a.key(0, G_)
    a.harm(0, "G | G . D .")
    a.bass(0, 2, "1 5 1 5", 2, "pizz", 13)
    a.drums(0, 2, "b13 - b11 -", 2)
    v = 2
    a.harm(v, H)
    a.lead(v, "o4 " + A + B + A + B + C + B + D + E, "clar", 14, tune="wences")
    e = v + 17
    a.bass(v, e, "1 5 1 5", 2, "pizz", 13)
    a.comp(v, e, "- x - x", 2, "lute", 10, lo=50)
    a.drums(v, e, "b13 - b11 -", 2)
    v = e
    a.harm(v, H)
    e = v + 17
    a.lead(v, "o4 " + A + B, "horn", 15)
    a.lead(v + 4, "o5 " + A + B, "flute", 14)
    a.lead(v + 8, "o4 " + C + B, "horn", 15)
    a.lead(v + 12, "o5 " + D + E, "flute", 14)
    a.tunes.append((v * 8, e * 8, 0, "wences"))
    a.bass(v, e, "1 5 8 5", 2, "pizz", 13)
    a.comp(v, e, "- c b c", 1, "harp", 11, 3, 50, 72)
    a.drums(v, e, "b13 b9 b11 b9", 2)
    a.key(2, G_)
    v = e
    a.harm(v, H)
    e = v + 17
    a.lead(v, "o4 " + A + B + A + B + C + B + D + E, "horn", 15, tune="wences")
    a.bass(v, e, "1", 2, "tuba", 15)
    a.under(v, e, "celes", 11, 2, top=12)
    a.drums(v, e, "b15 b11 b13 b11", 2)
    a.harm(e, "G | G")
    a.lead(e, "o4 g4 >g4 <g4 r4 | r1", "celes", 14, tr=12)
    a.bass(e, e + 1, "1 5 1 -", 2, "pizz", 13)
    a.drums(e, e + 1, "b13 b11 b13 -", 2)
    a.at = e + 1
    return a


# ------------------------------------------------------------------ 13. Hark! The Herald Angels Sing
def hark():
    a = Arr("hark", "Hark! The Herald Angels Sing", [14], 8, sharp=False, note="""
        Felix Mendelssohn, 1840 (from the Festgesang; W. H. Cummings, 1855). F major, then G; 117.
        A small organ in four parts; then brass over it, a bell on the tune and the drums.""")
    A = "o4 c4 f4 f4. e8 | f4 a4 a4 g4 | "
    T = (A + "o5 c4 c4 c4. <b-8 | a4 g4 a2 | " + A + "o5 c4 <g4 g4. e8 | e4 d4 c2 | " + "o5 c4 c4 c4 <f4 | b-4 a4 a4 g4 | " * 2 +
         "o5 d4 d4 d4 c4 | <b-4 a4 b-2 | g4 a8 b-8 >c4. <f8 | f4 g4 a2 | >d4. d8 d4 c4 | <b-4 a4 b-2 | g4 a8 b-8 >c4. <f8 | f4 g4 f2 |")
    h = "F . . . . . . C7 | F . F C | "
    H = (h + "F . . . . . . C7 | F C7 F . | " + h + "F/A G7 C . | C/G G7 C . | " + "F | C7 F . C | " * 2 +
         "Bb . . D7 | Gm D7 Gm . | C7 . F . | F/C C7 F . | " * 2)
    a.key(0, F_)
    a.harm(0, "C7 . F . | F/C C7 F .")
    a.lead(0, "o4 g4 a8 b-8 >c4. <f8 | f4 g4 f2", "celes", 14, tr=12)
    a.bass(0, 2, "1", 2, "pizz", 12)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, T, lead, vol, tr=tr, tune="hark")
        return b + 20
    v = 2
    e = verse(v, "organ", 13)
    a.bass(v, e, "1", 2, "tuba", 13, lo=36)
    a.parts(v, e, "organq", 12)
    a.harm(e, "F/C . C7 . | F . D7 .")
    a.lead(e, "o5 c8 d8 c8 <b-8 a4 g4 | a4 >c4 c4 r4", "bell", 14)
    a.bass(e, e + 2, "1 5", 2, "tuba", 14)
    a.drums(e, e + 2, "C11 - C12 - F12 - D13 -", 2)
    a.key(2, F_)
    v = e + 2
    e = verse(v, "horn", 15)
    a.bass(v, e, "1 5 8 5", 2, "tuba", 15)
    a.under(v, v + 8, "bell", 10, 2, top=12)
    a.comp(v + 8, v + 12, "- X X X", 2, "bell", 11, 2, 74, 91, gap=-30)
    a.under(v + 12, e, "bell", 10, 2, top=12)
    a.drums(v, e, "G14 - D11 - G12 - D11 D10", 2)
    a.harm(e, "C7 . F . | F/C . C7 . | F | F")
    a.lead(e, "o4 g4 a8 b-8 >c4. <f8 | f2 g2 | f1 | r1", "horn", 15)
    a.bass(e, e + 2, "1 5", 2, "tuba", 15)
    a.bass(e + 2, e + 3, "1 . . .", 2, "tuba", 15)
    a.comp(e, e + 2, "X", 2, "horn", 10, 3, 50, 72, slur=True)
    a.comp(e + 2, e + 3, "X . . .", 2, "horn", 10, 3, 50, 72, slur=True)
    a.drums(e, e + 3, "D13 - G12 - D13 - D14 - G15 - - -", 2)
    a.at = e + 3
    return a


# ------------------------------------------------------------------ 14. O Come, All Ye Faithful
def adeste():
    a = Arr("adeste", "O Come, All Ye Faithful", [15, 14], 8, sharp=True, note="""
        Adeste fideles, John Francis Wade, about 1743. G major, then A; 113. Clarinet and strings;
        `O come, let us adore Him` begins with one voice, then two, then all; then the organ, the horn and bells.""")
    T = ("g4 | g2 d4 g4 | a2 d2 | b4 a4 b4 >c4 | <b2 a4 g4 | g2 f+4 e4 | f+4 g4 a4 b4 | f+2 e4. d8 | d2. r4 | >d2 c4 <b4 | >c2 <b2 | a4 b4 g4 a4 |"
         "f+4. e8 d4 g4 | g4 f+4 g4 a4 | g2 d4 b4 | b4 a4 b4 >c4 | <b2 a4 b4 | >c4 <b4 a4 g4 | f+2 g4 >c4 | <b2 a4. g8 | g2.")
    H = ("G | D | G D G C | G/D . D Em | Em . D A7 | D G/D D G/D | D/A . . . A7 . . D | D | G . D/A G/B | Am . G . | D7 G Em Am |"
         "D . . G | G D G D | G . . G | G D G Am | G/D . D G | Am G D/F# Em | D . G/B C | G/D . . . D7 . . G | G")
    a.key(0, G_)
    a.harm(0, "G . D7 . | G . D7 .")
    a.bass(0, 2, "1 b c b", 2, "harp", 13, lo=38)
    a.lead(0, "o5 d4 g4 f+4 a4 | g2.", "celes", 13, tr=0)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, "o4 " + T + " r4", lead, vol, tr=tr, pick=2, tune="adeste")
        return b + 20
    v = 2
    e = verse(v, "clar", 14)
    a.bass(v, v + 12, "1 b c b", 2, "harp", 12, lo=38)
    a.parts(v, v + 12, "strg", 10, 2)
    a.bass(v + 12, e, "1", 2, "pizz", 13, lo=36)
    a.line("bass", v + 11, "o2 d4 f+4 d4 r4 | r1 | r1 |", "pizz", 12)
    a.t["chord"] = [x for x in a.t["chord"] if x[0] < (v + 12) * 8 - 2]
    a.under(v + 14, v + 16, "strg", 10, 1, pick=2)
    a.parts(v + 16, e, "strg", 10)
    a.harm(e, "G . C . | D . E7 .")
    a.lead(e, "o5 b4 >d4 c4 <e4 | f+4 a4 g+4", "bell", 14)
    a.bass(e, e + 2, "1 5", 2, "pizz", 13)
    a.drums(e, e + 2, "- - G11 - D12 - E13 -", 2)
    a.key(2, G_)
    v = e + 2
    e = verse(v, "horn", 15)
    a.bass(v, e, "1", 2, "tuba", 15, lo=33)
    a.parts(v, e, "organq", 12)
    a.drums(v, e, "A13 - - - E12 - - -", 2)
    a.harm(v + 12, H.split("|G D G D")[0] and "G D G D | G . . G | G D G Am | G/D . D G | Am G D/F# Em | D . G/B C | G/D . . . D7 . . G | G")
    a.under(v + 12, e, "bell", 11, 2, pick=2, top=12)
    a.harm(e, "C . G . | G/D . . . D7 . . G | G | G")
    a.lead(e - 1, "o4 g2 g4 >c4 |", "horn", 15)
    a.harm(e - 1, "G . . C |")
    a.lead(e, "o4 b1 | b2 a4. g8 | g1 | r1", "horn", 15)
    a.harm(e, "G/D | G/D . . . D7 . . G | G | G")
    a.bass(e - 1, e + 2, "1", 2, "tuba", 15)
    a.parts(e - 1, e + 2, "organq", 12)
    a.bass(e + 2, e + 3, "1 . . .", 2, "tuba", 15)
    a.comp(e + 2, e + 3, "X . . .", 2, "organq", 12, 3, 50, 74, slur=True)
    a.drums(e - 1, e + 3, "A13 - - - E13 - E13 - E13 - E14 - A15 - - -", 2)
    a.at = e + 3
    return a


# ------------------------------------------------------------------ 15. Silent Night
def silent():
    a = Arr("silent", "Silent Night", [12, 11], 12, 4, sharp=False, note="""
        Franz Xaver Gruber, 1818. C major; a dotted quarter is 47, and no drums. A music box and a harp;
        a flute, with the strings under it; the clarinet and a second voice below, as it was first sung with a guitar.""")
    T = ("g8. a16 g8 e4. | g8. a16 g8 e4. | >d4 d8 <b4. | >c4 c8 <g4. | a4 a8 >c8. <b16 a8 | g8. a16 g8 e4. | a4 a8 >c8. <b16 a8 | g8. a16 g8 e4. |"
         ">d4 d8 f8. d16 <b8 | >c4. e4. | c8 <g8 e8 g8. f16 d8 | c2. |")
    H = "C | C | G7 | C | F | C | F | C | G7 | C | C G7 | C"
    a.key(0, C_)
    a.harm(0, "C | G7")
    a.bass(0, 2, "1 b c d c b", 2, "harp", 12, lo=43)

    def verse(b, lead, vol, tr=0):
        a.harm(b, H)
        a.lead(b, "o4 " + T, lead, vol, tr=tr, tune="silent")
        return b + 12
    e = verse(2, "mbox", 15, 12)
    a.bass(2, e, "1 b c d c b", 2, "harp", 11, lo=43)
    v = e
    e = verse(v, "flute", 14, 12)
    a.bass(v, e, "1 . b . c .", 2, "harp", 13, lo=36)
    a.comp(v, e, "X . . . . .", 2, "strg", 10, 3, 55, 76, slur=True)
    v = e
    e = verse(v, "clar", 14, 0)
    a.bass(v, e, "1 b c d c b", 2, "harp", 12, lo=36)
    a.under(v, e, "strg", 10, 1)
    a.harm(e, "C G7 | C | C")
    a.lead(e, "o5 c8 <g8 e8 g8. f16 d8 | c2. | r2.", "mbox", 13, tr=12)
    a.bass(e, e + 2, "1 b c d c b", 2, "harp", 11, lo=43)
    a.bass(e + 2, e + 3, "1 . . . . .", 2, "harp", 11, lo=36, ring=110)
    a.at = e + 3
    return a


# ------------------------------------------------------------------ 16. We Wish You a Merry Christmas
def wewish():
    a = Arr("wewish", "We Wish You a Merry Christmas", [10], 6, sharp=True, note="""
        English West Country traditional. G major, A, then B flat; 164. The last of the round, at the door:
        lute and pizzicato; clarinet and bells; the whole band, each time a step higher; and good night.""")
    A = "g4 g8 a8 g8 f+8 | e4 e4 e4 | a4 a8 b8 a8 g8 | f+4 d4 d4 | b4 b8 >c8 <b8 a8 | g4 e4 d8 d8 | e4 a4 f+4 | "
    B = "g4 g4 g4 | f+2 f+4 | g4 f+4 e4 | d2 a4 | b4 a4 g4 | >d4 <d4 d8 d8 | e4 a4 f+4 | "
    HA = "G | C | A7 | D | B7/F# | Em | C . D7 | G"
    HB = "G | D | Em . A7 | D | G | G/D D7 . | C . D7 | G"
    a.key(0, G_)
    a.harm(0, "G | C . D7 | G | D7")
    a.lead(0, "o5 b4 a4 g4 | e4 a4 f+4 | g4 b4 d4 | r2", "bell", 13)
    a.bass(0, 4, "1 . .", 2, "pizz", 13)
    a.comp(0, 4, "- X X", 2, "harp", 9)
    a.drums(2, 4, "J12 - j8 j7 j8 j7", 1)

    def va(b, lead, vol, tr=0, end="g2"):
        a.harm(b, HA)
        a.lead(b, "o4 d4 | " + A + end, lead, vol, tr=tr, pick=2, tune="wishA")
        return b + 8

    def vb(b, lead, vol, tr=0, end="g2"):
        a.harm(b, HB)
        a.lead(b, "o4 d4 | " + B + end, lead, vol, tr=tr, pick=2, tune="wishB")
        return b + 8

    def band(v, e, bass, comp, vol=9, dr=1):
        a.bass(v, e, "1 . .", 2, bass, 13)
        a.comp(v, e, "- X X", 2, comp, vol, lo=50)
        a.drums(v, e, "J12 - j8 j7 j8 j7", 1)
    v = 4
    e = vb(va(v, "lute", 15), "lute", 15)
    a.turn(e - 1, "D7", 2)
    band(v, e, "pizz", "harp")
    a.key(2, G_)
    v = e
    e = vb(va(v, "clar", 14), "clar", 14)
    a.turn(e - 1, "D7", 3)
    band(v, e, "tuba", "lute", 10)
    a.turn(e - 1, "D7", 3)
    a.comp(v + 8, e, "a c b d c b", 1, "bell", 11, 3, 72, 91, gap=-28)
    a.key(3, G_)
    v = e
    e = va(v, "bell", 15, 12)
    band(v, e, "tuba", "lute", 10)
    e = vb(e, "horn", 15)
    a.bass(v + 8, e, "1 . 5", 2, "tuba", 15)
    a.parts(v + 8, e, "organq", 12)
    a.drums(v + 8, e, "J11 j6 j8 j7 j8 j7", 1)
    v = e
    e = va(v, "horn", 15)
    a.bass(v, e, "1 . 5", 2, "tuba", 15)
    a.under(v, e, "bell", 11, 2, pick=2, top=12)
    a.drums(v, e, "J14 j8 j10 j9 j10 j9", 1)
    # good night: the last line at half the pace
    a.harm(e, "C | Am | D7 | G | G | G")
    a.lead(e, "o4 e2. | a2. | f+2. | g2. | r2 d4 | g4 r2", "celes", 14, tr=12)
    a.bass(e, e + 4, "1 . .", 2, "pizz", 12)
    a.comp(e, e + 4, "- X X", 2, "harp", 9, lo=50)
    a.bass(e + 5, e + 6, "1 . .", 2, "pizz", 14)
    a.drums(e, e + 4, "J12 - - - j9 -", 1)
    a.drums(e + 5, e + 6, "J14 - - - - -", 1)
    a.at = e + 6
    return a
