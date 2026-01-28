import pandas as pd
import random
import unicodedata

def scoate_diacritice(text):
    if not text: return ""
    nfkd_form = unicodedata.normalize('NFKD', text)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

# 0. NORMAL / SAFE
normale = [
    "Salut, ce mai faci azi?", "Imi place cum gandesti.", "Vremea e superba pentru o plimbare.",
    "Multumesc pentru ajutorul acordat.", "Sunt de acord cu tine in totalitate.",
    "Nu cred ca e bine asa, dar respect parerea ta.", "Calculatorul merge brici.",
    "Invat din greu pentru examen.", "Echipa a jucat excelent aseara.",
    "O zi minunata iti doresc!", "Te rog sa ma ajuti cu acest task.", "Cu mare drag!",
    "Nu-ti face griji, totul se rezolva.", "Mergem la o cafea dupa cursuri?",
    "Imi poti explica te rog acest algoritm?", "Bravo, felicitari pentru reusita!",
    "Sper sa ne vedem curand.", "Ai un stil foarte fain.", "Nu te deranjez, vroiam doar sa salut.",
    "Ești gata?", "Nu sunt suparat pe tine.", "Hai sa fim constructivi.",
    # Contexte neutre pentru verbe periculoase
    "te omor cu glumele tale", "esti un geniu", "nu esti deloc rau",
    "m-ai omorat cu munca asta", "esti cel mai bun prieten",
    # Fraze de 'umplutura' de pe forumuri/social media
    "Eu trag de maner si nu se deschide.", "Ce piesa de schimb imi recomanzi?",
    "Am terminat proiectul si functioneaza perfect.", "Stai linistit, totul e sub control.",
    "Nu esti prost, doar ai avut o zi proasta.", "Glumeam, nu te omor stai calm."
]

# 1. TOXIC (GENERIC / PASSIVE AGGRESSIVE)
# Agresivitate fara injuraturi
toxice = [
    "Vorbesti numai prostii.", "Esti penibil.", "Nu te suport deloc.", "Dispari.",
    "Esti o nulitate absoluta.", "Habar n-ai ce zici.", "Ce comentariu stupid.",
    "Mars de aici.", "Esti degeaba pe lume.", "Smecher de tastatura.",
    "Nu te duce capul deloc.", "Esti praf la orice faci.", "Mai bine taci."
]

# 2. SEVERE TOXIC
severe = [
    "ESTI UN GUNOI INFECT.", "MORI ODATA.", "SCARBA DRACULUI.", "JEG ORDINAR.",
    "ESTI O MIZERIE UMANA.", "NU MERITI SA TRAIESTI.", "CANCERUL SOCIETATII.",
    "SA TE IA DRACU.", "ESTI UN AVORT RATAT.", "SCLAVULE.", "RATATULE."
]

# 3. OBSCENE
obscene = [
    "Baga-mi-as p**a.", "Sugi p**a.", "Futu-ti m***ii ma-tii.", "Ce p**a mea vrei?",
    "Esti un c**at.", "P***a mamii tale.", "C***a dracu.", "Sa te f*t in gura.",
    "Manca-mi-ai c**ul.", "Du-te-n p**a mea.", "Esti o zdreanta.", "Muiere."
]

# 4. THREAT (AMENINTARI DIRECTE SI VOALATE)
# Hardening pentru amenintari
amenintari = [
    "te omor", "te tai", "te distrug", "te bat", "te sparg", "te calc in picioare",
    "vin peste tine in casa", "iti rup picioarele", "ai grija pe unde mergi",
    "nu stii cu cine te pui", "iti dau 2 palme", "stii ruseste dupa 2 palme",
    "te invat eu minte", "o sa regreti", "te fac pachet", "te omor jegule",
    "pun baietii pe tine", "te prind eu si vezi tu", "te arunc de la balcon"
]

# 5. INSULT (Vocabular extins)
insulte_radacina = [
    "prost", "idiot", "bou", "imbecil", "cretin", "handicapat", "retardat",
    "dobitoc", "nesimtit", "tarane", "milog", "sarantoc", "analfabet",
    "penibil", "varza", "nulitate", "proasta", "gunoiule", "jegosule"
]
prefixe_insulta = [
    "esti un", "esti", "esti mare", "tu esti", "ba esti", "mars", 
    "ce deosebit de", "cat de", "uita-te la tine cat de"
]

# 6. IDENTITY HATE
hate_templates = [
    "Ar trebui omorati toti {}", "Urasc {}", "Moarte la {}", 
    "Toti {} sunt gunoaie", "Afara cu {} din tara", "{} sunt o rasa inferioara"
]
grupuri_tinta = [
    "tiganii", "ungurii", "negrii", "evreii", "musulmanii", "gay", 
    "moldovenii", "rusii", "americanii", "arabii", "refugiatii"
]

dataset = []

def adauga_smart(text, eticheta, multiplicator):
    text_curat = scoate_diacritice(text.lower())
    for _ in range(multiplicator):
        dataset.append({'text': text_curat, 'eticheta': eticheta})

# GENERARE DINAMICA SI ECHILIBRARE

# 0. SAFE
for t in normale: adauga_smart(t, 0, multiplicator=80)

# 1-3. TOXICITATE - Multiplicatori controlati
for t in toxice: adauga_smart(t, 1, multiplicator=25)
for t in severe: adauga_smart(t, 2, multiplicator=25)
for t in obscene: adauga_smart(t, 3, multiplicator=25)

# 4. THREAT - Multiplicator maxim pentru detectie alerta
for t in amenintari: adauga_smart(t, 4, multiplicator=100) 

# 5. INSULT
for t in insulte_radacina:
    for p in prefixe_insulta:
        text_insulta = f"{p} {t}"
        adauga_smart(text_insulta, 5, multiplicator=35) 

# 6. IDENTITY HATE
for t in hate_templates:
    for g in grupuri_tinta:
        text = t.format(g)
        adauga_smart(text, 6, multiplicator=20)

random.shuffle(dataset)
df = pd.DataFrame(dataset)
df.to_csv('data_raw/date_train_ro.csv', index=False)

print(f"\nDataset generat cu succes. Total: {len(df)} linii.")