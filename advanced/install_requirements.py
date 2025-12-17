#!/usr/bin/env python3
"""
Instalador automático de dependencias
"""

import subprocess
import sys

def install_dependencies():
    """Instala solo lo esencial"""
    
    print("📦 Instalando dependencias...")
    
    packages = [
        "torch",
        "transformers",
        "colorama"
    ]
    
    for package in packages:
        print(f"  Instalando {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"    ✅ {package} instalado")
        except Exception as e:
            print(f"    ⚠️  Error con {package}: {e}")
    
    print("\n✅ Instalación completada")
    print("🎯 Ahora ejecuta: python trail_planner_parametrized.py")

if __name__ == "__main__":
    install_dependencies()