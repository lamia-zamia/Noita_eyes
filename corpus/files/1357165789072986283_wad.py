# Derived from Dr. Kaedings hill-climbing algorithm described in 
#"Automated cyphertext-only attack on the Wheatstone Cryptograph and related devices"
#(https://eprint.iacr.org/2020/1492.pdf), and his C implementation

from os import listdir
from os.path import isfile, join
from tqdm import tqdm
import re
import math
import json
import random

### Files and paths
corpusPath           =	r"./corpus/english/"				#place raw corpus files in here. files must be plaintext.
processedCorpusFile  = 	r"./processedCorpus.txt"
corpusTetraFreqsFile = 	r"./englishFreqs.json"
cipherTetraFreqsFile =	r"./cipherFreqs.json"

### These are the alphabets
cAlph = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z","2","3", "4", "5", "6", "7", "8"]
#pAlph = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z", " ", ".", "!"]
#cAlph = list(range(0,83))

#pAlph = [" ", "A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
pAlph = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]

### This is the ciphertext to attack or decrypt
CT ="HX5G2Y6YEMVJT24QTJVFK7WAKBXIRNTE4Q3FLON3K5DIPEKRU7W8NFH8JX4JS6EYRKMRF2LO8UJWNX2WBRXILUZDQI47XSPEFXOJ5ESGMDU3ZHJANUJ4XK6YRKMRF23EIU2FVJWPAG5ZBJVA2ARET2I4URPEFXL5FY2MDLVGYZJMSNHIOGWLO6I2QR6IYREA8AEL8BKAQ6NRXIOTIWLNTVOFYKNFHQG3YDPUAJVA8MBIS8Y5GKZCXLCUJV8TK4MTVWP23GZIKMZ5PTFSHERT5PXWNUXOELOQ2CM6CTIZNWF4P8WGHCXG4U4MNXCMCSO8ALU5SBHBMOR7Z8I6JN4IVBOJ2J2XJTJDS2QUFG5FPHXKQBNY6YGU4YAOU4VBKT2KDNTYR7I3LDTLDHV3CZRVXOJL2QGU7CTIUSMZ8P5FYGWLY6NCG6AJ7QEL3N2VBCIAHQDHIWCYEHYZ5V3UO6KAPXY2IH7SG3ETJPG6RPCXR7ATCMZI2MXJKV7BWG5IRX2WAT8ETEZCOK8GW6B245CXCWJWCKU68U2Y6M8KTLBRMRT4N5S2MXJS4BK23WABRFYCMOEN8MEWSKSF2KXRP3L7JDBXDBLYZF4N5ANPRLSRFYF4YKSKOMH7WA6I2Y6IUCTGDRN7K5VCX2A2MBCDBXSNAHCUGKQGX45S6N5DQZO4M8OENWH8SIABRCRIWEZNHQDFH5DLOQG3P68STZFQI2PGZBY6DMXJDESCDSPBSTK8IAMUOCWMNXDN5FG5M8KRCXYSPDCTP8JYFW8O8UJ6X7G5MDTYSU4EKBSTGPCRKY7QENQGIN7RCNBKNFHQGKW3XT7PU8JRHJAMW7V5GQBIMR5KDM4K4LM2JYOPDEGTKU58BL2QEXLSNSV3VO6WLH3LSPY3CMU7KNQVAQBITGHMQZBY6D4MO3GOQ5EL8ZLU5GZ7QHWEX38MA7RIKDOGM4FOJQ2A3ERJDNDN4GW7PTKOIMQCVCERTZ8TKVHZLU8"
#CT = [34,66,5,49,75,54,23,74,11,13,28,26,19,48,67,57,37,60,34,28,74,10,17,32,11,18,19,43,19,81,42,4,62,9,46,49,32,51,76,58,4,43,47,17,67,79,21,32,44,16,30,37,26,28,41,68,57,34,51,10,69,70,8,6,46,43,18,39,47,43,15,13,33,30,35,62,37,0,37,5,38,55,37,13,40,25,9,21,11,64,5,79,42,68,11,71,11,48,3,67,61,40,22,14,35,50,61,39,11,2,66,49,51,53,17,73,36,75,74,54,24,30,54,70]

### These are the script configuration flags
generateCorpusFlag = True				#setting this to true will regenerate the normalized corpus. This should be done anytime either alphabet gets changed, or if new files are put into the corpus directory
generatePlainTetragramsFlag = True		#setting this to true will regenerate the tetragrams. This should be done anytime the normalized corpus gets regenerated
generateCipherTetragramsFlag = True 	#setting this to true will regenerate the tetragrams. This should be done anytime the normalized corpus gets regenerated
attackFlag = True 						#setting this to true will attack the CT
additionalStepsFlag = False

### These are the attack parameters used during the attack
attackN = 10000
attackDelta = 0.15
outerEpsilon = 0.000000001
innerEpsilon = 0.000000001 #only used if generating plain tetragrams

### These parameters are only used for test encryption/decryption; they arent used during the attack
encryptKey = "WADSORTH123456789BCEFGIJKLMNPQUVXYZ"
#PT = "HESAWTHATAFEWYARDSAWAYSTOODASMALLCRAFTOFSOMEKINDASMALLHOVERCRAFTARTHURGUESSEDITSHEDADIMPOOLOFLIGHTAROUNDITTHEMANLOOKEDATARTHURSADLYITSEEMEDYOUCHOOSEACOLDNIGHTTOVISITOURDEADPLANETHESAIDWHOWHOAREYOUSTAMMEREDARTHURTHEMANLOOKEDAWAYAGAINAKINDOFSADNESSSEEMEDTOCROSSHISFACEMYNAMEISNOTIMPORTANTHESAIDHESEEMEDTOHAVESOMETHINGONHISMINDCONVERSATIONWASCLEARLYSOMETHINGHEFELTHEDIDNTHAVETORUSHATARTHURFELTAWKWARDIERYOUSTARTLEDMEHESAIDLAMELYTHEMANLOOKEDROUNDTOHIMAGAINANDSLIGHTLYRAISEDHISEYEBROWSHMMMMHESAIDISAIDYOUSTARTLEDMEDONOTBEALARMEDIWILLNOTHARMYOUARTHURFROWNEDATHIMBUTYOUSHOTATUSTHEREWEREMISSILESHESAIDTHEMANCHUCKLEDSLIGHTLYANAUTOMATICSYSTEMHESAIDANDGAVEASMALLSIGHANCIENTCOMPUTERSRANGEDINTHEBOWELSOFTHEPLANETTICKAWAYTHEDARKMILLENNIAANDTHEAGESHANGHEAVYONTHEIRDUSTYDATABANKSITHINKTHEYTAKETHEOCCASIONALPOTSHOTTORELIEVETHEMONOTONYHELOOKEDGRAVELYATARTHURANDSAIDIMAGREATFANOFSCIENCEYOUKNOWOHERREALLYSAIDARTHURWHOWASBEGINNINGTOFINDTHEMANSCURIOUSKINDLYMANNERDISCONCERTINGOHYESSAIDTHEOLDMANANDSIMPLYSTOPPEDTALKING"
PT = "HE SAW THAT A FEW YARDS AWAY STOOD A SMALL CRAFT OF SOME KIND. A SMALL HOVERCRAFT. ARTHUR GUESSED. IT SHED A DIM POOL OF LIGHT AROUND IT. THE MAN LOOKED AT ARTHUR SADLY. IT SEEMED YOU CHOSE A COLD NIGHT TO VISIT OUR DEAD PLANET! HE SAID. WHO WHO ARE YOU STAMMERED ARTHUR. THE MAN LOOKED AWAY AGAIN. A KIND OF SADNESS SEEMED TO CROSS HIS FACE. MY NAME IS NOT IMPORTANT. HE SAID. HE SEEMED TO HAVE SOMETHING ON HIS MIND. CONVERSATION WAS CLEARLY SOMETHING HE FELT HE DIDNT HAVE TO RUSH. ARTHUR FELT AWKWARD. ER YOU STARTLED ME. HE SAID LAMELY. THE MAN LOOKED ROUND TO HIM AGAIN AND SLIGHTLY RAISED HIS EYEBROWS. HMMMM. HE SAID. I SAID YOU STARTLED ME. DO NOT BE ALARMED. I WILL NOT HARM YOU. ARTHUR FROWNED AT HIM. BUT YOU SHOT AT US. THERE WERE MISSILES! HE SAID. THE MAN CHUCKLED SLIGHTLY. AN AUTOMATIC SYSTEM. HE SAID. AND GAVE A SMALL SIGH. ANCIENT COMPUTERS RANGED IN THE BOWELS OF THE PLANET TICK AWAY THE DARK MILLENNIA. AND THE AGES HANG HEAVY ON THEIR DUSTY DATABANKS. I THINK THEY TAKE THE OCCASIONAL POTSHOT TO RELIEVE THE MONOTONY. HE LOOKED GRAVELY AT ARTHUR AND SAID. IM A GREAT FAN OF SCIENCE YOU KNOW! OH ER REALLY. SAID ARTHUR WHO WAS BEGINNING TO FIND THE MANS CURIOUS KINDLY MANNER DISCONCERTING. OH YES! SAID THE OLD MAN. AND SIMPLY STOPPED TALKING."

### These are helper values and declarations and shouldnt be changed
clen = len(cAlph)
plen = len(pAlph)
cAlphIndexLookup = dict(zip(cAlph,range(0,clen)))
pAlphIndexLookup = dict(zip(pAlph,range(0,plen)))
cipherTetraFreqsTable = []
corpusTetraFreqsTable = []

#################
### FUNCTIONS ###
#################
def main():
	if generateCorpusFlag:
		generateCorpus()

	if generatePlainTetragramsFlag:	
		with open(processedCorpusFile, 'r') as file:
					file_content = file.read()
		freqs = generatePlainTetragramFreq(file_content, innerEpsilon)		
		json.dump( freqs, open( corpusTetraFreqsFile, 'w' ), indent = 2 ) # Serialize data into file

	if generateCipherTetragramsFlag:
		with open(processedCorpusFile, 'r') as file:
					file_content = file.read()
		cipheredCorpus = encrypt(file_content, cAlph, corpus=True)
		freqs = generateCipherTetragramFreq(cipheredCorpus)
		json.dump( freqs, open( cipherTetraFreqsFile, 'w' ), indent = 2 ) # Serialize data into file

	if attackFlag:
		attack(CT, attackN, attackDelta, outerEpsilon)
	
	##additional steps can be included here if desired
	if additionalStepsFlag:
		print(''.join(encrypt(PT,encryptKey)))
		
#applies epsilon value and calculates logs across cipher tetragrams
def fillTable(outerEpsilon):
	for i in tqdm(range(0, len(cipherTetraFreqsTable)), desc="Calculating logs of cipher tetragrams"):
		if cipherTetraFreqsTable[i] > outerEpsilon:
			cipherTetraFreqsTable[i] = math.log(cipherTetraFreqsTable[i])
		else:
			cipherTetraFreqsTable[i] = math.log(outerEpsilon)

#this routine generates a normalized corpus, by stitching together all corpus files and stripping out all characters that are not a part of the plain alphabet
def generateCorpus():
	corpusFiles = [f for f in listdir(corpusPath) if isfile(join(corpusPath, f))]	#get all files in the corpus directory.
	pAlphAsString = ''.join(pAlph)
	count = 0
	
	#clear the processed file
	open(processedCorpusFile, 'w').close()
	
	for i in tqdm(range(0,len(corpusFiles)), desc="Generating normalized corpus file..."):
		file = corpusFiles[i]
		with open(corpusPath + file, 'r', errors="ignore") as file:
			file_content = file.read()

		file_content = file_content.upper()
		file_content = " ".join(file_content.split())
		file_content = re.sub('[^'+ pAlphAsString+']', '', file_content)
		
		
		with open(processedCorpusFile, "a") as file:
			file.write(file_content)
		
		count = count + 1
		
#generate plain tetragrams
def generatePlainTetragramFreq(normalizedCorpus, innerEpsilon):
	size = plen * plen * plen * plen
	freqs = [0] * size
	o = pAlphIndexLookup[(pAlph[0])]
	for i in tqdm(range(0,len(normalizedCorpus)-3), desc="Generating Plain Tetragram Counts"):
		freqs[(pAlphIndexLookup[normalizedCorpus[i+0]]-o)*plen*plen*plen + (pAlphIndexLookup[normalizedCorpus[i+1]]-o)*plen*plen + (pAlphIndexLookup[normalizedCorpus[i+2]]-o)*plen + (pAlphIndexLookup[normalizedCorpus[i+3]]-o)] += 1
		
	
	for i in tqdm(range(0,len(freqs)), desc="Generating Plain Tetragram Frequencies"):
		freqs[i] = freqs[i] / size
		
	for i in tqdm(range(0,len(freqs)), desc="Calculating logs of Plain tetragrams"):
		if freqs[i] > innerEpsilon:
			freqs[i] = math.log(freqs[i])
		else:
			freqs[i] = math.log(innerEpsilon)
	
	return freqs

#generate cipher tetragrams
def generateCipherTetragramFreq(cipheredCorpus):
	size = clen * clen * clen
	freqs = [0] * size
	for i in tqdm(range(0,len(cipheredCorpus)-3), desc="Generating Cipher Tetragram Counts"):
		pos = cAlphIndexLookup[cipheredCorpus[i]]
		freqs[((clen + cAlphIndexLookup[cipheredCorpus[i+1]] - pos)%clen)*clen*clen + ((clen + cAlphIndexLookup[cipheredCorpus[i+2]]-pos)%clen)*clen + ((clen + cAlphIndexLookup[cipheredCorpus[i+3]]-pos)%clen)] += 1
	for i in tqdm(range(0,len(freqs)), desc="Generating Cipher Tetragram Frequencies"):
		freqs[i] = freqs[i] / size


	return freqs



def calculateInnerFitness(ptlist):
	sum = 0
	length = len(ptlist)
	o = pAlphIndexLookup[(pAlph[0])]
	for i in range(0,length-3):
		sum += corpusTetraFreqsTable[(pAlphIndexLookup[ptlist[i+0]]-o)*plen*plen*plen + (pAlphIndexLookup[ptlist[i+1]]-o)*plen*plen + (pAlphIndexLookup[ptlist[i+2]]-o)*plen + (pAlphIndexLookup[ptlist[i+3]]-o)]
		
	mean = sum/(length-3)
	return mean

def calculateOuterFitness(ctlist):
	sum = 0
	length = len(ctlist);
	for i in range(length-3):
		pos = cAlphIndexLookup[ctlist[i]]
		sum += cipherTetraFreqsTable[((clen + cAlphIndexLookup[ctlist[i+1]] - pos)%clen)*clen*clen + ((clen + cAlphIndexLookup[ctlist[i+2]]-pos)%clen)*clen + ((clen + cAlphIndexLookup[ctlist[i+3]]-pos)%clen)]
	return sum/(length-3)
		

#pt, key are required. bar=True/False is optional argument to print a progress bar to console.
def encrypt(pt, key, *args, **kwargs):
	corpus = kwargs.get('corpus', False)
	length = len(pt)
	c = [None] * length
	S = 0
	
	if corpus:
		for i in tqdm(range(length), desc="Enciphering corpus..."):
			x = (plen + pAlph.index(pt[i]) - (S % plen)) % plen
			S += x
			c[i] = key[(S % clen)]
	else:
		for i in range(length):
			x = (plen + pAlph.index(pt[i]) - (S % plen)) % plen
			S += x
			c[i] = key[(S % clen)]
			
	return c

def decrypt(ct, key):
	length = len(ct)
	p = [None] * length
	S = 0
	x = 0
	for i in range(length):
		x = (clen + key.index(ct[i]) - (S%clen)) % clen
		S += x
		p[i] = pAlph[S%plen]
	return p
	
def sdecrypt(ct, key):
	length = len(ct)
	p = [None] * length
	for i in range(length):
		p[i] = cAlph[key.index(ct[i])]
	return p

def attack(ct, N, delta, eOuter):
	# Read cipher tetragrams
	global cipherTetraFreqsTable
	cipherTetraFreqsTable = json.load( open( cipherTetraFreqsFile ) )

	# Read english tetragrams:
	global corpusTetraFreqsTable
	corpusTetraFreqsTable = json.load( open( corpusTetraFreqsFile ) )

	#apply outer epsilon value and calculate logs of frequencies
	fillTable(eOuter)

	#For the sake of clarity, here is the full algorithm. Notice that there are three explicit parameters:
	#N, delta, and epsilonOuter

	#1. Set the parent key kparent equal to the unmixed ciphertext alphabet
	kparent = cAlph.copy()

	#2. Set the parent’s fitness Fparent equal to the outer fitness of the undeciphered ciphertext C
	Fparent = calculateOuterFitness(ct)

	#3. Set the counter to 0
	counter = 0
	mainCounter = 0
	maxCount = 0
	averageCount = 0
	
	#4. While the counter is less than N...
	while counter < N:

		#a. Increment the counter
		counter = counter + 1
		mainCounter = mainCounter + 1
		
		#b. Set the child key kchild equal to kparent
		kchild = kparent.copy()
		
		#c. Flip a coin...
		coin = random.randint(0, 1000)
		
		#i. If heads, then swap two randomly selected characters in kchild
		if coin < 500:
			a = random.randint(0, len(kchild)-1)
			b = random.randint(0, len(kchild)-1)
			while b == a:
				b = random.randint(0, len(kchild)-1)
			kchild[a], kchild[b] = kchild[b], kchild[a]
		
		#ii. If tails, then pluck a randomly selected character from kchild and move it to a
		#new randomly selected position (but not such that the key merely rolls by one
		#place)
		else:
			a = random.randint(1, len(kchild)-2)
			b = random.randint(1, len(kchild)-2)
				
			value = kchild[a]
			kchild.remove(value)
			kchild.insert(b,value)

		#d. Find the intermediate plaintext Y obtained by decrypting C with kchild
		Y = sdecrypt(ct, kchild)
		
		#e. Set the child’s fitness Fchild equal to the outer fitness of Y
		Fchild = calculateOuterFitness(Y)

		#f. If (Fchild > Fparent) or [(Fchild > Fparent − δ) and (we roll a 20 on a 20-sided die)]...
			#i. Copy kchild into kparent
			#ii. Copy Fchild into Fparent
			#iii. Set the counter to 0
		if Fchild > Fparent:	
			averageCount += counter
			counter = 0
		if Fchild > Fparent or ((Fchild > Fparent - delta) and (random.randint(1,20) == 1)):
			kparent = kchild.copy()
			Fparent = Fchild
			
		#just log some stats periodically
		if mainCounter % 10000 == 0:
			if counter > maxCount:
				maxCount = counter
			print(mainCounter, "/", averageCount/10000,"/", maxCount, "/", N, "\t\t","total iterations, average streak, highest streak so far, target streak")
			averageCount = 0



	#step 2
	fbest = -99
	key = [None] * clen
	for i in range(clen):
		for j in range(clen): 
			key[j] = kparent[(j+i)%clen]
			
		pt = decrypt(ct,key);
		
		f = calculateInnerFitness(pt);
		if (f > fbest):
		  fbest = f
		  bestk = key.copy()
		  bestp = pt
	
	
	print("KEY:",bestk)
	print("PLAIN:",''.join(bestp))
	
	return()

main()
