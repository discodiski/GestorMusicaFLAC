import sys
import gc
import datetime
from pathlib import Path
from multiprocessing import Pool, cpu_count
import soundfile as sf
import numpy as np
from scipy import signal
import matplotlib
matplotlib.use('Agg')  # Backend sin GUI para multiprocessing
import matplotlib.pyplot as plt

# ==============================================================================
# CONFIGURACIÓN FORENSE (Importada de config.py)
# ==============================================================================
import config

SEGUNDOS_ANALISIS = config.SEGUNDOS_ANALISIS
UMBRAL_RUIDO_DB = config.UMBRAL_RUIDO_DB
EXTENSIONES = config.EXTENSIONES_AUDIO

# Configuración de workers (None = autodetectar)
NUM_WORKERS = config.NUM_WORKERS

# ==============================================================================
# WORKER FUNCTION (Debe estar en top-level para multiprocessing)
# ==============================================================================
def analizar_archivo_worker(args):
    """
    Worker que analiza un archivo de audio.
    Retorna: (exito, mensaje, nombre_archivo)
    """
    archivo, salida, i, total = args
    
    try:
        # 1. Leer información técnica
        info = sf.info(archivo)
        
        # 2. Lectura optimizada (solo X segundos)
        frames_to_read = min(int(info.samplerate * SEGUNDOS_ANALISIS), info.frames)
        data, sr = sf.read(archivo, stop=frames_to_read, dtype='float32', always_2d=True)
        
        # Usar canal izquierdo para análisis
        if data.ndim > 1:
            data = data[:, 0]
        
        # Cálculos técnicos
        duracion_total = info.frames / sr
        bits = info.subtype.replace("PCM_", "") if "PCM" in info.subtype else info.subtype
        
        txt_info = f"[{i:02d}] {archivo.name}\n      ↳ Tech: {sr}Hz | {bits} bits | {duracion_total:.1f}s"
        
        # 3. Generar espectrograma
        f_spec, t_spec, Sxx = signal.spectrogram(
            data, sr,
            nperseg=4096,
            noverlap=2048,
            scaling='spectrum',
            mode='magnitude'
        )
        
        # 4. Crear gráfico con estilo local
        with plt.style.context('dark_background'):
            fig, ax = plt.subplots(figsize=(12, 7))
            
            # Mapa de calor
            mesh = ax.pcolormesh(
                t_spec, f_spec,
                10 * np.log10(Sxx + 1e-12),
                shading='gouraud',
                cmap='inferno',
                vmin=UMBRAL_RUIDO_DB
            )
            
            # Configuración de ejes
            ax.set_ylim(0, sr / 2)
            ax.set_title(f"ANÁLISIS ESPECTRAL: {archivo.name}", fontsize=10, color='white', pad=10)
            ax.set_ylabel("Frecuencia [Hz] (Escala Lineal)")
            ax.set_xlabel("Tiempo [segundos]")
            
            # Líneas de evidencia
            ax.axhline(16000, color='#ff3333', linestyle=':', linewidth=2, alpha=0.9, label='Límite MP3 128k (FAKE)')
            ax.axhline(20000, color='#00ffff', linestyle='--', linewidth=2, alpha=0.9, label='Límite MP3 320k (FAKE)')
            ax.axhline(22050, color='#33ff33', linestyle='-', linewidth=1, alpha=0.7, label='Calidad CD (REAL)')
            
            # Leyenda y barra de color
            ax.legend(loc='upper right', frameon=True, facecolor='black', framealpha=0.6, fontsize='small')
            cbar = fig.colorbar(mesh, ax=ax, pad=0.02)
            cbar.set_label('Intensidad (dB)')
            
            # 5. Guardar imagen
            output_path = salida / f"{archivo.stem}_FORENSE.png"
            plt.savefig(output_path, dpi=100, bbox_inches='tight')
            plt.close(fig)
        
        # 6. Liberar memoria agresivamente
        del data, f_spec, t_spec, Sxx
        gc.collect()
        
        return (True, txt_info, archivo.name)
        
    except Exception as e:
        # Limpieza en caso de error
        gc.collect()
        err_msg = f"[{i:02d}] ❌ Error en {archivo.name}: {str(e)[:100]}"
        return (False, err_msg, archivo.name)

# ==============================================================================
# GENERACIÓN DE INFORME
# ==============================================================================
def generar_informe(ruta_reporte, datos, stats):
    """Escribe informe técnico con estadísticas"""
    with open(ruta_reporte, "w", encoding="utf-8") as f:
        f.write("="*60 + "\n")
        f.write(f" INFORME PERICIAL DE AUDIO - {datetime.datetime.now()}\n")
        f.write("="*60 + "\n\n")
        
        f.write(f"Estadísticas de Procesamiento:\n")
        f.write(f"  • Total de archivos: {stats['total']}\n")
        f.write(f"  • Procesados correctamente: {stats['exitosos']}\n")
        f.write(f"  • Errores: {stats['errores']}\n")
        f.write(f"  • Tiempo total: {stats['tiempo']:.2f} segundos\n")
        f.write(f"  • Tiempo promedio por archivo: {stats['tiempo_promedio']:.2f}s\n")
        f.write(f"  • Workers utilizados: {stats['workers']}\n\n")
        
        f.write("-"*60 + "\n")
        f.write("Detalles de Archivos:\n")
        f.write("-"*60 + "\n\n")
        
        for linea in datos:
            f.write(linea + "\n")
        
        f.write("\n" + "="*60 + "\n")
        f.write(" GUÍA RÁPIDA DE INTERPRETACIÓN:\n")
        f.write("="*60 + "\n")
        f.write(" 1. FUEGO HASTA ARRIBA (> 22 kHz): Calidad CD Real (FLAC Auténtico).\n")
        f.write(" 2. CORTE EN LÍNEA CIAN (20 kHz): MP3 320kbps inflado a FLAC.\n")
        f.write(" 3. CORTE EN LÍNEA ROJA (16 kHz): MP3 128kbps (Mala calidad).\n")
        f.write(" 4. GRADIENTE SUAVE: Posible upsampling (analizar con cuidado).\n\n")
        f.write(" Nota: Este análisis examina los primeros {SEGUNDOS_ANALISIS}s de cada pista.\n")

# ==============================================================================
# FUNCIÓN PRINCIPAL CON MULTIPROCESSING
# ==============================================================================
def analizar_carpeta(ruta_carpeta):
    import time
    inicio = time.time()
    
    # Limpiar rutas
    ruta_carpeta = ruta_carpeta.strip('"').strip("'")
    path = Path(ruta_carpeta)

    if not path.exists():
        print(f"❌ Error: La carpeta no existe: {ruta_carpeta}")
        return

    # Buscar archivos
    archivos = []
    for ext in EXTENSIONES:
        archivos.extend(path.glob(ext))

    if not archivos:
        print("⚠️ No se encontraron archivos de audio compatibles (FLAC/WAV/AIFF).")
        return

    # Crear carpeta de salida
    salida = path / "🔬_Auditoria_Forense"
    salida.mkdir(exist_ok=True)
    
    # Determinar número de workers
    if NUM_WORKERS is None:
        num_workers = max(1, cpu_count() - 1)  # Dejar 1 núcleo libre
    else:
        num_workers = min(NUM_WORKERS, cpu_count())
    
    total = len(archivos)
    
    print("\n" + "="*65)
    print(f"🕵️  AUDITORÍA FORENSE PARALELA")
    print("="*65)
    print(f"📂 Carpeta: {path.name}")
    print(f"🎵 Archivos encontrados: {total}")
    print(f"⚡ Workers (núcleos CPU): {num_workers}/{cpu_count()}")
    print(f"⏱️  Analizando primeros {SEGUNDOS_ANALISIS}s de cada pista")
    print("-"*65)
    
    # Preparar tareas
    tasks = [(archivo, salida, i, total) for i, archivo in enumerate(archivos, 1)]
    
    # Procesar en paralelo
    informe_datos = []
    exitosos = 0
    errores = 0
    
    with Pool(processes=num_workers) as pool:
        # imap_unordered: procesa conforme van terminando (más rápido)
        # imap: procesa en orden (más lento pero ordenado)
        resultados = pool.imap_unordered(analizar_archivo_worker, tasks)
        
        for i, (exito, mensaje, nombre) in enumerate(resultados, 1):
            print(f"[{i}/{total}] {mensaje}")
            informe_datos.append(mensaje)
            
            if exito:
                exitosos += 1
            else:
                errores += 1
            
            # Mostrar progreso cada 10%
            if i % max(1, total // 10) == 0:
                progreso = (i / total) * 100
                print(f"   📊 Progreso: {progreso:.0f}% ({i}/{total})")
    
    # Estadísticas finales
    tiempo_total = time.time() - inicio
    tiempo_promedio = tiempo_total / total if total > 0 else 0
    
    stats = {
        'total': total,
        'exitosos': exitosos,
        'errores': errores,
        'tiempo': tiempo_total,
        'tiempo_promedio': tiempo_promedio,
        'workers': num_workers
    }
    
    # Generar informe
    generar_informe(salida / "_INFORME_PERICIAL.txt", informe_datos, stats)
    
    print("-"*65)
    print(f"✅ AUDITORÍA COMPLETADA")
    print(f"   📊 Exitosos: {exitosos} | Errores: {errores}")
    print(f"   ⏱️  Tiempo total: {tiempo_total:.2f}s")
    print(f"   ⚡ Velocidad: {tiempo_promedio:.2f}s por archivo")
    print(f"   📁 Resultados en: {salida.name}")
    print("="*65)

# ==============================================================================
# PUNTO DE ENTRADA
# ==============================================================================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("="*65)
        print("🔬 ANALIZADOR ESPECTRAL MULTICORE - V4.0")
        print("="*65)
        print("\nUso: python 3_analizar.py <ruta_carpeta>")
        print("\nEjemplos:")
        print('  python 3_analizar.py "C:\\Music\\Album"')
        print('  python 3_analizar.py .')  # Carpeta actual
        print("\nConfiguración actual:")
        print(f"  • Núcleos CPU disponibles: {cpu_count()}")
        print(f"  • Workers que se usarán: {max(1, cpu_count() - 1)}")
        print(f"  • Segundos analizados por pista: {SEGUNDOS_ANALISIS}")
        print("\nDependencias:")
        print("  pip install soundfile matplotlib numpy scipy")
    else:
        # Une argumentos por si la ruta tiene espacios
        analizar_carpeta(" ".join(sys.argv[1:]))