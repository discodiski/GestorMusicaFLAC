import os
import sys
import io
import shutil
from mutagen.flac import FLAC
from pathlib import Path

# Forzar UTF-8 en consola Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# ==============================================================================
# CONFIGURACIÓN (Importada de config.py)
# ==============================================================================
import config

CARPETA_DESCARGAS = config.CARPETA_DESCARGAS
CARPETA_DESTINO = config.CARPETA_DESTINO 

EXT_IMAGENES = config.EXTENSIONES_IMAGENES
CHARS_PROHIBIDOS = config.CHARS_PROHIBIDOS

def verificar_rutas():
    if not Path(CARPETA_DESCARGAS).exists():
        print(f"❌ ERROR CRÍTICO: No existe la carpeta de origen: {CARPETA_DESCARGAS}")
        input("Presiona ENTER para salir...")
        exit(1)
    
    if not Path(CARPETA_DESTINO).exists():
        try:
            Path(CARPETA_DESTINO).mkdir(parents=True, exist_ok=True)
            print(f"✅ Creada carpeta destino: {CARPETA_DESTINO}")
        except Exception as e:
            print(f"❌ No se pudo crear destino: {e}")
            exit(1)

def limpiar_nombre(texto):
    """Reemplaza caracteres prohibidos por guion bajo."""
    for char in CHARS_PROHIBIDOS:
        texto = texto.replace(char, '_')
    return texto.strip()

def obtener_metadatos(ruta_archivo):
    try:
        audio = FLAC(ruta_archivo)
        artista = audio.get("artist", ["Desconocido"])[0]
        album = audio.get("album", ["Desconocido"])[0]
        fecha = audio.get("date", ["0000"])[0]
        anio = fecha.split("-")[0]
        
        return limpiar_nombre(artista), limpiar_nombre(album), anio
    except Exception as e:
        print(f"⚠️ Error leyendo metadatos de {ruta_archivo.name}: {e}")
        return None, None, None

def mover_imagenes(carpeta_origen, carpeta_final):
    """Busca imágenes en la carpeta original y las copia."""
    try:
        if not carpeta_origen.exists():
            return

        imagenes_copiadas = 0
        for archivo in carpeta_origen.iterdir():
            if archivo.is_file() and archivo.suffix.lower() in EXT_IMAGENES:
                destino_imagen = carpeta_final / archivo.name
                
                if not destino_imagen.exists():
                    try:
                        shutil.copy2(archivo, destino_imagen)
                        imagenes_copiadas += 1
                    except Exception as e:
                        print(f"   ⚠️ Fallo al copiar imagen {archivo.name}: {e}")
        
        if imagenes_copiadas > 0:
            print(f"   🖼️  {imagenes_copiadas} imagen(es) copiada(s)")
            
    except Exception as e:
        print(f"   ⚠️ Error escaneando imágenes: {e}")

def limpiar_carpetas_vacias():
    """Elimina carpetas vacías después de mover archivos."""
    print("\n🧹 Limpiando carpetas vacías...")
    eliminadas = 0
    
    for root, dirs, files in os.walk(CARPETA_DESCARGAS, topdown=False):
        try:
            # Saltar la carpeta raíz
            if root == CARPETA_DESCARGAS:
                continue
                
            if not os.listdir(root):
                os.rmdir(root)
                print(f"   🗑️  {root}")
                eliminadas += 1
        except (OSError, PermissionError):
            pass
    
    if eliminadas > 0:
        print(f"✅ {eliminadas} carpeta(s) vacía(s) eliminada(s)")
    else:
        print("✅ No hay carpetas vacías")

def organizar_musica():
    verificar_rutas()
    
    print("=" * 60)
    print("🧹 ORGANIZADOR V4.1 - AUDITADO Y BLINDADO")
    print("=" * 60)
    
    contador = 0
    saltados = 0
    
    for root, dirs, files in os.walk(CARPETA_DESCARGAS):
        for file in files:
            if file.lower().endswith(".flac"):
                ruta_completa = Path(root) / file
                
                # Obtener metadatos
                artista, album, anio = obtener_metadatos(ruta_completa)
                
                if artista:
                    # Definir estructura de carpetas
                    nombre_carpeta = f"[{anio}] {album}"
                    ruta_final_dir = Path(CARPETA_DESTINO) / artista / nombre_carpeta
                    ruta_final_dir.mkdir(parents=True, exist_ok=True)
                    
                    ruta_final_archivo = ruta_final_dir / file
                    
                    # CRÍTICO: Guardar referencia ANTES del move
                    carpeta_origen_original = ruta_completa.parent

                    try:
                        if not ruta_final_archivo.exists():
                            # Mover FLAC
                            shutil.move(ruta_completa, ruta_final_archivo)
                            print(f"✅ {file} → {artista}/{nombre_carpeta}")
                            
                            # Copiar imágenes SOLO cuando movemos el archivo
                            mover_imagenes(carpeta_origen_original, ruta_final_dir)
                            
                            contador += 1
                        else:
                            saltados += 1
                            # No intentes copiar imágenes si el archivo ya existía
                            
                    except Exception as e:
                        print(f"❌ Error crítico moviendo {file}: {e}")

    # Limpieza final
    limpiar_carpetas_vacias()

    print("-" * 60)
    print(f"🎉 Proceso completado:")
    print(f"   📥 {contador} archivos procesados")
    print(f"   ⏭️  {saltados} archivos ya existían")
    input("\nPresiona ENTER para salir...")

if __name__ == "__main__":
    organizar_musica()