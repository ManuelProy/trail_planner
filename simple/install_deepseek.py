#!/usr/bin/env python3
"""
INSTALADOR AUTOMÁTICO DEEPSEEK TRAIL PLANNER
Ejecuta este archivo primero
"""

import subprocess
import sys
import os
import platform

def print_header():
    print("=" * 60)
    print("🏔️  INSTALADOR DEEPSEEK TRAIL RUNNING PLANNER")
    print("=" * 60)
    print()

def check_python():
    """Verifica versión de Python"""
    print("🔍 Verificando Python...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detectado")
        print("✅ Requerido: Python 3.8 o superior")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
    return True

def install_pytorch():
    """Instala PyTorch según el sistema"""
    print("\n🔧 Instalando PyTorch...")
    
    system = platform.system()
    
    # Comando según sistema (CPU solo para simplicidad)
    if system == "Windows":
        cmd = [sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"]
    elif system == "Darwin":  # macOS
        cmd = [sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio"]
    else:  # Linux
        cmd = [sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"]
    
    try:
        subprocess.check_call(cmd)
        print("✅ PyTorch instalado correctamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Error instalando PyTorch: {e}")
        print("Intentando instalación alternativa...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "torch"])
            print("✅ PyTorch instalado (versión básica)")
            return True
        except:
            print("❌ No se pudo instalar PyTorch")
            return False

def install_transformers():
    """Instala transformers y dependencias"""
    print("\n📦 Instalando transformers...")
    
    packages = [
        "transformers==4.35.0",
        "accelerate==0.24.1",
        "sentencepiece==0.1.99",
        "protobuf==3.20.3",
        "bitsandbytes==0.41.3",  # Para 4-bit quantization
        "peft==0.7.0",  # Para fine-tuning
        "scipy"  # Necesario para algunos modelos
    ]
    
    try:
        for package in packages:
            print(f"Instalando {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        
        print("✅ Todas las dependencias instaladas")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Error: {e}")
        print("Intentando instalación mínima...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "transformers", "accelerate"])
            print("✅ Transformers instalado (mínimo)")
            return True
        except:
            print("❌ Error crítico en instalación")
            return False

def install_basic_deps():
    """Instala dependencias básicas"""
    print("\n📊 Instalando dependencias básicas...")
    
    packages = [
        "pandas",
        "numpy",
        "scikit-learn",
        "matplotlib",
        "tqdm",
        "requests",
        "colorama"
    ]
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages)
        print("✅ Dependencias básicas instaladas")
        return True
    except:
        print("⚠️  Algunas dependencias no se pudieron instalar")
        return True  # Continuamos aunque falle

def download_model():
    """Descarga el modelo DeepSeek (opcional)"""
    print("\n🤖 Configurando modelo DeepSeek...")
    print("NOTA: El modelo se descargará automáticamente al primer uso")
    print("Tamaño aproximado: 2.7GB (paciencia en la primera ejecución)")
    return True

def create_structure():
    """Crea la estructura de archivos"""
    print("\n📁 Creando estructura de archivos...")
    
    structure = {
        "data": ["athletes.json", "workouts.json"],
        "models": ["__init__.py"],
        "configs": ["model_config.json"],
        "output": [],
        "logs": []
    }
    
    for folder, files in structure.items():
        os.makedirs(folder, exist_ok=True)
        print(f"  📂 {folder}/")
        for file in files:
            open(os.path.join(folder, file), 'a').close()
            print(f"     📄 {file}")
    
    # Crear archivos principales
    main_files = [
        "deepseek_trainer.py",
        "trail_planner_ai.py",
        "train_local.py",
        "requirements.txt"
    ]
    
    for file in main_files:
        open(file, 'a').close()
        print(f"  📄 {file}")
    
    return True

def create_requirements():
    """Crea archivo requirements.txt"""
    requirements = """# DeepSeek Trail Planner - Requirements
torch>=2.0.0
transformers>=4.35.0
accelerate>=0.24.0
sentencepiece>=0.1.99
protobuf>=3.20.0
bitsandbytes>=0.41.0  # Opcional para 4-bit
peft>=0.7.0  # Para fine-tuning

# Utilidades
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
matplotlib>=3.7.0
tqdm>=4.65.0
colorama>=0.4.0

# Desarrollo
jupyter>=1.0.0
ipython>=8.0.0
"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    
    print("✅ requirements.txt creado")
    return True

def main():
    print_header()
    
    print("Este instalador configurará todo para usar DeepSeek con trail running.")
    print("Puede tomar varios minutos y requerir ~3GB de espacio.")
    print()
    
    input("Presiona Enter para continuar...")
    
    # Paso 1: Verificar Python
    if not check_python():
        print("\n❌ Actualiza Python a versión 3.8 o superior")
        return
    
    # Paso 2: Instalar PyTorch
    if not install_pytorch():
        print("\n❌ Error crítico con PyTorch")
        return
    
    # Paso 3: Instalar Transformers
    if not install_transformers():
        print("\n❌ Error con transformers")
        return
    
    # Paso 4: Dependencias básicas
    install_basic_deps()
    
    # Paso 5: Estructura
    create_structure()
    create_requirements()
    
    # Paso 6: Información del modelo
    download_model()
    
    print("\n" + "=" * 60)
    print("✅ INSTALACIÓN COMPLETADA")
    print("=" * 60)
    print("\n🎯 Pasos siguientes:")
    print("1. Ejecuta: python deepseek_trainer.py")
    print("2. Sigue las instrucciones en pantalla")
    print("3. En la primera ejecución se descargará el modelo (~2.7GB)")
    print("\n⚠️  La primera descarga puede tardar varios minutos")
    print("   Depende de tu velocidad de internet")
    print("\n📞 Para ayuda: Revisa los logs en carpeta 'logs/'")

if __name__ == "__main__":
    main()