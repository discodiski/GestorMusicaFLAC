# Changelog

Todos los cambios notables de este proyecto serán documentados aquí.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).

## [1.0.0] - 2024-12-23

### 🎉 Versión Inicial

#### Añadido
- `1_descargar.py` - Extractor de álbumes de Qobuz con anti-detección stealth
  - Uso de Brave Browser con perfil de usuario
  - Inyección de scripts anti-bot
  - Scroll automático inteligente
  - Integración con qobuz-dl
  - Historial de descargas para evitar duplicados

- `2_ordenar.py` - Organizador de archivos FLAC
  - Lectura de metadatos con Mutagen
  - Estructura automática: `Artista/[Año] Álbum/`
  - Copia de carátulas (JPG, PNG)
  - Limpieza de carpetas vacías

- `3_analizar_flac.py` - Analizador espectral forense
  - Procesamiento multi-núcleo (multiprocessing)
  - Generación de espectrogramas PNG
  - Detección de FLAC falsos (upscaled)
  - Informe pericial automático

- `4_backup_nas.py` - Sincronizador a NAS
  - Copia atómica con verificación de integridad
  - Sincronización incremental
  - Verificación de espacio en disco
  - Log de operaciones

- `config.py` - Archivo de configuración centralizado
  - Detección automática de SO (Windows/Linux)
  - Rutas personalizables
  - Parámetros ajustables

- `install_linux.sh` - Instalador automático para Linux
  - Soporte para Ubuntu, Zorin OS, Fedora
  - Instalación de Brave Browser
  - Configuración de dependencias
