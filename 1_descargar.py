import sys
import time
import subprocess
import os
from contextlib import contextmanager
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import SessionNotCreatedException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import psutil

# ==============================================================================
# CONFIGURACIÓN (Importada de config.py)
# ==============================================================================
import config

ARCHIVO_SALIDA = "cola_descargas.txt"
HISTORIAL_DESCARGAS = "historial_descargas.txt"
EJECUTAR_DESCARGA = config.EJECUTAR_DESCARGA
COMANDO_QOBUZ = config.COMANDO_QOBUZ
TIMEOUT_POR_ALBUM = config.TIMEOUT_POR_ALBUM
MAX_SCROLLS = config.MAX_SCROLLS

# ==============================================================================
# DETECCIÓN DINÁMICA DE RUTAS (MULTI-USUARIO)
# ==============================================================================
def encontrar_brave():
    """Busca Brave en ubicaciones comunes de Windows"""
    posibles_rutas = [
        Path(os.environ.get('PROGRAMFILES', 'C:\\Program Files')) / 'BraveSoftware' / 'Brave-Browser' / 'Application' / 'brave.exe',
        Path(os.environ.get('PROGRAMFILES(X86)', 'C:\\Program Files (x86)')) / 'BraveSoftware' / 'Brave-Browser' / 'Application' / 'brave.exe',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'BraveSoftware' / 'Brave-Browser' / 'Application' / 'brave.exe'
    ]
    
    for ruta in posibles_rutas:
        if ruta.exists():
            return str(ruta)
    return None

def encontrar_perfil_brave():
    """Busca el directorio de perfil de Brave del usuario actual"""
    base = Path(os.environ.get('LOCALAPPDATA', '')) / 'BraveSoftware' / 'Brave-Browser' / 'User Data'
    if base.exists():
        return str(base)
    return None

RUTA_BRAVE_EXE = encontrar_brave()
RUTA_PERFIL_BRAVE = encontrar_perfil_brave()

# ==============================================================================
# VERIFICACIONES INICIALES
# ==============================================================================
def verificar_entorno():
    """Verifica que todo esté instalado antes de empezar"""
    errores = []
    
    if not RUTA_BRAVE_EXE:
        errores.append("❌ Brave Browser no encontrado. Instálalo desde: https://brave.com")
    else:
        print(f"✅ Brave encontrado: {RUTA_BRAVE_EXE}")
    
    if not RUTA_PERFIL_BRAVE:
        errores.append("❌ No se encontró el perfil de Brave")
    else:
        print(f"✅ Perfil encontrado: {RUTA_PERFIL_BRAVE}")
    
    if errores:
        for err in errores:
            print(err)
        return False
    
    return True

def verificar_qobuz_dl():
    """Verifica que qobuz-dl está instalado"""
    try:
        resultado = subprocess.run(
            [COMANDO_QOBUZ, "--version"],
            capture_output=True,
            timeout=5,
            text=True
        )
        if resultado.returncode == 0:
            version = resultado.stdout.strip()
            print(f"✅ qobuz-dl encontrado: {version}")
            return True
    except FileNotFoundError:
        print(f"❌ ERROR: '{COMANDO_QOBUZ}' no está instalado")
        print("   Instala con: pip install qobuz-dl")
        return False
    except subprocess.TimeoutExpired:
        print("⚠️ qobuz-dl no responde (timeout)")
        return False
    except Exception as e:
        print(f"⚠️ Error verificando qobuz-dl: {e}")
        return False
    return False

def brave_esta_corriendo():
    """Detecta si Brave está en ejecución"""
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'] and 'brave.exe' in proc.info['name'].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False

def cerrar_brave_si_existe():
    """Gestiona el cierre de Brave si está abierto"""
    if not brave_esta_corriendo():
        return True
    
    print("\n⚠️  BRAVE ESTÁ ABIERTO")
    print("   El script necesita acceso exclusivo al perfil.")
    print("\n   Opciones:")
    print("   1. Cerrar automáticamente (se perderán pestañas no guardadas)")
    print("   2. Cerrar manualmente y continuar")
    print("   3. Cancelar script")
    
    opcion = input("\n   Elige [1/2/3]: ").strip()
    
    if opcion == "1":
        print("   🔄 Cerrando Brave...")
        intentos = 0
        max_intentos = 5
        
        while brave_esta_corriendo() and intentos < max_intentos:
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name'] and 'brave.exe' in proc.info['name'].lower():
                        proc.terminate()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            time.sleep(2)
            intentos += 1
        
        if brave_esta_corriendo():
            print("   ❌ No se pudo cerrar Brave automáticamente.")
            print("   Por favor, ciérralo manualmente y presiona ENTER...")
            input()
            if brave_esta_corriendo():
                print("   ⛔ Brave sigue abierto. Abortando.")
                return False
        
        print("   ✅ Brave cerrado correctamente")
        return True
        
    elif opcion == "2":
        print("   Cierra Brave y presiona ENTER cuando esté listo...")
        input()
        if brave_esta_corriendo():
            print("   ❌ Brave sigue abierto. Abortando.")
            return False
        print("   ✅ Listo para continuar")
        return True
    else:
        print("   ⛔ Script cancelado por el usuario")
        return False

# ==============================================================================
# GESTIÓN DE HISTORIAL
# ==============================================================================
def cargar_historial():
    if os.path.exists(HISTORIAL_DESCARGAS):
        with open(HISTORIAL_DESCARGAS, "r", encoding="utf-8") as f:
            return set(line.strip() for line in f)
    return set()

def guardar_en_historial(link):
    with open(HISTORIAL_DESCARGAS, "a", encoding="utf-8") as f:
        f.write(link + "\n")

# ==============================================================================
# NAVEGADOR CONFIGURADO (ANTI-DETECCIÓN MODERNA)
# ==============================================================================
@contextmanager
def navegador_brave_stealth():
    """Abre Brave con configuración anti-detección actualizada"""
    chrome_options = Options()
    chrome_options.binary_location = RUTA_BRAVE_EXE
    
    # Perfil de usuario
    chrome_options.add_argument(f"user-data-dir={RUTA_PERFIL_BRAVE}")
    chrome_options.add_argument("--profile-directory=Default")
    
    # Anti-detección moderna (2024)
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Configuraciones adicionales
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # User-Agent realista (actualizado 2024)
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    
    driver = None
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Inyectar scripts anti-detección
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
                window.chrome = { runtime: {} };
            """
        })
        
        yield driver
    finally:
        if driver:
            try:
                driver.quit()
                print("🧹 Navegador cerrado correctamente")
            except Exception as e:
                print(f"⚠️ Error al cerrar driver: {e}")

# ==============================================================================
# FUNCIONES AUXILIARES
# ==============================================================================
def scroll_completo(driver):
    """Scroll inteligente con detección de fin de página"""
    last_height = driver.execute_script("return document.body.scrollHeight")
    scroll_count = 0
    sin_cambios = 0
    
    print("🔄 Iniciando scroll automático...")
    
    while scroll_count < MAX_SCROLLS and sin_cambios < 3:
        # Scroll suave (más humano)
        driver.execute_script("window.scrollBy(0, 800);")
        time.sleep(1.5)
        
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        if new_height == last_height:
            sin_cambios += 1
            print(f"   ⏸️  Esperando carga... ({sin_cambios}/3)")
        else:
            sin_cambios = 0
            scroll_count += 1
            print(f"   ⬇️  Scroll {scroll_count}/{MAX_SCROLLS}")
        
        last_height = new_height
    
    print(f"🛑 Scroll completado ({scroll_count} desplazamientos)")
    return scroll_count

# ==============================================================================
# LÓGICA PRINCIPAL
# ==============================================================================
def extraer_y_descargar(url_objetivo):
    # Validación URL
    if not (url_objetivo.startswith("https://play.qobuz.com/") or 
            url_objetivo.startswith("https://www.qobuz.com/")):
        print("❌ URL inválida. Debe ser de qobuz.com")
        return

    # Verificaciones previas
    print("\n" + "="*60)
    print("🔍 VERIFICACIÓN DEL ENTORNO")
    print("="*60)
    
    if not verificar_entorno():
        return
    
    if EJECUTAR_DESCARGA and not verificar_qobuz_dl():
        print("\n⚠️ qobuz-dl no está disponible.")
        print("   ¿Deseas continuar solo con la extracción de URLs? [S/n]: ", end='')
        if input().strip().lower() == 'n':
            return
    
    if not cerrar_brave_si_existe():
        return

    print("\n" + "="*60)
    print(f"🦁 EXTRACTOR BRAVE - MODO STEALTH")
    print(f"🎯 URL: {url_objetivo}")
    print("="*60)

    try:
        with navegador_brave_stealth() as driver:
            try:
                driver.get(url_objetivo)
            except SessionNotCreatedException as e:
                if "user data directory is already in use" in str(e).lower():
                    print("\n❌ ERROR: El perfil de Brave sigue en uso")
                    print("   Asegúrate de haber cerrado TODAS las ventanas de Brave")
                else:
                    print(f"\n❌ Error de sesión: {e}")
                return
            except WebDriverException as e:
                print(f"\n❌ Error del WebDriver: {e}")
                return

            print("🌐 Página cargada. Esperando elementos...")
            time.sleep(5)

            # Scroll inteligente
            scroll_completo(driver)

            # Extracción
            print("\n🔍 Escaneando álbumes...")
            elementos = driver.find_elements(By.CSS_SELECTOR, "a[href*='/album/']")
            
            links_unicos = set()
            for elem in elementos:
                url = elem.get_attribute("href")
                if url and '/album/' in url:
                    links_unicos.add(url.split('?')[0])

            if not links_unicos:
                print("❌ No se encontraron álbumes en la página")
                return

            print(f"✅ DETECTADOS: {len(links_unicos)} ÁLBUMES")

        # Guardar URLs
        with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
            for link in sorted(links_unicos):
                f.write(link + "\n")
        print(f"📝 URLs guardadas en: {ARCHIVO_SALIDA}")
        
        # Descargar si está habilitado
        if EJECUTAR_DESCARGA:
            historial = cargar_historial()
            total = len(links_unicos)
            pendientes = [l for l in links_unicos if l not in historial]
            
            if not pendientes:
                print("\n🎉 TODOS LOS ÁLBUMES YA FUERON DESCARGADOS")
                return
            
            print("\n" + "="*60)
            print(f"🚀 DESCARGA MASIVA")
            print(f"   Total: {total} | Ya descargados: {total - len(pendientes)} | Pendientes: {len(pendientes)}")
            print("="*60)
            
            input("\nPresiona ENTER para iniciar las descargas...")
            
            for i, link in enumerate(sorted(pendientes), 1):
                print(f"\n💿 [{i}/{len(pendientes)}] Procesando:")
                print(f"   {link}")
                
                try:
                    resultado = subprocess.run(
                        [COMANDO_QOBUZ, "dl", link], 
                        capture_output=True, 
                        text=True,
                        check=False,
                        timeout=TIMEOUT_POR_ALBUM
                    )

                    if resultado.returncode == 0:
                        print("   ✅ Descarga completada")
                        guardar_en_historial(link)
                    else:
                        print(f"   ⚠️ Falló qobuz-dl (Código {resultado.returncode})")
                        if resultado.stderr:
                            # Mostrar primeras líneas del error
                            errores = resultado.stderr.split('\n')[:3]
                            for err in errores:
                                if err.strip():
                                    print(f"      {err[:100]}")

                except subprocess.TimeoutExpired:
                    print(f"   ⏱️ TIMEOUT ({TIMEOUT_POR_ALBUM}s). Saltando...")
                except Exception as e:
                    print(f"   ❌ Error inesperado: {e}")
            
            print("\n" + "="*60)
            print("🎉 PROCESO FINALIZADO")
            print("="*60)

    except Exception as e:
        print(f"\n❌ ERROR GENERAL: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        url = sys.argv[1]
        extraer_y_descargar(url)
    else:
        print("="*60)
        print("🦁 EXTRACTOR BRAVE + QOBUZ-DL - V2.0 STEALTH")
        print("="*60)
        print("\nUso: python 1_descargar.py <URL_QOBUZ>")
        print("\nEjemplo:")
        print('  python 1_descargar.py "https://play.qobuz.com/artist/12345"')
        print("\nDependencias necesarias:")
        print("  pip install selenium webdriver-manager psutil")
        print("  pip install qobuz-dl")