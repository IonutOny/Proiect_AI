import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

def antreneaza_limba(fisier_csv, nume_model_salvat, limba):
    print(f"\n---ANTRENEZ MODELUL PENTRU: {limba} ---")
    try:
        # 1. Incarcare
        df = pd.read_csv(fisier_csv)
        df['text'] = df['text'].astype(str)
        
        # Verificam cate clase avem
        nr_clase = df['eticheta'].nunique()
        print(f"   [OK] Am incarcat {len(df)} exemple. Detectat {nr_clase} tipuri de etichete.")
        
        # 2. Pipeline optimizat pentru Context si Capacitate
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 3),   # INVATA CONTEXT: grupuri de 1, 2 si 3 cuvinte
                analyzer='word',      # Punem pe word ca sa inteleaga negatiile
                max_features=10000,   # Retine cele mai importante 10.000 de cuvinte/expresii
                min_df=2,             # Ignora greselile care apar o singura data
                lowercase=True
            )), 
            ('clf', LogisticRegression(C=1.0, solver='lbfgs', max_iter=2000))        ])

        # 3. Fit
        print("Incepem antrenarea (poate dura cateva secunde)...")
        pipeline.fit(df['text'], df['eticheta'])
        
        # 4. Save
        with open(nume_model_salvat, 'wb') as f:
            pickle.dump(pipeline, f)
        print(f"[SUCCES] Modelul a fost salvat ca '{nume_model_salvat}'")
        
    except Exception as e:
        print(f"[EROARE] Nu am putut antrena {limba}: {e}")

# Executam pentru ambele limbi
if __name__ == "__main__":
    # Antrenam Romana 
    antreneaza_limba('data_raw/date_train_ro.csv', 'model_ro.pkl', 'ROMANA')
    
    # Antrenam Engleza 
    antreneaza_limba('data_raw/date_train_en.csv', 'model_en.pkl', 'ENGLEZA')
    
    print("\nAmbele modele sunt pregatite.")