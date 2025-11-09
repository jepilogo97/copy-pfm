"""
Agente Experto en Generación de Diagramas BPMN con Gemini 2.0
Integrado con bpmn_advanced.py para generación XML BPMN 2.0
"""

import google.generativeai as genai
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import re
import unicodedata
from typing import Dict, List, Any, Optional
from config import ANALYSIS_CONFIG, BPMN_CONFIG

# Importar el builder BPMN avanzado y el generador de nombres compactos
from bpmn_advanced import (
    build_bpmn_xml_advanced,
    render_bpmn_xml,
    to_builder_inputs_from_process_data,
    generate_compact_name, 
)

def initialize_gemini(api_key: str) -> bool:
    """Inicializar la configuración de Gemini"""
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        st.error(f"Error configurando Gemini: {str(e)}")
        return False

    
def prepare_data_for_diagram(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Preparar datos del DataFrame para generación de diagramas BPMN
    
    Args:
        df: DataFrame con los datos del proceso
        
    Returns:
        Diccionario con datos estructurados
    """
    from utils import find_matching_columns
    from config import FILE_CONFIG
    
    column_matches = find_matching_columns(df.columns.tolist(), FILE_CONFIG['expected_columns'])
    
    diagram_data = {
        "total_activities": len(df),
        "activities": [],
        "flow_sequence": [],
        "responsibles": {},
        "automation_status": {},
        "time_data": {}
    }
    
    for idx, row in df.iterrows():
        activity_data = {
            "id": f"A{idx+1}",
            "name": "",
            "responsible": "",
            "description": "",
            "automated": False,
            "time_min": None,
            "time_max": None,
            "time_avg": None,
            "time_standard": None,
            "volume": None,
            "collaborators": None
        }
        
        # Mapear datos disponibles
        for expected_col, actual_col in column_matches.items():
            if actual_col in df.columns and pd.notna(row[actual_col]):
                value = str(row[actual_col])
                
                if expected_col == "Actividades del Proceso":
                    activity_data["name"] = value
                elif expected_col == "Cargo que ejecuta la tarea":
                    activity_data["responsible"] = value
                elif expected_col == "Descripción de las Tareas":
                    activity_data["description"] = value
                elif expected_col == "Tarea Automatizada":
                    activity_data["automated"] = value.upper() in ["SI", "SÍ", "YES", "TRUE"]
                elif expected_col == "Tiempo Menor":
                    try:
                        activity_data["time_min"] = float(pd.to_numeric(value, errors='coerce'))
                    except:
                        pass
                elif expected_col == "Tiempo Mayor":
                    try:
                        activity_data["time_max"] = float(pd.to_numeric(value, errors='coerce'))
                    except:
                        pass
                elif expected_col == "Tiempo Prom (Min/Tarea)":
                    try:
                        activity_data["time_avg"] = float(pd.to_numeric(value, errors='coerce'))
                    except:
                        pass
                elif expected_col == "Volumen Promedio Mensual":
                    try:
                        activity_data["volume"] = float(pd.to_numeric(value, errors='coerce'))
                    except:
                        pass
                elif expected_col == "No. Colaboradores que ejecutan la tarea":
                    try:
                        activity_data["collaborators"] = int(pd.to_numeric(value, errors='coerce'))
                    except:
                        pass
        
        # Generar nombre compacto
        compact_name = generate_compact_name(
            activity_data["description"],
            activity_data["name"]
        )
        activity_data["compact_name"] = compact_name
        
        if not activity_data["name"]:
            activity_data["name"] = f"Actividad {idx+1}"
        
        diagram_data["activities"].append(activity_data)
        
        # Agrupar por responsable
        responsible = activity_data["responsible"] or "Sin asignar"
        if responsible not in diagram_data["responsibles"]:
            diagram_data["responsibles"][responsible] = []
        diagram_data["responsibles"][responsible].append(activity_data["id"])
        
        # Agrupar por automatización
        automation_key = "Automatizada" if activity_data["automated"] else "Manual"
        if automation_key not in diagram_data["automation_status"]:
            diagram_data["automation_status"][automation_key] = []
        diagram_data["automation_status"][automation_key].append(activity_data["id"])
    
    return diagram_data


def generate_bpmn_xml_with_advanced_builder(
    process_data: Dict[str, Any],
    diagram_type: str = "Completo"
) -> str:
    """
    Generar XML BPMN 2.0 usando el builder avanzado
    
    Args:
        process_data: Datos del proceso preparados
        diagram_type: Tipo de diagrama BPMN
        
    Returns:
        XML BPMN 2.0 completo
    """
    # Convertir process_data al formato que espera el builder
    builder_input = to_builder_inputs_from_process_data(process_data)
    
    # Configurar opciones según tipo de diagrama
    decisions = []
    timers = []
    messages = []
    subprocesses = []
    
    # Ejemplo: añadir decisiones si hay múltiples actividades
    if len(builder_input["activities"]) >= 3:
        decisions.append({
            "id": "GW_Decision1",
            "name": "¿Proceso válido?",
            "incoming": builder_input["activities"][1]["id"],
            "branches": [
                {"name": "Sí", "target": builder_input["activities"][2]["id"]},
                {"name": "No", "target": builder_input["activities"][0]["id"]}
            ]
        })
    
    # Generar XML BPMN
    xml = build_bpmn_xml_advanced(
        activities=builder_input["activities"],
        flows=builder_input["flows"],
        decisions=decisions,
        timers=timers,
        messages=messages,
        subprocesses=subprocesses,
        pool_name=BPMN_CONFIG["pool_name_default"],
        use_lanes=BPMN_CONFIG["use_lanes"],
        add_di=BPMN_CONFIG["add_di"]
    )
    
    return xml


def render_bpmn_diagram_in_streamlit(bpmn_xml: str, height: int = 800) -> None:
    """
    Renderizar diagrama BPMN usando bpmn-js en Streamlit
    
    Args:
        bpmn_xml: XML BPMN 2.0
        height: Altura del visor en píxeles
    """
    st.markdown("### 🎨 Diagrama BPMN 2.0 Interactivo")
    
    # Usar el render del builder avanzado
    render_bpmn_xml(bpmn_xml, height=height, key="bpmn_viewer_main")
    
    # Botón de descarga
    st.download_button(
        "⬇️ Descargar BPMN (XML)",
        data=bpmn_xml,
        file_name="proceso.bpmn",
        mime="application/xml",
        help="Descarga el archivo BPMN para abrirlo en Camunda Modeler u otras herramientas"
    )


def display_expert_diagram(diagram_data: Dict[str, Any]) -> None:
    """
    Mostrar el diagrama BPMN generado
    
    Args:
        diagram_data: Datos del diagrama (puede incluir XML o código Mermaid)
    """
    if "error" in diagram_data:
        st.error(f"❌ Error en generación de diagrama: {diagram_data['error']}")
        return
    
    # Mostrar análisis si existe
    if "diagram_analysis" in diagram_data:
        st.markdown("### 📊 Análisis del Proceso")
        
        analysis = diagram_data["diagram_analysis"]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Pasos Totales", analysis.get("total_steps", "N/A"))
        
        with col2:
            st.metric("Tasa Automatización", analysis.get("automation_rate", "N/A"))
        
        with col3:
            st.metric("Complejidad", analysis.get("complexity_level", "N/A"))
        
        with col4:
            bottlenecks = analysis.get("bottlenecks", [])
            st.metric("Cuellos de Botella", len(bottlenecks))
    
    # Mostrar diagrama visual
    if "visual_diagram" in diagram_data:
        visual_diagram = diagram_data["visual_diagram"]
        
        # Si hay XML BPMN, renderizarlo con bpmn-js
        if "bpmn_xml" in visual_diagram and visual_diagram["bpmn_xml"]:
            render_bpmn_diagram_in_streamlit(visual_diagram["bpmn_xml"])
        
        # Si hay código Mermaid como alternativa
        elif "mermaid_code" in visual_diagram and visual_diagram["mermaid_code"]:
            st.markdown("#### 📈 Diagrama Mermaid (Alternativo)")
            
            # Mostrar descripción
            if visual_diagram.get("description"):
                st.info(f"📝 **Descripción:** {visual_diagram['description']}")
            
            # Intentar renderizar con streamlit-mermaid
            try:
                import streamlit_mermaid as stmd
                diagram_id = f"mermaid_{hash(visual_diagram['mermaid_code']) % 10000}"
                stmd.st_mermaid(
                    visual_diagram["mermaid_code"], 
                    height=800,
                    key=diagram_id
                )
            except ImportError:
                st.warning("⚠️ streamlit-mermaid no disponible. Mostrando código para copiar.")
                with st.expander("📋 Ver Código Mermaid", expanded=True):
                    st.code(visual_diagram["mermaid_code"], language="mermaid")


def generate_process_diagram_with_gemini_and_bpmn(
    df: pd.DataFrame,
    api_key: str,
    diagram_type: str = "Completo",
    preserve_names: bool = False
) -> Dict[str, Any]:
    """
    Generar diagrama BPMN 2.0 a partir de un DataFrame de proceso.
    - Si preserve_names=True → usa nombres y descripciones EXACTAS del Excel.
    - Si preserve_names=False → permite que Gemini reformule actividades.
    """
    if not initialize_gemini(api_key):
        return {"error": "No se pudo inicializar Gemini"}
    
    try:
        # ============================================================
        # 1️⃣ MODO "PRESERVAR NOMBRES" → SOLO EXCEL (SIN GEMINI)
        # ============================================================
        if preserve_names:
            from utils import find_matching_columns
            from config import FILE_CONFIG
            from bpmn_advanced import build_bpmn_xml_advanced

            column_matches = find_matching_columns(
                df.columns.tolist(),
                FILE_CONFIG['expected_columns']
            )

            activity_col = column_matches.get("Actividades del Proceso")
            desc_col     = column_matches.get("Descripción de las Tareas") 
            resp_col     = column_matches.get("Cargo que ejecuta la tarea")
            auto_col     = column_matches.get("Tarea Automatizada")
            time_std_col = column_matches.get("Tiempo Estándar (Min/Tarea)")
            time_avg_col = column_matches.get("Tiempo Prom (Min/Tarea)")
            tmin_col     = column_matches.get("Tiempo Menor")
            tmax_col     = column_matches.get("Tiempo Mayor")

            activities = []
            for idx, row in df.iterrows():
                act_id = f"A{idx+1}"
                activities.append({
                    "id": act_id,
                    "name": str(row[activity_col]) if activity_col else f"Actividad {idx+1}",
                    "description": str(row[desc_col]) if desc_col and pd.notna(row[desc_col]) else "",
                    "responsible": str(row[resp_col]) if resp_col and pd.notna(row[resp_col]) else "Sin asignar",
                    "automated": str(row[auto_col]).upper() in ["SI", "SÍ", "YES"] if auto_col in df.columns else False,
                    "time_standard": float(row[time_std_col]) if time_std_col and pd.notna(row[time_std_col]) else None,
                    "time_avg": float(row[time_avg_col]) if time_avg_col and pd.notna(row[time_avg_col]) else None,
                    "time_min": float(row[tmin_col]) if tmin_col and pd.notna(row[tmin_col]) else None,
                    "time_max": float(row[tmax_col]) if tmax_col and pd.notna(row[tmax_col]) else None,
                })

            # 🔹 Flujos secuenciales simples (A1 → A2 → ... → An)
            flows = []
            if len(activities) >= 2:
                for i in range(len(activities) - 1):
                    flows.append({
                        "source": activities[i]["id"],
                        "target": activities[i + 1]["id"]
                    })

            # 🔹 Generar XML BPMN sin usar Gemini
            bpmn_xml = build_bpmn_xml_advanced(
                activities=activities,
                flows=flows,
                pool_name="Proceso desde Excel",
                use_lanes=True,
                decisions=[],
                timers=[],
                messages=[],
                subprocesses=[],
                add_di=True,
                show_times=True
            )

            process_data = {
                "activities": activities,
                "flows": flows,
                "decisions": [],
                "messages": [],
                "timers": [],
                "subprocesses": []
            }

        # ============================================================
        # 2️⃣ MODO "GEMINI" → GENERACIÓN AUTOMÁTICA (CON VALIDACIÓN)
        # ============================================================
        else:
            # Usa Gemini para inferir dependencias y tiempos
            process_data = prepare_data_for_diagram(df)

            # Genera el XML con el builder avanzado habitual
            bpmn_xml = generate_bpmn_xml_with_advanced_builder(process_data, diagram_type)

        # ============================================================
        # 3️⃣ ESTRUCTURA FINAL DE RESULTADO
        # ============================================================
        total_acts = len(process_data['activities']) or 1
        automation_rate = (
            len([a for a in process_data['activities'] if a.get('automated')]) / total_acts * 100.0
        )

        diagram_result = {
            "success": True,
            "diagram_analysis": {
                "flow_type": f"Flujo {diagram_type.lower()}",
                "total_steps": len(process_data['activities']),
                "automation_rate": f"{automation_rate:.1f}%",
                "complexity_level": "medio",
                "bottlenecks": [],
                "optimization_opportunities": []
            },
            "visual_diagram": {
                "bpmn_xml": bpmn_xml,
                "diagram_type": diagram_type,
                "description": f"Diagrama BPMN 2.0 {diagram_type.lower()} generado con bpmn-js",
                "visual_elements": {
                    "colors_used": ["#1ABC9C", "#3498DB", "#2ECC71", "#F39C12"],
                    "shapes_used": ["rectangulo", "diamante", "circulo_doble"],
                    "connections": "Flujo direccional BPMN estándar",
                    "icons_used": ["👤", "🤖", "⏱️", "📊", "👥", "🏢"]
                }
            },
            "process_insights": {
                "flow_efficiency": "Proceso BPMN 2.0 estándar generado",
                "critical_path": [],
                "recommendations": [
                    {
                        "type": "bpmn_standard",
                        "description": "Diagrama BPMN 2.0 compatible con Camunda y otras herramientas BPM",
                        "impact": "Compatible con estándares internacionales de modelado"
                    }
                ]
            }
        }
        
        return diagram_result
        
    except Exception as e:
        st.error(f"Error en generación de diagrama: {str(e)}")
        return {"error": str(e)}
