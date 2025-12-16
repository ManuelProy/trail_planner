# download_and_save.py
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

MODEL_NAME = "microsoft/DialoGPT-small"  # 500MB, recomendado
LOCAL_PATH = "./models/trail_model"

print("📥 Descargando modelo (solo primera vez)...")

# Descargar y guardar
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)

# Guardar localmente
tokenizer.save_pretrained(LOCAL_PATH)
model.save_pretrained(LOCAL_PATH)

print(f"✅ Modelo guardado en: {LOCAL_PATH}")
print("📊 Tamaño: ~500MB")
print("\n🎯 Ahora puedes usar offline:")
print(f"  tokenizer = AutoTokenizer.from_pretrained('{LOCAL_PATH}')")