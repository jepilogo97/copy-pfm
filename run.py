#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAC Assistant - Script de Instalación y Ejecución
Versión: 2.0.0
Compatible con: Windows, Linux, macOS
Python: >= 3.8
"""

import subprocess
import sys
import os
import platform
import time
from utils import *
#from agente_comp import analizar_actividades_json

def print_banner():
    """Mostrar banner de bienvenida"""
    print("\n" + "=" * 70)
    print("🚀 RAC ASSISTANT - Optimización Inteligente de Procesos con IA")
    print("=" * 70)
    print("📌 Versión: 2.0.0")
    print("🐍 Python requerido: >= 3.8")
    print("\n🤖 Modelos de IA disponibles:")
    print("   • IA Local - Sin API Key (recomendado para pruebas)")
    print("   • Hugging Face - Gratuito online")
    print("   • OpenAI GPT - Requiere API Key ($)")
    print("   • DeepSeek - Requiere API Key (económico)")
    print("   • Google Gemini 2.0 - Requiere API Key (BPMN avanzado)")
    print("\n🎯 Características:")
    print("   • Generación de diagramas BPMN 2.0 profesionales")
    print("   • Análisis de desperdicios Lean y Six Sigma")
    print("   • Recomendaciones de automatización Power Platform")
    print("   • Chat inteligente con experto en procesos")
    print("=" * 70 + "\n")

def print_status(message, status="INFO"):
    """Imprimir mensaje con status visual"""
    status_symbols = {
        "OK": "✅",
        "ERROR": "❌",
        "WARNING": "⚠️",
        "INFO": "ℹ️",
        "WAIT": "⏳"
    }
    symbol = status_symbols.get(status, "ℹ️")
    print(f"{symbol} {message}")

def print_section(title):
    """Imprimir encabezado de sección"""
    print("\n" + "=" * 70)
    print(f"📋 {title.upper()}")
    print("=" * 70)

def run_command(command, description="", capture_output=True, show_output=False):
    """Ejecutar comando del sistema y manejar errores"""
    try:
        if description:
            print_status(description, "WAIT")
        
        if capture_output:
            result = subprocess.run(
                command, 
                shell=True, 
                check=True,
                capture_output=True, 
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            output = result.stdout.strip()
            
            if show_output and output:
                print(f"   {output}")
            
            return True, output
        else:
            # Para comandos interactivos (como streamlit run)
            result = subprocess.run(command, shell=True, check=True)
            return True, ""
            
    except subprocess.CalledProcessError as e:
        error_msg = getattr(e, 'stderr', str(e))
        return False, error_msg
    except Exception as e:
        return False, str(e)

def check_python():
    """Verificar versión de Python"""
    print_section("Verificación de Python")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    print_status(f"Sistema operativo: {platform.system()} {platform.release()}", "INFO")
    print_status(f"Arquitectura: {platform.machine()}", "INFO")
    print_status(f"Python detectado: {version_str}", "INFO")
    
    if version.major >= 3 and version.minor >= 8:
        print_status(f"✓ Python {version_str} es compatible (>= 3.8 requerido)", "OK")
        return True
    else:
        print_status(f"✗ Python {version_str} es muy antiguo (>= 3.8 requerido)", "ERROR")
        print_status("Descarga Python más reciente desde:", "INFO")
        print_status("   https://www.python.org/downloads/", "INFO")
        return False

def check_pip():
    """Verificar pip"""
    print_section("Verificación de pip")
    
    success, output = run_command("pip --version", capture_output=True)
    
    if success:
        pip_version = output.split()[1] if output else "desconocida"
        print_status(f"pip encontrado: versión {pip_version}", "OK")
        
        # Verificar si pip necesita actualización
        print_status("Verificando actualizaciones de pip", "WAIT")
        success_check, _ = run_command(
            "pip list --outdated | findstr pip" if platform.system() == "Windows" else "pip list --outdated | grep pip",
            capture_output=True
        )
        
        if success_check:
            print_status("pip tiene actualizaciones disponibles", "WARNING")
            print_status("Recomendación: python -m pip install --upgrade pip", "INFO")
        
        return True
    else:
        print_status("pip no está disponible", "ERROR")
        print_status("Instala pip ejecutando:", "INFO")
        print_status("python -m ensurepip --upgrade", "INFO")
        return False

def verify_files():
    """Verificar archivos necesarios del proyecto"""
    print_section("Verificación de archivos del proyecto")
    
    # Archivos obligatorios
    required_files = [
        ("app.py", "Aplicación principal"),
        ("config.py", "Configuración"),
        ("utils.py", "Utilidades"),
        ("analysis_models.py", "Modelos de IA"),
        ("ui_components.py", "Componentes UI"),
        ("gemini_integration.py", "Integración Gemini"),
        ("bpmn_advanced.py", "Builder BPMN 2.0")
    ]
    
    # Archivos opcionales
    optional_files = [
        ("requirements.txt", "Dependencias"),
        ("README.md", "Documentación"),
        ("QUICKSTART.md", "Guía rápida")
    ]
    
    missing_required = []
    missing_optional = []
    
    print_status("Verificando archivos obligatorios:", "INFO")
    for filename, description in required_files:
        if os.path.exists(filename):
            file_size = os.path.getsize(filename)
            print_status(f"   {filename} ({description}) - {file_size:,} bytes", "OK")
        else:
            print_status(f"   {filename} ({description}) - NO ENCONTRADO", "ERROR")
            missing_required.append(filename)
    
    print_status("\nVerificando archivos opcionales:", "INFO")
    for filename, description in optional_files:
        if os.path.exists(filename):
            print_status(f"   {filename} ({description})", "OK")
        else:
            print_status(f"   {filename} ({description}) - no encontrado", "WARNING")
            missing_optional.append(filename)
    
    if missing_required:
        print_status("\nARCHIVOS CRÍTICOS FALTANTES:", "ERROR")
        for filename in missing_required:
            print_status(f"   - {filename}", "ERROR")
        print_status("Descarga todos los archivos del proyecto antes de continuar", "INFO")
        return False
    
    print_status("\n✓ Todos los archivos obligatorios están presentes", "OK")
    
    if missing_optional:
        print_status("Archivos opcionales faltantes (no críticos):", "WARNING")
        for filename in missing_optional:
            print_status(f"   - {filename}", "WARNING")
    
    return True

def install_dependencies():
    """Instalar dependencias del proyecto"""
    print_section("Instalación de dependencias")
    
    # Verificar si requirements.txt existe
    if not os.path.exists("requirements.txt"):
        print_status("requirements.txt no encontrado", "WARNING")
        print_status("Instalando dependencias manualmente", "INFO")
        return install_manual()
    
    print_status("requirements.txt encontrado", "OK")
    print_status("Instalando dependencias (esto puede tomar varios minutos)", "WAIT")
    print_status("Por favor espera...", "INFO")
    
    # Instalar dependencias
    success, output = run_command(
        "pip install -r requirements.txt --quiet --disable-pip-version-check",
        capture_output=True
    )
    
    if success:
        print_status("✓ Dependencias instaladas correctamente", "OK")
        
        # Verificar instalación de paquetes clave
        print_status("\nVerificando paquetes instalados:", "INFO")
        key_packages = ["streamlit", "pandas", "openpyxl", "google-generativeai", "requests"]
        
        for package in key_packages:
            success_check, version = run_command(
                f"pip show {package} | findstr Version" if platform.system() == "Windows" else f"pip show {package} | grep Version",
                capture_output=True
            )
            if success_check:
                version_num = version.split()[-1] if version else "desconocida"
                print_status(f"   {package}: v{version_num}", "OK")
            else:
                print_status(f"   {package}: no instalado", "WARNING")
        
        return True
    else:
        print_status("Error al instalar desde requirements.txt", "ERROR")
        print_status("Intentando instalación manual de paquetes", "WARNING")
        return install_manual()

def install_manual():
    """Instalar dependencias manualmente una por una"""
    print_status("Instalación manual de paquetes", "INFO")
    
    packages = [
        ("streamlit", ">=1.28.0", "Framework web"),
        ("pandas", ">=2.0.0", "Procesamiento de datos"),
        ("numpy", ">=1.24.0", "Cálculos numéricos"),
        ("openpyxl", ">=3.1.0", "Lectura de Excel"),
        ("google-generativeai", ">=0.3.0", "Google Gemini API"),
        ("requests", ">=2.31.0", "Peticiones HTTP")
    ]
    
    failed_packages = []
    
    for package, version, description in packages:
        print_status(f"Instalando {package} {version} - {description}", "WAIT")
        success, _ = run_command(
            f"pip install '{package}{version}' --quiet --disable-pip-version-check",
            capture_output=True
        )
        
        if success:
            print_status(f"   {package} instalado", "OK")
        else:
            print_status(f"   Error instalando {package}", "ERROR")
            failed_packages.append(package)
    
    if failed_packages:
        print_status(f"\nPaquetes con problemas: {', '.join(failed_packages)}", "ERROR")
        print_status("La aplicación puede no funcionar correctamente", "WARNING")
        print_status("Intenta instalar manualmente:", "INFO")
        for package in failed_packages:
            print_status(f"   pip install {package}", "INFO")
        return False
    
    print_status("\n✓ Instalación manual completada", "OK")
    return True

def run_app():
    """Ejecutar la aplicación Streamlit"""
    print_section("Iniciando RAC Assistant")
    
    print_status("Configuración de Streamlit", "INFO")
    print_status("   • La aplicación se abrirá automáticamente en tu navegador", "INFO")
    print_status("   • URL local: http://localhost:8501", "INFO")
    print_status("   • Para acceso en red local: http://<tu-ip>:8501", "INFO")
    
    print_status("\n🎮 Controles:", "INFO")
    print_status("   • Ctrl+C - Detener la aplicación", "INFO")
    print_status("   • F5 en navegador - Recargar", "INFO")
    
    print("\n" + "=" * 70)
    print("🚀 APLICACIÓN EN EJECUCIÓN")
    print("=" * 70)
    print("💡 Abre tu navegador en: http://localhost:8501")
    print("🛑 Para detener: presiona Ctrl+C")
    print("=" * 70 + "\n")
    
    try:
        # Ejecutar Streamlit
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "app.py"],
            check=True
        )
    except subprocess.CalledProcessError as e:
        print_status("\nError al ejecutar la aplicación", "ERROR")
        print_status("Posibles causas:", "INFO")
        print_status("   1. Dependencias no instaladas correctamente", "INFO")
        print_status("   2. Puerto 8501 ya en uso", "INFO")
        print_status("   3. Archivos del proyecto corruptos", "INFO")
        print_status("\nIntenta:", "INFO")
        print_status("   streamlit cache clear", "INFO")
        print_status("   python -m streamlit run app.py --server.port 8502", "INFO")
        return False
    except KeyboardInterrupt:
        print("\n")
        print_status("Aplicación detenida por el usuario", "INFO")
        return True
    except Exception as e:
        print_status(f"\nError inesperado: {str(e)}", "ERROR")
        return False
    
    return True

def show_help():
    """Mostrar ayuda y consejos"""
    print_section("Información adicional")
    
    print_status("📚 Documentación:", "INFO")
    print_status("   • README.md - Documentación completa", "INFO")
    
    print_status("\n💡 Consejos:", "INFO")
    print_status("   1. Usa 'IA Local' primero para probar sin API Keys", "INFO")
    print_status("   2. Google Gemini genera los mejores diagramas BPMN", "INFO")
    print_status("   3. Descarga el XML BPMN para usarlo en Camunda/Bizagi", "INFO")
    print_status("   4. Los archivos Excel deben tener 11 columnas específicas", "INFO")
    
    print_status("\n🆘 Soporte:", "INFO")
    print_status("   • GitHub Issues: <tu-repositorio>/issues", "INFO")
    print_status("   • Email: support@rac-assistant.com", "INFO")

def main():
    """Función principal del script"""
    try:
        # Banner de bienvenida
        print_banner()
        
        # # Paso 1: Verificar Python
        # if not check_python():
        #     print_status("\n❌ Python no cumple los requisitos mínimos", "ERROR")
        #     input("\nPresiona Enter para salir...")
        #     sys.exit(1)
        
        # # Paso 2: Verificar pip
        # if not check_pip():
        #     print_status("\n❌ pip no está disponible", "ERROR")
        #     input("\nPresiona Enter para salir...")
        #     sys.exit(1)
        
        # # Paso 3: Verificar archivos del proyecto
        # if not verify_files():
        #     print_status("\n❌ Archivos del proyecto incompletos", "ERROR")
        #     input("\nPresiona Enter para salir...")
        #     sys.exit(1)
        
        # # Paso 4: Preguntar sobre instalación de dependencias
        # print_section("Instalación de dependencias")
        # print_status("¿Deseas instalar/actualizar las dependencias ahora?", "INFO")
        # print_status("(Recomendado si es la primera vez o si actualizaste el proyecto)", "INFO")
        
        # response = input("\n👉 ¿Instalar dependencias? [S/n]: ").strip().lower()
        
        # if response in ['', 's', 'si', 'y', 'yes']:
        #     install_success = install_dependencies()
            
        #     if not install_success:
        #         print_status("\nHubo problemas durante la instalación", "WARNING")
        #         response = input("\n👉 ¿Deseas continuar de todos modos? [s/N]: ").strip().lower()
        #         if response not in ['s', 'si', 'y', 'yes']:
        #             print_status("Instalación cancelada", "INFO")
        #             input("\nPresiona Enter para salir...")
        #             sys.exit(1)
        # else:
        #     print_status("Omitiendo instalación de dependencias", "WARNING")
        #     print_status("Asegúrate de tener todas las dependencias instaladas", "WARNING")
        
        # # Paso 5: Mostrar ayuda opcional
        # print_section("Antes de iniciar")
        # response = input("\n👉 ¿Deseas ver consejos de uso antes de iniciar? [s/N]: ").strip().lower()
        # if response in ['s', 'si', 'y', 'yes']:
        #     show_help()
        #     input("\nPresiona Enter para continuar...")
        
        # Paso 6: Ejecutar aplicación
        time.sleep(1)  # Pausa breve para que el usuario lea los mensajes
        run_app()
        
        # Despedida
        print("\n" + "=" * 70)
        print_status("¡Gracias por usar RAC Assistant! 🚀", "OK")
        print("=" * 70 + "\n")
        input("Presiona Enter para salir...")
        
    except KeyboardInterrupt:
        print("\n")
        print_status("Proceso cancelado por el usuario", "INFO")
        sys.exit(0)
    except Exception as e:
        print_status(f"\nError crítico inesperado: {str(e)}", "ERROR")
        print_status("Por favor reporta este error en GitHub", "INFO")
        input("\nPresiona Enter para salir...")
        sys.exit(1)

if __name__ == "__main__":
    main()