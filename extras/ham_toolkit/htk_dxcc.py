"""Callsign prefix -> DXCC entity (324 of 340: the ones that share a prefix with another
entity, such as 4U1UN or 3D2/R, cannot be told apart by prefix and are left out).

One line per entity: main prefix | name | continent | CQ zone | ITU zone | lat | lon | prefixes,
where EA(89) stands for EA8 and EA9. Longest match wins. Positions are one representative
point per entity. Compiled from the AD1C country files (country-files.com) and the ARRL list.
"""
TABLE = """\
1A|Sov Mil Order of Malta|EU|15|28|41.9|12.4|1A
1S|Spratly Islands|AS|26|50|9.9|114.2|9M0 BM9S BN9S BO9S BP9S BQ9S BU9S BV9S BW9S BX9S
3A|Monaco|EU|14|27|43.7|7.4|3A
3B6|Agalega & St. Brandon|AF|39|53|-10.4|56.7|3B(67)
3B8|Mauritius|AF|39|53|-20.4|57.5|3B8
3B9|Rodriguez Island|AF|39|53|-19.7|63.4|3B9
3C|Equatorial Guinea|AF|36|47|1.7|10.3|3C
3C0|Annobon Island|AF|36|52|-1.4|5.6|3C0
3D2|Fiji|OC|32|56|-17.8|177.9|3D2
3DA|Kingdom of Eswatini|AF|38|57|-26.6|31.5|3DA
3V|Tunisia|AF|33|37|35.4|9.3|3V TS
3W|Vietnam|AS|26|49|15.8|107.9|3W XV
3X|Guinea|AF|35|46|11|-10.7|3X
4J|Azerbaijan|AS|21|29|40.5|47.4|4(JK)
4L|Georgia|AS|21|29|42|45|4L
4O|Montenegro|EU|15|28|42.5|19.3|4O
4S|Sri Lanka|AS|22|41|7.6|80.7|4(PQRS)
4W|Timor - Leste|OC|28|54|-8.8|126|4W
4X|Israel|AS|20|39|31.3|34.8|4(XZ)
5A|Libya|AF|34|38|27.2|16.6|5A
5B|Cyprus|AS|20|39|35|33|5B C4 H2 P3
5H|Tanzania|AF|37|53|-5.8|33.9|5(HI)
5N|Nigeria|AF|35|46|9.9|7.5|5(NO)
5R|Madagascar|AF|39|53|-19|46.6|5(RS) 6X
5T|Mauritania|AF|35|46|20.6|-10.5|5T
5U|Niger|AF|35|46|17.6|9.4|5U
5V|Togo|AF|35|46|8.4|1.3|5V
5W|Samoa|OC|32|62|-13.9|-171.7|5W
5X|Uganda|AF|37|48|1.9|32.6|5X
5Z|Kenya|AF|37|48|0.3|38.1|5(YZ)
6W|Senegal|AF|35|46|15.2|-14.6|6(VW)
6Y|Jamaica|NA|8|11|18.2|-77.5|6Y
7O|Yemen|AS|21|39|15.7|48.1|7O
7P|Lesotho|AF|38|57|-29.2|27.9|7P
7Q|Malawi|AF|37|53|-14|34|7Q
7X|Algeria|AF|33|37|28|2|7(RTUVWXY)
8P|Barbados|NA|8|11|13.2|-59.5|8P
8Q|Maldives|AS|22|41|4.2|73.5|8Q
8R|Guyana|SA|9|12|6|-59.5|8R
9A|Croatia|EU|15|28|45.2|15.3|9A
9G|Ghana|AF|35|46|7.7|-1.6|9G
9H|Malta|EU|15|28|35.9|14.4|9H
9J|Zambia|AF|36|53|-14.2|26.7|9(IJ)
9K|Kuwait|AS|21|39|29.4|47.4|9K NLD
9L|Sierra Leone|AF|35|46|8.5|-13.2|9L
9M2|West Malaysia|AS|28|54|4|102.2|9(MW)
9M6|East Malaysia|OC|28|54|2.7|113.3|9M(68) 9W(68)
9N|Nepal|AS|22|42|27.7|85.3|9N
9Q|Dem. Rep. of the Congo|AF|36|52|-3.1|23|9(OPQRST)
9U|Burundi|AF|36|52|-3.2|29.8|9U
9V|Singapore|AS|28|54|1.4|103.8|9V S6
9X|Rwanda|AF|36|52|-1.8|29.8|9X
9Y|Trinidad & Tobago|SA|9|11|10.4|-61.3|9(YZ)
A2|Botswana|AF|38|57|-22|24|8O A2
A3|Tonga|OC|32|62|-21.2|-175.1|A3
A4|Oman|AS|21|39|23.6|58.5|A4
A5|Bhutan|AS|22|41|27.4|90.2|A5
A6|United Arab Emirates|AS|21|39|24|54|A6
A7|Qatar|AS|21|39|25.2|51.1|A7
A9|Bahrain|AS|21|39|26|50.5|A9
AP|Pakistan|AS|21|41|30|70|6(PQRS) A(PQRS)
BV|Taiwan|AS|24|44|23.7|120.9|B(MNOPQUVWX)
BV9P|Pratas Island|AS|24|44|20.7|116.7|BM9P BN9P BO9P BP9P BQ9P BU9P BV9P BW9P BX9P
BY|China|AS|23|43|36|102|3(HIJKLMNOPQRSTU) B(0123456789ABCDEFGHIJKLTYZ) XS
C2|Nauru|OC|31|65|-0.5|166.9|C2
C3|Andorra|EU|14|27|42.6|1.6|C3
C5|The Gambia|AF|35|46|13.4|-16.4|C5
C6|Bahamas|NA|8|11|24.2|-76|C6
C9|Mozambique|AF|37|53|-18.2|35|C(89)
CE|Chile|SA|12|14|-30|-71|3G C(ABCDE) X(QR)
CE0X|San Felix & San Ambrosio|SA|12|14|-26.3|-80.1|3G0X CA0X CB0X CC0X CD0X CE0X XQ0X XR0X
CE0Y|Easter Island|SA|12|63|-27.1|-109.4|3G0 CA0 CB0 CC0 CD0 CE0 XQ0 XR0
CE0Z|Juan Fernandez Islands|SA|12|14|-33.6|-78.8|3G0Z CA0Z CB0Z CC0Z CD0Z CE0(IZ) XQ0Z XR0Z
CE9|Antarctica|SA|13|73|-90|0|3Y AX0 AY1Z AY2Z AY3Z AY4Z AY5Z AY6Z AY7Z AY8Z AY9Z FT0Y FT1Y FT2Y FT3Y FT4Y FT5Y FT6Y FT7Y FT8Y LU1Z LU2Z LU3Z LU4Z LU5Z LU6Z LU7Z LU8Z LU9Z RI1AN VI0 VK0 ZL5 ZM5 ZS7
CM|Cuba|NA|8|11|21.5|-80|C(LMO) T4
CN|Morocco|AF|33|37|32|-5|5(CDEFG) CN
CP|Bolivia|SA|10|12|-17|-65|CP
CT|Portugal|EU|14|37|39.5|-8|C(QRST)
CT3|Madeira Islands|AF|33|36|32.8|-16.9|CQ(239) CR(39) CS(39) CT(39)
CU|Azores|EU|14|36|38.7|-27.2|CQ(18) CR(128) CS(48) CT8 CU
CX|Uruguay|SA|13|14|-33|-56|C(VWX)
CY0|Sable Island|NA|5|9|43.9|-59.9|CY0
CY9|St. Paul Island|NA|5|9|47|-60|CY9
D2|Angola|AF|36|52|-12.5|18.5|D(23)
D4|Cabo Verde|AF|35|46|16|-24|D4
D6|Comoros|AF|39|53|-11.6|43.3|D6
DL|Fed. Rep. of Germany|EU|14|28|51|10|D(ABCDEFGHJKLMNOPQR)
DU|Philippines|OC|27|50|13|122|4(DEFGHI) D(UVWXYZ)
E3|Eritrea|AF|37|48|15|39|E3
E4|Palestine|AS|20|39|31.3|34.3|E4
E5/s|South Cook Islands|OC|32|63|-21.9|-157.9|E5
E6|Niue|OC|32|62|-19|-169.8|E6
E7|Bosnia-Herzegovina|EU|15|28|44.3|17.6|E7
EA|Spain|EU|14|37|40.3|-3.4|A(MNO) E(ABCDEFGH)
EA6|Balearic Islands|EU|14|37|39.6|3|AM6 AN6 AO6 EA6 EB6 EC6 ED6 EE6 EF6(0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ) EG6 EH6
EA8|Canary Islands|AF|33|36|28.3|-15.8|AM8 AN8 AO8 EA8 EB8 EC8 ED8 EE8 EF8 EG8 EH8
EA9|Ceuta & Melilla|AF|33|37|35.9|-5.3|AM9 AN9 AO9 EA9 EB9 EC9 ED9 EE9 EF9 EG9 EH9
EI|Ireland|EU|14|27|53.1|-8|E(IJ)
EK|Armenia|AS|21|29|40.4|44.9|EK
EL|Liberia|AF|35|46|6.5|-9.5|5(LM) 6Z A8 D5 EL
EP|Iran|AS|21|40|32|53|9(BCD) E(PQ)
ER|Moldova|EU|16|29|47|29|ER
ES|Estonia|EU|15|29|59|25|ES
ET|Ethiopia|AF|37|48|9|39|9(EF) ET
EU|Belarus|EU|16|29|54|28|E(UVW)
EX|Kyrgyzstan|AS|17|30|41.7|74.1|EX
EY|Tajikistan|AS|17|30|38.8|71.2|EY
EZ|Turkmenistan|AS|17|30|38|58|EZ
F|France|EU|14|27|46|2|F H(WXY) T(HMOPQVX)
FG|Guadeloupe|NA|8|11|16.1|-61.7|FG
FH|Mayotte|AF|39|53|-12.9|45.1|FH
FJ|St. Barthelemy|NA|8|11|17.9|-62.8|FJ
FK|New Caledonia|OC|32|56|-21.5|165.5|FK
FM|Martinique|NA|8|11|14.7|-61|FM
FO|French Polynesia|OC|32|63|-17.6|-149.4|FO
FP|St. Pierre & Miquelon|NA|5|9|46.8|-56.2|FP
FR|Reunion Island|AF|39|53|-21.1|55.5|FR
FS|St. Martin|NA|8|11|18.1|-63|FS
FT/g|Glorioso Islands|AF|39|53|-11.6|47.3|FT0G FT1G FT2G FT3G FT4G FT5G FT6G FT7G FT8G FT9G
FT/j|Juan de Nova & Europa|AF|39|53|-17.1|42.7|FT0(EJ) FT1(EJ) FT2(EJ) FT3(EJ) FT4(EJ) FT6(EJ) FT7(EJ) FT8(EJ) FT9(EJ)
FT/t|Tromelin Island|AF|39|53|-15.9|54.5|FT0T FT1T FT2T FT3T FT4T FT5T FT6T FT7T FT8T FT9T
FT/w|Crozet Island|AF|39|68|-46.4|51.8|FT0W FT4W FT5W FT8W
FT/x|Kerguelen Islands|AF|39|68|-49|69.3|FT0X FT2X FT4X FT5X FT8X
FT/z|Amsterdam & St. Paul Is.|AF|39|68|-37.9|77.5|FT0Z FT1Z FT2Z FT3Z FT4Z FT5Z FT6Z FT7Z FT8Z
FW|Wallis & Futuna Islands|OC|32|62|-13.3|-176.2|FW TW
FY|French Guiana|SA|9|12|4|-53|FY
G|England|EU|14|27|52.8|-1.5|2E (GM)
GD|Isle of Man|EU|14|27|54.2|-4.5|2D G(DT) M(DT)
GI|Northern Ireland|EU|14|27|54.7|-6.7|2I G(IN) M(IN)
GJ|Jersey|EU|14|27|49.2|-2.2|2J G(HJ) M(HJ)
GM|Scotland|EU|14|27|56.8|-4.2|2(AM) G(MS) M(AMS)
GU|Guernsey|EU|14|27|49.5|-2.6|2U G(PU) M(PU)
GW|Wales|EU|14|27|52.3|-3.7|2W G(CW) M(CW)
H4|Solomon Islands|OC|28|51|-9|160|H4
H40|Temotu Province|OC|32|51|-10.7|165.8|H40
HA|Hungary|EU|15|28|47.1|19.3|H(AG)
HB|Switzerland|EU|14|28|46.9|8.1|H(BE)
HB0|Liechtenstein|EU|14|28|47.1|9.6|HB0 HE0
HC|Ecuador|SA|10|12|-1.4|-78.4|H(CD)
HC8|Galapagos Islands|SA|10|12|-0.8|-91|HC8 HD8
HH|Haiti|NA|8|11|19|-72.2|4V HH
HI|Dominican Republic|NA|8|11|19.1|-70.7|HI
HK|Colombia|SA|9|12|5|-74|5(JK) H(JK)
HK0/a|San Andres & Providencia|NA|7|11|12.6|-81.7|5J0 5K0 HJ0 HK0
HK0/m|Malpelo Island|SA|9|12|4|-81.6|HJ0M HK0M
HL|Republic of Korea|AS|25|44|36.2|127.9|6(KLMN) D(789ST) HL KL9K
HP|Panama|NA|7|11|9|-80|3(EF) H(389OP)
HR|Honduras|NA|7|11|15|-87|H(QR)
HS|Thailand|AS|26|49|12.6|99.7|E2 HS
HV|Vatican City|EU|15|28|41.9|12.5|HV
HZ|Saudi Arabia|AS|21|39|24.2|43.8|7Z 8Z HZ
I|Italy|EU|15|28|42.8|12.6|4U I
IG9|African Italy|AF|33|37|35.7|12.7|IG9 IH9
IS|Sardinia|EU|15|28|40.1|9.3|IM0 IS0 IW0(UVWXYZ)
IT9|Sicily|EU|15|28|37.5|14|IB9 ID9 IE9 IF9 II9 IJ9 IO9 IP9 IQ9 IR9 IT9 IU9 IW9 IY9
J2|Djibouti|AF|37|48|11.8|42.4|J2
J3|Grenada|NA|8|11|12.1|-61.7|J3
J5|Guinea-Bissau|AF|35|46|12|-14.8|J5
J6|St. Lucia|NA|8|11|13.9|-61|J6
J7|Dominica|NA|8|11|15.4|-61.4|J7
J8|St. Vincent|NA|8|11|13.2|-61.2|J8
JA|Japan|AS|25|45|36.4|138.4|7(JKLMN) 8(JKLMN) J(AEFGHIJKLMNOPQRS)
JD/o|Ogasawara|AS|27|45|27.1|142.2|JD1
JT|Mongolia|AS|23|32|46.8|102.2|J(TUV)
JW|Svalbard|EU|40|18|78|16|JW
JX|Jan Mayen|EU|40|18|71|-8.3|JX
JY|Jordan|AS|20|39|31.2|36.4|JY
K|United States|NA|4|8|37.6|-91.9|A(ABCDEFGIJK) (KNW)
KG4|Guantanamo Bay|NA|8|11|20|-75|KG4
KH0|Mariana Islands|OC|27|64|15.2|145.7|AH0 KH0 NH0 WH0
KH1|Baker & Howland Islands|OC|31|61|0|-176|AH1 KH1 NH1 WH1
KH2|Guam|OC|27|64|13.4|144.7|AH2 KH2 NH2 WH2
KH3|Johnston Island|OC|31|61|16.7|-169.5|AH3 KH3 NH3 WH3
KH4|Midway Island|OC|31|61|28.2|-177.4|AH4 KH4 NH4 WH4
KH5|Palmyra & Jarvis Islands|OC|31|61|5.9|-162.1|AH5 KH5 NH5 WH5
KH6|Hawaii|OC|31|61|21.1|-157.5|AH(67) KH(67) NH(67) WH(67)
KH7K|Kure Island|OC|31|61|29|-178|AH7K KH7K NH7K WH7K(0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ)
KH8|American Samoa|OC|32|62|-14.3|-170.8|AH8 KH8 NH8 WH8
KH9|Wake Island|OC|31|65|19.3|166.6|AH9 KH9 NH9 WH9
KL|Alaska|NA|1|1|61.4|-148.9|AL KL NL WL
KP1|Navassa Island|NA|8|11|18.4|-75|KP1 NP1 WP1
KP2|US Virgin Islands|NA|8|11|17.7|-64.8|KP2 NP2 WP2
KP4|Puerto Rico|NA|8|11|18.2|-66.5|KP(34) NP(34) WP(34)
KP5|Desecheo Island|NA|8|11|18.1|-67.9|KP5 NP5 WP5
LA|Norway|EU|14|18|61|9|L(ABCDEFGHIJKLMN)
LU|Argentina|SA|13|14|-32.5|-62.1|A(YZ) L(123456789OPQRSTUVW)
LX|Luxembourg|EU|14|27|50|6|LX
LY|Lithuania|EU|15|29|55.5|23.6|LY
LZ|Bulgaria|EU|20|28|42.8|25.1|LZ
OA|Peru|SA|10|12|-10|-76|4T O(ABC)
OD|Lebanon|AS|20|39|33.8|35.8|OD
OE|Austria|EU|15|28|47.3|13.3|OE
OH|Finland|EU|15|18|61.4|24.8|O(FGHIJ)
OH0|Aland Islands|EU|15|18|60.1|20.4|OF0 OG0 OH0 OI0
OJ0|Market Reef|EU|15|18|60|19|OJ0
OK|Czech Republic|EU|15|28|50|16|O(KL)
OM|Slovak Republic|EU|15|28|49|20|OM
ON|Belgium|EU|14|27|50.7|4.8|O(NOPQRST)
OX|Greenland|NA|40|5|74|-42.8|OX XP
OY|Faroe Islands|EU|14|18|62.1|-6.9|O(WY)
OZ|Denmark|EU|14|18|56|10|5(PQ) O(UVZ)
P2|Papua New Guinea|OC|28|51|-9.5|147.1|P2
P4|Aruba|SA|9|11|12.5|-70|P4
P5|DPR of Korea|AS|25|44|39.8|126.3|P(56789)
PA|Netherlands|EU|14|27|52.3|5.5|P(ABCDEFGHI)
PJ2|Curacao|SA|9|11|12.2|-69|PJ2
PJ4|Bonaire|SA|9|11|12.2|-68.2|PJ4
PJ5|Saba & St. Eustatius|NA|8|11|17.6|-63.1|PJ(56)
PJ7|Sint Maarten|NA|8|11|18.1|-63.1|PJ(078)
PY|Brazil|SA|11|13|-10|-53|P(PQRSTUVWXY) Z(VWXYZ)
PY0F|Fernando de Noronha|SA|11|13|-3.9|-32.4|PP0(FR) PP0Z(FR) PQ0(FR) PQ0Z(FR) PR0(FR) PR0Z(FR) PS0(FR) PS0Z(FR) PT0(FR) PT0Z(FR) PU0(FR) PU0Z(FR) PV0(FR) PV0Z(FR) PW0(FR) PW0Z(FR) PX0(FR) PX0Z(FR) PY0(FRZ) ZV0(FR) ZV0Z(FR) ZW0(FR) ZW0Z(FR) ZX0(FR) ZX0Z(FR) ZY0(FRZ) ZZ0(FR) ZZ0Z(FR)
PY0S|St. Peter & St. Paul|SA|11|13|0|-29|PP0S PP0ZS PQ0S PQ0ZS PR0S PR0ZS PS0S PS0ZS PT0S PT0ZS PU0S PU0ZS PV0S PV0ZS PW0S PW0ZS PX0S PX0ZS PY0S PY0ZS ZV0S ZV0ZS ZW0S ZW0ZS ZX0S ZX0ZS ZY0S ZY0ZS ZZ0S ZZ0ZS
PY0T|Trindade & Martim Vaz|SA|11|15|-20.5|-29.3|PP0T PP0ZT PQ0T PQ0ZT PR0T PR0ZT PS0T PS0ZT PT0T PT0ZT PU0T PU0ZT PV0T PV0ZT PW0T PW0ZT PX0T PX0ZT PY0T PY0ZT ZV0T ZV0ZT ZW0T ZW0ZT ZX0T ZX0ZT ZY0T ZY0ZT ZZ0T ZZ0ZT
PZ|Suriname|SA|9|12|4|-56|PZ
R1FJ|Franz Josef Land|EU|40|75|80.7|49.9|RI1F
S0|Western Sahara|AF|33|46|24.8|-13.8|S0
S2|Bangladesh|AS|22|41|24.1|89.7|S(23)
S5|Slovenia|EU|15|28|46|14|S5
S7|Seychelles|AF|39|53|-4.7|55.5|S7
S9|Sao Tome & Principe|AF|36|47|0.2|6.6|S9
SM|Sweden|EU|14|18|58.9|15.3|7S 8S S(ABCDEFGHIJKLM)
SP|Poland|EU|15|28|52.3|18.7|3Z HF S(NOPQR)
ST|Sudan|AF|34|48|14.5|28.6|6(TU) ST
SU|Egypt|AF|34|38|26.3|28.6|6(AB) S(SU)
SV|Greece|EU|20|28|39.8|21.8|J4 S(VWXYZ)
SV5|Dodecanese|EU|20|28|36.2|27.9|J45 SV5 SW5 SX5 SY5 SZ5
SV9|Crete|EU|20|28|35.2|24.8|J49 SV9 SW9 SX9 SY9 SZ9
T2|Tuvalu|OC|31|65|-8.5|179.2|T2
T30|Western Kiribati|OC|31|65|1.4|173|T30
T31|Central Kiribati|OC|31|62|-2.8|-171.7|T31
T32|Eastern Kiribati|OC|31|61|1.8|-157.3|T32
T33|Banaba Island|OC|31|65|-0.9|169.5|T33
T5|Somalia|AF|37|48|2|45.4|6O T5
T7|San Marino|EU|15|28|44|12.4|T7
T8|Palau|OC|27|64|7.5|134.5|T8
TA|Asiatic Turkey|AS|20|39|39.2|35.6|T(ABC) YM
TA1|European Turkey|EU|20|39|41|29|TA1 TB1 TC1 YM1
TF|Iceland|EU|40|17|64.8|-18.7|TF
TG|Guatemala|NA|7|11|15.5|-90.3|T(DG)
TI|Costa Rica|NA|7|11|10|-84|T(EI)
TI9|Cocos Island|NA|7|11|5.5|-87|TE9 TI9
TJ|Cameroon|AF|36|47|5.4|11.9|TJ
TK|Corsica|EU|15|28|42|9|TK
TL|Central African Republic|AF|36|47|6.8|20.3|TL
TN|Republic of the Congo|AF|36|52|-1|15.4|TN(0123456789)
TR|Gabon|AF|36|52|-0.4|11.7|TR
TT|Chad|AF|36|47|15.8|18.2|TT
TU|Cote d'Ivoire|AF|35|46|7.6|-5.8|TU(0123456789)
TY|Benin|AF|35|46|9.9|2.2|TY
TZ|Mali|AF|35|46|18|-2.6|TZ
UA|European Russia|EU|17|20|53.6|41.4|(RU) R8(FGX) R9(FGX) RA8(FGX) RA9(FGX) RC8(FGX) RC9(FGX) RD8(FGX) RD9(FGX) RE8(FGX) RE9(FGX) RF8(FGX) RF9(FGX) RG8(FGX) RG9(FGX) RI8X RI9X RJ8(FGX) RJ9(FGX) RK8(FGX) RK9(FGX) RL8(FGX) RL9(FGX) RM8(FGX) RM9(FGX) RN8(FGX) RN9(FGX) RO8(FGX) RO9(FGX) RQ8(FGX) RQ9(FGX) RT8(FGX) RT9(FGX) RU8(FGX) RU9(FGX) RV8(FGX) RV9(FGX) RW8(FGX) RW9(FGX) RX8(FGX) RX9(FGX) RY8(FGX) RY9(FGX) RZ8(FGX) RZ9(FGX) U8(FGX) U9(FGX) UA8(FGX) UA9(FGX) UB8(FGX) UB9(FGX) UC8(FGX) UC9(FGX) UD8(FGX) UD9(FGX) UE27 UE8(FGX) UE9(FGX) UF8(FGX) UF9(FGX) UG8(FGX) UG9(FGX) UH8(FGX) UH9(FGX) UI8(FGX) UI9(FGX)
UA2|Kaliningrad|EU|15|29|54.7|20.5|R2(FK) RA2 RC2(FK) RD2(FK) RE2(FK) RF2(FK) RG2(FK) RJ2(FK) RK2(FK) RL2(FK) RM2(FK) RN2(FK) RO2(FK) RQ2(FK) RT2(FK) RU2(FK) RV2(FK) RW2(FK) RX2(FK) RY2(FK) RZ2(FK) U2(FK) UA2 UB2 UC2 UD2 UE2 UF2 UG2 UH2 UI2
UA9|Asiatic Russia|AS|17|30|55.9|84.1|R(089) RA(089) RC(089) RD(089) RE(089) RF(089) RG(089) RI(089) RJ(089) RK(089) RL(089) RM(089) RN(089) RO(089) RQ(089) RT(089) RU(089) RV(089) RW(089) RX(089) RY(089) RZ(089) U(089) UA(089) UB(089) UC(089) UD(089) UE(089) UF(089) UG(089) UH(089) UI(089)
UK|Uzbekistan|AS|17|30|41.4|64|U(JKLM)
UN|Kazakhstan|AS|17|30|48.2|65.2|U(NOPQ)
UR|Ukraine|EU|16|29|50|30|E(MNO) U(5RSTUVWXYZ)
V2|Antigua & Barbuda|NA|8|11|17.1|-61.8|V2
V3|Belize|NA|7|11|17|-88.7|V3
V4|St. Kitts & Nevis|NA|8|11|17.4|-62.8|V4
V5|Namibia|AF|38|57|-22|17|V5
V6|Micronesia|OC|27|65|6.9|158.2|V6
V7|Marshall Islands|OC|31|65|9.1|167.3|V7
V8|Brunei Darussalam|OC|28|54|4.5|114.6|V8
VE|Canada|NA|5|9|44.4|-78.8|C(FGJK) CH(12) CI(012) CY(12) CZ(012) V(ABCEGX) VD(12) VF(12) VO(12) VY(0129) XJ(12) XK(012) X(LM) XN(12) XO(012)
VK|Australia|OC|30|59|-23.7|132.3|AX V(IJKL)
VK9C|Cocos (Keeling) Islands|OC|29|54|-12.2|96.8|AX9(CY) VI9(CY) VK9(CY) VK9FC VK9KC VK9ZY VZ9Y
VK9L|Lord Howe Island|OC|30|60|-31.6|159.1|VK9FL
VK9M|Mellish Reef|OC|30|56|-17.4|155.8|AX9M VI9M VK9M VZ9M
VK9N|Norfolk Island|OC|32|60|-29|167.9|AX9 VI9 VK9
VK9W|Willis Island|OC|30|55|-16.2|150|AX9(WZ) VI9(WZ) VK9FW VK9(WZ) VZ9W
VK9X|Christmas Island|OC|29|54|-10.5|105.6|AX9X VI9X VK9FX VK9KX VK9X VZ9X
VP2E|Anguilla|NA|8|11|18.2|-63|VP2E
VP2M|Montserrat|NA|8|11|16.8|-62.2|VP2M
VP2V|British Virgin Islands|NA|8|11|18.3|-64.8|VP2V
VP5|Turks & Caicos Islands|NA|8|11|21.8|-71.8|VP5 VQ5
VP6|Pitcairn Island|OC|32|63|-25.1|-130.1|VP6
VP8|Falkland Islands|SA|13|16|-51.6|-58.7|VP8
VP8/g|South Georgia Island|SA|13|73|-54.5|-37.1|VP0G
VP8/h|South Shetland Islands|SA|13|73|-62.1|-58.7|CE9 XR9
VP8/s|South Sandwich Islands|SA|13|73|-58.4|-26.3|VP0S
VP9|Bermuda|NA|5|11|32.3|-64.7|VP9
VQ9|Chagos Islands|AF|39|41|-7.3|72.4|VQ9
VR|Hong Kong|AS|24|44|22.3|114.2|VR
VU|India|AS|22|41|22.5|77.6|8(TUVWXY) A(TUVW) V(TUVW)
VU4|Andaman & Nicobar Is.|AS|26|49|12.4|92.8|VU4
VU7|Lakshadweep Islands|AS|22|41|11.2|72.8|VU7
XE|Mexico|NA|6|10|21.3|-100.2|4(ABC) 6(DEFGHIJ) X(ABCDEFGHI)
XF4|Revillagigedo|NA|6|10|18.8|-111|4A4 4B4 4C4 6D4 6E4 6F4 6G4 6H4 6I4 6J4 XA4 XB4 XC4 XD4 XE4 XF4 XG4 XH4 XI4
XT|Burkina Faso|AF|35|46|12|-2|XT
XU|Cambodia|AS|26|49|12.9|105.1|XU
XW|Laos|AS|26|49|18.2|104.5|XW
XX9|Macao|AS|24|44|22.1|113.5|XX9
XZ|Myanmar|AS|26|49|20|96.4|X(YZ)
YA|Afghanistan|AS|21|40|34.7|65.8|T6 YA
YB|Indonesia|OC|28|54|-7.3|109.9|7(ABCDEFGHI) 8(ABCDEFGHI) P(KLMNO) Y(BCDEFGH)
YI|Iraq|AS|21|39|33.9|42.8|HN(0123456789) YI
YJ|Vanuatu|OC|32|56|-17.7|168.4|YJ
YK|Syria|AS|20|39|35.4|38.2|6C YK
YL|Latvia|EU|15|29|57|24.6|YL
YN|Nicaragua|NA|7|11|12.9|-85|H(67T) YN
YO|Romania|EU|20|28|45.8|24.7|Y(OPQR)
YS|El Salvador|NA|7|11|14|-89|HU YS
YU|Serbia|EU|15|28|44|21|Y(TU)
YV|Venezuela|SA|9|12|8|-66|4M Y(VWXY)
YV0|Aves Island|NA|8|11|15.7|-63.6|4M0 YV0 YW0 YX0 YY0
Z2|Zimbabwe|AF|38|53|-18|31|Z2
Z3|North Macedonia|EU|15|28|41.6|21.6|Z3
Z6|Republic of Kosovo|EU|15|28|42.7|21.2|Z6
Z8|Republic of South Sudan|AF|34|48|4.8|31.6|Z8
ZA|Albania|EU|15|28|41|20|ZA
ZB|Gibraltar|EU|14|37|36.1|-5.4|Z(BG)
ZC4|UK Base Areas on Cyprus|AS|20|39|35.3|33.6|ZC4
ZD7|St. Helena|AF|36|66|-16|-5.7|ZD7
ZD8|Ascension Island|AF|36|66|-7.9|-14.4|ZD8
ZD9|Tristan da Cunha & Gough Islands|AF|38|66|-37.1|-12.3|ZD9
ZF|Cayman Islands|NA|8|11|19.3|-81.2|ZF
ZK3|Tokelau Islands|OC|31|62|-9.4|-171.2|ZK3
ZL|New Zealand|OC|32|60|-39|174.5|Z(KLM) ZL50
ZL7|Chatham Islands|OC|32|60|-43.9|-176.5|ZL7 ZM7
ZL8|Kermadec Islands|OC|32|60|-29.2|-177.9|ZL8 ZM8
ZL9|N.Z. Subantarctic Is.|OC|32|60|-51.6|167.6|ZL9
ZP|Paraguay|SA|11|14|-25.3|-57.7|ZP
ZS|South Africa|AF|38|57|-29.1|22.6|H5 S(48) V9 Z(RSTU)
ZS8|Pr. Edward & Marion Is.|AF|38|57|-46.9|37.7|ZR8 ZS8 ZT8 ZU8
"""


def _expand(s):
    for tok in s.split():
        if "(" in tok:
            base, last = tok[:-1].split("(")
            for ch in last:
                yield base + ch
        else:
            yield tok


ENTITIES = []           # (main prefix, name, continent, cq, itu, lat, lon)
PREFIXES = {}           # prefix -> index into ENTITIES
for _line in TABLE.splitlines():
    _p = _line.split("|")
    if len(_p) == 8:
        for _x in _expand(_p[7]):
            PREFIXES[_x] = len(ENTITIES)
        ENTITIES.append((_p[0], _p[1], _p[2], int(_p[3]), int(_p[4]), float(_p[5]), float(_p[6])))

# The big countries: a better point per call area digit (approximate centres).
CALL_AREAS = {
    "United States": {"1": (43, -72), "2": (43, -75), "3": (40, -77), "4": (35, -82), "5": (33, -96),
                      "6": (37, -120), "7": (43, -114), "8": (40, -83), "9": (42, -89), "0": (42, -97)},
    "Canada": {"1": (45, -64), "2": (47, -72), "3": (45, -79), "4": (51, -98), "5": (52, -106),
               "6": (53, -114), "7": (51, -122), "9": (46, -66)},
    "Australia": {"1": (-35, 149), "2": (-33, 149), "3": (-37, 145), "4": (-23, 148), "5": (-33, 138),
                  "6": (-31, 117), "7": (-42, 147), "8": (-15, 132)},
}
