# one_time_download.py
import os
from transformers import AutoModelForCausalLM, AutoTokenizer

def download_model_once():
    """Descarga el modelo solo si no existe"""
    
    LOCAL_MODEL = "./models/trail_model"
    
    if os.path.exists(LOCAL_MODEL):
        print("✅ Modelo ya descargado (usando versión local)")
        return LOCAL_MODEL
    
    print("📥 Descargando modelo por primera vez...")
    print("⚠️  Esto puede tardar varios minutos (≈500MB)")
    
    # Crear directorio
    os.makedirs("./models", exist_ok=True)
    
    # Modelo ligero y funcional
    MODEL_NAME = "microsoft/DialoGPT-small"
    
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            torch_dtype="auto"
        )
        
        # Guardar localmente
        tokenizer.save_pretrained(LOCAL_MODEL)
        model.save_pretrained(LOCAL_MODEL)
        
        print(f"🎉 Modelo guardado en: {LOCAL_MODEL}")
        return LOCAL_MODEL
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    download_model_once()