"""Ham Toolkit - tables: bands, band plan, services, cables, presets, beacons, cores..."""

# IARU Region 1 amateur bands (MHz). National allocations differ - check your licence.
BANDS = (
    ("2200m", 0.1357, 0.1378), ("630m", 0.472, 0.479), ("160m", 1.810, 2.000),
    ("80m", 3.500, 3.800), ("60m", 5.3515, 5.3665), ("40m", 7.000, 7.200),
    ("30m", 10.100, 10.150), ("20m", 14.000, 14.350), ("17m", 18.068, 18.168),
    ("15m", 21.000, 21.450), ("12m", 24.890, 24.990), ("10m", 28.000, 29.700),
    ("6m", 50.000, 52.000), ("4m", 70.000, 70.500), ("2m", 144.000, 146.000),
    ("70cm", 430.000, 440.000), ("23cm", 1240.0, 1300.0), ("13cm", 2300.0, 2450.0),
)

# IARU Region 1 band plan, simplified to the main segments (MHz). Many national plans
# differ in detail (and 60m / 4m / 70cm / 13cm vary a lot): check your own licence.
CW, DIG, SSB, FM, BCN, SAT, ALL = "CW", "Digital", "SSB / phone", "FM", "Beacons", "Satellite", "All modes"
BANDPLAN = {
    "160m": ((1.810, 1.838, CW), (1.838, 1.843, DIG), (1.843, 2.000, SSB)),
    "80m": ((3.500, 3.570, CW), (3.570, 3.600, DIG), (3.600, 3.800, SSB)),
    "60m": ((5.3515, 5.354, CW), (5.354, 5.366, ALL), (5.366, 5.3665, "Weak signal")),
    "40m": ((7.000, 7.040, CW), (7.040, 7.060, DIG), (7.060, 7.200, SSB)),
    "30m": ((10.100, 10.130, CW), (10.130, 10.150, DIG)),
    "20m": ((14.000, 14.070, CW), (14.070, 14.099, DIG), (14.099, 14.101, BCN), (14.101, 14.350, SSB)),
    "17m": ((18.068, 18.095, CW), (18.095, 18.109, DIG), (18.109, 18.111, BCN), (18.111, 18.168, SSB)),
    "15m": ((21.000, 21.070, CW), (21.070, 21.149, DIG), (21.149, 21.151, BCN), (21.151, 21.450, SSB)),
    "12m": ((24.890, 24.915, CW), (24.915, 24.929, DIG), (24.929, 24.931, BCN), (24.931, 24.990, SSB)),
    "10m": ((28.000, 28.070, CW), (28.070, 28.190, DIG), (28.190, 28.225, BCN), (28.225, 29.000, SSB),
            (29.000, 29.200, ALL), (29.200, 29.300, DIG), (29.300, 29.510, SAT), (29.510, 29.700, FM)),
    "6m": ((50.000, 50.100, CW), (50.100, 50.400, SSB), (50.400, 50.500, BCN), (50.500, 52.000, ALL)),
    "4m": ((70.000, 70.500, ALL),),
    "2m": ((144.000, 144.025, SAT), (144.025, 144.150, CW), (144.150, 144.400, SSB), (144.400, 144.490, BCN),
           (144.490, 144.794, ALL), (144.794, 144.990, DIG), (144.990, 145.194, "FM repeater in"),
           (145.194, 145.594, "FM simplex"), (145.594, 145.800, "FM repeater out"), (145.800, 146.000, SAT)),
    "70cm": ((430.000, 432.000, ALL), (432.000, 432.100, CW), (432.100, 432.400, SSB), (432.400, 432.490, BCN),
             (432.490, 433.000, ALL), (433.000, 433.400, "FM repeater in"), (433.400, 434.000, "FM simplex"),
             (434.000, 435.000, ALL), (435.000, 438.000, SAT), (438.000, 440.000, "FM / digital / ATV")),
    "23cm": ((1240.0, 1296.0, ALL), (1296.0, 1296.150, CW), (1296.150, 1296.800, SSB),
             (1296.800, 1296.994, BCN), (1296.994, 1300.0, ALL)),
    "13cm": ((2300.0, 2450.0, ALL),),
}
MODE_COLOR = {CW: "teal", DIG: "purple", SSB: "ice", BCN: "warn", SAT: "magenta", ALL: "dim",
              "Weak signal": "warn"}

# Non-amateur services a harmonic could land in (MHz) - the ones worth a warning.
SERVICES = (
    (0.5265, 1.6065, "MW broadcast"), (5.900, 6.200, "SW broadcast 49m"), (7.200, 7.450, "SW broadcast 41m"),
    (9.400, 9.900, "SW broadcast 31m"), (11.600, 12.100, "SW broadcast 25m"),
    (13.570, 13.870, "SW broadcast 22m"), (15.100, 15.800, "SW broadcast 19m"),
    (17.480, 17.900, "SW broadcast 16m"), (21.450, 21.850, "SW broadcast 13m"),
    (25.670, 26.100, "SW broadcast 11m"), (26.965, 27.405, "CB 27 MHz"),
    (87.5, 108.0, "FM broadcast"), (108.0, 117.975, "aero radionav (VOR/ILS)"),
    (117.975, 137.0, "airband"), (137.0, 138.0, "weather satellites"), (156.0, 162.05, "marine VHF"),
    (174.0, 240.0, "DAB / TV band III"), (433.05, 434.79, "ISM 433"), (446.0, 446.2, "PMR446"),
    (380.0, 400.0, "TETRA emergency"), (470.0, 694.0, "DVB-T television"),
    (703.0, 733.0, "5G 700 uplink"), (758.0, 788.0, "5G 700 downlink"), (791.0, 821.0, "LTE 800 downlink"), (832.0, 862.0, "LTE 800 uplink"),
    (863.0, 870.0, "ISM / LoRa 868"), (880.0, 915.0, "GSM 900 uplink"), (925.0, 960.0, "GSM 900 downlink"),
    (1088.0, 1092.0, "ADS-B 1090"), (1164.0, 1215.0, "GNSS L5 / E5"), (1559.0, 1610.0, "GNSS L1 (GPS)"),
    (1452.0, 1492.0, "4G/5G 1500 downlink"), (1710.0, 1785.0, "LTE 1800 uplink"),
    (1805.0, 1880.0, "LTE 1800 downlink"), (1920.0, 1980.0, "LTE 2100 uplink"), (2110.0, 2170.0, "LTE 2100 downlink"),
    (2400.0, 2483.5, "Wi-Fi / Bluetooth 2.4"), (2500.0, 2690.0, "LTE 2600"), (3400.0, 3800.0, "5G n78"),
    (5150.0, 5850.0, "Wi-Fi 5 GHz"),
)

ANT_TYPES = ("Dipole", "Ground plane", "5/8 vertical", "J-pole")

# Matched loss in dB/100 m at (MHz, dB) points - typical catalogue figures, interpolated
# log-log. Real cable varies by maker and age: treat as a guide, check your datasheet.
CABLES = (
    ("RG-174", 0.66, ((10, 10.8), (50, 19.0), (100, 27.6), (200, 41.0), (400, 62.3), (1000, 111.6))),
    ("RG-58", 0.66, ((10, 4.6), (50, 10.8), (100, 16.1), (200, 24.0), (400, 36.7), (1000, 65.6))),
    ("RG-8X", 0.82, ((10, 3.6), (50, 8.2), (100, 12.1), (200, 17.7), (400, 26.2), (1000, 44.3))),
    ("RG-213", 0.66, ((10, 2.0), (50, 4.6), (100, 6.6), (200, 9.8), (400, 14.8), (1000, 26.2))),
    ("Aircell 7", 0.83, ((10, 2.1), (28, 3.5), (100, 6.6), (144, 7.9), (432, 14.1), (1296, 26.1), (2400, 37.0))),
    ("LMR-400", 0.85, ((30, 2.2), (50, 3.0), (150, 4.9), (220, 5.9), (450, 8.9), (900, 12.8), (1500, 16.7), (2400, 21.7))),
    ("Ecoflex 10", 0.86, ((10, 1.2), (28, 2.1), (144, 4.8), (432, 8.9), (1296, 16.5), (2400, 23.5))),
    ("Ecoflex 15", 0.86, ((10, 0.9), (28, 1.5), (144, 3.4), (432, 6.1), (1296, 11.4), (2400, 16.5))),
)

# Useful spots for the [P] key (MHz). EU / IARU Region 1 values.
PRESETS = (
    ("FT8 40m", 7.074), ("20m FT8", 14.074), ("10m FT8", 28.074), ("10m FM call", 29.600), ("CB ch 19", 27.185),
    ("6m SSB call", 50.150), ("Airband guard", 121.500), ("2m SSB call", 144.300), ("APRS Europe", 144.800),
    ("2m FM call", 145.500), ("ISS voice down", 145.800), ("ISS APRS", 145.825), ("Marine ch 16", 156.800),
    ("70cm FM call", 433.500), ("LoRa 433", 433.775), ("PMR446 ch 1", 446.00625), ("Meshtastic EU868", 869.525),
    ("MeshCore EU", 869.618), ("ADS-B", 1090.0), ("GPS L1", 1575.42), ("QO-100 uplink", 2400.05),
    ("Wi-Fi 2.4 ch 6", 2437.0), ("Wi-Fi 5 ch 36", 5180.0), ("QO-100 downlink", 10489.55),
)

# NCDXF / IARU International Beacon Project, in slot order. The last item is False for the
# beacons the project itself listed as off the air in December 2026.
BEACON_FREQS = ((14.100, "20m"), (18.110, "17m"), (21.150, "15m"), (24.930, "12m"), (28.200, "10m"))
BEACONS = (
    ("4U1UN", "New York (UN)", "FN30as", False), ("VE8AT", "Inuvik, Canada", "CP38gh", False),
    ("W6WX", "California", "CM97bd", True), ("KH6RS", "Hawaii", "BL10ts", True),
    ("ZL6B", "New Zealand", "RE78tw", True), ("VK6RBP", "W. Australia", "OF87av", True),
    ("JA2IGY", "Japan", "PM84jk", True), ("RR9O", "Novosibirsk", "NO14kx", True),
    ("VR2B", "Hong Kong", "OL72bg", False), ("4S7B", "Sri Lanka", "MJ96wv", True),
    ("ZS6DN", "South Africa", "KG44dc", True), ("5Z4B", "Kenya", "KI88ks", False),
    ("4X6TU", "Israel", "KM72jb", True), ("OH2B", "Finland", "KP20eh", True),
    ("CS3B", "Madeira", "IM12or", True), ("LU4AA", "Buenos Aires", "GF05tj", True),
    ("OA4B", "Lima, Peru", "FH17mw", True), ("YV5B", "Caracas", "FJ69cc", False),
)

# name, SF, bandwidth kHz, coding rate denominator (4/x)
LORA_PRESETS = (
    ("Custom", 0, 0, 0),
    ("MT LongFast", 11, 250.0, 5), ("MT LongModerate", 11, 125.0, 8), ("MT LongTurbo", 11, 500.0, 8),
    ("MT MediumSlow", 10, 250.0, 5), ("MT MediumFast", 9, 250.0, 5), ("MT ShortSlow", 8, 250.0, 5),
    ("MT ShortFast", 7, 250.0, 5), ("MT ShortTurbo", 7, 500.0, 5),
    ("MeshCore EU narrow", 8, 62.5, 8), ("MeshCore US", 7, 62.5, 5),
)
LORA_BWS = ("62.5", "125", "250", "500")

SATS = (
    ("QO-100 (ham)", 25.9), ("Astra 28.2E", 28.2), ("Astra 19.2E", 19.2), ("Hot Bird 13E", 13.0),
    ("Eutelsat 9E", 9.0), ("Hispasat 30W", -30.0), ("Custom", None),
)

# Toroids: name, AL (nH per turn squared), OD, ID, height (mm), ferrite?, useful range (MHz)
CORES = (
    ("T37-2 red", 4.0, 9.5, 5.2, 3.3, False, "1-30"), ("T37-6 yellow", 3.0, 9.5, 5.2, 3.3, False, "10-50"),
    ("T50-2 red", 4.9, 12.7, 7.7, 4.8, False, "1-30"), ("T50-6 yellow", 4.0, 12.7, 7.7, 4.8, False, "10-50"),
    ("T68-2 red", 5.7, 17.5, 9.4, 4.8, False, "1-30"), ("T68-6 yellow", 4.7, 17.5, 9.4, 4.8, False, "10-50"),
    ("T80-2 red", 5.5, 20.2, 12.6, 6.4, False, "1-30"), ("T106-2 red", 13.5, 26.9, 14.5, 11.1, False, "1-30"),
    ("T130-2 red", 11.0, 33.0, 19.8, 11.1, False, "1-30"), ("T200-2 red", 12.0, 50.8, 31.8, 14.0, False, "1-30"),
    ("FT50-43", 440.0, 12.7, 7.2, 4.8, True, "wideband"), ("FT82-43", 470.0, 21.0, 13.1, 6.4, True, "wideband"),
    ("FT114-43", 510.0, 29.0, 19.0, 7.5, True, "wideband"), ("FT140-43", 885.0, 35.6, 23.0, 12.7, True, "wideband"),
    ("FT240-43", 1075.0, 61.0, 35.6, 12.7, True, "wideband"), ("FT50-61", 68.0, 12.7, 7.2, 4.8, True, "HF"),
    ("FT114-61", 79.0, 29.0, 19.0, 7.5, True, "HF"), ("FT240-61", 170.0, 61.0, 35.6, 12.7, True, "HF"),
)

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....",
    "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.",
    "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.", ".": ".-.-.-", ",": "--..--",
    "?": "..--..", "/": "-..-.", "=": "-...-", "+": ".-.-.", "-": "-....-",
}
KOCH = "KMRSUAPTLOWINJEF0YVG5Q9ZH38B427C1D6X"

PHONETIC = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/", (
    "Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa "
    "Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu Zero One Two Three Four Five "
    "Six Seven Eight Nine Stroke").split()))
QCODES = (
    ("QRG", "exact frequency"), ("QRL", "are you busy? / in use"), ("QRM", "man-made interference"),
    ("QRN", "static / natural noise"), ("QRO", "increase power"), ("QRP", "low power (5 W CW)"),
    ("QRQ", "send faster"), ("QRS", "send slower"), ("QRT", "stop sending / closing down"),
    ("QRV", "I am ready"), ("QRX", "stand by"), ("QRZ", "who is calling me?"),
    ("QSB", "fading"), ("QSK", "full break-in"), ("QSL", "I acknowledge receipt"),
    ("QSO", "a contact"), ("QSP", "I will relay"), ("QSY", "change frequency"),
    ("QTC", "messages to send"), ("QTH", "my location is"), ("QTR", "exact time"),
)
CTCSS = (67.0, 69.3, 71.9, 74.4, 77.0, 79.7, 82.5, 85.4, 88.5, 91.5, 94.8, 97.4, 100.0, 103.5, 107.2, 110.9,
         114.8, 118.8, 123.0, 127.3, 131.8, 136.5, 141.3, 146.2, 151.4, 156.7, 162.2, 167.9, 173.8, 179.9,
         186.2, 192.8, 203.5, 210.7, 218.1, 225.7, 233.6, 241.8, 250.3)
CWABBR = (
    ("CQ", "calling any station"), ("DE", "from (this is)"), ("K", "go ahead, anyone"), ("KN", "go ahead, only you"),
    ("SK", "end of contact"), ("AR", "end of message"), ("BT", "break / new thought (=)"), ("R", "received"),
    ("TU", "thank you"), ("73", "best regards"), ("88", "love and kisses"), ("5NN", "599 report"),
    ("ANT", "antenna"), ("RIG", "radio"), ("WX", "weather"), ("HR", "here"),
    ("UR", "your"), ("PSE", "please"), ("AGN", "again"), ("OM", "old man (operator)"),
    ("YL", "young lady (operator)"), ("FB", "fine business"), ("HI", "laughter"), ("ES", "and"),
)
RST = (
    ("R1", "unreadable"), ("R2", "barely readable"), ("R3", "readable with difficulty"),
    ("R4", "readable, almost no difficulty"), ("R5", "perfectly readable"),
    ("S1", "faint, barely perceptible"), ("S3", "weak"), ("S5", "fairly good"), ("S7", "moderately strong"),
    ("S9", "extremely strong"), ("T1", "very rough tone"), ("T5", "filtered, strong ripple"), ("T9", "perfect tone"),
)
# ADIF mode, default report
LOG_MODES = (("SSB", "59"), ("CW", "599"), ("FM", "59"), ("FT8", "-10"), ("RTTY", "599"), ("AM", "59"),
             ("DIGITALVOICE", "59"))

# World Magnetic Model 2025 (NOAA / BGS, public domain), valid 2025.0 - 2030.0:
# n,m,g,h,dg/dt,dh/dt (nT and nT per year)
WMM2025 = """\
1,0,-29351.8,0,12,0 1,1,-1410.8,4545.4,9.7,-21.5 2,0,-2556.6,0,-11.6,0 2,1,2951.1,-3133.6,-5.2,-27.7
2,2,1649.3,-815.1,-8,-12.1 3,0,1361,0,-1.3,0 3,1,-2404.1,-56.6,-4.2,4 3,2,1243.8,237.5,0.4,-0.3
3,3,453.6,-549.5,-15.6,-4.1 4,0,895,0,-1.6,0 4,1,799.5,278.6,-2.4,-1.1 4,2,55.7,-133.9,-6,4.1
4,3,-281.1,212,5.6,1.6 4,4,12.1,-375.6,-7,-4.4 5,0,-233.2,0,0.6,0 5,1,368.9,45.4,1.4,-0.5
5,2,187.2,220.2,0,2.2 5,3,-138.7,-122.9,0.6,0.4 5,4,-142,43,2.2,1.7 5,5,20.9,106.1,0.9,1.9 6,0,64.4,0,-0.2,0
6,1,63.8,-18.4,-0.4,0.3 6,2,76.9,16.8,0.9,-1.6 6,3,-115.7,48.8,1.2,-0.4 6,4,-40.9,-59.8,-0.9,0.9
6,5,14.9,10.9,0.3,0.7 6,6,-60.7,72.7,0.9,0.9 7,0,79.5,0,-0,0 7,1,-77,-48.9,-0.1,0.6 7,2,-8.8,-14.4,-0.1,0.5
7,3,59.3,-1,0.5,-0.8 7,4,15.8,23.4,-0.1,0 7,5,2.5,-7.4,-0.8,-1 7,6,-11.1,-25.1,-0.8,0.6 7,7,14.2,-2.3,0.8,-0.2
8,0,23.2,0,-0.1,0 8,1,10.8,7.1,0.2,-0.2 8,2,-17.5,-12.6,0,0.5 8,3,2,11.4,0.5,-0.4 8,4,-21.7,-9.7,-0.1,0.4
8,5,16.9,12.7,0.3,-0.5 8,6,15,0.7,0.2,-0.6 8,7,-16.8,-5.2,-0,0.3 8,8,0.9,3.9,0.2,0.2 9,0,4.6,0,-0,0
9,1,7.8,-24.8,-0.1,-0.3 9,2,3,12.2,0.1,0.3 9,3,-0.2,8.3,0.3,-0.3 9,4,-2.5,-3.3,-0.3,0.3 9,5,-13.1,-5.2,0,0.2
9,6,2.4,7.2,0.3,-0.1 9,7,8.6,-0.6,-0.1,-0.2 9,8,-8.7,0.8,0.1,0.4 9,9,-12.9,10,-0.1,0.1 10,0,-1.3,0,0.1,0
10,1,-6.4,3.3,0,0 10,2,0.2,0,0.1,-0 10,3,2,2.4,0.1,-0.2 10,4,-1,5.3,-0,0.1 10,5,-0.6,-9.1,-0.3,-0.1
10,6,-0.9,0.4,0,0.1 10,7,1.5,-4.2,-0.1,0 10,8,0.9,-3.8,-0.1,-0.1 10,9,-2.7,0.9,-0,0.2 10,10,-3.9,-9.1,-0,-0
11,0,2.9,0,0,0 11,1,-1.5,0,-0,-0 11,2,-2.5,2.9,0,0.1 11,3,2.4,-0.6,0,-0 11,4,-0.6,0.2,0,0.1
11,5,-0.1,0.5,-0.1,-0 11,6,-0.6,-0.3,0,-0 11,7,-0.1,-1.2,-0,0.1 11,8,1.1,-1.7,-0.1,-0 11,9,-1,-2.9,-0.1,0
11,10,-0.2,-1.8,-0.1,0 11,11,2.6,-2.3,-0.1,0 12,0,-2,0,0,0 12,1,-0.2,-1.3,0,-0 12,2,0.3,0.7,-0,0
12,3,1.2,1,-0,-0.1 12,4,-1.3,-1.4,-0,0.1 12,5,0.6,-0,-0,-0 12,6,0.6,0.6,0.1,-0 12,7,0.5,-0.1,-0,-0
12,8,-0.1,0.8,0,0 12,9,-0.4,0.1,0,-0 12,10,-0.2,-1,-0.1,-0 12,11,-1.3,0.1,-0,0 12,12,-0.7,0.2,-0.1,-0.1
"""
