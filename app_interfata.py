import unicodedata
import streamlit as st
import pickle
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import time
import os
import numpy as np
from PIL import Image
import pytesseract
from streamlit_paste_button import paste_image_button
import csv

# 1. CONFIGURARE TESSERACT
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 2. REPERE SI ETICHETE
labels_map = {
    0: {"name": "NORMAL / SAFE", "color": "#28a745", "icon": "✅", "bg": "rgba(40, 167, 69, 0.1)"},
    1: {"name": "TOXIC (GENERIC)", "color": "#ffc107", "icon": "⚠️", "bg": "rgba(255, 193, 7, 0.1)"},
    2: {"name": "SEVERE TOXIC", "color": "#dc3545", "icon": "☣️", "bg": "rgba(220, 53, 69, 0.15)"},
    3: {"name": "OBSCENE", "color": "#fd7e14", "icon": "🔞", "bg": "rgba(253, 126, 20, 0.1)"},
    4: {"name": "THREAT (VIOLENCE)", "color": "#6f42c1", "icon": "👊", "bg": "rgba(111, 66, 193, 0.15)"},
    5: {"name": "INSULT", "color": "#e83e8c", "icon": "🤬", "bg": "rgba(232, 62, 140, 0.1)"},
    6: {"name": "IDENTITY HATE", "color": "#343a40", "icon": "🤮", "bg": "rgba(52, 58, 64, 0.3)"}
}

# 3. CONFIGURARE PAGINA
st.set_page_config(page_title="AI Sentinel", layout="wide", page_icon="🛡️", initial_sidebar_state="expanded")

# 4. CSS CUSTOM
st.markdown("""
<style>
    .main {background-color: #0E1117;}
    .block-container {padding-top: 1rem; padding-bottom: 2rem;}
    h1 {text-align: center; color: white;}
    
    /* Design butoane */
    .stButton button {font-weight: bold;}
    
    /* Input field mai citet */
    .stTextArea textarea {font-size: 16px; background-color: #161b24; color: #eee;}
    
    /* Paste button fix */
    iframe[title="streamlit_paste_button.paste_image_button"] {
        height: 100px !important;
        transform: scale(1.4) !important;
        transform-origin: center !important;
    }
    
    /* Card rezultat */
    .result-card {
        padding: 20px; border-radius: 15px; margin-top: 10px; margin-bottom: 20px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3); text-align: center;
        animation: fadeIn 0.6s ease-out;
    }
    
    .keyword-badge {
        display: inline-block; padding: 4px 12px; margin: 4px; border-radius: 20px;
        background-color: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); color: #ddd;
    }
    
    @keyframes fadeIn { from {opacity: 0; transform: translateY(15px);} to {opacity: 1; transform: translateY(0);} }
</style>
""", unsafe_allow_html=True)

# 5. FUNCTII CORE
def scoate_diacritice(text):
    if not text: return ""
    nfkd_form = unicodedata.normalize('NFKD', text)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

@st.cache_resource
def incarca_resurse():
    modele = {}
    for l in ['ro', 'en']:
        try:
            with open(f'model_{l}.pkl', 'rb') as f: modele[l] = pickle.load(f)
        except: modele[l] = None
    return modele

def explica_ai(model, text, target_class):
    tfidf = model.named_steps['tfidf']
    clf = model.named_steps['clf']
    feature_names = tfidf.get_feature_names_out()
    transformed = tfidf.transform([text])
    weights = transformed.toarray()[0] * clf.coef_[target_class]
    important_indices = np.argsort(weights)[-5:][::-1]
    return [feature_names[i] for i in important_indices if weights[i] > 0]

def salveaza_validare_ai(text, predictie, feedback_user):
    fisier = "validari_rezultate.csv"
    acum = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = ["Data", "Text Analizat", "Predictie AI", "Feedback User"]
    scriu_header = not os.path.exists(fisier)
    with open(fisier, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if scriu_header: writer.writerow(header)
        writer.writerow([acum, text, predictie, feedback_user])

def genereaza_wordcloud_plot(df, limba):
    txt = " ".join(df[df['eticheta'] > 0]['text'].astype(str).tolist())
    if len(txt) < 10: return None
    wc = WordCloud(width=800, height=400, background_color='#0E1117', colormap='Reds').generate(txt)
    fig, ax = plt.subplots(figsize=(10, 5)); ax.imshow(wc, interpolation='bilinear'); ax.axis("off"); fig.patch.set_alpha(0)
    return fig

# 6. LOGICA SIDEBAR SI INIT
modele = incarca_resurse()
if 'istoric' not in st.session_state: st.session_state['istoric'] = []
if 'ocr_text' not in st.session_state: st.session_state['ocr_text'] = ""

with st.sidebar:
    st.title("🛡️ AI SENTINEL")
    
    # METRICI LIVE
    st.markdown("### 📊 Status Sistem")
    col_s1, col_s2 = st.columns(2)
    total_scan = len(st.session_state['istoric'])
    toxic_cnt = len([x for x in st.session_state['istoric'] if x['class_id'] > 0])
    
    col_s1.metric("Scanari", total_scan)
    col_s2.metric("Pericole", toxic_cnt, delta_color="inverse")
    st.divider()
    
    st.subheader("⚙️ Configurare")
    limba_opt = st.selectbox("Limba Activa", ("Romana (RO)", "English (EN)"))
    cod_limba = 'ro' if "Romana" in limba_opt else 'en'
    
    st.divider()
    filtru = st.radio("Filtru Istoric:", ("Toate", "Toxice ⚠️", "Safe ✅"))
    
    st.divider()
    if st.session_state['istoric']:
        df_ex = pd.DataFrame(st.session_state['istoric'])
        csv_data = df_ex[['text', 'msg', 'conf', 'timestamp']].to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export CSV", csv_data, "raport_sentinel.csv", "text/csv", use_container_width=True)
    
    if st.button("🗑️ Reset Tot", use_container_width=True):
        st.session_state['istoric'] = []; st.session_state['ocr_text'] = ""; 
        if 'last' in st.session_state: del st.session_state['last']
        st.rerun()

# 7. INTERFATA PRINCIPALA
st.title("🛡️ AI SENTINEL PRO")
st.markdown("<p style='text-align: center; color: #888;'>Sistem Inteligent de Detectie a Toxicitatii (Text & Imagine)</p>", unsafe_allow_html=True)

t1, t2, t3 = st.tabs(["🕵️‍♂️ Analiza & OCR", "📜 Jurnal Activitate", "📊 Statistici Dataset"])

# TAB 1: SPLIT VIEW
with t1:
    col_stanga, col_dreapta = st.columns([1, 1], gap="large")
    
    # COLOANA STANGA (INPUT)
    with col_stanga:
        st.info("📷 1. Incarca Imagine sau Screenshot")
        up_file = st.file_uploader("Fisier din PC", type=["jpg", "png", "jpeg"], label_visibility="collapsed")
        
        st.write("Sau foloseste Clipboard:")
        pasted_image = paste_image_button(label="📋 PASTE IMAGINE", background_color="#161b24", hover_background_color="#2b313e")

        final_img = None
        if up_file: final_img = Image.open(up_file)
        elif pasted_image: final_img = pasted_image.image_data
        
        if final_img:
            st.image(final_img, caption="Preview Imagine", use_container_width=True)
            if st.button("🚀 EXTRAGE TEXT (OCR)", use_container_width=True, type="primary"):
                with st.spinner("🤖 Sentinel proceseaza pixelii..."):
                    try:
                        # Preprocesare simpla
                        txt_ext = pytesseract.image_to_string(final_img, lang='ron+eng').strip()
                        if len(txt_ext) < 2:
                            st.warning("Nu am putut detecta text clar.")
                        else:
                            st.session_state['ocr_text'] = txt_ext
                            st.toast("Text extras cu succes!", icon="📝")
                    except Exception as e: st.error(f"Eroare OCR: {e}")

    # COLOANA DREAPTA (ANALIZA)
    with col_dreapta:
        st.info("🧠 2. Analiza Semantica & Rezultat")
        
        # Text area care se updateaza automat din session_state
        input_text = st.text_area("Text de analizat:", value=st.session_state['ocr_text'], height=200, help="Poti edita textul manual aici.")
        
        col_btn_analiza, col_gol = st.columns([1, 0.1])
        if col_btn_analiza.button("🔍 ANALIZEAZA ACUM", type="primary", use_container_width=True) and input_text:
            model = modele[cod_limba]
            if model:
                text_cl = scoate_diacritice(input_text.lower())
                pred = model.predict([text_cl])[0]
                prob = model.predict_proba([text_cl])[0]
                inf = labels_map[pred]
                
                res = {
                    'text': input_text, 'msg': inf['name'], 'icon': inf['icon'], 'color': inf['color'],
                    'bg': inf['bg'], 'conf': prob[pred], 'probs': prob, 'class_id': pred,
                    'keywords': explica_ai(model, text_cl, pred), 'timestamp': time.strftime("%H:%M:%S")
                }
                st.session_state['istoric'].insert(0, res)
                st.session_state['last'] = res
                st.rerun()

        # Afisare Rezultat
        if 'last' in st.session_state:
            r = st.session_state['last']
            st.markdown(f'<div class="result-card" style="border: 2px solid {r["color"]}; background-color: {r["bg"]};">'
                        f'<h1>{r["icon"]} {r["msg"]}</h1><p style="font-size: 18px; color:#fff;">Incredere Model: <b>{r["conf"]*100:.1f}%</b></p></div>', unsafe_allow_html=True)
            
            if r['class_id'] > 0 and r['keywords']:
                st.write("🎯 **Cuvinte Trigger:**")
                st.markdown("".join([f"<span class='keyword-badge'>{w}</span>" for w in r['keywords']]), unsafe_allow_html=True)

            with st.expander("📊 Vezi Probabilitati Detaliate"):
                probs_df = pd.DataFrame({'Probabilitate': r['probs']}, index=[labels_map[i]['name'] for i in range(7)])
                st.bar_chart(probs_df)

            # Zona Feedback
            st.markdown("---")
            st.caption("Ajuta-ne sa invatam. A fost corect?")
            c_yes, c_no = st.columns(2)
            if c_yes.button("👍 DA (Corect)", key="da", use_container_width=True):
                salveaza_validare_ai(r['text'], r['msg'], "CORECT")
                st.toast("Feedback salvat!", icon="✅")
            if c_no.button("👎 NU (Gresit)", key="nu", use_container_width=True):
                salveaza_validare_ai(r['text'], r['msg'], "GRESIT")
                st.toast("Notat, vom re-antrena!", icon="🧪")

# TAB 2: ISTORIC
with t2:
    if filtru == "Toxice ⚠️":
        istoric_filtrat = [i for i in st.session_state['istoric'] if i['class_id'] > 0]
    elif filtru == "Safe ✅":
        istoric_filtrat = [i for i in st.session_state['istoric'] if i['class_id'] == 0]
    else:
        istoric_filtrat = st.session_state['istoric']

    if not istoric_filtrat:
        st.info("Nicio inregistrare gasita pentru filtrele curente.")
    else:
        for i in istoric_filtrat:
            st.markdown(f"<div style='border-left: 5px solid {i['color']}; background-color: #1e212b; padding: 15px; margin-bottom: 10px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.2);'>"
                        f"<div style='display:flex; justify-content:space-between;'><b>{i['icon']} {i['msg']}</b> <small>{i['timestamp']}</small></div>"
                        f"<i style='color:#bbb; display:block; margin-top:5px;'>\"{i['text'][:150]}...\"</i></div>", unsafe_allow_html=True)

# TAB 3: STATISTICI
with t3:
    st.header(f"Statistici Dataset: {cod_limba.upper()}")
    path_csv = f'data_raw/date_train_{cod_limba}.csv'
    if os.path.exists(path_csv):
        df = pd.read_csv(path_csv)
        c1, c2, c3, c4 = st.columns(4)
        total_l = len(df); tox = len(df[df['eticheta'] > 0]); safe = len(df[df['eticheta'] == 0])
        
        c1.metric("Total Exemple", f"{total_l:,}")
        c2.metric("Toxice", f"{tox:,}")
        c3.metric("Safe", f"{safe:,}")
        c4.metric("Balanta", f"{(safe/total_l)*100:.1f}% Safe")
        
        st.divider()
        st_dist, st_wc = st.tabs(["📊 Distributie Clase", "☁️ Word Cloud"])
        with st_dist:
            cts = df['eticheta'].value_counts().sort_index()
            cts.index = [labels_map[i]['name'] for i in cts.index if i in labels_map]
            st.bar_chart(cts, color="#ff4b4b")
        with st_wc:
            st.write("Cele mai frecvente cuvinte toxice:")
            f = genereaza_wordcloud_plot(df, cod_limba)
            if f: st.pyplot(f)
    else:
        st.warning(f"Fisierul {path_csv} nu a fost gasit. Ruleaza generatorul de date intai.")