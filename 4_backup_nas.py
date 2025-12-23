import os
import sys
import io
import shutil
import time
from pathlib import Path

# Forzar UTF-8 en consola Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# ==============================================================================
# CONFIGURACIÓN (Importada de config.py)
# ==============================================================================
import config

ORIGEN = config.CARPETA_DESTINO
DESTINO = config.RUTA_NAS 
LOG_FILE = config.LOG_BACKUP

def formatear_bytes(bytes_valor):
    """Convierte bytes a formato legible."""
    for unidad in ['B', 'KB', 'MB', 'GB']:
        if bytes_valor < 1024.0:
            return f"{bytes_valor:.2f} {unidad}"
        bytes_valor /= 1024.0
    return f"{bytes_valor:.2f} TB"

def escribir_log(mensaje):
    try:
        Path(LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(mensaje + "\n")
    except Exception as e:
        print(f"⚠️ Error escribiendo log: {e}")

def obtener_info(ruta):
    """Obtiene metadatos del archivo de forma segura."""
    try:
        s = ruta.stat()
        return {'tam': s.st_size, 'mtime': s.st_mtime}
    except Exception:
        return None

def copia_atomica_segura(origen, destino):
    """
    Copia con verificación de espacio, integridad y atomicidad.
    """
    tmp = str(destino) + ".tmp"
    try:
        # 1. Crear carpeta destino
        destino.parent.mkdir(parents=True, exist_ok=True)
        
        # 2. Verificar espacio en disco
        stat_origen = origen.stat()
        tamano_archivo = stat_origen.st_size
        
        try:
            uso_disco = shutil.disk_usage(destino.parent)
            # Buffer del 5% del tamaño o mínimo 50MB
            buffer = max(tamano_archivo * 0.05, 50 * 1024 * 1024)
            
            if uso_disco.free < (tamano_archivo + buffer):
                return False, f"Espacio insuficiente (Libre: {formatear_bytes(uso_disco.free)})"
        except Exception:
            # Si falla la verificación, intentamos copiar igualmente
            pass

        # 3. Copia al archivo temporal
        shutil.copy2(origen, tmp)
        
        # 4. Verificación de integridad
        stat_tmp = Path(tmp).stat()
        if stat_tmp.st_size != tamano_archivo:
            raise Exception(f"Tamaño no coincide: Origen={formatear_bytes(tamano_archivo)}, Copia={formatear_bytes(stat_tmp.st_size)}")

        # 5. Renombrado atómico (el archivo aparece completo instantáneamente)
        os.replace(tmp, destino)
        return True, None

    except Exception as e:
        # Limpieza de emergencia
        try:
            if os.path.exists(tmp): 
                os.remove(tmp)
        except:
            pass
        return False, str(e)

def sincronizar():
    print("="*60)
    print("🛡️ SYNC NAS V4.1 - GRADO MILITAR (AUDITADO)")
    print("="*60)
    
    # Verificar origen
    if not Path(ORIGEN).exists():
        print(f"❌ Error: No existe carpeta origen: {ORIGEN}")
        input("Enter para salir...")
        return

    # Verificar/crear destino
    if not Path(DESTINO).exists():
        print(f"⚠️ El destino {DESTINO} no existe.")
        print("   Intentando crear carpeta raíz...")
        try:
            Path(DESTINO).mkdir(parents=True, exist_ok=True)
            print("   ✅ Carpeta creada en el NAS.")
        except Exception as e:
            print(f"❌ ERROR CRÍTICO: No se puede acceder al NAS. {e}")
            print("   Verifica que la unidad X: está montada.")
            input("Enter para salir...")
            return

    # Escaneo de archivos
    print("\n🔍 Escaneando origen...", end='\r')
    files_origen = {str(p.relative_to(ORIGEN)): obtener_info(p) 
                    for p in Path(ORIGEN).rglob('*') if p.is_file()}
    print(f"✅ Origen: {len(files_origen)} archivos encontrados.      ")
    
    if len(files_origen) == 0:
        print("⚠️ ADVERTENCIA: No hay archivos en la carpeta origen.")
        input("Presiona ENTER para continuar o Ctrl+C para cancelar...")
    
    print("🔍 Escaneando destino...", end='\r')
    files_destino = {str(p.relative_to(DESTINO)): obtener_info(p) 
                     for p in Path(DESTINO).rglob('*') if p.is_file()}
    print(f"✅ Destino: {len(files_destino)} archivos encontrados.     ")
    
    # Calcular diferencias
    print("\n⚖️  Comparando archivos...")
    cola = []
    
    for rel, info_pc in files_origen.items():
        copiar = False
        razon = ""
        
        if rel not in files_destino:
            copiar = True
            razon = "NUEVO"
        else:
            info_nas = files_destino[rel]
            if info_pc['tam'] != info_nas['tam']:
                copiar = True
                razon = "TAMAÑO DIFERENTE"
            elif abs(info_pc['mtime'] - info_nas['mtime']) > 2:
                copiar = True
                razon = "ACTUALIZADO"

        if copiar:
            cola.append((rel, razon))

    total = len(cola)
    print(f"\n📋 Archivos a procesar: {total}")
    
    if total == 0:
        print("\n🎉 TODO SINCRONIZADO. Tu colección está perfectamente respaldada.")
        input("Presiona ENTER para salir...")
        return
    
    # Calcular tamaño total a copiar
    total_bytes = sum(Path(ORIGEN).joinpath(rel).stat().st_size for rel, _ in cola)
    print(f"📦 Tamaño total: {formatear_bytes(total_bytes)}")
    
    input(f"\nPresiona ENTER para iniciar sincronización...")
    
    escribir_log(f"\n--- SESIÓN {time.strftime('%Y-%m-%d %H:%M:%S')} ---")
    escribir_log(f"Archivos a copiar: {total} ({formatear_bytes(total_bytes)})")

    # Proceso de copia
    copiado_bytes = 0
    inicio = time.time()
    errores = 0

    for i, (rel, razon) in enumerate(cola, 1):
        src = Path(ORIGEN) / rel
        dst = Path(DESTINO) / rel
        
        tam = src.stat().st_size
        
        # Cálculo de progreso
        tiempo_transcurrido = time.time() - inicio
        velocidad = copiado_bytes / tiempo_transcurrido if tiempo_transcurrido > 0 else 0
        eta_segundos = (total_bytes - copiado_bytes) / velocidad if velocidad > 0 else 0
        
        print(f"\n[{i}/{total}] {formatear_bytes(tam)} | {razon}")
        print(f"📄 {rel}")
        
        if tiempo_transcurrido > 5:  # Mostrar estadísticas después de 5 segundos
            progreso = (copiado_bytes / total_bytes * 100) if total_bytes > 0 else 0
            print(f"📊 {progreso:.1f}% | {formatear_bytes(velocidad)}/s | ETA: {int(eta_segundos/60)}min {int(eta_segundos%60)}s")
        
        ok, err = copia_atomica_segura(src, dst)
        
        if ok:
            copiado_bytes += tam
            escribir_log(f"[OK] {rel}")
            print("✅ Copiado correctamente")
        else:
            errores += 1
            print(f"❌ ERROR: {err}")
            escribir_log(f"[ERROR] {rel} -> {err}")

    # Resumen final
    tiempo_total = time.time() - inicio
    print("\n" + "="*60)
    print("🎉 SINCRONIZACIÓN COMPLETADA")
    print("="*60)
    print(f"✅ Archivos copiados: {total - errores}/{total}")
    print(f"❌ Errores: {errores}")
    print(f"📦 Datos transferidos: {formatear_bytes(copiado_bytes)}")
    print(f"⏱️  Tiempo total: {int(tiempo_total/60)}min {int(tiempo_total%60)}s")
    if tiempo_total > 0:
        print(f"⚡ Velocidad promedio: {formatear_bytes(copiado_bytes/tiempo_total)}/s")
    
    escribir_log(f"Completado: {total - errores}/{total} | Errores: {errores}")
    
    input("\nPresiona ENTER para cerrar...")

if __name__ == "__main__":
    sincronizar()