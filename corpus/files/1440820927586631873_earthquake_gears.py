# Earthquake gears encryption implementation
import random

def shuffle_alphabet(alphabet):
    temp_alphabet = list(alphabet)
    random.shuffle(temp_alphabet)
    return "".join(temp_alphabet)

# Earthquake sequences (note I'm interpreting open and closed eyes as 1 and 0, otherwise the outer disk does nothing)
eq_seqs = [[1], [1,0], [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0]]

# Parameters
# Plaintext alphabet, can be changed to any number of symbols and any order.
pt_alphabet = "BDMAGICKEFHJLNOPQRSTUVWXYZ" # For example. 
# Ciphertext alphabet, with 83 symbols, using ASCII+33 for display
ct_alphabet = "".join([chr(i+33) for i in range(83)])
# If you want to use a shuffled CT alphabet, which increases security of this mechanism without any difference in things like isomorphs
# ct_alphabet = shuffle_alphabet(ct_alphabet)
# Multipliers on the rotation rates for each gear
rates = [1,1,1]

# Rotate backwards was an idea I was messing with but I don't think it adds much
# Initial states is a list of 3 numbers:
# - PT disk position (so mod PT alphabet size)
# - Earthquake sequence position (so mod 34)
# - CT disk position (so mod CT alphabet size or 83)
def encrypt(msg, rotate_backwards=False, initial_states=[0,0,0]):
    global pt_alphabet, ct_alphabet, eq_seqs, rates
    ct = ""
    pt_state = initial_states[0] % len(pt_alphabet)
    gear_state = initial_states[1] % 34
    ct_state = initial_states[2] % len(ct_alphabet)
    for pt_sym in msg:
        if pt_sym not in pt_alphabet:
            ct += pt_sym
            continue
        pt_index = pt_alphabet.find(pt_sym)
        direction = 1
        rotation_steps = pt_index - pt_state
        if rotation_steps <= 0:
            rotation_steps += len(pt_alphabet)
        if rotate_backwards:
            if rotation_steps > len(pt_alphabet)/2:
                rotaton_steps = len(pt_alphabet) - rotation_steps
                direction = -1
        for step in range(rotation_steps):
            # Currently this also rotates the intermediate gears backwards if the main gear rotates backwards, which makes sense physically but isn't the only option
            for gear_index in range(len(eq_seqs)):
                ct_state += direction * rates[gear_index] * eq_seqs[gear_index][gear_state%len(eq_seqs[gear_index])]
            gear_state += direction
        ct_sym = ct_alphabet[ct_state%len(ct_alphabet)]
        ct += ct_sym
        pt_state = pt_index
    return ct

pt = ''
ct = encrypt(pt, rotate_backwards=False, initial_states=[0,0,0])
print(ct)