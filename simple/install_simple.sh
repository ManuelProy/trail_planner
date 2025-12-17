#!/bin/bash

echo "Instalando DeepSeek Trail Planner..."
echo

# Actualizar pip
pip3 install --upgrade pip

# Instalar PyTorch (CPU para compatibilidad)
pip3 install torch torchvision torchaudio

# Instalar transformers
pip3 install transformers accelerate

# Instalar utilidades
pip3 install colorama pandas

echo
echo "✅ Instalación completada!"
echo
echo "Ejecuta: python3 deepseek_fixed.py"