#!/bin/bash
# ==============================================================================
# INSTALADOR GestorMusicaFLAC para Linux (Ubuntu/Zorin OS/Fedora)
# ==============================================================================

set -e  # Salir si hay errores

echo "=============================================="
echo "🎵 GestorMusicaFLAC - Instalador Linux"
echo "=============================================="

# Detectar distribución
if [ -f /etc/os-release ]; then
    . /etc/os-release
    DISTRO=$ID
else
    DISTRO="unknown"
fi

echo "📌 Distribución detectada: $DISTRO"

# Función para instalar en Ubuntu/Debian/Zorin
install_debian() {
    echo ""
    echo "📦 Instalando dependencias del sistema..."
    sudo apt update
    sudo apt install -y python3 python3-pip python3-venv ffmpeg

    # Instalar Brave Browser
    if ! command -v brave-browser &> /dev/null; then
        echo ""
        echo "🦁 Instalando Brave Browser..."
        sudo curl -fsSLo /usr/share/keyrings/brave-browser-archive-keyring.gpg https://brave-browser-apt-release.s3.brave.com/brave-browser-archive-keyring.gpg
        echo "deb [signed-by=/usr/share/keyrings/brave-browser-archive-keyring.gpg] https://brave-browser-apt-release.s3.brave.com/ stable main" | sudo tee /etc/apt/sources.list.d/brave-browser-release.list
        sudo apt update
        sudo apt install -y brave-browser
    else
        echo "✅ Brave Browser ya está instalado"
    fi
}

# Función para instalar en Fedora
install_fedora() {
    echo ""
    echo "📦 Instalando dependencias del sistema..."
    sudo dnf install -y python3 python3-pip ffmpeg

    # Instalar Brave Browser
    if ! command -v brave-browser &> /dev/null; then
        echo ""
        echo "🦁 Instalando Brave Browser..."
        sudo dnf install -y dnf-plugins-core
        sudo dnf config-manager --add-repo https://brave-browser-rpm-release.s3.brave.com/brave-browser.repo
        sudo rpm --import https://brave-browser-rpm-release.s3.brave.com/brave-core.asc
        sudo dnf install -y brave-browser
    else
        echo "✅ Brave Browser ya está instalado"
    fi
}

# Ejecutar instalación según distribución
case $DISTRO in
    ubuntu|debian|zorin|linuxmint|pop)
        install_debian
        ;;
    fedora)
        install_fedora
        ;;
    *)
        echo "⚠️ Distribución no reconocida. Instalando dependencias básicas..."
        echo "   Por favor, instala manualmente: python3, pip, ffmpeg, brave-browser"
        ;;
esac

# Instalar dependencias de Python
echo ""
echo "🐍 Instalando dependencias de Python..."
pip3 install --user -r requirements.txt

# Instalar qobuz-dl
echo ""
echo "🎵 Instalando qobuz-dl..."
pip3 install --user qobuz-dl

# Crear carpetas por defecto
echo ""
echo "📁 Creando carpetas de música..."
mkdir -p "$HOME/Música/qobuz"
mkdir -p "$HOME/Música/COLECCION_DEFINITIVA"

# Verificar instalación
echo ""
echo "=============================================="
echo "✅ INSTALACIÓN COMPLETADA"
echo "=============================================="
echo ""
echo "📌 Próximos pasos:"
echo "   1. Edita config.py con tus rutas personalizadas"
echo "   2. Configura qobuz-dl: qobuz-dl"
echo "   3. Inicia sesión en Brave con tu cuenta de Qobuz"
echo ""
echo "🚀 Uso:"
echo "   python3 1_descargar.py 'https://play.qobuz.com/artist/12345'"
echo "   python3 2_ordenar.py"
echo "   python3 3_analizar_flac.py '/ruta/album'"
echo "   python3 4_backup_nas.py"
echo ""
