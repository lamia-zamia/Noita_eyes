"""Solve Lymm/Torben's 1-swap practice cipher with our gak_attack.decode,
validating our model implementation against their independent generator."""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gak_attack import decode

M = 83
CT_ALPHABET = ''.join(chr(33 + i) for i in range(M))
B = np.array([((i + 26) * 3) % M for i in range(M)], dtype=np.int64)

PT1 = ("THESAMESEQUENCEOFSYMBOLSMAYREPRESENTDIFFERENTNUMBERSINDIFFERENT"
       "NUMERALSYSTEMSFOREXAMPLEELEVENREPRESENTSTHENUMBERELEVENINTHEDECIMAL"
       "ORBASETENNUMERALSYSTEMTODAYTHEMOSTCOMMONSYSTEMGLOBALLYTHENUMBERTHREE"
       "INTHEBINARYORBASETWONUMERALSYSTEMUSEDINMODERNCOMPUTERSANDTHENUMBERTWO"
       "INTHEUNARYNUMERALSYSTEMUSEDINTALLYINGSCORES")

def load_messages(path):
    text = open(path, encoding="utf-8").read()
    msgs = []
    for block in re.split(r"^\d+:\s*$", text, flags=re.M):
        body = block.strip()
        if body:
            msgs.append([CT_ALPHABET.index(ch) for ch in body if ch in CT_ALPHABET])
    return msgs

msgs = load_messages(r"d:\Noita_eyes\corpus\files\1522526192400470056_1_swap_ct.txt")
print(f"messages: {len(msgs)}, lengths {[len(m) for m in msgs]}, PT1 len {len(PT1)}")

streams = decode(B, [np.array(m) for m in msgs])
r1 = streams[0][:len(PT1)]

# Consistency: same plaintext letter -> same slot r, distinct letters -> distinct r
letter_to_r = {}
ok = True
for ch, r in zip(PT1, r1):
    if ch in letter_to_r and letter_to_r[ch] != r:
        ok = False
        print(f"CONFLICT: {ch} -> {letter_to_r[ch]} vs {r}")
        break
    letter_to_r.setdefault(ch, r)
print(f"letter->slot consistency on msg1: {ok}; distinct slots {len(set(letter_to_r.values()))} "
      f"for {len(letter_to_r)} letters")
if ok and len(set(letter_to_r.values())) == len(letter_to_r):
    print("KEY RECOVERED (letter -> top-swap slot r):")
    print(dict(sorted(letter_to_r.items())))
    # decode the remaining messages with the recovered key
    r_to_letter = {r: ch for ch, r in letter_to_r.items()}
    for k, s in enumerate(streams[1:], start=2):
        txt = ''.join(r_to_letter.get(r, '?') for r in s)
        print(f"message {k}: {txt[:120]}{'...' if len(txt) > 120 else ''}")
