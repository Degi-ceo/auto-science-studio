# captions for the demo: 2-4 words of the narration, the key word in amber, popping in on the word
CAPS = [
 (3.32, 6.10, "FOUR {CAMERAS}"), (6.17, 7.20, "NOT {ONE} OF THEM"), (7.26, 8.90, "CAUGHT THE {MOMENT}"),
 (13.95, 16.70, "FOUR NEWSREEL {CREWS}"), (16.76, 18.70, "CAMERAS AT THE {SKY}"),
 (19.48, 20.62, "THE {LONGEST} MACHINE"), (20.68, 22.20, "EVER {FLOWN}"), (22.34, 23.40, "THE {HINDENBURG}"),
 (25.10, 26.10, "NOSE TO {TAIL}"), (26.22, 27.50, "{INSIDE}"), (32.38, 33.90, "A SKIN OF {COTTON}"),
 (34.10, 35.85, "TWO {DECKS}"), (40.86, 43.00, "COULD {NEVER} GET IN"),
 (44.40, 45.78, "WAS {HYDROGEN}"), (45.83, 47.60, "{NEVER} MEANT TO BE"), (48.16, 49.58, "DESIGNED FOR {HELIUM}"),
 (49.62, 50.70, "DOESN'T {BURN}"), (52.48, 53.98, "WOULDN'T {SELL} IT"), (54.36, 56.40, "REBUILT FOR {HYDROGEN}"),
 (57.32, 58.30, "DIDN'T {MATTER}"), (64.22, 65.90, "WITHOUT A SINGLE {INCIDENT}"),
 (66.10, 67.40, "SO {SMOOTHLY}"), (67.98, 70.10, "STAND A {PENCIL}"), (70.30, 71.28, "IT WOULDN'T {FALL}"),
]
def ts(s):
    h = int(s // 3600); m = int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,54,&H00DDECF4,&H00DDECF4,&H001F252A,&H881F252A,0,0,0,0,100,100,3,0,1,3.5,2,2,40,40,44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
AMBER = r"{\c&H3DB3F2&}"; PAPER = r"{\c&HDDECF4&}"
out = [head]
for a, b, txt in CAPS:
    t = txt.replace("{", "\x01").replace("}", "\x02").replace("\x01", AMBER).replace("\x02", PAPER)
    out.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fscx78\\fscy78\\t(0,110,\\fscx104\\fscy104)\\t(110,190,\\fscx100\\fscy100)\\fad(40,90)}}{t}\n")
open("/tmp/claude-0/s/275706764271/scratchpad/pdemo/caps.ass", "w").write("".join(out))
print(len(CAPS))
