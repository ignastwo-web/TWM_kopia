# Kody WITS, które różnią się od ISO3 używanych w CEPII.
WITS_CODES = {
    "ROM": "ROU",
    "SER": "SRB",
    "SUD": "SDN",
    "ZAR": "COD",
    "MNT": "MNE",
    "TMP": "TLS",
    "OAS": "TWN",
}

# Nazwy krajów w tabelach WTO, które różnią się od nazw w WITS.
WTO_NAMES = {
    "European Union": "EU",
    "Bahrain, Kingdom of": "BHR",
    "Chinese Taipei": "TWN",
    "Taipei, Chinese": "TWN",
    "Egypt": "EGY",
    "Former Yugoslav Republic of Macedonia": "MKD",
    "Iran, Islamic Republic of": "IRN",
    "Korea, Democratic People's Republic of": "PRK",
    "Korea, Republic of": "KOR",
    "Kuwait, the State of": "KWT",
    "Libyan Arab Jamahiriya": "LBY",
    "Liechtenstein": "LIE",
    "Macao, China": "MAC",
    "Saudi Arabia, Kingdom of": "SAU",
    "Serbia": "SRB",
    "Serbia and Montenegro": "SCG",
    "Türkiye": "TUR",
    "Venezuela, Bolivarian Republic of": "VEN",
    "Viet Nam": "VNM",
    "Yugoslavia, Socialist Federal Republic of": "SRB",
}

# Unia celna prowadzi jedną politykę antydumpingową, więc sprawy jej organu przypisujemy każdemu członkowi.
# Rada Współpracy Zatoki Perskiej wszczęła pierwsze postępowanie dopiero w 2015 r., więc jej nie uwzględniamy.
UNIONS = {
    "EU": [
        "AUT",
        "BEL",
        "BGR",
        "HRV",
        "CYP",
        "CZE",
        "DNK",
        "EST",
        "FIN",
        "FRA",
        "DEU",
        "GRC",
        "HUN",
        "IRL",
        "ITA",
        "LVA",
        "LTU",
        "LUX",
        "MLT",
        "NLD",
        "POL",
        "PRT",
        "ROU",
        "SVK",
        "SVN",
        "ESP",
        "SWE",
        "GBR",
    ],
    "ZAF": ["ZAF", "BWA", "LSO", "NAM", "SWZ"],  # SACU
    "RUS": ["RUS", "BLR", "KAZ", "ARM", "KGZ"],  # Unia Eurazjatycka
}

# Organ AD każdego członka unii celnej. Pozostałe kraje są własnym organem.
AUTHORITY = {member: auth for auth, members in UNIONS.items() for member in members}
