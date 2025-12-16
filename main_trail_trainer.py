# trail_offline_ready.py
#!/usr/bin/env python3
"""
TRAIL RUNNING PLANNER - Versión OFFLINE
Modelo incluido localmente - No necesita internet después de primera descarga
"""

import os
import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from datetime import datetime
from colorama import Fore, Style, init
init(autoreset=True)

class OfflineTrailPlanner:
    def __init__(self):
        self.model_loaded = False
        self.model = None
        self.tokenizer = None
        self.generator = None
        
        # Rutas locales
        self.model_dir = "./trail_model"
        self.cache_file = os.path.join(self.model_dir, "model_cache.pt")
        
        self._setup_model()
    
    def _setup_model(self):
        """Configura el modelo offline o lo descarga una vez"""
        print(Fore.CYAN + "🔍 Verificando modelo local...")
        
        if self._check_local_model():
            self._load_local_model()
        else:
            self._download_model_once()
    
    def _check_local_model(self) -> bool:
        """Verifica si el modelo ya está descargado"""
        required_files = [
            "config.json",
            "pytorch_model.bin",
            "tokenizer_config.json",
            "vocab.json"
        ]
        
        if not os.path.exists(self.model_dir):
            return False
        
        for file in required_files:
            if not os.path.exists(os.path.join(self.model_dir, file)):
                return False
        
        print(Fore.GREEN + "✅ Modelo encontrado localmente")
        return True
    
    def _download_model_once(self):
        """Descarga el modelo solo la primera vez"""
        print(Fore.YELLOW + "📥 Descargando modelo (SOLO UNA VEZ)...")
        print(Fore.CYAN + "   Tamaño: ~500MB | Duración: 2-10 minutos")
        
        # Modelo pequeño y eficiente
        model_name = "microsoft/DialoGPT-small"
        
        try:
            # Descargar
            print(Fore.WHITE + "   Descargando tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            
            print(Fore.WHITE + "   Descargando modelo...")
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            
            # Crear directorio
            os.makedirs(self.model_dir, exist_ok=True)
            
            # Guardar localmente
            print(Fore.WHITE + "   Guardando localmente...")
            self.tokenizer.save_pretrained(self.model_dir)
            self.model.save_pretrained(self.model_dir)
            
            print(Fore.GREEN + f"✅ Modelo guardado en: {self.model_dir}")
            print(Fore.CYAN + "   ✅ ¡Ahora puedes usar OFFLINE!")
            
            self.model_loaded = True
            
        except Exception as e:
            print(Fore.RED + f"❌ Error descargando: {e}")
            print(Fore.YELLOW + "\n🔄 Usando modo simulación...")
            self._use_simulation_mode()
    
    def _load_local_model(self):
        """Carga el modelo desde archivos locales"""
        try:
            print(Fore.WHITE + "   Cargando tokenizer local...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
            
            print(Fore.WHITE + "   Cargando modelo local...")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_dir,
                torch_dtype=torch.float32
            )
            
            # Mover a GPU si está disponible
            if torch.cuda.is_available():
                self.model = self.model.to("cuda")
                print(Fore.GREEN + "   Usando GPU (CUDA)")
            elif torch.backends.mps.is_available():
                self.model = self.model.to("mps")
                print(Fore.GREEN + "   Usando Apple Silicon (MPS)")
            else:
                print(Fore.CYAN + "   Usando CPU")
            
            # Crear pipeline
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if torch.cuda.is_available() else -1
            )
            
            self.model_loaded = True
            print(Fore.GREEN + "✅ Modelo local cargado (OFFLINE READY)")
            
        except Exception as e:
            print(Fore.RED + f"❌ Error cargando modelo local: {e}")
            self._use_simulation_mode()
    
    def _use_simulation_mode(self):
        """Modo sin modelo real (para emergencias)"""
        print(Fore.YELLOW + "⚠️  Usando modo simulación (sin IA)")
        self.model_loaded = False
    
    def generate_plan(self, athlete, race):
        """Genera plan de entrenamiento"""
        if self.model_loaded and self.generator:
            return self._generate_with_ai(athlete, race)
        else:
            return self._generate_basic_plan(athlete, race)
    
    def _generate_with_ai(self, athlete, race):
        """Genera usando el modelo local"""
        prompt = f"""Crea un plan de trail running de {race['weeks']} semanas.

Atleta: {athlete['name']}, nivel {athlete['level']}
Carrera: {race['distance']}km, {race['elevation_gain']}m de desnivel
Disponibilidad: {athlete['availability']} días/semana

Plan detallado:"""
        
        try:
            result = self.generator(
                prompt,
                max_length=800,
                temperature=0.7,
                do_sample=True,
                top_p=0.9
            )
            
            return {
                "source": "AI Local",
                "plan": result[0]['generated_text'],
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(Fore.RED + f"⚠️  Error en generación AI: {e}")
            return self._generate_basic_plan(athlete, race)
    
    def _generate_basic_plan(self, athlete, race):
        """Plan básico sin IA"""
        return {
            "source": "Plantilla Básica",
            "plan": f"""## Plan de Trail Running - {race['distance']}km

### Fase Base (Semanas 1-4)
- Volumen: {athlete['weekly_km'] * 0.8}-{athlete['weekly_km']}km/semana
- 3-4 rodajes suaves + 1 sesión de fuerza

### Fase Build (Semanas 5-8)
- Hill repeats 1x/semana
- Largas progresivas
- Fuerza específica 2x/semana

### Fase Peak (Semanas 9-{race['weeks']-1})
- Simulación de carrera
- Tapering progresivo

### Ejercicios clave:
- Sentadillas búlgaras 3x10
- Step-ups 3x12
- Nordic curls 3x5
- Plancha 3x60s""",
            "timestamp": datetime.now().isoformat()
        }

# ============================================================================
# INTERFAZ PRINCIPAL
# ============================================================================

def main():
    print(Fore.CYAN + "=" * 60)
    print(Fore.YELLOW + "🏔️  TRAIL RUNNING PLANNER - OFFLINE EDITION")
    print(Fore.CYAN + "=" * 60)
    print(Fore.GREEN + "✅ No necesita internet después de primera descarga")
    
    # Inicializar planner (descarga automática si es primera vez)
    planner = OfflineTrailPlanner()
    
    # Obtener datos del usuario
    print(Fore.CYAN + "\n👤 INFORMACIÓN DEL ATLETA")
    athlete = {
        "name": input("Nombre: ") or "Trail Runner",
        "level": input("Nivel (beginner/intermediate/advanced): ") or "intermediate",
        "weekly_km": float(input("KM semanales: ") or 40),
        "availability": int(input("Días/semana: ") or 5)
    }
    
    print(Fore.CYAN + "\n🏆 INFORMACIÓN CARRERA")
    race = {
        "distance": float(input("Distancia (km): ") or 35),
        "elevation_gain": float(input("Desnivel (m): ") or 1800),
        "weeks": int(input("Semanas de entrenamiento: ") or 12)
    }
    
    # Generar plan
    print(Fore.YELLOW + "\n🎯 Generando plan...")
    result = planner.generate_plan(athlete, race)
    
    # Guardar
    save_dir = "train_plans"
    os.makedirs(save_dir, exist_ok=True)
    
    filename = f"plan_{athlete['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
    filepath = os.path.join(save_dir, filename)
    
    full_result = {
        "athlete": athlete,
        "race": race,
        "generation": result,
        "offline": True,
        "model_used": "Local" if planner.model_loaded else "Simulation"
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(full_result, f, indent=2, ensure_ascii=False)
    
    print(Fore.GREEN + f"\n✅ Plan guardado: {filepath}")
    print(Fore.CYAN + f"📊 Fuente: {result['source']}")
    
    # Mostrar preview
    print(Fore.YELLOW + "\n📋 VISTA PREVIA:")
    print("-" * 40)
    lines = result["plan"].split('\n')[:15]
    for line in lines:
        print(line)
    
    print(Fore.GREEN + "\n🎉 ¡Plan listo! ¡Buen entrenamiento! 🏃‍♂️")

if __name__ == "__main__":
    main()