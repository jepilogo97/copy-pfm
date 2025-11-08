"""
Utilidades comunes para RAC Assistant
"""

import pandas as pd
import streamlit as st
import re
from typing import Dict, Any, Optional
from config import FILE_CONFIG, UI_CONFIG


import os
import tempfile
import json
from datetime import datetime
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader, UnstructuredWordDocumentLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import JinaEmbeddings
import google.generativeai as genai



def recuperar_contexto(query: str, k: int = 3) -> str:
    """
    Recupera los fragmentos más relevantes desde la base vectorial
    según una consulta o descripción del problema.
    
    Args:
        query: Texto de la pregunta o tema a consultar.
        k: Número de fragmentos a recuperar (por defecto 3).
    """
    vector_store = inicializar_chroma()
    resultados = vector_store.similarity_search(query, k=k)

    contexto = "\n\n".join([doc.page_content for doc in resultados])
    return contexto


def inicializar_embeddings():
    api_key = os.getenv("JINA_API_KEY")
    if not api_key:
        raise ValueError("❌ No se encontró la variable de entorno JINA_API_KEY")
    
    return JinaEmbeddings(
        jina_api_key=api_key,
        model_name="jina-embeddings-v2-base-es"
    )

def inicializar_gemini_model(model_name: str = "gemini-2.0-flash"):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("❌ No se encontró la variable de entorno GOOGLE_API_KEY")

    genai.configure(api_key=api_key)

    try:
        model = genai.GenerativeModel(model_name)
        print(f"✅ Modelo {model_name} inicializado correctamente.")
        return model
    except Exception as e:
        raise RuntimeError(f"⚠️ Error al inicializar el modelo {model_name}: {e}")


def inicializar_chroma():
    persist_directory = "D:/DESCARGAS/AI/tarea2/vectorial"

    vector_store = Chroma(
        collection_name="opt-desperdicios",
        embedding_function=inicializar_embeddings(),
        persist_directory=persist_directory
    )
    return vector_store

def procesar_y_guardar_archivos(uploaded_files):
    """
    Procesa archivos cargados en Streamlit, los convierte en embeddings y los almacena en Chroma.
    """
    if not uploaded_files:
        return "⚠️ No se cargaron archivos."

    vector_store = inicializar_chroma()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    for file in uploaded_files:
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            tmp_file.write(file.read())
            tmp_path = tmp_file.name

        # Seleccionar loader según el tipo de archivo
        if file.name.endswith(".pdf"):
            loader = PyPDFLoader(tmp_path)
        elif file.name.endswith(".txt"):
            loader = TextLoader(tmp_path)
        elif file.name.endswith(".csv"):
            loader = CSVLoader(tmp_path)
        elif file.name.endswith(".docx"):
            loader = UnstructuredWordDocumentLoader(tmp_path)
        elif file.name.endswith(".xlsx"):
            from langchain_community.document_loaders import UnstructuredExcelLoader
            loader = UnstructuredExcelLoader(tmp_path)
        else:
            os.remove(tmp_path)
            continue

        docs = loader.load()
        chunks = text_splitter.split_documents(docs)

        # Almacenar en la base vectorial
        vector_store.add_documents(chunks)

        os.remove(tmp_path)

    # Guardar los cambios
        vector_store.persist()
    return "✅ Archivos procesados y almacenados correctamente en ChromaDB."



### desde aca jean 




def normalize_column_name(col_name: str) -> str:
    """
    Normalizar nombre de columna para comparación flexible
    
    Args:
        col_name: Nombre original de la columna
        
    Returns:
        Nombre normalizado (sin acentos, números, caracteres especiales)
    """
    col_name = str(col_name).strip().lower()
    
    # Reemplazar acentos y ñ
    replacements = str.maketrans("áéíóúñ", "aeioun")
    normalized = col_name.translate(replacements)
    
    # Eliminar números y puntos
    normalized = re.sub(r'[\d\.]', '', normalized)
    
    # Eliminar caracteres especiales (dejar solo letras y espacios)
    normalized = re.sub(r'[^a-z\s]', '', normalized)
    
    # Colapsar múltiples espacios
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    
    return normalized


def find_matching_columns(df_columns: list, expected_columns: list) -> Dict[str, str]:
    """
    Encontrar mapeo entre columnas del DataFrame y columnas esperadas
    
    Args:
        df_columns: Lista de columnas del DataFrame
        expected_columns: Lista de columnas esperadas
        
    Returns:
        Diccionario {columna_esperada: columna_encontrada}
    """
    matches = {}
    df_cols_normalized = {normalize_column_name(col): col for col in df_columns}
    
    for expected_col in expected_columns:
        expected_normalized = normalize_column_name(expected_col)
        
        # 1. Coincidencia exacta
        if expected_normalized in df_cols_normalized:
            matches[expected_col] = df_cols_normalized[expected_normalized]
            continue
            
        # 2. Coincidencia parcial
        for df_col_norm, df_col_orig in df_cols_normalized.items():
            if expected_normalized in df_col_norm or df_col_norm in expected_normalized:
                matches[expected_col] = df_col_orig
                break
                
        # 3. Búsqueda por palabras clave (>3 caracteres)
        if expected_col not in matches:
            expected_keywords = expected_normalized.split()
            for df_col_norm, df_col_orig in df_cols_normalized.items():
                if any(keyword in df_col_norm for keyword in expected_keywords if len(keyword) > 3):
                    matches[expected_col] = df_col_orig
                    break
    
    return matches


def convert_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convertir automáticamente columnas que deberían ser numéricas
    
    Args:
        df: DataFrame a procesar
        
    Returns:
        DataFrame con columnas numéricas convertidas
    """
    numeric_columns_mapping = {
        "Tiempo Menor": ["tiempo", "menor"],
        "Tiempo Mayor": ["tiempo", "mayor"], 
        "Tiempo Prom (Min/Tarea)": ["tiempo", "prom", "min"],
        "Tiempo Estándar (Min/Tarea)": ["tiempo", "estándar", "estandar", "min"],
        "No. Colaboradores que ejecutan la tarea": ["colaboradores", "no", "número", "numero"],
        "Volumen Promedio Mensual": ["volumen", "promedio", "mensual"]
    }
    
    for col in df.columns:
        col_lower = col.lower()
        
        # Verificar si debería ser numérica
        should_be_numeric = False
        for pattern_key, keywords in numeric_columns_mapping.items():
            if all(keyword in col_lower for keyword in keywords):
                should_be_numeric = True
                break
        
        if should_be_numeric:
            try:
                # Limpiar y convertir
                cleaned_col = df[col].astype(str).str.strip()
                cleaned_col = cleaned_col.replace(['', 'nan', 'NaN', 'NULL', 'null', 'N/A', 'n/a'], pd.NA)
                cleaned_col = cleaned_col.str.replace(r'[^\d.,\-]', '', regex=True)
                cleaned_col = cleaned_col.str.replace(',', '.')
                df[col] = pd.to_numeric(cleaned_col, errors='coerce')
            except Exception as e:
                st.warning(f"⚠️ No se pudo convertir '{col}' a numérico: {str(e)}")
    
    return df


def load_excel_file(uploaded_file) -> Optional[pd.DataFrame]:
    """
    Cargar archivo Excel y retornar DataFrame
    
    Args:
        uploaded_file: Archivo subido por el usuario
        
    Returns:
        DataFrame con los datos o None si hay error
    """
    try:
        if uploaded_file.name.endswith(tuple(f'.{ext}' for ext in FILE_CONFIG['allowed_extensions'])):
            df = pd.read_excel(
                uploaded_file,
                engine='openpyxl',
                na_values=['', ' ', 'N/A', 'n/a', 'NULL', 'null'],
                keep_default_na=True,
                header=0,
                dtype=str  # Leer como texto inicialmente
            )
            
            # Limpiar filas completamente vacías
            df = df.dropna(how='all')
            
            # Convertir columnas numéricas
            df = convert_numeric_columns(df)
            
            st.success(f"✅ Archivo cargado: {len(df)} filas, {len(df.columns)} columnas")
            
            return df
        else:
            st.error(f"Por favor, sube un archivo Excel ({', '.join(FILE_CONFIG['allowed_extensions'])})")
            return None
    except Exception as e:
        st.error(f"Error al cargar el archivo: {str(e)}")
        st.error("💡 Verifica que el archivo no esté corrupto y tenga el formato correcto")
        return None


def validate_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validar estructura del DataFrame para análisis de procesos
    
    Args:
        df: DataFrame a validar
        
    Returns:
        Diccionario con información de validación
    """
    validation_result = {
        "is_valid": True,
        "errors": [],
        "warnings": [],
        "suggestions": [],
        "column_mapping": {}
    }
    
    # Mapear columnas
    column_matches = find_matching_columns(df.columns.tolist(), FILE_CONFIG['expected_columns'])
    validation_result["column_mapping"] = column_matches
    
    # Verificar columnas requeridas
    required_columns = set(FILE_CONFIG['expected_columns'])
    matched_columns = set(column_matches.keys())
    missing_columns = required_columns - matched_columns
    
    if missing_columns:
        validation_result["is_valid"] = False
        validation_result["errors"].append(
            f"Columnas requeridas faltantes ({len(missing_columns)}): {', '.join(sorted(missing_columns))}"
        )
    
    # Verificar si hay datos
    if df.empty:
        validation_result["is_valid"] = False
        validation_result["errors"].append("El archivo está vacío")
    
    # Validaciones específicas (solo si no está vacío)
    if not df.empty and len(missing_columns) == 0:
        
        # Validar columnas de tiempo
        time_columns = ["Tiempo Menor", "Tiempo Mayor", "Tiempo Prom (Min/Tarea)", "Tiempo Estándar (Min/Tarea)"]
        for expected_col in time_columns:
            if expected_col in column_matches:
                actual_col = column_matches[expected_col]
                if not pd.api.types.is_numeric_dtype(df[actual_col]):
                    try:
                        df[actual_col] = pd.to_numeric(df[actual_col], errors='coerce')
                        if pd.api.types.is_numeric_dtype(df[actual_col]):
                            validation_result["suggestions"].append(
                                f"✅ Columna '{actual_col}' convertida a numérica"
                            )
                    except:
                        validation_result["warnings"].append(
                            f"La columna '{actual_col}' debería ser numérica"
                        )
                
                # Verificar valores negativos
                if pd.api.types.is_numeric_dtype(df[actual_col]) and (df[actual_col] < 0).any():
                    validation_result["warnings"].append(
                        f"La columna '{actual_col}' contiene valores negativos"
                    )
        
        # Validar columnas numéricas generales
        numeric_columns = ["No. Colaboradores que ejecutan la tarea", "Volumen Promedio Mensual"]
        for expected_col in numeric_columns:
            if expected_col in column_matches:
                actual_col = column_matches[expected_col]
                if not pd.api.types.is_numeric_dtype(df[actual_col]):
                    try:
                        df[actual_col] = pd.to_numeric(df[actual_col], errors='coerce')
                        if pd.api.types.is_numeric_dtype(df[actual_col]):
                            validation_result["suggestions"].append(
                                f"✅ Columna '{actual_col}' convertida a numérica"
                            )
                    except:
                        validation_result["warnings"].append(
                            f"La columna '{actual_col}' debería ser numérica"
                        )
        
        # Validar columna de automatización
        if "Tarea Automatizada" in column_matches:
            actual_col = column_matches["Tarea Automatizada"]
            unique_values = df[actual_col].dropna().str.upper().unique()
            expected_values = {"SI", "NO", "SÍ"}
            if not all(val in expected_values for val in unique_values):
                validation_result["warnings"].append(
                    f"La columna '{actual_col}' debería contener: SI/NO/SÍ"
                )
        
        # Validar consistencia de tiempos
        if "Tiempo Menor" in column_matches and "Tiempo Mayor" in column_matches:
            menor_col = column_matches["Tiempo Menor"]
            mayor_col = column_matches["Tiempo Mayor"]
            invalid_times = df[menor_col] > df[mayor_col]
            if invalid_times.any():
                validation_result["warnings"].append(
                    f"Hay {invalid_times.sum()} filas donde '{menor_col}' > '{mayor_col}'"
                )
    
    # Advertir sobre datos faltantes
    missing_data_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
    if missing_data_ratio > 0.1:
        validation_result["warnings"].append(
            f"Alto porcentaje de datos faltantes: {missing_data_ratio:.1%}"
        )
    
    return validation_result


def display_data_overview(df: pd.DataFrame) -> None:
    """Mostrar resumen del dataset con métricas principales"""
    st.markdown("### 📊 Métricas del Dataset")
    cols = st.columns(UI_CONFIG['metrics_columns'])
    
    metrics_data = [
        ("📊", "Filas", df.shape[0], "#3498DB"),
        ("📋", "Columnas", df.shape[1], "#1ABC9C"),
        ("⚠️", "Valores faltantes", df.isnull().sum().sum(), "#F39C12"),
        ("💾", "Memoria", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB", "#9B59B6")
    ]
    
    for i, (icon, label, value, color) in enumerate(metrics_data):
        with cols[i]:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {color}, {color}dd);
                color: white;
                padding: 1.2rem 0.8rem;
                border-radius: 12px;
                text-align: center;
                box-shadow: 0 4px 12px {color}33;
                margin-bottom: 0.5rem;
            ">
                <div style="font-size: 1.8rem; margin-bottom: 0.3rem;">{icon}</div>
                <div style="font-size: 1.1rem; font-weight: 600; margin-bottom: 0.2rem;">{value}</div>
                <div style="font-size: 0.85rem; opacity: 0.9;">{label}</div>
            </div>
            """, unsafe_allow_html=True)


def display_column_info(df: pd.DataFrame) -> None:
    """Mostrar información detallada de columnas"""
    from config import FILE_CONFIG
    
    column_matches = find_matching_columns(df.columns.tolist(), FILE_CONFIG['expected_columns'])
    
    col_info = []
    for col in df.columns:
        col_data = df[col]
        dtype_str = str(col_data.dtype)
        
        # Verificar si está mapeada
        mapped_to_required = None
        for expected_col, actual_col in column_matches.items():
            if actual_col == col:
                mapped_to_required = expected_col
                break
        
        # Calcular estadísticas según tipo
        if pd.api.types.is_numeric_dtype(col_data):
            non_null = col_data.dropna()
            if len(non_null) > 0:
                stats_info = f"Min: {non_null.min():.2f}, Max: {non_null.max():.2f}, Prom: {non_null.mean():.2f}"
            else:
                stats_info = "Sin datos numéricos"
        else:
            unique_vals = len(col_data.dropna().unique())
            most_common = col_data.mode().iloc[0] if len(col_data.mode()) > 0 else "N/A"
            stats_info = f"Valores únicos: {unique_vals}, Más común: {str(most_common)[:30]}"
        
        col_info.append({
            'Columna': col,
            'Mapeada a': mapped_to_required if mapped_to_required else "No mapeada",
            'Tipo': dtype_str,
            'Valores únicos': col_data.nunique(),
            'Valores faltantes': col_data.isnull().sum(),
            'Porcentaje faltantes': f"{(col_data.isnull().sum() / len(df) * 100):.1f}%",
            'Estadísticas': stats_info,
            'Es requerida': mapped_to_required is not None
        })
    
    col_df = pd.DataFrame(col_info)
    
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("📊 Análisis Detallado de Columnas")
    
    st.dataframe(
        col_df, 
        use_container_width=True,
        hide_index=True
    )
    
    # Validación de columnas requeridas
    st.markdown("### 🎯 Validación de Columnas Requeridas")
    
    required_cols = set(FILE_CONFIG['expected_columns'])
    matched_cols = set(column_matches.keys())
    missing_cols = required_cols - matched_cols
    extra_cols = set(df.columns) - set(column_matches.values())
    
    col1, col2 = st.columns(2)
    
    with col1:
        if missing_cols:
            st.error(f"❌ **Columnas faltantes ({len(missing_cols)}):**")
            for col in sorted(missing_cols):
                st.write(f"• {col}")
        else:
            st.success("✅ **Todas las columnas requeridas están mapeadas**")
    
    with col2:
        if extra_cols:
            st.warning(f"⚠️ **Columnas adicionales ({len(extra_cols)}):**")
            for col in sorted(extra_cols):
                st.write(f"• {col}")
        else:
            st.info("ℹ️ **No hay columnas adicionales**")
    
    st.markdown('</div>', unsafe_allow_html=True)


def initialize_session_state() -> None:
    """Inicializar el estado de la sesión de Streamlit"""
    default_state = {
        "messages": [],
        "uploaded_data": None,
        "analysis_results": None,
        "expert_diagram": None,
        "selected_model": "local",
        "api_key": None
    }
    
    for key, value in default_state.items():
        if key not in st.session_state:
            st.session_state[key] = value


def display_footer() -> None:
    """Mostrar el footer de la aplicación"""
    st.markdown("""
    <div style="
        margin-top: 3rem;
        padding: 2rem;
        background: linear-gradient(135deg, #2C3E50 0%, #34495E 100%);
        color: white;
        border-radius: 12px;
        text-align: center;
    ">
        <h4 style="margin: 0 0 0.5rem 0; color: #1ABC9C;">🚀 RAC Assistant</h4>
        <p style="margin: 0; opacity: 0.8;">
            Optimización Inteligente de Procesos con IA
        </p>
        <div style="margin-top: 1rem; opacity: 0.6;">
            Powered by Advanced AI Technology
        </div>
    </div>
    """, unsafe_allow_html=True)