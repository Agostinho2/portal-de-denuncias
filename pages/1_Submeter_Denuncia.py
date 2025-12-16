import streamlit as st
import folium
from streamlit_folium import st_folium
from datetime import datetime
from db import init_db, add_denuncia
from ui import header, TIPOS_CRIME, get_db_path, feedback
import streamlit.components.v1 as components

st.set_page_config(page_title="Submeter Denúncia", page_icon="📝", layout="wide")

db_path = get_db_path()
init_db(db_path)

header("Submeter Denúncia", "Sua identidade não é solicitada. Informe apenas os dados do ocorrido.")

with st.form("form_denuncia", clear_on_submit=False):
    col1, col2 = st.columns([1, 1])
    
    with col1:
        tipo = st.selectbox("Tipo de crime *", options=TIPOS_CRIME, index=0, help="Selecione a categoria que melhor descreve o fato.")
        data = st.date_input("Data do crime *")
        hora = st.time_input("Hora do crime *")
    
    with col2:
        st.markdown("**Descrição detalhada ***")
        descricao = st.text_area(
            label="",
            key="input_descricao",
            height=180,
            placeholder="Descreva o que aconteceu, circunstâncias, envolvidos, etc."
        )

        # Botão de voz (reconhecimento de fala)
        components.html(
            """
            <script>
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognition = new SpeechRecognition();
            recognition.lang = 'pt-BR';
            recognition.continuous = false;

            recognition.onresult = function(event) {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    transcript += event.results[i][0].transcript + ' ';
                }

                const textareas = window.parent.document.querySelectorAll('textarea');
                const target = textareas[textareas.length - 1];
                if (target) {
                    target.value += transcript;
                    target.dispatchEvent(new Event('input', { bubbles: true }));
                }

                const micButton = document.getElementById("mic-button");
                micButton.innerText = "🎤 Falar";
                micButton.style.backgroundColor = "#007bff";
            };

            recognition.onerror = function(event) {
                alert("Erro no reconhecimento de voz: " + event.error);
                const micButton = document.getElementById("mic-button");
                micButton.innerText = "🎤 Falar";
                micButton.style.backgroundColor = "#007bff";
            };

            function toggleRecognition() {
                const micButton = document.getElementById("mic-button");
                if (micButton.innerText === "🎤 Falar") {
                    recognition.start();
                    micButton.innerText = "🎙️ Gravando...";
                    micButton.style.backgroundColor = "#dc3545";
                } else {
                    recognition.stop();
                    micButton.innerText = "🎤 Falar";
                    micButton.style.backgroundColor = "#007bff";
                }
            }
            </script>

            <button id="mic-button" onclick="toggleRecognition()" style="
                margin-top: 5px;
                padding: 0.4rem 1rem;
                font-size: 16px;
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            ">🎤 Falar</button>
            """,
            height=100,
        )

    # ⬇️ Mapa fora das colunas para ocupar toda a largura da página
    st.markdown("**Selecione no mapa o local do crime (clique para marcar).**")

    default_center = (-14.9232551, 13.476089)
    m = folium.Map(location=default_center, zoom_start=12, tiles="CartoDB positron")

    from folium import LatLngPopup
    LatLngPopup().add_to(m)

    if "marker" in st.session_state:
        lat, lon = st.session_state["marker"]
        folium.Marker(location=(lat, lon), tooltip="Local selecionado").add_to(m)

    # ✅ Mapa ocupa toda a largura
    map_data = st_folium(m, height=500, use_container_width=True)

    if map_data and map_data.get("last_clicked"):
        lat = map_data["last_clicked"]["lat"]
        lon = map_data["last_clicked"]["lng"]
        st.session_state["marker"] = (lat, lon)

    # Botão "Enviar denúncia"
    st.markdown("""
        <style>
        .stForm button {
            background-color: #28a745 !important;
            color: white !important;
            border: none !important;
            padding: 0.5rem 1rem !important;
            border-radius: 0.25rem !important;
            font-size: 1rem !important;
        }
        .stForm button:hover {
            background-color: #218838 !important;
            color: white !important;
        }
        </style>
    """, unsafe_allow_html=True)

    submit = st.form_submit_button("Enviar denúncia", use_container_width=True)

# Validação e envio
if submit:
    erros = []
    if not tipo:
        erros.append("Tipo é obrigatório.")
    try:
        dt_iso = datetime.combine(data, hora).isoformat()
    except Exception:
        erros.append("Data e hora inválidas.")
        dt_iso = None
    if not descricao or len(descricao.strip()) < 10:
        erros.append("Descrição deve ter pelo menos 10 caracteres.")
    marker = st.session_state.get("marker")
    if not marker:
        erros.append("Selecione a localização no mapa.")
    if erros:
        for e in erros:
            feedback(e, "error")
    else:
        record = {
            "tipo": tipo,
            "data_hora": dt_iso,
            "descricao": descricao.strip(),
            "latitude": float(marker[0]),
            "longitude": float(marker[1]),
        }
        _id = add_denuncia(record, db_path)
        feedback(f"Denúncia #{_id} enviada com sucesso e aguardando aprovação.", "success")
        st.session_state.pop("marker", None)