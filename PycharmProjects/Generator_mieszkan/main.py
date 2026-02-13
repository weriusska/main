import random
from faker import Faker
fake = Faker('pl_PL')

def remove_polish_letters(text):
    polish_to_english = {
        'ą': 'a', 'Ą': 'A',
        'ć': 'c', 'Ć': 'C',
        'ę': 'e', 'Ę': 'E',
        'ł': 'l', 'Ł': 'L',
        'ń': 'n', 'Ń': 'N',
        'ó': 'o', 'Ó': 'O',
        'ś': 's', 'Ś': 'S',
        'ź': 'z', 'Ź': 'Z',
        'ż': 'z', 'Ż': 'Z'
    }
    translation_table = str.maketrans(polish_to_english)
    return text.translate(translation_table)

miasta =["katowice","gliwice","warszawa","krakow","poznan","gdansk","gdynia","wroclaw","lodz","torun"]

# Słownik z dzielnicami (bez polskich znaków)
dzielnice = {
    "katowice": [
        "Srodmiescie", "Ligota-Panewniki", "Zaleze", "Osiedle Tysiaclecia",
        "Dab", "Welnowiec-Jozefowiec", "Bogucice", "Szopienice-Burowiec",
        "Giszowiec", "Nikiszowiec", "Murcki", "Kostuchna", "Podlesie"
    ],
    "gliwice": [
        "Srodmiescie", "Labedy", "Trynek", "Sosnica", "Kopanina",
        "Zerniki", "Wojtowa Wies", "Obroncow Pokoju", "Bojkow",
        "Czechowice", "Pyskowice", "Stare Gliwice"
    ],
    "warszawa": [
        "Mokotow", "Praga-Polnoc", "Praga-Poludnie", "Ursynow", "Wola",
        "Bielany", "Srodmiescie", "Zoliborz", "Ochota", "Wawer",
        "Wilanow", "Targowek", "Bemowo", "Ursus", "Wlochy"
    ],
    "krakow": [
        "Stare Miasto", "Grzegorzki", "Pradnik Czerwony", "Pradnik Bialy",
        "Krowodrza", "Bronowice", "Zwierzyniec", "Debniki", "Lagiewniki",
        "Swoszowice", "Podgorze", "Biezanow", "Nowa Huta"
    ],
    "poznan": [
        "Stare Miasto", "Wilda", "Lazarz", "Gorczyn", "Jezyce",
        "Grunwald", "Piatkowo", "Winogrady", "Rataje", "Debiec",
        "Chartowo", "Antoninek", "Marlewo", "Naramowice"
    ],
    "gdansk": [
        "Srodmiescie", "Wrzeszcz", "Oliwa", "Przymorze", "Chelm",
        "Orunia", "Nowy Port", "Brzezno", "Zaspa", "Jasien",
        "Kokoszki", "VII Dwor", "Aniolki", "Letnica"
    ],
    "gdynia": [
        "Srodmiescie", "Oksywie", "Obluze", "Pogorze", "Dzialki Lesne",
        "Chylonia", "Leszczynki", "Grabowek", "Dabrowa", "Witomino",
        "Wzgorze Sw. Maksymiliana", "Redlowo", "Orlowo", "Maly Kack"
    ],
    "wroclaw": [
        "Stare Miasto", "Krzyki", "Psie Pole", "Fabryczna", "Srodmiescie",
        "Karlowice", "Oporow", "Biskupin", "Sepolno", "Borek",
        "Gaj", "Tarnogaj", "Lesnica", "Pracze Odrzanskie"
    ],
    "lodz": [
        "Srodmiescie", "Baluty", "Widzew", "Gorna", "Polesie",
        "Zaleze", "Retkinia", "Teofilow", "Radogoszcz", "Chojny",
        "Dabrowa", "Janow", "Olechow", "Marysin"
    ],
    "torun": [
        "Stare Miasto", "Bydgoskie Przedmiescie", "Jakubskie Przedmiescie",
        "Chelminskie Przedmiescie", "Rynek Nowomiejski", "Katarzynka",
        "Rubinkowo", "Na Skarpie", "Czerniewice", "Koniuchy", "Grebocin",
        "Barbarka", "Podgorz", "Rudak"
    ]
}

typy = ["W","B","S","G"]
typy_mieszkan = ["B","K","A","L"]
stan = ["R","D","Z","P"]

domy = ["maly","sredni","duzy","bduzy"]
mieszkania = ["kawalerka","male","srednie","duze"]

typy_domow = {
    "maly": {
        "metraz" : (60,100),
        "cena_za_m2_domu" : (8000, 12000),
        "cena_za_m2_dzialki" : (500,1000),
        "stosunek_dzialki" : (3,5),
        "ilosc_pokoi" : (2,3),
        "ilosc_lazienek" : (1,1),
        "pietra" : (1,1),
        "stopien_zabudowy" : (random.choice(typy)),
        "stan" : (random.choice(stan)),
        "garaz" : (0,1),
        "basen" : (0,0)
        },
    "sredni": {
        "metraz" : (100,150),
        "cena_za_m2_domu" : (7000, 10000),
        "cena_za_m2_dzialki" : (400,800),
        "stosunek_dzialki" : (4,6),
        "ilosc_pokoi" : (3,4),
        "ilosc_lazienek" : (1,2),
        "pietra" : (1,2),
        "stopien_zabudowy" : (random.choice(typy)),
        "stan" : (random.choice(stan)),
        "garaz" : (1,1),
        "basen" : (0,0)
        },
    "duzy": {
        "metraz" : (150,250),
        "cena_za_m2_domu" : (6000, 9000),
        "cena_za_m2_dzialki" : (300,600),
        "stosunek_dzialki" : (5,8),
        "ilosc_pokoi" : (4,5),
        "ilosc_lazienek" : (2,3),
        "pietra" : (2,2),
        "stopien_zabudowy" : (random.choice(typy)),
        "stan" : (random.choice(["P","Z"])),
        "garaz" : (1,2),
        "basen" : (0,1)
        },
    "bduzy": {
        "metraz" : (250,400),
        "cena_za_m2_domu" : (8000, 15000),
        "cena_za_m2_dzialki" : (1000,2000),
        "stosunek_dzialki" : (8,12),
        "ilosc_pokoi" : (5,7),
        "ilosc_lazienek" : (3,5),
        "pietra" : (2,4),
        "stopien_zabudowy" : "W",
        "stan": "P",
        "garaz" : (2,3),
        "basen" : (1,1)
        },
}

typy_mieszkan = {
    "kawalerka": {
        "metraz" : (20,35),
        "cena_za_m2_domu" : (10000, 15000),
        "ilosc_pokoi" : (1,1),
        "ilosc_lazienek" : (1,1),
        "stopien_zabudowy" : (random.choice(typy_mieszkan)),
        "winda" : (0,1),
        "miejsce_parkingowe": (0,1),
        "balkon": (0,1),
        "pietro" : (1,6),
        "stan" : (random.choice(["R","D","Z"])),
    },
    "male": {
        "metraz" : (35,50),
        "cena_za_m2_domu" : (9000, 13000),
        "ilosc_pokoi" : (1,2),
        "ilosc_lazienek" : (1,1),
        "stopien_zabudowy" : (random.choice(typy_mieszkan)),
        "winda" : (0,1),
        "miejsce_parkingowe": (0,1),
        "balkon": (0,1),
        "pietro" : (1,10),
        "stan" : (random.choice(["R","D","Z"])),
    },
    "srednie": {
        "metraz" : (50,70),
        "cena_za_m2_domu" : (8000, 11000),
        "ilosc_pokoi" : (2,3),
        "ilosc_lazienek" : (1,2),
        "stopien_zabudowy" : (random.choice(typy_mieszkan)),
        "winda" : (0,1),
        "miejsce_parkingowe": (0,1),
        "balkon": (1,1),
        "pietro" : (1,15),
        "stan" : (random.choice(["R","D","Z"])),
    },
    "duze": {
        "metraz" : (70,120),
        "cena_za_m2_domu" : (7000, 10000),
        "ilosc_pokoi" : (3,4),
        "ilosc_lazienek" : (2,2),
        "stopien_zabudowy" : (["A", "L", "K"]),
        "winda" : (1,1),
        "miejsce_parkingowe": (1,2),
        "balkon": (1,1),
        "pietro" : (7, 15),
        "stan" : (random.choice(["D","Z"])),
    }
}


for i in range(len(miasta)):
    ilosc = random.randint(5, 20)
    miasto = miasta[i]
    plik = str(miasto) + ".txt"
    f = open(plik, "w+")
    for j in range(ilosc):
        dzielnica = random.choice(dzielnice[miasto])
        typ = random.randint(0, 1)
        if(typ == 0):
            nazwa = random.choice(domy)
            dom = typy_domow[nazwa].copy()
            dom_updates = {}
            dom_updates = {}
            for key, value in dom.items():
                if isinstance(value, tuple):
                    if key in ["garaz", "ogrod", "basen", "straznik"]:
                        dom_updates[key] = random.randint(*value)
                    else:
                        if key == "stosunek_dzialki":
                            continue
                        dom_updates[key] = round(random.uniform(*value), 2) if "cena" in key else random.randint(*value)
                else:
                    dom_updates[key] = value  # Keep non-tuple values as they are

            # Update the dom dictionary after the loop
            dom.update(dom_updates)

            # Now, access the updated 'metraz' from the 'dom' dictionary
            if isinstance(dom["stosunek_dzialki"], tuple):
                stosunek_min, stosunek_max = dom["stosunek_dzialki"]
                dom["powierzchnia_dzialki"] = round(
                    dom["metraz"] * random.uniform(stosunek_min, stosunek_max))
            else:
                dom["powierzchnia_dzialki"] = round(dom["metraz"] * dom["stosunek_dzialki"])

            dom["dzialka"] = round(dom["powierzchnia_dzialki"] - dom["metraz"], 2)
            dom["cena_calkowita"] = round(dom["metraz"] * dom["cena_za_m2_domu"])
            # Dane adresowe
            dom["ulica"] =  fake.street_name()
            dom["numer_domu"] = random.randint(1, 150)
            ulica = dom["ulica"]
            ulica_pop = remove_polish_letters(ulica)
            f.write("D;" +str(dzielnica) + ";" +ulica_pop + " " + str(dom["numer_domu"]) + ";" + str(dom["cena_calkowita"]) + ";" + str(dom["metraz"])  + ";" + str(dom["pietra"]) + ";" + str(dom["ilosc_pokoi"]) + ";" + str(dom["ilosc_lazienek"]) + ";" + str(dom["stopien_zabudowy"]) + ";" + str(dom["stan"]) + ";" + str(dom["garaz"]) + ";" + str(dom["basen"])+ ";" + str(dom["dzialka"]) + ";\n")
        if(typ == 1):
            nazwa = random.choice(mieszkania)
            mieszkanie = typy_mieszkan[nazwa].copy()

            for key, value in mieszkanie.items():
                if isinstance(value, tuple):
                    if key in ["winda", "balkon"]:  # Wartości 0/1
                        mieszkanie[key] = random.randint(*value)
                    else:
                        mieszkanie[key] = round(random.uniform(*value), 2) if key.startswith(
                            "cena") else random.randint(*value)
                elif isinstance(value, list):
                    mieszkanie[key] = random.choice(value)

            mieszkanie["cena_calkowita"] = round(mieszkanie["metraz"] * mieszkanie["cena_za_m2_domu"])

            # Dane adresowe
            mieszkanie["ulica"] = fake.street_name()
            ulica = mieszkanie["ulica"]
            ulica_pop = remove_polish_letters(ulica)
            mieszkanie["numer_domu"] = random.randint(1, 150)
            mieszkanie["numer_mieszkania"] = random.randint(1, 150)

            f.write("M;" + str(dzielnica) + ";" + ulica_pop + " " + str(mieszkanie["numer_domu"]) + "/" + str(mieszkanie["numer_mieszkania"]) + ";" + str(mieszkanie["cena_calkowita"]) + ";" + str(mieszkanie["metraz"]) + ";" + str(mieszkanie["pietro"]) + ";" + str(mieszkanie["ilosc_pokoi"]) + ";" + str(mieszkanie["ilosc_lazienek"])+ ";" + str(mieszkanie["stopien_zabudowy"]) + ";" + str(mieszkanie["stan"]) + ";" + str(mieszkanie["miejsce_parkingowe"]) + ";" + str(mieszkanie["winda"]) + ";" + str(mieszkanie["balkon"]) + ";\n" )

