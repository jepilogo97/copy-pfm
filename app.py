"""
RAC Assistant - Aplicación principal para optimización de procesos con IA
Versión: 2.0.0
- BPMN 2.0 Advanced integrado con tiempos estándar
- Layout optimizado sin líneas entrecruzadas
- Múltiples modelos de IA soportados
"""

import streamlit as st
import sys
from config import PAGE_CONFIG
from utils import (
    initialize_session_state, 
    load_excel_file, 
    validate_dataframe,
    display_footer
)
from ui_components import (
    render_sidebar,
    render_main_layout,
    render_file_upload_tab,
    render_data_preview,
    render_process_understanding_tab,
    render_chat_tab,
    render_chat_response,
    render_classifier_tab,
    render_tobe_tab,
    render_tobe_response,
    render_activity_segmenter_tab,
    render_dependency_validator_tab
)

def main():
    """Función principal de la aplicación"""
    try:
        # Configurar página
        st.set_page_config(**PAGE_CONFIG)

        # Estado de sesión
        initialize_session_state()

        # Sidebar
        selected_model, api_key = render_sidebar(
            st.session_state.get("selected_model", "local"),
            st.session_state.get("api_key")
        )
        st.session_state.selected_model = selected_model
        st.session_state.api_key = api_key

        # Tabs
        tab1, tab2, tab3, tab4, tab5, tab6, tab7 = render_main_layout()




# ============== TAB 1: CARGA DE DATOS ==============
#        with tab1:
#            uploaded_file = render_file_upload_tab()
#            if uploaded_file is not None:
#                df = load_excel_file(uploaded_file)
#                if df is not None:
#                    validation = validate_dataframe(df)
#                    # 🟩 NUEVA CAJA DE TEXTO: CONTEXTO DEL PROCESO
#                    st.markdown("### 🧠 Contexto del proceso")
#                    st.info("Describe brevemente el proceso que se analizará. Ejemplo: *programación y asignación de servicios de ambulancias en la ciudad*")
#                    contexto_input = st.text_area(
#                        "Ingresa el contexto del proceso:",
#                        value=st.session_state.get("contexto_proceso", ""),
#                        placeholder="Ejemplo: programación y asignación de servicios de ambulancias en la ciudad"
#                    )
#
#                    if validation["is_valid"]:
#                        st.session_state.uploaded_data = df
#                        for warning in validation.get("warnings", []):
#                            st.warning(f"⚠️ {warning}")
#                        for suggestion in validation.get("suggestions", []):
#                            st.info(f"💡 {suggestion}")
#                        render_data_preview(df)
#
#                        
#                        # Guardar en sesión
#                        st.session_state.contexto_proceso = contexto_input
#
#                    else:
#                        for error in validation.get("errors", []):
#                            st.error(f"❌ {error}")
#                        for warning in validation.get("warnings", []):
#                            st.warning(f"⚠️ {warning}")
#                        for suggestion in validation.get("suggestions", []):
#                            st.info(f"💡 {suggestion}")


        # ============== TAB 1: CARGA DE DATOS ==============
        with tab1:
            uploaded_file = render_file_upload_tab()
            if uploaded_file is not None:
                df = load_excel_file(uploaded_file)
                if df is not None:
                    validation = validate_dataframe(df)
                    if validation["is_valid"]:
                        st.session_state.uploaded_data = df
                        for warning in validation.get("warnings", []):
                            st.warning(f"⚠️ {warning}")
                        for suggestion in validation.get("suggestions", []):
                            st.info(f"💡 {suggestion}")
                        render_data_preview(df)
                    else:
                        for error in validation.get("errors", []):
                            st.error(f"❌ {error}")
                        for warning in validation.get("warnings", []):
                            st.warning(f"⚠️ {warning}")
                        for suggestion in validation.get("suggestions", []):
                            st.info(f"💡 {suggestion}")

        # ============== TAB 2: VALIDATOR ==============
        with tab2:
            render_dependency_validator_tab(st.session_state.get("uploaded_data"))

        # ============== TAB 3: BPMN ==============
        with tab3:
            render_process_understanding_tab(
                st.session_state.get("uploaded_data"),
                st.session_state.get("validated_data"),
                st.session_state.get("validation_result")
            )

        # ============== TAB 4: CLASIFICADOR LEAN ✅ (SOLO CLASIFICADOR) ==============
        with tab4:
            render_classifier_tab(                   # 👈 AQ    UÍ VA el clasificador
                st.session_state.get("uploaded_data")
            )

        # ============== TAB 5: CHAT INTELIGENTE ==============
        with tab5:
            prompt = render_chat_tab(                # 👈 EL CHAT SOLO AQUÍ
                st.session_state.get("uploaded_data")
            )
            if prompt is not None:
                render_chat_response(
                    selected_model,
                    st.session_state.get("uploaded_data"),
                    prompt,
                    api_key
                )

        # ============== TAB 6: PROCESO TO-BE ==============
        with tab6:
            tobe_prompt = render_tobe_tab()
            
            if tobe_prompt is not None:
                render_tobe_response(
                    selected_model,
                    tobe_prompt,
                    api_key
                )        
        # ============== TAB 7: Clasificador de actividades ==============
        #render_activity_segmenter_tab(st.session_state.get("uploaded_data"))
        with tab7:
            render_activity_segmenter_tab(
                st.session_state.get("uploaded_data")
            )        

        

        # Footer
        display_footer()
    
    except Exception as e:
        st.error("❌ **Error crítico en la aplicación**")
        st.error(f"Detalles: {str(e)}")
        with st.expander("🔍 Información de depuración"):
            st.code(f"Tipo de error: {type(e).__name__}")
            st.code(f"Mensaje: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
        st.info("💡 **Sugerencias:**")
        st.info("1. Recarga la página (F5)")
        st.info("2. Limpia el cache: Menu → Clear cache")
        st.info("3. Verifica que todos los archivos estén presentes")
        st.info("4. Reinstala dependencias: `pip install -r requirements.txt`")


if __name__ == "__main__":
    if sys.version_info < (3, 8):
        print("❌ Error: Python >= 3.8 es requerido")
        print(f"Versión actual: {sys.version}")
        sys.exit(1)
    main()

