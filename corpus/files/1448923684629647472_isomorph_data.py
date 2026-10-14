eye_messages = r"""Rb%P^-k=8]Jfb^@.q(/n"=-Q!prH_q53~HSa:.5fOLPJ3P-O3Qh?%8#K[cAQI\5:>%94g+jX$j3g$SIKphV_oq/0L?>,AY<-`KP
pb%P^-k=8]Jfb^@.q(/n"=-Q!=+>Tq53~9:V4.5fOLPJ3P-O3QL:[m`Ko<h`!>i7c&A9`qdN1D-15d-)NcYB^r/*i^"+ahEL*Kd^)B2
Db%P^-k=8]Jfb^@.q(/n"=-Q!elT)Pbp6`YHQn#0X3OHp&-`=Q`_&Q?-0*M8:m*\q]BVf5/$bmJE>6~+IhY47YaI72hJ%#:n(%VMm9`]0LVS4_9+:MU\FB
lb%QkVeN@!J\:PRp@8W]O,5,QVB9D/XW4)(^-r)L=\UrJp%Kg#pmOnB9^2*Q^`Tq+b^-O1Tf:7@?`7C@R&!9(EOK:ladp1'M_.U_\0
_b%QkV"\=HnO\kcg\"a'O.Mj[Ip-\-q6CRHG"[P?l"pk!Xc+5(HaMkWG\J-#6Y"&Z)f!ZX_d9o'43`"bi>g0,>aE4-6_2N`[Iqr6nDO1$&1%Do_!`e/K$ZX?.`Z2Lne!~N4gi9C(8
Bb%QkV7j+-<:3PcYE\B<j*1@+23K3qJ$^)NQ@SlZ$KO1co5@L0>E:<IdYBS*ef(&NK2GOK/-A>C^E~E%FWE-H9)5+`%oJd+g+P#c]H6.CR]G+"bQSU1iDkjV8>Vf
;b%QkV"\=H"W)/[2d#D%OmLF!2<l$B\_Zp1VokPVW3^`.OSfk%+OMZdeo9FMiOdRBMn:oY$X6\2kK\[c_JQAHaom'#:^?n:YeH$7:-cJFh+Ga\9&pbdm[n3
mb%QkV"\=H"W)/[2d#D%O\5p!hW0rCY3!b2;G1jqG.n~9aKb`Fq78RY>gk:dVYXRgi.5(@:_%E3KbOUBb7i?VFmc+_o&65Sej5%1cE=5\.rL>$4JC!?VN4H>
Ab%QkV"\=H"W)/[2d#D%OA5[L2<l[B\_o;,V%QPVWT^he*Y6ZPcU'B@>?3:(BN'>gWBkV)&\%79MJp9,6l4S^5H)I*Li(Afi&?5h%H]SJb`j]9_J8I""".split('\n')


isomorph_set_1 = {
	'pattern': 'A.....BCD.ED.BE.CA',
	'internal_repeats': 5,
	'occurrences': 4,
	'length': 18,
	'isomorphs': [ #               A.....BCD.ED.BE.CA
		{'pos': (1, 34), 'ct': r''':V4.5fOLPJ3P-O3QL:'''},
		{'pos': (1, 64), 'ct': r'''c&A9`qdN1D-15d-)Nc'''},
		{'pos': (2, 39), 'ct': r'''0X3OHp&-`=Q`_&Q?-0'''},
		{'pos': (2, 74), 'ct': r'''JE>6~+IhY47YaI72hJ'''}
	]
}

isomorph_set_2 = {
	'pattern': 'AB...C...C......D.A...E...EB.D',
	'internal_repeats': 5,
	'occurrences': 3,
	'length': 30,
	'isomorphs': [ #               AB...C...C......D.A...E...EB.D
		{'pos': (6, 68), 'ct': r'''oY$X6\2kK\[c_JQAHaom'#:^?n:YeH'''},
		{'pos': (7, 71), 'ct': r'''_%E3KbOUBb7i?VFmc+_o&65Sej5%1c'''},
		{'pos': (8, 69), 'ct': r''')&\%79MJp9,6l4S^5H)I*Li(Afi&?5'''},
	]
}

isomorph_set_2p = {
	'pattern': 'ABC..D...D......E.A...F...FB.EC.F',
	'internal_repeats': 7,
	'occurrences': 2,
	'length': 33,
	'isomorphs': [ #               ABC..D...D......E.A...F...FB.EC.F
		{'pos': (6, 68), 'ct': r'''oY$X6\2kK\[c_JQAHaom'#:^?n:YeH$7:'''},
		{'pos': (7, 71), 'ct': r'''_%E3KbOUBb7i?VFmc+_o&65Sej5%1cE=5'''}
	]
}

isomorph_set_2m = {
	'pattern': 'A...A......B.....C...C..B',
	'internal_repeats': 3,
	'occurrences': 4,
	'length': 25,
	'isomorphs': [ #               A...A......B.....C...C..B
		{'pos': (4, 64), 'ct': r'''Z)f!ZX_d9o'43`"bi>g0,>aE4'''},
		{'pos': (6, 73), 'ct': r'''\2kK\[c_JQAHaom'#:^?n:YeH'''},
		{'pos': (7, 76), 'ct': r'''bOUBb7i?VFmc+_o&65Sej5%1c'''},
		{'pos': (8, 74), 'ct': r'''9MJp9,6l4S^5H)I*Li(Afi&?5'''},
	]
}

isomorph_set_3 = {
	'pattern': 'AB.C....B.AC',
	'internal_repeats': 3,
	'occurrences': 3,
	'length': 12,
	'isomorphs': [ #               AB.C....B.AC
		{'pos': (6, 51), 'ct': r'''OMZdeo9FMiOd'''},
		{'pos': (7, 53), 'ct': r'''RY>gk:dVYXRg'''},
		{'pos': (8, 52), 'ct': r''''B@>?3:(BN'>'''}
	]
}

isomorph_set_3p = {
	'pattern': 'AB.C....B.AC..B',
	'internal_repeats': 4,
	'occurrences': 2,
	'length': 15,
	'isomorphs': [ #               AB.C....B.AC..B
		{'pos': (6, 51), 'ct': r'''OMZdeo9FMiOdRBM'''},
		{'pos': (8, 52), 'ct': r''''B@>?3:(BN'>gWB'''}
	]
}

# Low confidence but similar positions in set of 3 messages makes this more likely to be accurate
isomorph_set_4 = {
	'pattern': 'A..B.B.......A',
	'internal_repeats': 2,
	'occurrences': 3,
	'length': 14,
	'isomorphs': [ #               A..B.B.......A
		{'pos': (3, 18), 'ct': r'''W]O,5,QVB9D/XW'''},
		{'pos': (4, 24), 'ct': r'''[Ip-\-q6CRHG"['''},
		{'pos': (5, 23), 'ct': r'''@+23K3qJ$^)NQ@'''}
	]
}

isomorph_set_C0 = {
	'pattern': 'A.....BCD.ED.BE.CAF....F',
	'internal_repeats': 6,
	'occurrences': 2,
	'length': 24,
	'isomorphs': [ #               A.....BCD.ED.BE.CAF....F
		{'pos': (2, 39), 'ct': r'''0X3OHp&-`=Q`_&Q?-0*M8:m*'''},
		{'pos': (2, 74), 'ct': r'''JE>6~+IhY47YaI72hJ%#:n(%'''}
	]
}

isomorph_set_C1 = {
	'pattern': 'A.....BCD.ED.BE.CA..F....F',
	'internal_repeats': 6,
	'occurrences': 2,
	'length': 26,
	'isomorphs': [ #               A.....BCD.ED.BE.CA..F....F
		{'pos': (1, 34), 'ct': r''':V4.5fOLPJ3P-O3QL:[m`Ko<h`'''},
		{'pos': (1, 64), 'ct': r'''c&A9`qdN1D-15d-)NcYB^r/*i^'''}
	]
}

isomorph_set_M = {
	'pattern': 'A.B.CB.AC',
	'internal_repeats': 3,
	'occurrences': 6,
	'length': 9,
	'isomorphs': [ #               A.B.CB.AC
		{'pos': (0, 40), 'ct': r'''OLPJ3P-O3'''},
		{'pos': (0, 68), 'ct': r'''g+jX$j3g$'''},
		{'pos': (1, 40), 'ct': r'''OLPJ3P-O3'''}, # Duplicate
		{'pos': (1, 70), 'ct': r'''dN1D-15d-'''},
		{'pos': (2, 45), 'ct': r'''&-`=Q`_&Q'''},
		{'pos': (2, 80), 'ct': r'''IhY47YaI7'''}
	]
}

# Low confidence, the extra occurrence could be coincidental
isomorph_set_Mm = {
	'pattern': 'A.B..B.A',
	'internal_repeats': 2,
	'occurrences': 7,
	'length': 8,
	'isomorphs': [ #               A.B..B.A
		{'pos': (0, 40), 'ct': r'''OLPJ3P-O'''},
		{'pos': (0, 68), 'ct': r'''g+jX$j3g'''},
		{'pos': (1, 40), 'ct': r'''OLPJ3P-O'''}, # Duplicate
		{'pos': (1, 70), 'ct': r'''dN1D-15d'''},
		{'pos': (2, 45), 'ct': r'''&-`=Q`_&'''},
		{'pos': (2, 80), 'ct': r'''IhY47YaI'''},
		{'pos': (4, 101), 'ct': r'''DO1$&1%D'''} # Possibly coincidental
	]
}



isomorph_set_S = {
	'pattern': 'A..BAC........B..DE.F....E.DF.C',
	'internal_repeats': 6,
	'occurrences': 2,
	'length': 31,
	'isomorphs': [ #               A..BAC........B..DE.F....E.DF.C
		{'pos': (7, 36), 'ct': r'''G1jqG.n~9aKb`Fq78RY>gk:dVYXRgi.'''},
		{'pos': (8, 35), 'ct': r'''V%QPVWT^he*Y6ZPcU'B@>?3:(BN'>gW'''}
	]
}

isomorph_set_F = {
	'pattern': 'AB......A.C.D.BD.CB',
	'internal_repeats': 5,
	'occurrences': 3,
	'length': 19,
	'isomorphs': [ #               AB......A.C.D.BD.CB
		{'pos': (0, 30), 'ct': r'''53~HSa:.5fOLPJ3P-O3'''},
		{'pos': (1, 30), 'ct': r'''53~9:V4.5fOLPJ3P-O3'''}, # Funny-looking but still isomorphic
		{'pos': (2, 35), 'ct': r'''HQn#0X3OHp&-`=Q`_&Q'''}
	]
}

