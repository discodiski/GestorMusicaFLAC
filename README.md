# GestorMusicaFLAC

> 🎵 Sistema completo de gestión de música FLAC de alta calidad

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey.svg)
![License](https://img.shields.io/badge/License-GPL--3.0-green.svg)

## 📖 Descripción

**GestorMusicaFLAC** es un conjunto de herramientas de línea de comandos para gestionar tu colección de música en formato FLAC. El sistema automatiza todo el flujo de trabajo desde la descarga hasta el backup:

```
Descarga → Organización → Verificación de Autenticidad → Backup
```

## ✨ Características

| Script | Función |
|--------|---------|
| `1_descargar.py` | 🦁 Extrae URLs de álbumes de Qobuz usando Brave con anti-detección stealth |
| `2_ordenar.py` | 📁 Organiza FLAC por metadatos: `Artista/[Año] Álbum/` |
| `3_analizar_flac.py` | 🔬 Análisis espectral forense multi-núcleo para detectar FLAC falsos |
| `4_backup_nas.py` | 🛡️ Sincronización atómica a NAS con verificación de integridad |

### Puntos destacados

- 🔒 **Anti-detección moderna**: Inyección de scripts para evitar detección de automatización
- ⚡ **Multi-núcleo**: El analizador utiliza todos los núcleos de tu CPU
- 🎯 **Verificación de integridad**: Detecta FLAC falsos (upscaled de MP3)
- 📊 **Informes visuales**: Genera espectrogramas PNG para cada archivo analizado
- 💾 **Backup atómico**: Copias seguras con verificación de tamaño y timestamp

## 📋 Requisitos

### Sistema Operativo
- **Linux**: Ubuntu 22.04+, Zorin OS 17+, Fedora 38+ ⭐ Recomendado
- **Windows**: Windows 10/11

### Software
- Python 3.8 o superior
- Brave Browser (para el descargador)
- qobuz-dl (para descargar de Qobuz)

## 🚀 Instalación

### Linux (Ubuntu/Zorin OS) ⭐ Recomendado

```bash
# Clonar el repositorio
git clone https://github.com/discodiski/GestorMusicaFLAC.git
cd GestorMusicaFLAC

# Ejecutar instalador automático
chmod +x install_linux.sh
./install_linux.sh
```

El instalador automáticamente:
- ✅ Instala dependencias del sistema (FFmpeg, Brave)
- ✅ Instala dependencias de Python
- ✅ Configura qobuz-dl

### Windows

```powershell
# Clonar el repositorio
git clone https://github.com/discodiski/GestorMusicaFLAC.git
cd GestorMusicaFLAC

# Instalar dependencias
pip install -r requirements.txt

# Instalar qobuz-dl
pip install qobuz-dl
```

> **Nota**: En Windows necesitas [Brave Browser](https://brave.com/) instalado.

## 🔧 Configuración

Edita el archivo `config.py` para personalizar las rutas:

```python
# config.py
CARPETA_DESCARGAS = "C:\\Users\\TU_USUARIO\\Music\\qobuz"
CARPETA_DESTINO = "C:\\Users\\TU_USUARIO\\Music\\COLECCION_DEFINITIVA"
RUTA_NAS = "X:\\Multimedia\\Musica\\MusicaFlac"
```

## 🎯 Uso

### Flujo de trabajo completo

```
1. Descargar    →   python 1_descargar.py "URL_QOBUZ"
2. Organizar    →   python 2_ordenar.py
3. Verificar    →   python 3_analizar_flac.py "CARPETA_ALBUM"
4. Backup       →   python 4_backup_nas.py
```

### 1. Descargar álbumes de Qobuz

```bash
python 1_descargar.py "https://play.qobuz.com/artist/12345"
```

- Abre Brave con tu sesión de Qobuz
- Extrae todas las URLs de álbumes
- Descarga automáticamente con qobuz-dl

### 2. Organizar tu colección

```bash
python 2_ordenar.py
```

- Lee los metadatos de cada FLAC
- Crea estructura: `Artista/[Año] Álbum/`
- Copia las carátulas automáticamente

### 3. Verificar autenticidad

```bash
python 3_analizar_flac.py "C:\Music\Album"
```

- Genera espectrogramas forenses
- Detecta FLAC falsos (MP3 upscaled)
- Crea informe pericial en `🔬_Auditoria_Forense/`

**Interpretación de resultados:**
| Patrón en espectrograma | Significado |
|-------------------------|-------------|
| 🔥 Fuego hasta arriba (>22 kHz) | FLAC auténtico |
| 📉 Corte en línea cian (20 kHz) | MP3 320kbps inflado |
| 📉 Corte en línea roja (16 kHz) | MP3 128kbps (mala calidad) |

### 4. Backup a NAS

```bash
python 4_backup_nas.py
```

- Compara archivos origen/destino
- Sincronización incremental (solo cambios)
- Verificación de integridad post-copia

## 📁 Estructura del proyecto

```
GestorMusicaFLAC/
├── 1_descargar.py        # Extractor + descargador de Qobuz
├── 2_ordenar.py          # Organizador de archivos FLAC
├── 3_analizar_flac.py    # Analizador espectral forense
├── 4_backup_nas.py       # Sincronizador a NAS
├── config.py             # Configuración de rutas
├── requirements.txt      # Dependencias de Python
├── install_linux.sh      # Instalador para Linux
├── .gitignore            # Archivos ignorados
├── LICENSE               # Licencia GPL-3.0
├── CHANGELOG.md          # Historial de versiones
└── README.md             # Este archivo
```

## ⚠️ Notas importantes

1. **Sesión de Qobuz**: Debes tener una sesión activa en Brave para que el descargador funcione.
2. **qobuz-dl**: Requiere configuración inicial con tus credenciales. Ejecuta `qobuz-dl` la primera vez para configurar.
3. **NAS**: Asegúrate de que la unidad de red esté montada antes de ejecutar el backup.

## 📄 Licencia

Este proyecto está bajo la Licencia GPL-3.0 - ver el archivo [LICENSE](LICENSE) para más detalles.

## 👤 Autor

**@discodiski**

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un Issue primero para discutir los cambios propuestos.

---

## 📝 Changelog

### V1.0.0 (2024-12-23)
- 🎉 Versión inicial
- ✅ Script de descarga con anti-detección stealth
- ✅ Organizador de FLAC por metadatos
- ✅ Analizador espectral forense multi-núcleo
- ✅ Sincronizador atómico a NAS
