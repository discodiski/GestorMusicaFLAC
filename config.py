# ==============================================================================
# CONFIGURACIÓN DE RUTAS - GestorMusicaFLAC
# ==============================================================================
# Edita este archivo para adaptar las rutas a tu sistema.
# Los scripts importan estas variables automáticamente.
# ==============================================================================

import os
from pathlib import Path

# ==============================================================================
# DETECCIÓN AUTOMÁTICA DEL SISTEMA
# ==============================================================================
IS_WINDOWS = os.name == 'nt'
IS_LINUX = os.name == 'posix'
HOME = Path.home()

# ==============================================================================
# RUTAS DE MÚSICA (EDITA ESTAS SEGÚN TU SISTEMA)
# ==============================================================================

if IS_WINDOWS:
    # === WINDOWS ===
    # Carpeta donde qobuz-dl descarga los archivos
    CARPETA_DESCARGAS = HOME / "Music" / "qobuz"
    
    # Carpeta donde se organizará tu colección final
    CARPETA_DESTINO = HOME / "Music" / "COLECCION_DEFINITIVA"
    
    # Ruta del NAS (unidad de red mapeada)
    RUTA_NAS = Path("X:/02_Multimedia/Musica/MusicaFlac")
    
    # Archivo de log del backup
    LOG_BACKUP = HOME / "Desktop" / "historial_backups_nas.txt"

else:
    # === LINUX (Ubuntu, Zorin OS, etc.) ===
    # Carpeta donde qobuz-dl descarga los archivos
    CARPETA_DESCARGAS = HOME / "Música" / "qobuz"
    
    # Carpeta donde se organizará tu colección final
    CARPETA_DESTINO = HOME / "Música" / "COLECCION_DEFINITIVA"
    
    # Ruta del NAS (punto de montaje)
    # Ejemplo: /mnt/nas/Musica o /media/usuario/NAS/Musica
    RUTA_NAS = Path("/mnt/nas/Musica/MusicaFlac")
    
    # Archivo de log del backup
    LOG_BACKUP = HOME / "historial_backups_nas.txt"

# ==============================================================================
# CONFIGURACIÓN DEL DESCARGADOR (1_descargar.py)
# ==============================================================================
# Tiempo máximo de espera por álbum (en segundos)
TIMEOUT_POR_ALBUM = 600

# Número máximo de scrolls en la página de Qobuz
MAX_SCROLLS = 10

# Ejecutar descarga automáticamente después de extraer URLs
EJECUTAR_DESCARGA = True

# Comando de qobuz-dl (normalmente no necesita cambiar)
COMANDO_QOBUZ = "qobuz-dl"

# ==============================================================================
# CONFIGURACIÓN DEL ANALIZADOR (3_analizar_flac.py)
# ==============================================================================
# Segundos de audio a analizar por pista (más = más preciso pero más lento)
SEGUNDOS_ANALISIS = 180  # 3 minutos

# Umbral de ruido para el espectrograma (en dB)
UMBRAL_RUIDO_DB = -120

# Extensiones de audio soportadas
EXTENSIONES_AUDIO = ['*.flac', '*.wav', '*.aiff', '*.aif', '*.m4a']

# Número de workers (None = autodetectar según CPU)
NUM_WORKERS = None

# ==============================================================================
# CONFIGURACIÓN DEL ORGANIZADOR (2_ordenar.py)
# ==============================================================================
# Extensiones de imagen a copiar junto con los FLAC
EXTENSIONES_IMAGENES = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}

# Caracteres prohibidos en nombres de archivo (Windows)
CHARS_PROHIBIDOS = '<>:"/\\|?*'

# ==============================================================================
# VERIFICACIÓN DE RUTAS
# ==============================================================================
def verificar_config():
    """Muestra el estado de la configuración actual"""
    print("=" * 60)
    print("🔧 CONFIGURACIÓN ACTUAL")
    print("=" * 60)
    print(f"Sistema: {'Windows' if IS_WINDOWS else 'Linux'}")
    print(f"Home: {HOME}")
    print("-" * 60)
    print(f"📥 Descargas: {CARPETA_DESCARGAS}")
    print(f"   └─ Existe: {'✅' if CARPETA_DESCARGAS.exists() else '❌'}")
    print(f"📁 Destino: {CARPETA_DESTINO}")
    print(f"   └─ Existe: {'✅' if CARPETA_DESTINO.exists() else '❌'}")
    print(f"💾 NAS: {RUTA_NAS}")
    print(f"   └─ Existe: {'✅' if RUTA_NAS.exists() else '❌'}")
    print("=" * 60)

if __name__ == "__main__":
    verificar_config()
