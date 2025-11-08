"""
Componentes de interfaz de usuario para RAC Assistant
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import Optional, Dict
from config import MODEL_OPTIONS, FUNCTIONALITIES, UI_CONFIG, BPMN_CONFIG
from prompt_TOBE import get_prompt_TOBE
from utils import procesar_y_guardar_archivos




def apply_custom_css():
    """Aplicar estilos CSS modernos basados en el diseño React con Tailwind"""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* ───────── Design System Variables (basados en React app) ───────── */
    :root {
        --background: hsl(220, 17%, 97%);
        --foreground: hsl(220, 13%, 13%);
        --card: hsl(0, 0%, 100%);
        --card-foreground: hsl(220, 13%, 13%);
        --primary: hsl(221, 71%, 54%);
        --primary-foreground: hsl(0, 0%, 100%);
        --primary-glow: hsl(221, 71%, 64%);
        --secondary: hsl(220, 17%, 95%);
        --secondary-foreground: hsl(220, 13%, 13%);
        --muted: hsl(220, 14%, 96%);
        --muted-foreground: hsl(220, 9%, 46%);
        --accent: hsl(221, 83%, 53%);
        --accent-foreground: hsl(0, 0%, 100%);
        --success: hsl(142, 76%, 36%);
        --success-foreground: hsl(0, 0%, 100%);
        --warning: hsl(38, 92%, 50%);
        --warning-foreground: hsl(0, 0%, 100%);
        --destructive: hsl(0, 84%, 60%);
        --destructive-foreground: hsl(0, 0%, 100%);
        --border: hsl(220, 13%, 91%);
        --input: hsl(220, 13%, 91%);
        --ring: hsl(221, 71%, 54%);
        --radius: 0.75rem;
        --shadow-sm: 0 1px 2px 0 hsl(220 13% 13% / 0.05);
        --shadow-md: 0 4px 6px -1px hsl(220 13% 13% / 0.1);
        --shadow-lg: 0 10px 15px -3px hsl(220 13% 13% / 0.1);
        --shadow-glow: 0 0 20px hsl(221 71% 54% / 0.3);
    }
    
    /* ───────── Base Styles ───────── */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: var(--background);
        font-family: 'Inter', sans-serif;
    }
    
    .stApp > header {
        background-color: transparent;
    }
    
    .stApp > header[data-testid="stHeader"] {
        background-color: transparent;
    }
    
    .stApp > div[data-testid="stToolbar"] {
        display: none;
    }
    
    hr, .stHorizontal {
        display: none;
    }
    
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* ───────── Typography ───────── */
    h1 {
        color: var(--foreground);
        font-weight: 700;
        margin-bottom: 1rem;
        font-size: 2.5rem;
    }
    
    h2 {
        color: var(--foreground);
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 0.8rem;
        font-size: 1.875rem;
    }
    
    h3 {
        color: var(--foreground);
        font-weight: 500;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        font-size: 1.5rem;
    }
    
    /* ───────── Cards ───────── */
    .custom-card {
        background: var(--card);
        border-radius: var(--radius);
        padding: 1.5rem;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border);
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .custom-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
    }
    
    /* ───────── Cuadro visual para el clasificador ───────── */
    .cuadro-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: calc(var(--radius) + 2px);
        padding: 1.5rem;
        box-shadow: var(--shadow-lg);
        margin: 1rem 0 1.5rem 0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .cuadro-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-glow);
    }
    
    .cuadro-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 1rem;
    }
    
    .cuadro-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--primary);
        margin: 0;
    }
    
    .cuadro-sub {
        font-size: 0.875rem;
        color: var(--muted-foreground);
        margin-top: 0.25rem;
    }
    
    /* ───────── Gradient Primary (Hero Section) ───────── */
    .gradient-primary {
        background: linear-gradient(135deg, hsl(221, 71%, 54%), hsl(221, 83%, 53%));
    }
    
    .gradient-secondary {
        background: linear-gradient(135deg, hsl(220, 17%, 95%), hsl(0, 0%, 100%));
    }
    
    .gradient-glow {
        background: linear-gradient(135deg, hsl(221, 71%, 64%), hsl(221, 83%, 63%));
    }
    
    /* ───────── Buttons ───────── */
    .stButton > button {
        background: var(--primary);
        color: var(--primary-foreground);
        border: none;
        border-radius: var(--radius);
        padding: 0.625rem 1.25rem;
        font-weight: 500;
        font-family: 'Inter', sans-serif;
        transition: all 0.2s ease;
        box-shadow: var(--shadow-sm);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
        background: var(--accent);
    }
    
    .stButton > button:focus {
        box-shadow: 0 0 0 2px var(--ring);
    }
    
    /* Primary button variant */
    button[kind="primary"] {
        background: var(--primary) !important;
        color: var(--primary-foreground) !important;
    }
    
    button[kind="primary"]:hover {
        background: var(--accent) !important;
        box-shadow: var(--shadow-glow) !important;
    }
    
    /* ───────── Tabs ───────── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.5rem;
        border-bottom: 2px solid var(--border);
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 3rem;
        border-radius: var(--radius);
        font-weight: 500;
        color: var(--muted-foreground);
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--foreground);
        background: var(--secondary);
    }
    
    .stTabs [aria-selected="true"] {
        color: var(--primary);
        background: var(--secondary);
        border-bottom: 2px solid var(--primary);
    }
    
    /* ───────── File Uploader ───────── */
    .stFileUploader > div > div {
        border-radius: var(--radius);
        border: 2px dashed var(--primary);
        background: var(--card);
        transition: all 0.2s ease;
    }
    
    .stFileUploader > div > div:hover {
        border-color: var(--accent);
        background: var(--secondary);
    }
    
    /* ───────── Chat Messages ───────── */
    .chat-message {
        padding: 1rem;
        border-radius: var(--radius);
        margin: 0.5rem 0;
        animation: fadeIn 0.4s ease-in-out;
    }
    
    .user-message {
        background: var(--primary);
        color: var(--primary-foreground);
        margin-left: 20%;
        box-shadow: var(--shadow-md);
    }
    
    .assistant-message {
        background: var(--card);
        border: 1px solid var(--border);
        margin-right: 20%;
        box-shadow: var(--shadow-sm);
    }
    
    /* ───────── Alerts & Info Boxes ───────── */
    .stSuccess {
        border-radius: var(--radius);
        border-left: 4px solid var(--success);
        margin: 0.5rem 0;
        background: var(--card);
        border-color: var(--success);
        box-shadow: var(--shadow-sm);
    }
    
    .stWarning {
        border-radius: var(--radius);
        border-left: 4px solid var(--warning);
        margin: 0.5rem 0;
        background: var(--card);
        border-color: var(--warning);
        box-shadow: var(--shadow-sm);
    }
    
    .stError {
        border-radius: var(--radius);
        border-left: 4px solid var(--destructive);
        margin: 0.5rem 0;
        background: var(--card);
        border-color: var(--destructive);
        box-shadow: var(--shadow-sm);
    }
    
    .stInfo {
        border-radius: var(--radius);
        border-left: 4px solid var(--primary);
        margin: 0.5rem 0;
        background: var(--card);
        border-color: var(--primary);
        box-shadow: var(--shadow-sm);
    }
    
    /* ───────── Inputs ───────── */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: var(--radius);
        border: 1px solid var(--input);
        transition: all 0.2s ease;
        font-family: 'Inter', sans-serif;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--ring);
        box-shadow: 0 0 0 2px var(--ring);
    }
    
    /* ───────── Sidebar ───────── */
    .css-1d391kg {
        background: var(--card);
        border-right: 1px solid var(--border);
    }
    
    .css-1d391kg .stSidebar {
        background: var(--card);
    }
    
    /* ───────── Metrics ───────── */
    .metric-container {
        background: var(--primary);
        color: var(--primary-foreground);
        padding: 1rem;
        border-radius: var(--radius);
        text-align: center;
        margin: 0.2rem 0;
        box-shadow: var(--shadow-md);
    }
    
    [data-testid="stMetricValue"] {
        font-family: 'Inter', sans-serif;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        font-family: 'Inter', sans-serif;
        color: var(--muted-foreground);
    }
    
    /* ───────── Dataframes ───────── */
    .stDataFrame {
        border-radius: var(--radius);
        border: 1px solid var(--border);
        overflow: hidden;
    }
    
    /* ───────── Spacing ───────── */
    .stMarkdown div[data-testid="stMarkdownContainer"] > div {
        margin-bottom: 0;
    }
    
    .element-container {
        margin-bottom: 0.5rem;
    }
    
    .stColumn > div {
        margin-bottom: 0.5rem;
    }
    
    .stTextInput > div > div > input {
        margin-bottom: 0;
    }
    
    .stSelectbox > div {
        margin-bottom: 0.3rem;
    }
    
    .css-1d391kg .element-container {
        margin-bottom: 0.3rem;
    }
    
    /* ───────── Animations ───────── */
    @keyframes fadeIn {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }
    
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animate-fade-in {
        animation: fadeIn 0.4s ease-in-out;
    }
    
    .animate-slide-up {
        animation: slideUp 0.5s ease-out;
    }
    
    /* ───────── Glass Effect ───────── */
    .glass-effect {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    /* ───────── Hover Lift Effect ───────── */
    .hover-lift {
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .hover-lift:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
    }
    
    /* ───────── Scrollbar Styling ───────── */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--secondary);
        border-radius: var(--radius);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--muted-foreground);
        border-radius: var(--radius);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--foreground);
    }
    </style>
    """, unsafe_allow_html=True)






def render_sidebar(selected_model: str, api_key: Optional[str] = None) -> tuple:
    """Renderizar la barra lateral con configuración"""
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0; border-bottom: 2px solid var(--primary); margin-bottom: 1.5rem;">
            <h2 style="color: var(--primary); margin: 0; font-size: 1.5rem; font-weight: 600;">⚙️ Configuración</h2>
        </div>
        """, unsafe_allow_html=True)


        # 🔹 Nueva sección: campo de texto personalizado
        st.markdown("---")
        st.subheader("🧩 Contexto")

        project_id = st.text_area(
            "Descripción del proyecto",
            placeholder="Ejemplo: proceso para la gestión de servicios de ambulancias en la ciudad, agendamiento de servicios y gestion de ambulancias para atender las demandas diarias",
            help="Nombre o código interno para identificar el proyecto actual",
            height=120
        )

        # Puedes guardar el valor en session_state para usarlo luego:
        st.session_state.project_id = project_id


        #st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("🤖 Motor de IA")
        
        available_models = [k for k in MODEL_OPTIONS.keys() if k != "local"]

        default_index = available_models.index("gemini") if "gemini" in available_models else 0

        selected_model = st.selectbox(
            "Selecciona el tipo de IA",
            options=list(MODEL_OPTIONS.keys()),
            index=default_index,
            format_func=lambda x: MODEL_OPTIONS[x],
            help="Elige el motor de IA que mejor se adapte a tus necesidades",
            label_visibility="collapsed"
        )
        
        # Manejar API keys según el modelo
        api_key = None
        
        if selected_model == "openai":
            st.markdown("**🔑 API Key requerida**")
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                value="",
                placeholder="Ingresa tu API Key de OpenAI",
                help="Ingresa tu API Key de OpenAI para acceder a GPT models",
                label_visibility="collapsed"
            )
            if not api_key:
                st.info("💡 Necesitas una API Key de OpenAI para usar este modelo")
                
        elif selected_model == "deepseek":
            st.markdown("**🔑 API Key requerida**")
            api_key = st.text_input(
                "DeepSeek API Key",
                type="password",
                value="",
                placeholder="Ingresa tu API Key de DeepSeek",
                help="Ingresa tu API Key de DeepSeek para acceso premium",
                label_visibility="collapsed"
            )
            if not api_key:
                st.info("💡 Necesitas una API Key de DeepSeek para usar este modelo")
                
        elif selected_model == "gemini":
            st.markdown("**🔑 API Key requerida**")
            api_key = st.text_input(
                "Google Gemini API Key",
                type="password",
                value="",
                placeholder="Ingresa tu API Key de Google Gemini",
                help="Ingresa tu API Key de Google Gemini para análisis avanzado de procesos",
                label_visibility="collapsed"
            )
            if not api_key:
                st.info("💡 Necesitas una API Key de Google Gemini para usar este modelo")
                
        else:
            api_key = None
            st.info("✅ Modelo listo para usar sin configuración adicional")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Funcionalidades
        st.markdown("""
        <div style="margin-top: 1.5rem;">
            <h3 style="color: #2C3E50; margin-bottom: 0.8rem; text-align: left;">✨ Documentacion complementaria</h3>
        </div>
        """, unsafe_allow_html=True)
        
#        func_html = ""
#        for functionality in FUNCTIONALITIES:
#            func_html += f"""
#            <div style="
#                background: white;
#                border-radius: 8px;
#                padding: 0.6rem 0.8rem;
#                margin: 0.3rem 0;
#                border-left: 4px solid #1ABC9C;
#                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
#                font-size: 0.9rem;
#            ">
#                {functionality}
#            </div>
#            """
#st.markdown(func_html, unsafe_allow_html=True)
    


#        st.markdown("""
#        <div style="margin-top: 1.5rem;">
#            <h3 style="color: #2C3E50; margin-bottom: 0.8rem; text-align: center;">
#                📘 Textos que deseas tener en cuenta para complementar tu análisis
#            </h3>
#        </div>
#        """, unsafe_allow_html=True)   



        uploaded_files = st.file_uploader(
            "Archivos con información que complementaran las decisiones del agente de IA",
            type=["pdf", "docx", "txt", "csv", "xlsx"],
            accept_multiple_files=True,
            help="Puedes cargar varios archivos a la vez para análisis o procesamiento.",
            label_visibility="visible"
        )
    
    # Guardar en session state
    st.session_state.selected_model = selected_model
    st.session_state.api_key = api_key
    
    return selected_model, api_key


def render_file_upload_tab() -> Optional[object]:
    """Renderizar la pestaña de carga de archivos"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 style="color: var(--primary); margin-bottom: 1rem; font-weight: 700;">📂 Carga Inteligente de Datos</h1>
        <p style="color: var(--muted-foreground); font-size: 1.1rem; margin: 0;">
            Sube tu archivo Excel y comienza el análisis de procesos
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="margin: 1rem 0;">
        <h3 style="color: #2C3E50; text-align: center; margin-bottom: 0.5rem;">⬆️ Selecciona tu archivo</h3>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Arrastra y suelta tu archivo Excel aquí, o haz clic para seleccionar",
        type=['xlsx', 'xls'],
        help="El archivo debe contener las 11 columnas requeridas para análisis de procesos",
        label_visibility="collapsed"
    )
    
    if uploaded_file is None:
        st.markdown("""
        <div style="
            background: var(--secondary);
            border: 2px dashed var(--primary);
            border-radius: var(--radius);
            padding: 1.5rem;
            text-align: center;
            margin-top: 0.8rem;
        ">
            <div style="color: var(--muted-foreground); font-size: 1rem;">
                💡 <strong>¿No tienes el formato correcto?</strong><br>
                Puedes usar nuestro asistente de chat para recibir ayuda
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Información del formato esperado
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown("### 📋 Formato Requerido")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("""
        **Estructura requerida del archivo Excel:**
        
        **📋 Columnas Obligatorias (11 columnas):**
        1. **Estado Actividad** - Estado actual de la actividad
        2. **Actividades del Proceso** - Nombre de la actividad o proceso
        3. **Descripción de las Tareas** - Descripción detallada de las tareas
        4. **Cargo que ejecuta la tarea** - Rol o posición responsable
        5. **Tarea Automatizada** - Si la tarea está automatizada (SI/NO)
        6. **No. Colaboradores que ejecutan la tarea** - Número de personas asignadas
        7. **Volumen Promedio Mensual** - Cantidad promedio mensual
        8. **Tiempo Menor** - Tiempo mínimo registrado
        9. **Tiempo Mayor** - Tiempo máximo registrado  
        10. **Tiempo Prom (Min/Tarea)** - Tiempo promedio en minutos
        11. **Tiempo Estándar (Min/Tarea)** - Tiempo estándar esperado
        """)
    
    with col2:
        st.markdown("""
        <div style="
            background: var(--primary);
            color: var(--primary-foreground);
            padding: 1rem;
            border-radius: var(--radius);
            text-align: center;
            font-size: 0.9rem;
            box-shadow: var(--shadow-md);
        ">
            📊 Máximo 10MB<br>
            📁 Formatos: .xlsx, .xls
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    return uploaded_file


def render_data_preview(df) -> None:
    """Renderizar vista previa de los datos cargados"""
    if df is not None:
        st.markdown("""
        <div class="gradient-primary" style="
            color: white;
            padding: 1rem 2rem;
            border-radius: var(--radius);
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: var(--shadow-glow);
        ">
            <h3 style="margin: 0; color: white;">✅ Archivo cargado exitosamente</h3>
        </div>
        """, unsafe_allow_html=True)
        
        from utils import display_data_overview
        display_data_overview(df)
        
        st.markdown("### 👀 Vista Previa de los Datos")
        
        col1, col2 = st.columns([1, 2])
        with col1:
            show_option = st.selectbox(
                "Mostrar:",
                options=["Primeras 10 filas", "Últimas 10 filas", "Todas las filas", "Muestra aleatoria"],
                help="Selecciona qué filas mostrar en la vista previa"
            )
        
        with col2:
            if show_option == "Muestra aleatoria":
                sample_size = st.slider("Número de filas aleatorias:", 5, min(50, len(df)), 10)
        
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        
        if show_option == "Primeras 10 filas":
            data_to_show = df.head(10)
            st.info(f"📊 Mostrando las primeras 10 filas de {len(df)} filas totales")
        elif show_option == "Últimas 10 filas":
            data_to_show = df.tail(10)
            st.info(f"📊 Mostrando las últimas 10 filas de {len(df)} filas totales")
            if len(df) > 0:
                st.success(f"✅ **Última fila cargada:** Índice {df.index[-1]} (fila {len(df)} del archivo)")
        elif show_option == "Todas las filas":
            data_to_show = df
            st.info(f"📊 Mostrando todas las {len(df)} filas")
        else:
            data_to_show = df.sample(n=min(sample_size, len(df)))
            st.info(f"📊 Mostrando {len(data_to_show)} filas aleatorias de {len(df)} filas totales")
        
        st.dataframe(
            data_to_show, 
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown(f"""
        <div style="
            background: #f8f9fa;
            border-radius: 8px;
            padding: 1rem;
            margin-top: 1rem;
            border-left: 4px solid #1ABC9C;
        ">
            <strong>📈 Información del Dataset:</strong><br>
            • <strong>Total de filas:</strong> {len(df):,}<br>
            • <strong>Total de columnas:</strong> {len(df.columns)}<br>
            • <strong>Memoria utilizada:</strong> {df.memory_usage(deep=True).sum() / 1024:.1f} KB<br>
            • <strong>Primera fila (índice):</strong> {df.index[0] if len(df) > 0 else 'N/A'}<br>
            • <strong>Última fila (índice):</strong> {df.index[-1] if len(df) > 0 else 'N/A'}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        from utils import display_column_info
        display_column_info(df)


def render_process_understanding_tab(uploaded_data) -> None:
    """Renderizar la pestaña de entendimiento del proceso con BPMN"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 style="color: var(--primary); margin-bottom: 1rem; font-weight: 700;">📊 Generador de Diagramas BPMN 2.0</h1>
        <p style="color: var(--muted-foreground); font-size: 1.1rem; margin: 0;">
            Powered by Google Gemini 2.0 - Diagramas BPMN profesionales y estándar
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if uploaded_data is None:
        st.markdown("""
        <div style="
            background: #F8F9FA;
            border: 2px dashed #1ABC9C;
            border-radius: 12px;
            padding: 2rem;
            text-align: center;
            margin: 2rem 0;
        ">
            <div style="color: #7F8C8D; font-size: 1.2rem;">
                📂 <strong>Primero carga tus datos</strong><br>
                Ve a la pestaña "Carga de Datos" para subir tu archivo Excel
            </div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Verificar columnas necesarias
    from utils import find_matching_columns
    from config import FILE_CONFIG
    
    required_columns = ["Actividades del Proceso", "Cargo que ejecuta la tarea"]
    column_matches = find_matching_columns(uploaded_data.columns.tolist(), required_columns)
    
    missing_columns = [col for col in required_columns if col not in column_matches]
    
    if missing_columns:
        st.error(f"❌ No se pudieron encontrar las columnas necesarias: {', '.join(missing_columns)}")
        st.info("💡 Asegúrate de que tu archivo contenga columnas similares a 'Actividades del Proceso' y 'Cargo que ejecuta la tarea'")
        
        st.markdown("**📋 Columnas disponibles en tu archivo:**")
        for col in uploaded_data.columns:
            st.write(f"• {col}")
        return
    
    # Configuración del diagrama
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown("### ⚙️ Configuración del Diagrama BPMN")
    
    col1, col2 = st.columns(2)
    
    with col1:
        diagram_type = st.selectbox(
            "Tipo de diagrama BPMN:",
            options=BPMN_CONFIG["diagram_types"],
            help="Selecciona el tipo de diagrama BPMN que mejor represente tu proceso"
        )
    
    with col2:
        detail_level = st.selectbox(
            "Nivel de detalle:",
            options=["Alto", "Medio", "Básico"],
            help="Controla el nivel de detalle en el diagrama"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Verificar configuración de Gemini
    if "selected_model" not in st.session_state or st.session_state.selected_model != "gemini":
        st.warning("⚠️ Para usar el generador BPMN, selecciona 'Google Gemini 2.0' en la barra lateral")
        return
    
    if "api_key" not in st.session_state or not st.session_state.api_key:
        st.error("❌ Necesitas configurar tu API Key de Google Gemini en la barra lateral")
        return
    
    # Botón para generar diagrama BPMN
    if st.button("📊 Generar Diagrama BPMN 2.0", type="primary", use_container_width=True):
        with st.spinner("🎨 Generando diagrama BPMN profesional..."):
            from gemini_integration import (
                generate_process_diagram_with_gemini_and_bpmn,
                display_expert_diagram
            )
            
            try:
                diagram_result = generate_process_diagram_with_gemini_and_bpmn(
                    uploaded_data,
                    st.session_state.api_key,
                    diagram_type
                )
                
                if diagram_result.get("success"):
                    display_expert_diagram(diagram_result)
                    st.session_state.expert_diagram = diagram_result
                    st.success("✅ Diagrama BPMN 2.0 generado exitosamente!")
                else:
                    st.error(f"❌ Error: {diagram_result.get('error', 'Error desconocido')}")
                
            except Exception as e:
                st.error(f"❌ Error al generar diagrama: {str(e)}")
                import traceback
                st.error(f"🔍 Detalles del error: {traceback.format_exc()}")
    
    # Mostrar diagrama previo si existe
    if "expert_diagram" in st.session_state and st.session_state.expert_diagram:
        st.markdown("### 🎨 Diagrama Anterior")
        
        if st.button("🔄 Ver Diagrama Anterior"):
            from gemini_integration import display_expert_diagram
            display_expert_diagram(st.session_state.expert_diagram)
    
    # Información sobre BPMN
    st.markdown("### 💡 Acerca de BPMN 2.0")
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #1ABC9C, #16A085);
        color: white;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
    ">
        <h4 style="margin: 0 0 1rem 0;">📊 Business Process Model and Notation</h4>
        <ul style="margin: 0; padding-left: 1.5rem;">
            <li><strong>Estándar Internacional:</strong> Notación reconocida mundialmente para modelado de procesos</li>
            <li><strong>Elementos BPMN:</strong> Eventos (círculos), Tareas (rectángulos), Gateways (diamantes), Pools (carriles)</li>
            <li><strong>Compatible:</strong> Camunda Modeler, Bizagi, Draw.io y otras herramientas BPM</li>
            <li><strong>Automatización:</strong> Identifica claramente procesos manuales vs automatizados</li>
            <li><strong>Optimización:</strong> Permite identificar cuellos de botella y oportunidades de mejora</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


def render_chat_tab(uploaded_data) -> None:
    """Renderizar la pestaña de chat con IA"""
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 style="color: var(--primary); margin-bottom: 1rem; font-weight: 700;">🤖 Chat Inteligente</h1>
        <p style="color: var(--muted-foreground); font-size: 1.1rem; margin: 0;">
            Conecta con nuestro experto en optimización de procesos
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 Experto en Optimización")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("""
        **🧠 Especialidades:**
        - Metodologías Six Sigma y Lean
        - Microsoft Power Platform
        - Optimización de procesos
        - Análisis de desperdicios
        """)
    
    with col2:
        st.markdown("""
        **💡 Puedes preguntar sobre:**
        - Identificación de cuellos de botella
        - Estrategias de mejora continua
        - Automatización de procesos
        - Reducción de desperdicios
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if uploaded_data is None:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #F39C12, #E67E22);
            color: white;
            padding: 1.5rem;
            border-radius: 12px;
            text-align: center;
            margin: 2rem 0;
            box-shadow: 0 4px 12px rgba(243, 156, 18, 0.3);
        ">
            <h4 style="margin: 0; color: white;">⚠️ Datos requeridos</h4>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">
                Primero carga un archivo Excel en la pestaña 'Cargar Datos' para comenzar el análisis
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("### 💬 Conversación")
        
        # Mostrar historial de chat
        if st.session_state.messages:
            chat_html = ""
            for message in st.session_state.messages:
                role = message["role"]
                content = message["content"]
                
                if role == "user":
                    chat_html += f"""
                    <div class="chat-message user-message">
                        <strong>👤 Tú:</strong><br>
                        {content}
                    </div>
                    """
                else:
                    chat_html += f"""
                    <div class="chat-message assistant-message">
                        <strong>🤖 Asistente:</strong><br>
                        {content}
                    </div>
                    """
            st.markdown(chat_html, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="margin-top: 1.5rem;">
            <h4 style="color: #2C3E50; margin-bottom: 0.8rem;">Escribe tu pregunta:</h4>
        </div>
        """, unsafe_allow_html=True)
        
        if prompt := st.chat_input("💭 Haz una pregunta sobre optimización de procesos...", key="chat_input"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            st.markdown(f"""
            <div class="chat-message user-message">
                <strong>👤 Tú:</strong><br>
                {prompt}
            </div>
            """, unsafe_allow_html=True)
            
            return prompt
    
    return None


def render_chat_response(selected_model: str, uploaded_data, prompt: str, api_key: Optional[str] = None) -> None:
    """Renderizar respuesta del chat"""
    with st.spinner("🤔 El experto está analizando tu proceso..."):
        from analysis_models import get_analyzer
        
        analyzer = get_analyzer(selected_model, api_key)
        response = analyzer.analyze(uploaded_data, prompt)
    
    st.markdown(f"""
    <div class="chat-message assistant-message">
        <strong>🤖 Asistente:</strong><br>
        {response}
    </div>
    """, unsafe_allow_html=True)
    
    st.session_state.messages.append({"role": "assistant", "content": response})


def render_main_layout() -> None:
    """Renderizar el layout principal de la aplicación"""
    apply_custom_css()
    
    st.markdown(f"""
    <div class="gradient-primary" style="
        text-align: center;
        color: white;
        padding: 2rem;
        border-radius: var(--radius);
        margin-bottom: 2rem;
        box-shadow: var(--shadow-glow);
        position: relative;
        overflow: hidden;
    ">
        <div style="position: relative; z-index: 10;">
            <h1 style="margin: 0; font-size: 2.5rem; font-weight: 700; color: white;">
                {UI_CONFIG['main_title']}
            </h1>
            <p style="margin: 0.5rem 0 0 0; font-size: 1.2rem; opacity: 0.95;">
                Transforma tus procesos con inteligencia artificial
            </p>
        </div>
        <div style="position: absolute; top: 0; right: 0; width: 200px; height: 200px; background: rgba(255,255,255,0.1); border-radius: 50%; filter: blur(60px);"></div>
        <div style="position: absolute; bottom: 0; left: 50%; width: 300px; height: 300px; background: rgba(255,255,255,0.05); border-radius: 50%; filter: blur(60px);"></div>
    </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📂 Carga de Datos", 
        "🎯 Clasificador Lean",
        "🤖 Chat Inteligente",
        "🔍 Generador BPMN",
        "🚀 Proceso TO-BE",
        "🧠 Segmentador de Actividades"
        
    ])
    
    return tab1, tab2, tab3, tab4, tab5, tab6

#de aca ult
    with tab2:
        #st.subheader("🎯 Clasificador Lean")
        #actividad = st.text_input("Actividad")
        #descripcion = st.text_area("Descripción")
        #contexto = st.text_area("Contexto del proceso")

        if st.button("Ejecutar Clasificación"):
            from prompts import create_classification_prompt
            resultado = create_classification_prompt(actividad, descripcion, contexto)
            st.code(resultado)
 #hasta aca ult   

    return tab1, tab2, tab3, tab4, tab5

def render_classifier_tab(uploaded_data) -> None:
    """Renderizar la pestaña de clasificación Lean"""
    import traceback
    from agente_comp import create_classification_prompt, classify_activities_batch, generate_classification_summary

    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 style="color: var(--primary); margin-bottom: 1rem; font-weight: 700;">🎯 Clasificador Lean de Actividades</h1>
        <p style="color: var(--muted-foreground); font-size: 1.1rem; margin: 0;">
            Powered by Google Gemini 2.0 - Identifica actividades de valor vs desperdicio
        </p>
    </div>
    """, unsafe_allow_html=True)

    if uploaded_data is None:
        st.info("📂 Primero carga tus datos desde la pestaña 'Carga de Datos'.")
        return

    if st.session_state.get("selected_model") != "gemini":
        st.warning("⚠️ Para usar el clasificador, selecciona 'Google Gemini 2.0' en la barra lateral.")
        return

    if not st.session_state.get("api_key"):
        st.error("❌ Necesitas configurar tu API Key de Google Gemini en la barra lateral.")
        return

    # Obtener contexto del proceso
    contexto_proceso = st.session_state.get("project_id", "").strip()

    if not contexto_proceso:
        st.warning("⚠️ Debes ingresar una **Descripción del proyecto** antes de clasificar las actividades.")

    # Botón principal (solo uno)
    boton_clasificar = st.button(
        "🚀 Clasificar Actividades con IA",
        type="primary",
        use_container_width=True,
        disabled=not bool(contexto_proceso)  # 🔒 Deshabilitado si no hay contexto
    )

    if boton_clasificar:
        try:
            st.info("🧠 Analizando actividades... por favor espera ⏳")

            # Barra de progreso
            progress_bar = st.progress(0)
            status_text = st.empty()

            def update_progress(current, total, activity_name):
                progress = current / total
                progress_bar.progress(progress)
                status_text.text(f"Analizando: {activity_name} ({current}/{total})")

            # Clasificar con el contexto
            df_resultado = classify_activities_batch(
                uploaded_data,
                st.session_state.api_key,
                contexto_proceso,
                progress_callback=update_progress
            )

            # Limpiar progreso
            progress_bar.empty()
            status_text.empty()

            # Generar resumen
            summary = generate_classification_summary(df_resultado)

            # Guardar en sesión
            st.session_state.classified_data = df_resultado
            st.session_state.classification_summary = summary

            st.success("✅ Clasificación completada exitosamente!")
            st.dataframe(df_resultado)

        except Exception as e:
            st.error(f"❌ Error al clasificar: {str(e)}")
            st.error(f"🔍 Detalles:\n{traceback.format_exc()}")

    # Mostrar resultados anteriores si existen
    if st.session_state.get("classified_data") is not None:
        st.markdown("### 📊 Resultados de Clasificación Anterior")
        if st.button("🔄 Ver Resultados"):
            display_classification_results(
                st.session_state.classified_data,
                st.session_state.classification_summary
            )

def render_activity_segmenter_tab(uploaded_data):
    from agente_div_cla_act import segment_process, export_report

    st.markdown("## 🧠 Segmentador de Actividades (As-IS → Subactividades)")
    
    if st.session_state.get("selected_model") != "gemini":
        st.warning("Selecciona Google Gemini 2.0 en la barra lateral.")
        return
    
    if not st.session_state.get("api_key"):
        st.error("Agrega tu API Key en la barra lateral.")
        return

    proceso = st.text_input("Nombre del proceso", value=st.session_state.get("project_id",""))
    descripcion = st.text_area("Descripción As-Is")

    if st.button("🔎 Dividir y Clasificar Actividades"):
        df = segment_process(proceso, descripcion, st.session_state.api_key)

        if df.empty:
            st.error("No se generaron subactividades")
            return
        
        st.success("✅ Subactividades generadas")
        st.dataframe(df)

        formato = st.selectbox("Formato exportación",["excel","csv","json"])
        file = export_report(df, formato)
        st.download_button("⬇️ Descargar resultados", data=file, file_name=f"subactividades.{formato}")

        st.session_state["subactividades"] = df


#def render_classifier_tab(uploaded_data) -> None:
#    """Renderizar la pestaña de clasificación Lean"""
#    st.markdown("""
#    <div style="text-align: center; margin-bottom: 2rem;">
#        <h1 style="color: #1ABC9C; margin-bottom: 1rem;">🎯 Clasificador Lean de Actividades</h1>
#        <p style="color: #7F8C8D; font-size: 1.1rem; margin: 0;">
#            Powered by Google Gemini 2.0 - Identifica actividades de valor vs desperdicio
#        </p>
#    </div>
#    """, unsafe_allow_html=True)
#    
#    if uploaded_data is None:
#        st.markdown("""
#        <div style="
#            background: #F8F9FA;
#            border: 2px dashed #1ABC9C;
#            border-radius: 12px;
#            padding: 2rem;
#            text-align: center;
#            margin: 2rem 0;
#        ">
#            <div style="color: #7F8C8D; font-size: 1.2rem;">
#                📂 <strong>Primero carga tus datos</strong><br>
#                Ve a la pestaña "Carga de Datos" para subir tu archivo Excel
#            </div>
#        </div>
#        """, unsafe_allow_html=True)
#        return
#    
#    # Verificar que Gemini esté configurado
#    if "selected_model" not in st.session_state or st.session_state.selected_model != "gemini":
#        st.warning("⚠️ Para usar el clasificador, selecciona 'Google Gemini 2.0' en la barra lateral")
#        return
#    
#    if "api_key" not in st.session_state or not st.session_state.api_key:
#        st.error("❌ Necesitas configurar tu API Key de Google Gemini en la barra lateral")
#        return
#    
#    # Información del clasificador
#    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
#    st.markdown("### 🎯 Acerca del Clasificador Lean")
#    
#    col1, col2 = st.columns(2)
#    
#    with col1:
#        st.markdown("""
#        **📋 Categorías de clasificación:**
#        - **Valor** - Actividades que transforman el servicio
#        - **Desperdicio** - Actividades que no agregan valor
#        - **Falta detalle** - Información insuficiente
#        """)
#    
#    with col2:
#        st.markdown("""
#        **🔍 Tipos de desperdicio identificados:**
#        - Espera, Transporte, Sobreproceso
#        - Defectos, Movimiento, Inventario
#        - Sobreproducción, Talento no utilizado
#        """)
#    
#    st.markdown('</div>', unsafe_allow_html=True)
#    
#    # Botón para clasificar
#    if st.button("🚀 Clasificar Actividades con IA", type="primary", use_container_width=True):
#        from agente_comp import create_classification_prompt, create_classification_prompt
#        from agente_comp import classify_activities_batch, generate_classification_summary
#        
#        
#        # Obtener el contexto del proceso desde el session_state
##desde acá
#        contexto_proceso = st.session_state.get("project_id", "").strip()
#
#        # Mostrar aviso si no se ha definido el contexto
#        if not contexto_proceso:
#            st.warning("⚠️ Debes ingresar una **Descripción del proyecto** antes de clasificar las actividades.")
#            boton_clasificar = st.button("🚀 Clasificar Actividades", disabled=True)
#        else:
#            boton_clasificar = st.button("🚀 Clasificar Actividades")
#
#        # Si el botón se presiona y hay contexto, ejecutamos la clasificación
#        if boton_clasificar and contexto_proceso:
#            with st.spinner("Analizando actividades... por favor espera ⏳"):
#                df_resultado = classify_activities_batch(
#                    uploaded_data,
#                    st.session_state.api_key,
#                    contexto_proceso,
#                    progress_callback=update_progress
#                )
#                st.success("✅ Clasificación completada exitosamente.")
#                st.dataframe(df_resultado)
##hasta aca
#
#        # Barra de progreso
#        progress_bar = st.progress(0)
#        status_text = st.empty()
#        
        def update_progress(current, total, activity_name):
            progress = current / total
            progress_bar.progress(progress)
            status_text.text(f"Analizando: {activity_name} ({current}/{total})")
        
        try:
            # Clasificar actividades
            contexto_proceso = st.session_state.get("project_id", "Sin contexto definido") #modi

            df_classified = classify_activities_batch(
                uploaded_data,
                #contexto_proceso = st.session_state.project_id, # esto le meti
                st.session_state.api_key,
                contexto_proceso,
                progress_callback=update_progress
            )
            
            # Generar resumen
            summary = generate_classification_summary(df_classified)
            
            # Guardar en session state
            st.session_state.classified_data = df_classified
            st.session_state.classification_summary = summary
            
            # Limpiar progreso
            progress_bar.empty()
            status_text.empty()
            
            st.success("✅ Clasificación completada exitosamente!")
            
            # Mostrar resultados
            display_classification_results(df_classified, summary)
            
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"❌ Error al clasificar: {str(e)}")
            import traceback
            st.error(f"🔍 Detalles: {traceback.format_exc()}")
    
    # Mostrar resultados previos si existen
    if "classified_data" in st.session_state and st.session_state.classified_data is not None:
        st.markdown("### 📊 Resultados de Clasificación Anterior")
        
        if st.button("🔄 Ver Resultados"):
            display_classification_results(
                st.session_state.classified_data,
                st.session_state.classification_summary
            )


def display_classification_results(df_classified: pd.DataFrame, summary: Dict) -> None:
    """Mostrar resultados de la clasificación en un cuadro visual (card),
    garantizando columnas: 'desperdicio', 'justificación', 'fecha de analisis'."""
    # ── Construir df_view garantizando las 3 columnas solicitadas ─────────────
    df_view = df_classified.copy()

    # 'desperdicio' desde 'Tipo Desperdicio'
    if "desperdicio" not in df_view.columns:
        if "Tipo Desperdicio" in df_view.columns:
            df_view["desperdicio"] = df_view["Tipo Desperdicio"].fillna("").astype(str)
        else:
            df_view["desperdicio"] = ""

    # 'justificación' desde 'Justificación'
    if "justificación" not in df_view.columns:
        if "Justificación" in df_view.columns:
            df_view["justificación"] = df_view["Justificación"].fillna("").astype(str)
        else:
            df_view["justificación"] = ""

    # 'fecha de analisis' desde 'Fecha Análisis'
    if "fecha de analisis" not in df_view.columns:
        if "Fecha Análisis" in df_view.columns:
            df_view["fecha de analisis"] = pd.to_datetime(
                df_view["Fecha Análisis"], errors="coerce"
            ).dt.strftime("%Y-%m-%d %H:%M:%S")
        else:
            df_view["fecha de analisis"] = ""

    # ── Card contenedora ──────────────────────────────────────────────────────
    st.markdown('<div class="cuadro-card">', unsafe_allow_html=True)
    st.markdown("""
      <div class="cuadro-header">
        <div>
          <p class="cuadro-title">🎯 Clasificación Lean – Resultado</p>
          <div class="cuadro-sub">Incluye Valor, Desperdicio y Falta detalle, con justificación y recomendación</div>
        </div>
      </div>
    """, unsafe_allow_html=True)

    # ── Métricas principales ─────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Actividades", summary.get("total_actividades", 0))
    with col2:
        valor_pct = summary.get("porcentaje_valor", 0)
        st.metric("Actividades de Valor", summary.get("valor", 0), delta=f"{valor_pct:.1f}%")
    with col3:
        desperdicio_pct = summary.get("porcentaje_desperdicio", 0)
        st.metric("Desperdicios", summary.get("desperdicio", 0),
                  delta=f"{desperdicio_pct:.1f}%", delta_color="inverse")
    with col4:
        st.metric("Recomendaciones", summary.get("recomendaciones_count", 0))

    # ── Tipos de desperdicio (opcional) ──────────────────────────────────────
    if summary.get("tipos_desperdicio"):
        st.markdown("### 📈 Tipos de Desperdicio Identificados")
        tipos_df = pd.DataFrame(
            list(summary["tipos_desperdicio"].items()),
            columns=["Tipo", "Cantidad"]
        ).sort_values("Cantidad", ascending=False)
        st.bar_chart(tipos_df.set_index("Tipo"))

    # ── Filtros y columnas por defecto (prioriza las 3 solicitadas) ──────────
    st.markdown("### 📋 Detalles de Clasificación")
    fc1, fc2 = st.columns(2)
    with fc1:
        # Construir opciones existentes robustas
        opciones = ["Valor", "Desperdicio", "Falta detalle", "Indeterminado", "Error"]
        existentes = [o for o in opciones if o in df_view.get("Clasificación Lean", pd.Series([], dtype=str)).astype(str).unique()]
        if not existentes:
            existentes = ["Valor", "Desperdicio", "Falta detalle"]
        filtro_clasificacion = st.multiselect(
            "Filtrar por clasificación:",
            options=opciones,
            default=existentes
        )
    with fc2:
        columnas_disponibles = df_view.columns.tolist()
        columnas_default = [col for col in [
            "Actividades del Proceso",
            "Descripción de las Tareas",
            "justificación",
            "fecha de analisis",
            "Clasificación Lean",
            "desperdicio",
            #"Recomendación"
        ] if col in columnas_disponibles]
        if not columnas_default:
            # fallback al set anterior si algo falta
            columnas_default = [col for col in columnas_disponibles
                                if col in ["Actividades del Proceso",
                                           "Descripción de las Tareas",
                                           "Clasificación Lean",
                                           "Justificación"]][:5]
                                           #"Recomendación"]][:5]
        mostrar_columnas = st.multiselect(
            "Columnas a mostrar:",
            options=columnas_disponibles,
            default=columnas_default
        )

    # ── Filtrar y mostrar tabla ──────────────────────────────────────────────
    df_filtrado = df_view.copy()
    if "Clasificación Lean" in df_filtrado.columns and filtro_clasificacion:
        df_filtrado = df_filtrado[df_filtrado["Clasificación Lean"].astype(str).isin(filtro_clasificacion)]

    if mostrar_columnas:
        st.dataframe(df_filtrado[mostrar_columnas], use_container_width=True, hide_index=True)
    else:
        st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    # ── Exportar (usa df_view para incluir las columnas nuevas) ──────────────
    st.markdown("### 📥 Exportar Resultados")
    c1, c2, c3 = st.columns(3)
    from agente_comp import export_classification_report
    excel_data = export_classification_report(df_view, summary, "excel")
    csv_data   = export_classification_report(df_view, summary, "csv")
    json_data  = export_classification_report(df_view, summary, "json")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    with c1:
        st.download_button(
            "📊 Descargar Excel",
            data=excel_data,
            file_name=f"clasificacion_lean_{ts}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    with c2:
        st.download_button(
            "📄 Descargar CSV",
            data=csv_data,
            file_name=f"clasificacion_lean_{ts}.csv",
            mime="text/csv"
        )
    with c3:
        st.download_button(
            "🔧 Descargar JSON",
            data=json_data,
            file_name=f"clasificacion_lean_{ts}.json",
            mime="application/json"
        )

    st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# Tab 5: Proceso TO-BE
# ──────────────────────────────────────────────────────────────────────────────

def render_tobe_tab() -> Optional[str]:
    """Render the Proceso TO-BE tab interface"""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("## 🚀 Proceso TO-BE")
    st.caption("Ejecuta el prompt predefinido para generar el análisis TO-BE.")
    
    # Initialize session state for TO-BE results
    if "tobe_results" not in st.session_state:
        st.session_state.tobe_results = []
    
    # Check for PyTorch compatibility issues
    try:
        import torch
        # Test PyTorch functionality
        _ = torch.tensor([1, 2, 3])
    except RuntimeError as e:
        if "torch" in str(e).lower() or "path" in str(e).lower():
            st.warning("⚠️ **Advertencia de compatibilidad:** Se detectó un problema con PyTorch. El análisis usará el motor local como respaldo.")
    
    # Display predefined prompt
    st.markdown("### 💭 Prompt Predefinido")
    predefined_prompt = get_prompt_TOBE()
    
    # Show the predefined prompt in a highlighted box with scroll
    st.markdown(
        f'<div class="hl" style="background:#F0F4FF; border-left:4px solid var(--brand); padding:1rem; border-radius:12px; margin:1rem 0;">'
        f'<strong>Prompt a ejecutar:</strong><br>'
        f'<div style="max-height:200px; overflow-y:auto; background:#FFFFFF; padding:0.5rem; border-radius:8px; margin-top:0.5rem;">'
        f'<em style="color:#1E293B; font-size:0.9rem; white-space:pre-wrap;">{predefined_prompt[:500]}...</em>'
        f'</div>'
        f'<div style="margin-top:0.5rem; font-size:0.8rem; color:#666;">'
        f'<strong>Longitud total:</strong> {len(predefined_prompt)} caracteres'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Execute button
    execute_clicked = st.button(
        "🚀 Ejecutar Prompt Predefinido", 
        type="primary", 
        use_container_width=True,
        help="Procesará el prompt predefinido y mostrará el resultado"
    )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Return prompt if execute button was clicked
    if execute_clicked:
        st.info("🔄 Ejecutando análisis TO-BE...")
        return predefined_prompt
    
    return None

def render_tobe_response(selected_model: str, prompt: str, api_key: Optional[str] = None) -> None:
    """Render the response for TO-BE analysis"""
    st.info("🔍 **DEBUG: Iniciando render_tobe_response**")
    st.info(f"📊 Parámetros recibidos - Modelo: {selected_model}, Prompt length: {len(prompt) if prompt else 'None'}")
    
    if not prompt:
        st.warning("⚠️ No hay prompt para procesar")
        return
    
    st.info(f"🎯 Procesando análisis TO-BE con modelo: {selected_model}")
    
    # Initialize response variable
    response = ""
    
    with st.spinner("🎯 Analizando proceso y generando optimización TO-BE..."):
        try:
            # Import the analyzer
            from analysis_models import get_analyzer
            analyzer = get_analyzer(selected_model, api_key)
            
            # Create a specialized prompt for TO-BE analysis
            tobe_prompt = f"""
            Analiza el proceso o servicio inicialmente suministrado en su estado actual (AS-IS), identificar desperdicios según la metodología Lean Six Sigma, y diseñar el proceso mejorado (TO-BE) sintetizado en un diagrama SIPOC.
            
            PROMPT ORIGINAL: {prompt}
            
            Formato la respuesta de manera clara y estructurada.
            """
            
            # Get response from the analyzer
            st.info("🔍 **DEBUG: Llamando al analizador...**")
            response = analyzer.analyze(None, tobe_prompt)
            st.info(f"🔍 **DEBUG: Respuesta obtenida - Longitud: {len(response) if response else 'None'}**")
            
            # Store result in session state
            result_entry = {
                "timestamp": st.session_state.get("tobe_results", []),
                "prompt": prompt,
                "response": response,
                "model": selected_model
            }
            
            if "tobe_results" not in st.session_state:
                st.session_state.tobe_results = []
            
            st.session_state.tobe_results.append(result_entry)
            
        except RuntimeError as e:
            if "torch" in str(e).lower() or "path" in str(e).lower():
                st.warning("⚠️ Error de compatibilidad con PyTorch detectado. Usando analizador local como respaldo...")
                # Fallback to local analyzer
                from analysis_models import LocalAnalyzer
                local_analyzer = LocalAnalyzer()
                response = local_analyzer.analyze(None, tobe_prompt)
                
                # Store result in session state
                result_entry = {
                    "timestamp": st.session_state.get("tobe_results", []),
                    "prompt": prompt,
                    "response": response,
                    "model": "local (fallback)"
                }
                
                if "tobe_results" not in st.session_state:
                    st.session_state.tobe_results = []
                
                st.session_state.tobe_results.append(result_entry)
            else:
                response = f"❌ Error de runtime: {str(e)}"
                st.error(response)
                return
        except Exception as e:
            response = f"❌ Error al procesar el análisis TO-BE: {str(e)}"
            st.error(response)
            return
    
    # Display the response
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 🎯 Resultado del Análisis TO-BE")
    
    # Debug information
    st.info(f"📊 Longitud de la respuesta: {len(response)} caracteres")
    
    # Display response in a formatted way
    if response and len(response.strip()) > 0:
        # Usar el método estándar de Streamlit para mostrar la respuesta
        st.markdown("**📋 Respuesta del Análisis:**")
        st.markdown("---")
        st.markdown(response)
        st.markdown("---")
    else:
        st.error("❌ No se generó respuesta del análisis")
        st.markdown("**Información de depuración:**")
        st.code(f"Response type: {type(response)}")
        st.code(f"Response length: {len(response) if response else 'None'}")
        st.code(f"Response content: {repr(response)}")
    
    # Add action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📋 Copiar resultado", use_container_width=True):
            st.write("Resultado copiado al portapapeles")
    with col2:
        if st.button("💾 Guardar análisis", use_container_width=True):
            st.success("Análisis guardado en el historial")
    with col3:
        if st.button("🔄 Nuevo análisis", use_container_width=True):
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Show history if available
    if st.session_state.get("tobe_results") and len(st.session_state.tobe_results) > 1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📚 Historial de Análisis")
        
        for i, result in enumerate(st.session_state.tobe_results[-3:], 1):  # Show last 3
            with st.expander(f"Análisis #{len(st.session_state.tobe_results) - 3 + i} - {result['prompt'][:50]}..."):
                st.markdown(f"**Prompt:** {result['prompt']}")
                st.markdown(f"**Modelo:** {result['model']}")
                st.markdown(f"**Resultado:** {result['response'][:200]}...")
        
        st.markdown("</div>", unsafe_allow_html=True)
