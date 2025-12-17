#!/usr/bin/env python3
"""
TRAIL RUNNING PLANNER - VERSIÓN CORREGIDA
Sin dependencias problemáticas
"""

import json
import os
import re
from datetime import datetime

# ============================================================================
# CATÁLOGO DE MODELOS SIMPLIFICADO
# ============================================================================

MODEL_CATALOG = {
    "tiny": {
        "name": "distilgpt2",
        "size": "82M",
        "ram": "300MB",
        "quality": "⭐☆☆☆☆",
        "desc": "Muy rápido, básico"
    },
    "small": {
        "name": "gpt2",
        "size": "124M",
        "ram": "500MB",
        "quality": "⭐⭐☆☆☆", 
        "desc": "Equilibrado"
    },
    "medium": {
        "name": "gpt2-medium",
        "size": "355M", 
        "ram": "1.4GB",
        "quality": "⭐⭐⭐☆☆",
        "desc": "Recomendado ★",
        "recommended": True
    }
}

# ============================================================================
# CLASE PRINCIPAL - SIN DEPENDENCIAS PROBLEMÁTICAS
# ============================================================================

class SimpleTrailPlanner:
    def __init__(self, model_key="medium"):
        """Inicializa sin dependencias externas"""
        self.model_key = model_key
        self.model_info = MODEL_CATALOG.get(model_key, MODEL_CATALOG["medium"])
        
        print("=" * 60)
        print("🏔️  TRAIL RUNNING PLANNER - Simple Edition")
        print("=" * 60)
        print(f"Modelo: {self.model_info['desc']}")
        print(f"Tamaño: {self.model_info['size']}")
        print(f"RAM: {self.model_info['ram']}")
        print(f"Calidad: {self.model_info['quality']}")
        
        # Intentar cargar transformers, pero continuar si falla
        self.has_ai = False
        self.generator = None
        
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
            
            print("\n🔧 Intentando cargar IA...")
            self._load_ai_model()
            self.has_ai = True
            print("✅ IA disponible")
            
        except ImportError as e:
            print(f"⚠️  Transformers no disponible: {e}")
            print("🔄 Usando modo plantilla (sin IA)")
    
    def _load_ai_model(self):
        """Carga el modelo de IA si está disponible"""
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
            
            model_name = self.model_info["name"]
            
            print(f"📥 Cargando {model_name}...")
            
            # Cargar tokenizer
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
            
            # Cargar modelo
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float32
            )
            
            # Crear pipeline
            self.generator = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                device=-1  # CPU
            )
            
        except Exception as e:
            print(f"⚠️  Error cargando IA: {e}")
            self.generator = None
    
    def generate_plan(self, athlete, race, detail_level="medium"):
        """Genera plan de entrenamiento"""
        print(f"\n🎯 Generando plan ({detail_level})...")
        
        if self.has_ai and self.generator:
            try:
                return self._generate_with_ai(athlete, race, detail_level)
            except Exception as e:
                print(f"⚠️  Error con IA: {e}")
                print("🔄 Usando plantilla...")
                return self._generate_template(athlete, race, detail_level)
        else:
            return self._generate_template(athlete, race, detail_level)
    
    def _generate_with_ai(self, athlete, race, detail_level):
        """Genera usando IA"""
        prompt = self._create_prompt(athlete, race, detail_level)
        
        result = self.generator(
            prompt,
            max_length=800 if detail_level == "low" else 1200,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            num_return_sequences=1
        )
        
        plan_text = result[0]['generated_text']
        
        # Eliminar el prompt del resultado
        if prompt in plan_text:
            plan_text = plan_text[len(prompt):]
        
        return self._create_result_structure(athlete, race, plan_text, "ai")
    
    def _generate_template(self, athlete, race, detail_level):
        """Genera plan usando plantilla"""
        plan = self._get_template_plan(athlete, race, detail_level)
        return self._create_result_structure(athlete, race, plan, "template")
    
    def _create_prompt(self, athlete, race, detail_level):
        """Crea prompt para IA"""
        detail_map = {
            "low": "breve",
            "medium": "detallado", 
            "high": "muy detallado"
        }
        
        return f"""Genera un plan de entrenamiento {detail_map.get(detail_level, 'detallado')} para trail running.

Atleta: {athlete['name']}
Nivel: {athlete['level']}
KM semanales: {athlete['weekly_km']}
Días/semana: {athlete['availability']}

Carrera: {race['name']}
Distancia: {race['distance']}km
Desnivel: {race['elevation']}m
Semanas: {race['weeks']}

Plan:
"""
    
    def _get_template_plan(self, athlete, race, detail_level):
        """Plan de plantilla predefinido"""
        
        # Calcular progresión
        base_km = athlete['weekly_km']
        peak_km = base_km * 1.3
        taper_km = base_km * 0.5
        
        if detail_level == "low":
            return f"""PLAN BÁSICO - {race['weeks']} semanas

FASE BASE (semanas 1-4):
- Rodajes suaves 3-4x por semana
- Fuerza general 2x por semana
- Larga progresiva domingos

FASE CONSTRUCCIÓN (semanas 5-8):
- Añadir hill repeats 1x/semana
- Aumentar volumen gradualmente
- Fuerza específica para trail

FASE PICO (semanas 9-{race['weeks']-1}):
- Máximo volumen en semana {race['weeks']-2}
- Entrenamientos específicos
- Reducción progresiva

FASE TAPER (última semana):
- Reducir volumen 50%
- Mantener intensidad baja
- Descanso y preparación

EJERCICIOS CLAVE:
- Sentadillas búlgaras
- Step-ups
- Plancha
- Calf raises"""
        
        elif detail_level == "high":
            return f"""PLAN DETALLADO - {race['name']}

INFORMACIÓN:
- Atleta: {athlete['name']} ({athlete['level']})
- Carrera: {race['distance']}km, {race['elevation']}m+
- Duración: {race['weeks']} semanas
- Volumen inicial: {base_km}km/semana
- Volumen pico: {peak_km:.0f}km/semana

SEMANA POR SEMANA:

Semanas 1-4 (BASE):
- Lunes: Descanso
- Martes: Rodaje 45min Z2
- Miércoles: Fuerza 60min
- Jueves: Rodaje 40min Z2
- Viernes: Descanso/Fuerza
- Sábado: Larga 90min progresiva
- Domingo: Recuperación activa 30min

Semanas 5-8 (CONSTRUCCIÓN):
- Añadir hill repeats miércoles
- Largas hasta 2h30
- Fuerza específica 2x/semana
- Introducir tempo runs

Semanas 9-{race['weeks']-1} (PICO):
- Hill repeats más intensos
- Largas específicas en terreno similar
- Volumen máximo semana {race['weeks']-2}
- Comenzar reducción progresiva

Semana {race['weeks']} (TAPER):
- Reducir volumen 50%
- Mantener 2-3 rodajes cortos
- Descanso completo 2 días antes
- Activación suave día antes

FUERZA ESPECÍFICA PARA TRAIL:
1. SUBIDAS:
   - Sentadillas búlgaras 3x10-12
   - Step-ups 3x12-15
   - Calf raises excéntricos 3x15

2. BAJADAS:
   - Nordic curls 3x5-8
   - Pistol squat excéntrico 3x6
   - Single leg RDL 3x10

3. CORE:
   - Plancha 3x60s
   - Plancha lateral 2x45s
   - Russian twists 3x20

NUTRICIÓN:
- Hidratación constante
- Carbos complejos pre-entreno
- Proteína post-entreno
- Prueba geles en largas

CONSEJOS:
- Comienza conservador
- Escucha a tu cuerpo
- Duerme 7-8 horas
- Estira después de entrenar"""
        
        else:  # medium
            return f"""PLAN DE ENTRENAMIENTO - {race['weeks']} SEMANAS

ATLETA: {athlete['name']}
CARRERA: {race['distance']}km con {race['elevation']}m de desnivel

PROGRESIÓN DE VOLUMEN:
- Semanas 1-4: {base_km*0.8:.0f}-{base_km:.0f}km
- Semanas 5-8: {base_km:.0f}-{base_km*1.2:.0f}km  
- Semanas 9-{race['weeks']-1}: {base_km*1.2:.0f}-{peak_km:.0f}km
- Última semana: {taper_km:.0f}km

ENTRENAMIENTOS SEMANALES (ejemplo):
- 2 rodajes suaves (45-60min)
- 1 sesión de cuestas o intervalos
- 2 sesiones de fuerza
- 1 larga (90min-3h)
- 1-2 días descanso/recuperación

HILL REPEATS PROGRESIVOS:
- Semanas 1-4: 4-6x2min @ 6-8%
- Semanas 5-8: 6-8x3min @ 8-10%
- Semanas 9+: 8-10x2min @ 10-12%

LARGAS:
- Aumentar 15-20min cada 2 semanas
- Incluir terreno similar a carrera
- Practicar nutrición e hidratación

FUERZA CLAVE:
1. Sentadilla búlgara 3x10
2. Step-ups 3x12
3. Nordic curls 3x6
4. Plancha 3x45s
5. Calf raises 3x15

TAPERING:
- 3 semanas antes: reducir volumen 10%
- 2 semanas antes: reducir 25%
- 1 semana antes: reducir 50%
- 2 días antes: descanso completo
- Día antes: activación suave 20min

RECOMENDACIONES:
- Calentar 10min antes de cada entreno
- Enfriar y estirar después
- Hidratar durante ejercicio
- Dormir mínimo 7 horas
- Escuchar señales de fatiga"""
    
    def _create_result_structure(self, athlete, race, plan_text, source):
        """Crea estructura de resultado consistente"""
        # Asegurar que todas las claves existan
        race_data = {
            "name": race.get("name", "Carrera"),
            "distance": race.get("distance", 35),
            "elevation": race.get("elevation", race.get("elevation_gain", 1800)),
            "weeks": race.get("weeks", 12),
            "terrain": race.get("terrain", "montaña")
        }
        
        # Usar claves consistentes
        athlete_data = {
            "name": athlete.get("name", "Atleta"),
            "level": athlete.get("level", "intermediate"),
            "weekly_km": athlete.get("weekly_km", 40),
            "availability": athlete.get("availability", 5)
        }
        
        return {
            "metadata": {
                "athlete": athlete_data["name"],
                "race": race_data["name"],
                "distance_km": race_data["distance"],
                "elevation_m": race_data["elevation"],
                "training_weeks": race_data["weeks"],
                "model_used": self.model_info["name"],
                "source": source,
                "generated_date": datetime.now().strftime("%Y-%m-%d"),
                "generated_time": datetime.now().strftime("%H:%M:%S")
            },
            "plan_text": plan_text,
            "statistics": {
                "word_count": len(plan_text.split()),
                "line_count": len(plan_text.split('\n')),
                "has_strength": "fuerza" in plan_text.lower() or "ejercicio" in plan_text.lower(),
                "has_hills": "cuesta" in plan_text.lower() or "hill" in plan_text.lower()
            }
        }

# ============================================================================
# FUNCIONES DE INTERFAZ
# ============================================================================

def show_welcome():
    """Muestra pantalla de bienvenida"""
    print("\n" + "=" * 60)
    print("🏔️  TRAIL RUNNING PLANNER")
    print("=" * 60)
    print("Crea planes personalizados de entrenamiento")
    print("\nModelos disponibles:")
    print("  tiny   - Básico y rápido (82M)")
    print("  small  - Equilibrado (124M)")
    print("  medium - Recomendado (355M) ★")
    print("=" * 60)

def get_model_choice():
    """Obtiene elección de modelo"""
    while True:
        choice = input("\nElige modelo (tiny/small/medium) [medium]: ").strip().lower()
        if choice == "":
            return "medium"
        if choice in MODEL_CATALOG:
            return choice
        print("❌ Opción no válida. Elige: tiny, small o medium")

def get_detail_level():
    """Obtiene nivel de detalle"""
    print("\nNiveles de detalle:")
    print("  low    - Plan básico")
    print("  medium - Equilibrado (recomendado) ★")
    print("  high   - Muy detallado")
    
    while True:
        level = input("\nNivel (low/medium/high) [medium]: ").strip().lower()
        if level == "":
            return "medium"
        if level in ["low", "medium", "high"]:
            return level
        print("❌ Nivel no válido")

def get_athlete_info():
    """Obtiene información del atleta"""
    print("\n" + "-" * 40)
    print("👤 INFORMACIÓN DEL ATLETA")
    print("-" * 40)
    
    athlete = {}
    
    athlete["name"] = input("Tu nombre: ").strip() or "Trail Runner"
    
    while True:
        level = input("Nivel (beginner/intermediate/advanced) [intermediate]: ").strip().lower()
        if level == "":
            athlete["level"] = "intermediate"
            break
        if level in ["beginner", "intermediate", "advanced"]:
            athlete["level"] = level
            break
        print("❌ Nivel no válido")
    
    # KM semanales
    try:
        km = input("KM semanales actuales [40]: ").strip()
        athlete["weekly_km"] = float(km) if km else 40.0
    except:
        athlete["weekly_km"] = 40.0
        print("⚠️  Usando valor por defecto: 40km")
    
    # Días disponibles
    try:
        days = input("Días disponibles por semana (3-7) [5]: ").strip()
        athlete["availability"] = int(days) if days else 5
        athlete["availability"] = max(3, min(7, athlete["availability"]))
    except:
        athlete["availability"] = 5
    
    return athlete

def get_race_info():
    """Obtiene información de la carrera"""
    print("\n" + "-" * 40)
    print("🏆 INFORMACIÓN DE LA CARRERA")
    print("-" * 40)
    
    race = {}
    
    race["name"] = input("Nombre de la carrera [Trail Challenge]: ").strip() or "Trail Challenge"
    
    # Distancia
    try:
        dist = input("Distancia en km [35]: ").strip()
        race["distance"] = float(dist) if dist else 35.0
    except:
        race["distance"] = 35.0
    
    # Desnivel - usar clave 'elevation' para consistencia
    try:
        elev = input("Desnivel positivo en metros [1800]: ").strip()
        race["elevation"] = float(elev) if elev else 1800.0
    except:
        race["elevation"] = 1800.0
    
    # Semanas
    try:
        weeks = input("Semanas hasta la carrera [12]: ").strip()
        race["weeks"] = int(weeks) if weeks else 12
        race["weeks"] = max(4, min(52, race["weeks"]))
    except:
        race["weeks"] = 12
    
    # Terreno
    race["terrain"] = input("Tipo de terreno [montaña]: ").strip() or "montaña"
    
    return race

def save_plan(result, base_filename):
    """Guarda el plan en train_plans"""
    # Crear carpeta si no existe
    os.makedirs("train_plans", exist_ok=True)
    
    # 1. Guardar JSON
    json_file = os.path.join("train_plans", f"{base_filename}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # 2. Guardar texto plano
    txt_file = os.path.join("train_plans", f"{base_filename}.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        meta = result["metadata"]
        f.write(f"PLAN DE ENTRENAMIENTO TRAIL RUNNING\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Atleta: {meta['athlete']}\n")
        f.write(f"Carrera: {meta['race']}\n")
        f.write(f"Distancia: {meta['distance_km']}km\n")
        f.write(f"Desnivel: {meta['elevation_m']}m\n")
        f.write(f"Semanas: {meta['training_weeks']}\n")
        f.write(f"Generado: {meta['generated_date']} {meta['generated_time']}\n")
        f.write(f"Modelo: {meta['model_used']}\n")
        f.write(f"Fuente: {meta['source']}\n\n")
        f.write("=" * 50 + "\n\n")
        f.write(result["plan_text"])
    
    print(f"\n✅ Plan guardado en train_plans/")
    print(f"   📄 {base_filename}.json")
    print(f"   📄 {base_filename}.txt")
    
    return json_file, txt_file

def show_result_summary(result):
    """Muestra resumen del resultado"""
    meta = result["metadata"]
    stats = result["statistics"]
    
    print("\n" + "=" * 60)
    print("✅ PLAN GENERADO")
    print("=" * 60)
    
    print(f"\n👤 Atleta: {meta['athlete']}")
    print(f"🏆 Carrera: {meta['race']}")
    print(f"📏 Distancia: {meta['distance_km']}km")
    print(f"📈 Desnivel: {meta['elevation_m']}m+")
    print(f"📅 Semanas: {meta['training_weeks']}")
    print(f"🤖 Modelo: {meta['model_used']}")
    print(f"🔧 Fuente: {meta['source']}")
    
    print(f"\n📊 Estadísticas:")
    print(f"   📝 {stats['word_count']} palabras")
    print(f"   📄 {stats['line_count']} líneas")
    print(f"   💪 Incluye fuerza: {'Sí' if stats['has_strength'] else 'No'}")
    print(f"   🏔️ Incluye cuestas: {'Sí' if stats['has_hills'] else 'No'}")

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal"""
    try:
        show_welcome()
        
        # Configuración
        model_choice = get_model_choice()
        detail_level = get_detail_level()
        
        # Datos
        athlete = get_athlete_info()
        race = get_race_info()
        
        print("\n⏳ Generando plan...")
        
        # Crear planner
        planner = SimpleTrailPlanner(model_key=model_choice)
        
        # Generar plan
        result = planner.generate_plan(athlete, race, detail_level)
        
        # Crear nombre de archivo
        safe_name = re.sub(r'[^\w\s-]', '', athlete["name"])
        safe_name = re.sub(r'[-\s]+', '_', safe_name).strip('-_')[:20]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        base_filename = f"plan_{safe_name}_{model_choice}_{detail_level}_{timestamp}"
        
        # Guardar
        json_file, txt_file = save_plan(result, base_filename)
        
        # Mostrar resumen
        show_result_summary(result)
        
        # Vista previa
        print("\n" + "-" * 50)
        preview = input("¿Ver vista previa? (s/N): ").strip().lower()
        
        if preview in ['s', 'si', 'sí', 'y', 'yes']:
            print("\n📋 VISTA PREVIA:")
            print("-" * 40)
            lines = result["plan_text"].split('\n')[:20]
            for line in lines:
                print(line)
            
            if len(result["plan_text"].split('\n')) > 20:
                print(f"... ({len(result['plan_text'].split('\n')) - 20} líneas más)")
        
        print("\n🎉 ¡Plan listo! Revisa la carpeta 'train_plans'")
        print("💪 ¡Buen entrenamiento! 🏃‍♂️")
        
    except KeyboardInterrupt:
        print("\n\n❌ Operación cancelada")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Solución: Instala las dependencias:")
        print("   pip install transformers torch")
        print("\nO usa la versión portable:")
        print("   python trail_planner_parametrized.py")

if __name__ == "__main__":
    main()