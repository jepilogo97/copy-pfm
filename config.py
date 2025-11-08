"""
Configuración centralizada de RAC Assistant
"""

# Configuración de página Streamlit
PAGE_CONFIG = {
    "page_title": "RAC Assistant - Optimización con IA",
    "page_icon": "🚀",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Modelos de IA disponibles
MODEL_OPTIONS = {
    "gemini": "Google Gemini 2.0 (Requiere API Key)",
    "huggingface": "Hugging Face (Online)",
    "openai": "OpenAI (Requiere API Key)",
    "deepseek": "DeepSeek (Requiere API Key)"
}

# Configuración de análisis de IA
ANALYSIS_CONFIG = {
    "sample_rows": 10,
    # OpenAI
    "max_tokens_openai": 2000,
    "temperature_openai": 0.7,
    # Hugging Face
    "timeout_huggingface": 30,
    # DeepSeek
    "max_tokens_deepseek": 1500,
    "temperature_deepseek": 0.7,
    "timeout_deepseek": 60,
    # Gemini
    "max_tokens_gemini": 4000,
    "temperature_gemini": 0.3,
    "timeout_gemini": 120,
    # Reintentos
    "retry_attempts": 3,
    "retry_delay": 2
}

# Configuración de archivos Excel
FILE_CONFIG = {
    "allowed_extensions": ['xlsx', 'xls'],
    "expected_columns": [
        "Estado Actividad",
        "Actividades del Proceso", 
        "Descripción de las Tareas",
        "Cargo que ejecuta la tarea",
        "Tarea Automatizada",
        "No. Colaboradores que ejecutan la tarea",
        "Volumen Promedio Mensual",
        "Tiempo Menor",
        "Tiempo Mayor", 
        "Tiempo Prom (Min/Tarea)",
        "Tiempo Estándar (Min/Tarea)"
    ],
    "max_file_size_mb": 10
}

# Configuración de UI
UI_CONFIG = {
    "sidebar_title": "⚙️ Configuración",
    "main_title": "🚀 Optimización Inteligente de Procesos",
    "metrics_columns": 4,
    "primary_color": "#1ABC9C",
    "secondary_color": "#3498DB",
    "accent_color": "#E74C3C",
    "background_color": "#F8F9FA"
}

# Funcionalidades principales
FUNCTIONALITIES = [
    "📂 Carga inteligente de archivos Excel",
    "🔍 Análisis avanzado de desperdicios Lean",
    "🧠 Clasificación automática Six Sigma",
    "⚡ Automatización Power Platform",
    "🤖 Chat inteligente con experto en procesos",
    "📊 Diagramas BPMN 2.0 profesionales",
    "🗺️ Roadmap personalizado de optimización"
]

# Configuración de BPMN
BPMN_CONFIG = {
    "pool_name_default": "Proceso",
    "use_lanes": True,
    "add_di": True,
    "diagram_types": [
        "Completo",
        "Flujo Secuencial", 
        "Por Responsables (Pools)",
        "Enfoque Automatización"
    ]
}