
primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 301, 307, 311, 313, 319, 321, 327, 331, 337, 347, 349, 351, 357, 361, 367, 371, 377, 381, 387, 391, 397, 401]
alph = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]
modified = []
running = 0
input = "THISISTHEMESSAGE"
output = []
modNum = 83

for i in range(0, len(input)):
    for j in range(0, len(primes)):
        if (running != 0) & ((running % primes[j]) == 0):
            running = running
        else:
            modified.append(primes[j])
    for k in range(0, len(alph)):
        if input[i] == alph[k]:
            output.append(modified[k])
            running = (running+modified[k]) % modNum
    modified.clear()
print(output)
