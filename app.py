import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from dateutil import tz
from datetime import datetime, date, timedelta


from db import init_db, filter_aprovadas
from ui import header, TIPOS_CRIME, ICONES, get_db_path

st.set_page_config(page_title="Mapa de Denúncias", page_icon="🗺️", layout="wide")

db_path = get_db_path()
init_db(db_path)

header("Mapa de Denúncias", "Visualize denúncias aprovadas e filtre por tipo e período.")

with st.sidebar:
    st.subheader("Filtros")
    tipo = st.selectbox("Tipo de crime", options=["Todos"] + TIPOS_CRIME, index=0)
    hoje = date.today()
    dt_ini = st.date_input("Data inicial", value=hoje - timedelta(days=30))
    dt_fim = st.date_input("Data final", value=hoje)
    if dt_ini > dt_fim:
        st.error("Data inicial não pode ser maior que a data final.")
        st.stop()
    # Converter para ISO 8601 (fim do dia para dt_fim)
    dt_ini_iso = datetime.combine(dt_ini, datetime.min.time()).isoformat()
    dt_fim_iso = datetime.combine(dt_fim, datetime.max.time()).isoformat()

dados = filter_aprovadas(tipo, dt_ini_iso, dt_fim_iso, db_path)
df = pd.DataFrame(dados)

# Centro padrão (latitude/longitude aproximada de Lubango, personalizável)
center = (-14.9232551, 13.476089)

m = folium.Map(location=center, zoom_start=12, control_scale=True, tiles="CartoDB positron")
from folium.plugins import MarkerCluster
cluster = MarkerCluster(name="Denúncias").add_to(m)
for _, row in df.iterrows():
    if 'tipo' in row:  # Verifica se 'tipo' está presente na linha
        icon_name, color = ICONES.get(row['tipo'], ("glyphicon glyphicon-map-marker", "blue"))
        popup = folium.Popup(
            html=f"""<b>Tipo:</b> {row['tipo']}<br>
            <b>Data/Hora:</b> {row['data_hora']}<br>
            <b>Descrição:</b> {row['descricao']}<br>
            <b>ID:</b> {row['id']}""",
            max_width=300
        )
        folium.Marker(
            location=(row["latitude"], row["longitude"]),
            popup=popup,
            icon=folium.Icon(color=color, icon="info-sign")
        ).add_to(cluster)
    else:
        print(f"Chave 'tipo' não encontrada na linha: {row}")
else:
    folium.Marker(
        location=center,
        tooltip="Sem denúncias aprovadas para o filtro atual",
        icon=folium.Icon(color="green", icon="ok-sign")
    ).add_to(m)

st_folium(m, height=620, width=None, returned_objects=[])

with st.expander("Sobre o projeto"):
    st.write(
        "- RF05/RF06: Mapa interativo com filtros por tipo e intervalo de datas.\n"
        "- Dados exibidos apenas após aprovação administrativa.\n"
        "- Privacidade: Denúncias são anônimas; apenas coordenadas e detalhes do fato são mostrados."
    )
