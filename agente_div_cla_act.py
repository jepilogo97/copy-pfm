"""
Agente Divisor de Procesos (As-Is) con Gemini 2.0
Divide un proceso en subactividades clasificadas por tipo funcional.
Clasifica: Cognitiva, Analítica, Operativa, Colaborativa, Decisoria, Administrativa o Espera.
Salida: JSON estructurado o DataFrame para alimentar otros agentes Lean.
"""

import pandas as pd
import json
import streamlit as st
from datetime import datetime
from typing import Dict, List, Any, Optional
import google.generativeai as genai


# =========================================================
# 🔧 Inicialización del modelo Gemini
# =========================================================

def initialize_gemini_segmenter(api_key: str) -> bool:
    """
    Inicializar Gemini para segmentación de procesos
    """
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        st.error(f"Error configurando Gemini: {str(e)}")
        return False


# =========================================================
# 🧠 Prompt del agente divisor de procesos
# =========================================================

def create_subactivities_prompt(proceso_general: str, proceso_as_is: str) -> str:
    """
    Crear prompt para dividir un proceso en subactividades y clasificarlas por tipo funcional.
    
    Args:
        proceso_general (str): Nombre del proceso general
        proceso_as_is (str): Descripción detallada del proceso actual
        
    Raises:
        ValueError: Si proceso_as_is está vacío o contiene solo espacios
    """
   
    if not proceso_as_is or proceso_as_is.isspace():
        raise ValueError("La descripción del proceso As-Is no puede estar vacía")
    

    return f"""
    Eres un **consultor experto en optimización de procesos, análisis de valor y automatización inteligente**, 
    especializado en metodologías **Lean Six Sigma, BPMN, Kaizen, SCAMPER y RPA (Robotic Process Automation)**.
    
    Tu tarea consiste en **analizar un proceso actual (As-Is)**, **dividirlo en subactividades claras y secuenciales**, 
    y **clasificar cada una según su naturaleza funcional**.  
    El resultado se usará en una segunda etapa para evaluar desperdicios Lean y oportunidades de mejora.
    
    ---
    
    ### 🧭 Contexto del proceso:
    Proceso general: **{proceso_general}**
    
    Descripción del proceso As-Is:
    """
    {proceso_as_is}
    """
    
    ---
    
    ### 🎯 Objetivos del análisis:
    1. **Dividir el proceso** en subactividades o pasos atómicos que puedan medirse, observarse o automatizarse.  
    2. **Identificar el tipo de carga de cada subactividad**, según su naturaleza principal.
    3. **No realizar aún análisis de desperdicio o valor**, solo la descripción y clasificación técnica.
    4. **Mantener la secuencia lógica** del flujo de trabajo original.
    
    ---
    
    ### 🧠 Tipos de actividad funcional:
    
    Cada subactividad debe clasificarse en una de las siguientes categorías:
    
    - **Cognitiva** → Requiere comprensión, interpretación o toma de decisiones humanas (ej. analizar, razonar, evaluar).  
    - **Analítica** → Involucra el uso de datos, indicadores o informes para comparar, calcular o diagnosticar.  
    - **Operativa** → Consiste en ejecutar tareas manuales o automáticas directas (ej. registrar, enviar, verificar).  
    - **Colaborativa** → Implica interacción o coordinación entre dos o más roles, áreas o sistemas.  
    - **Decisoria** → Se basa en la selección entre opciones, aprobación o priorización.  
    - **Administrativa** → Documentación, control, registro o soporte al flujo principal.  
    - **De Espera o Transición** → Inactividad, transferencia o espera entre etapas.
    
    ---
    
    ### 🧩 Formato de salida JSON:
    
    Responde **solo en formato JSON válido**, sin texto adicional ni explicaciones fuera del bloque.
    
    {{
      "proceso": "{proceso_general}",
      "numero_subactividades": <int>,
      "subactividades": [
        {{
          "id": 1,
          "nombre": "Nombre breve de la subactividad",
          "descripcion": "Descripción detallada y concreta del paso actual",
          "objetivo": "Resultado o propósito de esta acción dentro del proceso",
          "tipo_actividad": "Cognitiva | Analítica | Operativa | Colaborativa | Decisoria | Administrativa | Espera o Transición",
          "dependencias": "Si depende de otra subactividad, indicar su id; si no, null"
        }},
        ...
      ]
    }}
    
    ---
    
    ### 🧩 Ejemplo de salida esperada:
    
    Proceso general: Atención de emergencias médicas  
    Descripción As-Is: El operador recibe la llamada del paciente, toma los datos, verifica disponibilidad de ambulancias, coordina el despacho y actualiza el registro final.
    
    Respuesta esperada:
    {{
      "proceso": "Atención de emergencias médicas",
      "numero_subactividades": 5,
      "subactividades": [
        {{
          "id": 1,
          "nombre": "Recepción de llamada",
          "descripcion": "El operador atiende la llamada del paciente para registrar la emergencia.",
          "objetivo": "Iniciar el proceso de atención.",
          "tipo_actividad": "Cognitiva",
          "dependencias": null
        }},
        {{
          "id": 2,
          "nombre": "Registro de datos del paciente",
          "descripcion": "El operador ingresa los datos del paciente y del incidente en el sistema.",
          "objetivo": "Capturar la información necesaria para asignar recursos.",
          "tipo_actividad": "Operativa",
          "dependencias": 1
        }},
        {{
          "id": 3,
          "nombre": "Verificación de disponibilidad de ambulancias",
          "descripcion": "Se consulta el sistema o se analiza el tablero de recursos para verificar ambulancias disponibles.",
          "objetivo": "Asegurar la disponibilidad del recurso adecuado.",
          "tipo_actividad": "Analítica",
          "dependencias": 2
        }},
        {{
          "id": 4,
          "nombre": "Asignación y coordinación del conductor",
          "descripcion": "El operador notifica al conductor disponible y coordina la salida de la ambulancia.",
          "objetivo": "Garantizar la ejecución del servicio de atención médica.",
          "tipo_actividad": "Colaborativa",
          "dependencias": 3
        }},
        {{
          "id": 5,
          "nombre": "Registro final del evento",
          "descripcion": "Se actualiza el sistema con los detalles del despacho y atención realizada.",
          "objetivo": "Cerrar el registro de atención y mantener trazabilidad.",
          "tipo_actividad": "Administrativa",
          "dependencias": 4
        }}
      ]
    }}
    
    ---
    
    ### 🧩 Instrucciones finales:
    - No incluyas texto antes o después del JSON.  
    - Si el proceso está incompleto o ambiguo, asume un flujo lógico y explícitalo en las subactividades.  
    - Evita duplicar pasos, redundancias o comentarios.
    - El JSON resultante debe ser **válido y utilizable** por otro sistema para su posterior clasificación Lean.
    
    Responde únicamente con el **JSON final**.
    """
    

# =========================================================
# ⚙️ Función principal de segmentación
# =========================================================

def segment_process(proceso_general: str, proceso_as_is: str, api_key: str) -> pd.DataFrame:
    """
    Generar subactividades del proceso usando Gemini
    """
    if not initialize_gemini_segmenter(api_key):
        st.error("No se pudo inicializar Gemini")
        return pd.DataFrame()

    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash-exp",
        generation_config={"temperature": 0.25, "max_output_tokens": 1500}
    )

    prompt = create_subactivities_prompt(proceso_general, proceso_as_is)

    try:
        response = model.generate_content(prompt)
        text = response.text.strip().replace("```json", "").replace("```", "").strip()

        # Parsear JSON generado
        result = json.loads(text)
        subacts = result.get("subactividades", [])

        df = pd.DataFrame(subacts)
        df["proceso"] = result.get("proceso", proceso_general)
        df["fecha_generacion"] = datetime.now().isoformat()

        return df

    except json.JSONDecodeError as e:
        st.error(f"Error al analizar JSON: {e}")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error generando subactividades: {e}")
        return pd.DataFrame()


# =========================================================
# 📊 Resumen del proceso segmentado
# =========================================================

def generate_segmentation_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generar resumen estadístico del proceso segmentado
    """
    if df.empty:
        return {}

    total = len(df)
    tipos = df["tipo_actividad"].value_counts().to_dict() if "tipo_actividad" in df.columns else {}

    return {
        "total_subactividades": total,
        "tipos_actividad": tipos,
        "porcentaje_operativas": (tipos.get("Operativa", 0) / total * 100) if total > 0 else 0,
        "porcentaje_cognitivas": (tipos.get("Cognitiva", 0) / total * 100) if total > 0 else 0,
        "porcentaje_analiticas": (tipos.get("Analítica", 0) / total * 100) if total > 0 else 0,
    }


# =========================================================
# 💾 Exportación del reporte
# =========================================================

def export_segmentation_report(
    df_segmented: pd.DataFrame,
    summary: Dict[str, Any],
    format: str = "excel"
) -> bytes:
    """
    Exportar reporte de segmentación (Excel, CSV, JSON)
    """
    if format == "excel":
        from io import BytesIO
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df_segmented.to_excel(writer, sheet_name="Subactividades", index=False)
            pd.DataFrame([summary]).to_excel(writer, sheet_name="Resumen", index=False)
        return output.getvalue()

    elif format == "csv":
        return df_segmented.to_csv(index=False).encode("utf-8")

    elif format == "json":
        data = {"subactividades": df_segmented.to_dict(orient="records"), "resumen": summary}
        return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")

    return b""


# =========================================================
# 🧪 Ejemplo de uso (modo script)
# =========================================================

if __name__ == "__main__":
    st.title("🧩 Agente Divisor de Procesos (As-Is)")

    api_key = st.text_input("🔑 API Key de Gemini", type="password")
    proceso = st.text_input("🏭 Nombre del proceso general", "Atención de emergencias médicas")
    # En la sección main
    descripcion = st.text_area(
        "🧾 Descripción del proceso As-Is",
        "El operador recibe la llamada...",
        max_chars=1000,  # Limitar longitud
        help="Describe el proceso actual en detalle (máximo 1000 caracteres)"
    )

    if not descripcion.strip():
        st.warning("Por favor ingrese una descripción del proceso")

    if st.button("🚀 Generar subactividades"):
        df = segment_process(proceso, descripcion, api_key)
        if not df.empty:
            st.success("✅ Proceso segmentado correctamente.")
            st.dataframe(df)

            summary = generate_segmentation_summary(df)
            st.json(summary)

            formato = st.selectbox("📤 Exportar como:", ["excel", "csv", "json"])
            file_data = export_segmentation_report(df, summary, formato)

            st.download_button(
                label=f"⬇️ Descargar reporte en {formato.upper()}",
                data=file_data,
                file_name=f"segmentacion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{formato}",
                mime="application/octet-stream"
            )
