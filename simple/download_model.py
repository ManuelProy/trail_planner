#!/usr/bin/env python3
"""
Descarga el modelo DeepSeek localmente para uso offline
"""

from transformers import AutoModelForCausalLM, AutoTokenizer
import os

def download_deepseek_local():
    """Descarga el modelo para uso offline"""
    print("📥 Descargando modelo DeepSeek localmente...")
    print("⚠️  Esto requiere ~2.7GB de espacio libre")
    print("   Puede tomar tiempo dependiendo de tu internet")
    
    model_name = "deepseek-ai/deepseek-coder-1.3b-instruct"
    local_path = "./models/deepseek-local"
    
    # Crear directorio si no existe
    os.makedirs(local_path, exist_ok=True)
    
    try:
        print("1. Descargando tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        tokenizer.save_pretrained(local_path)
        print("   ✅ Tokenizer descargado")
        
        print("2. Descargando modelo (esto puede tardar)...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            device_map="auto",
            low_cpu_mem_usage=True
        )
        model.save_pretrained(local_path)
        print("   ✅ Modelo descargado")
        
        print(f"\n🎉 Modelo guardado en: {local_path}")
        print("📊 Tamaño total: ~2.7GB")
        print("\nAhora puedes usar el modelo offline:")
        print("  python deepseek_trainer.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nIntenta:")
        print("1. Verificar conexión a internet")
        print("2. Tener suficiente espacio libre")
        print("3. Usar una conexión estable")

if __name__ == "__main__":
    download_deepseek_local()