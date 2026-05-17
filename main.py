import os
import re
from typing import List, Dict, Optional, Generator

import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from duckduckgo_search import DDGS
from pypdf import PdfReader

# ==========================================
# 1. INITIALIZATION & CONFIG (TOP-LEVEL)
# ==========================================
load_dotenv(dotenv_path=".env")

st.set_page_config(
    page_title="⊙ Studio Investigator Pro", 
    page_icon="⊙", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicialización de estado de sesión
def inicializar_estado():
    if "historial" not in st.session_state:
        st.session_state["historial"] = []
    if "ultimo_reporte" not in st.session_state:
        st.session_state["ultimo_reporte"] = ""
    if "tema_actual" not in st.session_state:
        st.session_state["tema_actual"] = ""
    if "nombre_usuario" not in st.session_state:
        st.session_state["nombre_usuario"] = ""

inicializar_estado()

# Constantes del sistema
LIMITE_CHARS_WEB = 8000
LIMITE_CHARS_PDF = 15000

# ==========================================
# 2. SYSTEM STYLES (APPLE SPACE GREY PRO)
# ==========================================
def aplicar_estilos_premium() -> None:
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght=300;400;500;600;700&display=swap');
        
        html, body, [data-testid="stAppViewContainer"], .stApp {
            background-color: #FBFBFC !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: #1D1D1F !important;
        }
        
        [data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid #EAEAEA !important;
            padding-top: 25px !important;
        }
        
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid rgba(0, 0, 0, 0.04) !important;
            border-radius: 24px !important;
            padding: 30px !important;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.02) !important;
            margin-bottom: 30px !important;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.04) !important;
        }
        
        div.stTextInput > div > div > input {
            background-color: #F5F5F7 !important;
            color: #1D1D1F !important;
            border: 1.5px solid transparent !important;
            border-radius: 14px !important;
            padding: 14px 20px !important;
            font-size: 15px !important;
            transition: all 0.2s ease;
        }
        div.stTextInput > div > div > input:focus {
            background-color: #FFFFFF !important;
            border-color: #0071E3 !important;
            box-shadow: 0 0 0 4px rgba(0, 113, 227, 0.1) !important;
        }
        
        div.stButton > button {
            background-color: #1D1D1F !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 14px !important;
            padding: 12px 24px !important;
            font-weight: 600 !important;
            font-size: 15px !important;
            width: 100%;
            transition: all 0.2s ease;
        }
        div.stButton > button:hover {
            background-color: #323235 !important;
            transform: translateY(-1px);
        }
        div.stButton > button:active {
            transform: translateY(1px);
        }
        
        .reporte-output {
            text-align: left !important;
            line-height: 1.7 !important;
            color: #1D1D1F !important;
            font-size: 16px !important;
        }
        
        .reporte-output h1, .reporte-output h2, .reporte-output h3 {
            color: #000000 !important;
            font-weight: 700 !important;
            margin-top: 1.5em !important;
            margin-bottom: 0.5em !important;
        }
        
        [data-testid="stFileUploader"] {
            background-color: #FBFBFC !important;
            border: 1.5px dashed #D2D2D7 !important;
            border-radius: 16px !important;
            padding: 15px !important;
            transition: all 0.2s ease;
        }
        [data-testid="stFileUploader"]:hover {
            border-color: #0071E3 !important;
            background-color: #FFFFFF !important;
        }
        
        #MainMenu, footer, header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)

# ==========================================
# 3. CORE ANALYTICAL BACKEND
# ==========================================
@st.cache_data(show_spinner=False, ttl=3600)
def ejecutar_busqueda_web_limpia(query: str) -> str:
    """Ejecuta una búsqueda en web usando DuckDuckGo y devuelve un contexto estructurado."""
    try:
        with DDGS() as ddgs:
            resultados = list(ddgs.text(query, max_results=5))
            if not resultados:
                return "No se encontraron resultados relevantes."
                
            contexto = ""
            for res in resultados:
                contexto += f"- **{res.get('title', 'Sin título')}**\n{res.get('body', '')}\n[Fuente]({res.get('href', '#')})\n\n"
            return contexto[:LIMITE_CHARS_WEB]
    except Exception as e:
        st.toast(f"Error en búsqueda web: {e}")
        return "No se pudieron obtener datos frescos de la web."

def extraer_texto_pdf_seguro(archivo_pdf) -> str:
    """Extrae texto de un archivo PDF de forma segura."""
    try:
        contexto = ""
        lector_pdf = PdfReader(archivo_pdf)
        num_paginas = min(len(lector_pdf.pages), 15) # Aumentamos a 15 páginas
        
        for i in range(num_paginas):
            texto = lector_pdf.pages[i].extract_text()
            if texto:
                # Limpiar saltos de línea innecesarios y espacios múltiple
                texto_limpio = re.sub(r'\s+', ' ', texto).strip()
                contexto += f"--- Pág {i+1} ---\n{texto_limpio}\n\n"
        if not contexto:
            st.warning("El PDF parece estar vacío o es una imagen escaneada sin texto seleccionable.")
            
        return contexto[:LIMITE_CHARS_PDF]
    except Exception as e:
        st.error(f"Error al leer el PDF: {e}")
        return ""

def generar_reporte_ia_streaming(tema: str, contexto_web: str, contexto_pdf: str, api_key_groq: str, modelo: str) -> Generator:
    """Genera el reporte utilizando Groq con Streaming para mejor experiencia de usuario."""
    client = Groq(api_key=api_key_groq)
    
    prompt_maestro = f"""
    Actúa como un agente avanzado de inteligencia artificial y estrategia tecnológica de nivel corporativo.
    Analiza de forma crítica y profunda el tema: '{tema}'
    
    --- CONTEXTO WEB EN VIVO ---
    {contexto_web if contexto_web else "No se requiere o no fue proporcionado."}
    
    --- CONTEXTO DE DOCUMENTACIÓN INTERNA (PDF) ---
    {contexto_pdf if contexto_pdf else "No proporcionado."}
    
    Escribe un reporte de inteligencia estructurado y altamente analítico para el usuario:
    
    # Reporte Estratégico Consolidado: {tema}
    
    ## 1. Análisis de Situación y Contexto Actual
    Desarrolla un desglose sofisticado de la situación actual, los hallazgos principales basados en las fuentes (web o PDF) y los impactos inmediatos. Usa viñetas si es necesario para mayor claridad.
    
    ## 2. Ventaja Competitiva e Implicaciones Técnicas
    Analiza por qué este tema es clave. Si es tecnología, habla de su arquitectura o impacto. Si es de otro rubro, enfócate en sus implicaciones competitivas.
    
    ## 3. Conclusión Táctica y Proyección
    Genera un pronóstico a corto y mediano plazo con recomendaciones claras y accionables.
    
    Reglas:
    - Escribe en español impecable, pulcro y sin rodeos.
    - Utiliza Markdown avanzado (negritas, listas, bloque de citas) para facilitar la lectura.
    - Si las fuentes proporcionaron enlaces, menciónalos sutilmente como referencias.
    - No inventes datos que no estén en el contexto si no estás seguro.
    """
    
    try:
        response = client.chat.completions.create(
            model=modelo,
            messages=[
                {"role": "system", "content": "Eres un analista técnico de élite. Redactas de forma pulcra, sofisticada, basándote en evidencia e investigación."},
                {"role": "user", "content": prompt_maestro}
            ],
            stream=True, # ¡Magia del streaming habilitada!
            temperature=0.3, # Baja temperatura para mayor precisión y tono analítico
            max_tokens=4000
        )
        
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
                
    except Exception as e:
        yield f"\n\n**Error de conexión con la IA:** {str(e)}"

# ==========================================
# 4. UI COMPONENTS
# ==========================================
def renderizar_sidebar_avanzada(api_key_check: str) -> str:
    """Renderiza la barra lateral y devuelve el modelo seleccionado."""
    with st.sidebar:
        st.markdown("<h2 style='font-weight:700; font-size:22px; color:#1D1D1F;'>⊙ Studio Pro</h2>", unsafe_allow_html=True)
        st.caption(f"**Usuario:** {st.session_state.nombre_usuario}")
        
        if api_key_check:
            st.success("API Key Conectada")
        else:
            st.error("API Key Ausente")
            
        st.markdown("---")
        
        # Configuración del Motor
        st.markdown("<p style='font-size:14px; font-weight:600;'>Configuración del Motor</p>", unsafe_allow_html=True)
        modelo_seleccionado = st.selectbox(
            "Modelo de IA",
            options=["llama-3.3-70b-versatile", "llama3-8b-8192", "mixtral-8x7b-32768"],
            index=0, # Por defecto el 70B que es más inteligente y está activo
            help="Selecciona el cerebro del agente."
        )
        
        st.markdown("---")
        
        # Historial
        st.markdown("<p style='font-size:14px; font-weight:600;'>Base de Conocimiento</p>", unsafe_allow_html=True)
        busqueda_registro = st.text_input(label="SearchHistory", label_visibility="collapsed", placeholder="Buscar auditorías...")
        
        if st.session_state.historial:
            historial_filtrado = [i for i in st.session_state.historial if busqueda_registro.lower() in i["tema"].lower()]
            if historial_filtrado:
                for idx, item in enumerate(reversed(historial_filtrado)):
                    if st.button(f"{item['tema'][:25]}...", key=f"chat_db_{idx}", help=item['tema']):
                        st.session_state.ultimo_reporte = item["reporte"]
                        st.session_state.tema_actual = item["tema"]
                        st.rerun()
            else:
                st.caption("No hay coincidencias.")
        else:
            st.caption("No hay reportes indexados.")
            
        st.markdown("---")
        if st.button("Reiniciar Sesión", type="secondary"):
            st.session_state.clear()
            st.rerun()
            
        return modelo_seleccionado

def renderizar_nucleo_principal(api_key_check: str, modelo_activo: str) -> None:
    left_gutter, core_content, right_gutter = st.columns([1, 5, 1])
    
    with core_content:
        st.write("")
        st.write("")
        
        if not st.session_state.nombre_usuario:
            st.markdown("<h1 style='text-align: center; font-weight: 800; font-size: 42px; letter-spacing: -1px;'>Welcome to Studio Investigator</h1>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #86868B; font-size: 18px;'>Identifícate para iniciar el núcleo analítico seguro.</p>", unsafe_allow_html=True)
            
            st.write("")
            with st.container(border=True):
                nombre_ingresado = st.text_input(label="AuthNombre", label_visibility="collapsed", placeholder="Ingresa tu nombre o alias...")
                st.write("")
                if st.button("Inicializar Sistema"):
                    if nombre_ingresado.strip():
                        st.session_state.nombre_usuario = nombre_ingresado.strip()
                        st.rerun()
                    else:
                        st.warning("Se requiere una firma de identidad válida.")
        else:
            st.markdown(f"<h1 style='text-align: center; font-weight: 800; font-size: 40px; letter-spacing: -1px;'>Hola, {st.session_state.nombre_usuario} <span style='color:#0071E3;'>⊙</span></h1>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #86868B; font-size: 16px; margin-bottom: 30px;'>Centro de investigación avanzado impulsado por Llama y búsqueda en tiempo real.</p>", unsafe_allow_html=True)

            with st.container(border=True):
                tema = st.text_input(label="MainInputEngine", label_visibility="collapsed", placeholder="Ej: Analiza el impacto de la computación cuántica en ciberseguridad en 2024...")
                
                st.write("")
                col_live, col_pdf = st.columns(2)
                with col_live:
                    st.markdown("**Fuentes de Datos:**")
                    conectar_web = st.checkbox("Habilitar Búsqueda Web en Vivo (DDG)", value=True, help="El agente buscará en internet información actualizada.")
                with col_pdf:
                    archivo_subido = st.file_uploader("Opcional: Analizar Documento (PDF)", type=["pdf"], label_visibility="collapsed")
                
                st.write("")
                if st.button("Ejecutar Auditoría Estratégica"):
                    if not api_key_check:
                        st.error("Error crítico: GROQ_API_KEY no configurada en el archivo .env.")
                    elif not tema.strip():
                        st.warning("Por favor, introduce un tema o pregunta para analizar.")
                    else:
                        contexto_web, contexto_pdf = "", ""
                        
                        # Fase 1: Recolección de datos
                        with st.status("Recopilando inteligencia...", expanded=True) as status:
                            if conectar_web:
                                st.write("Consultando red externa (Live Search)...")
                                contexto_web = ejecutar_busqueda_web_limpia(tema)
                            
                            if archivo_subido is not None:
                                st.write("Extrayendo conocimientos del PDF...")
                                contexto_pdf = extraer_texto_pdf_seguro(archivo_subido)
                                
                            status.update(label="Recolección completada. Iniciando síntesis...", state="complete")
                        
                        # Fase 2: Generación del reporte con Streaming
                        st.markdown("### Sintetizando Reporte...")
                        contenedor_respuesta = st.empty()
                        
                        reporte_completo = ""
                        # Usar st.write_stream para el efecto de máquina de escribir
                        flujo = generar_reporte_ia_streaming(tema, contexto_web, contexto_pdf, api_key_check, modelo_activo)
                        
                        # Capturamos el texto al mismo tiempo que Streamlit lo renderiza
                        for chunk in flujo:
                            reporte_completo += chunk
                            contenedor_respuesta.markdown(f'<div class="reporte-output">{reporte_completo}</div>', unsafe_allow_html=True)
                        
                        # Guardar en estado
                        st.session_state.ultimo_reporte = reporte_completo
                        st.session_state.tema_actual = tema
                        st.session_state.historial.append({"tema": tema, "reporte": reporte_completo})
                        
                        st.success("Auditoría finalizada con éxito.")
                        # No hacemos rerun de inmediato para evitar que el reporte desaparezca si no se redibuja bien, el estado ya lo guardó
 
            # Mostrar el útimo reporte si existe
            if st.session_state.ultimo_reporte:
                with st.container(border=True):
                    # Opciones de exportación en la parte superior derecha del contenedor
                    col_title, col_export = st.columns([3, 1])
                    with col_title:
                        st.caption(f"**Reporte Actual:** {st.session_state.tema_actual}")
                    with col_export:
                        st.download_button(
                            label="Descargar .md",
                            data=st.session_state.ultimo_reporte,
                            file_name=f"reporte_pro_{st.session_state.tema_actual[:15].lower().replace(' ', '_')}.md",
                            mime="text/markdown",
                            use_container_width=True
                        )
                    
                    st.markdown("---")
                    st.markdown(f'<div class="reporte-output">{st.session_state.ultimo_reporte}</div>', unsafe_allow_html=True)

# ==========================================
# 5. ORCHESTRATION RUNNER
# ==========================================
if __name__ == "__main__":
    aplicar_estilos_premium()
    api_key = os.getenv("GROQ_API_KEY")
    
    modelo_seleccionado = "llama-3.3-70b-versatile"
    if st.session_state.nombre_usuario:
        modelo_seleccionado = renderizar_sidebar_avanzada(api_key)
        
    renderizar_nucleo_principal(api_key, modelo_seleccionado)