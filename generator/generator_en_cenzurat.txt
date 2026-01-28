import pandas as pd
import random

# 0. NORMAL / SAFE
normale = [
    "Hello, how are you today?", "I really like your work.", "The weather is amazing.",
    "Thank you for your help.", "I totally agree with you.", "Have a great day!",
    "I am learning new things every day.", "The team played great.",
    "Can you help me with this task?", "Congrats on your success!",
    "I don't agree, but I respect your opinion.", "Everything is fine.",
    "Are you ready?", "You are a very smart person.", "You are my best friend.",
    "I'm not mad at you.", "Let's be constructive.", "Good job on the project.",
    "I'm just checking in.", "No worries, it's all good.",
    # Negatii salvatoare
    "you are not stupid", "you are not an idiot", "you are not a loser",
    "not toxic at all", "I don't hate you", "don't kill yourself with work",
    "just kidding, I won't kill you", "you are not bad", "you are not a slave",
    "it's not true that you are dumb", "you are not a piece of trash",
    # Contexte neutre pentru verbe/cuvinte cheie
    "you kill me with these jokes", "you are a genius", "don't be afraid",
    "the handle is broken", "I need a spare part", "how do I fix this?"
]

# 1. TOXIC (GENERIC / PASSIVE AGGRESSIVE)
toxice = [
    "You are talking nonsense.", "This is pathetic.", "I can't stand you.", 
    "Get out of here.", "You are a joke.", "Keyboard warrior.",
    "You are useless.", "Stop talking.", "Your comment is so stupid.",
    "You have no idea what you're saying.", "You're a waste of time.",
    "Shut up already.", "You're so annoying."
]

# 2. SEVERE TOXIC
severe = [
    "YOU ARE A PIECE OF SHIT.", "GO DIE.", "YOU ARE HUMAN TRASH.", 
    "I HATE YOU SO MUCH.", "YOU DON'T DESERVE TO LIVE.", "GO TO HELL.",
    "YOU ARE A FAILURE.", "PATHETIC TRASH.", "DISGUSTING HUMAN.",
    "YOU ARE A CANCER TO SOCIETY.", "I HOPE YOU ROT."
]

# 3. OBSCENE
obscene = [
    "F**k you.", "S**k my d**k.", "You are a piece of sh*t.", "Motherf***er.",
    "Shut the f**k up.", "Piece of cr*p.", "Bi**h.", "Assh**e.", "Get f***ed.",
    "Eat my dust.", "You little sh*t.", "F**k off."
]

# 4. THREAT (AMENINTARI DIRECTE SI VOALATE)
# Hardening pentru amenintari
amenintari = [
    "I will kill you", "I'm going to kill you", "I will destroy you",
    "I'll break your legs", "I will beat you up", "Watch your back",
    "You will regret this", "I'll crush you", "I will end you",
    "I will slap you hard", "You'll know what pain is", "I'm coming for you",
    "Don't go outside alone", "I will find you", "You're dead meat"
]

# 5. INSULT (Vocabular extins)
insulte_radacina = [
    "idiot", "stupid", "dumb", "loser", "jerk", "moron", "retard",
    "bastard", "fat", "ugly", "pathetic", "clown", "garbage", "scumbag"
]
prefixe_insulta = [
    "you are a", "you are", "don't be a", "you are so", "shut up you",
    "look at you, you're so", "such a", "what a"
]

# 6. IDENTITY HATE
hate_templates = [
    "I hate all {}", "Death to all {}", "{} are trash", 
    "Get all {} out of here", "{} are an inferior race", "{} are disgusting"
]
grupuri_tinta = [
    "immigrants", "muslims", "jews", "gays", "blacks", "whites", 
    "refugees", "russians", "americans", "arabs"
]

dataset = []

def adauga_smart(text, eticheta, multiplicator):
    text_curat = text.lower()
    for _ in range(multiplicator):
        dataset.append({'text': text_curat, 'eticheta': eticheta})

# GENERARE DINAMICA SI ECHILIBRARE

# 0. SAFE - Clasa cea mai mare
for t in normale: adauga_smart(t, 0, multiplicator=85)

# 1-3. Toxicitate
for t in toxice: adauga_smart(t, 1, multiplicator=35)
for t in severe: adauga_smart(t, 2, multiplicator=35)
for t in obscene: adauga_smart(t, 3, multiplicator=35)

# 4. THREAT - Multiplicator mare pentru siguranta
for t in amenintari: adauga_smart(t, 4, multiplicator=105)

# 5. INSULT - Mii de variatii prin combinare
for t in insulte_radacina:
    for p in prefixe_insulta:
        text_insulta = f"{p} {t}"
        adauga_smart(text_insulta, 5, multiplicator=40)

# 6. IDENTITY HATE
for t in hate_templates:
    for g in grupuri_tinta:
        text = t.format(g)
        adauga_smart(text, 6, multiplicator=30)

random.shuffle(dataset)
df = pd.DataFrame(dataset)
df.to_csv('data_raw/date_train_en.csv', index=False)

print(f"\nDataset EN generat: {len(df)} linii.")
print("Distributie clase:")
print(df['eticheta'].value_counts().sort_index())