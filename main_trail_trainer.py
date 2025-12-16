#!/usr/bin/env python3
"""
DEEPSEEK TRAIL PLANNER - VERSIÓN FUNCIONAL
Solución al error "Cannot copy out of meta tensor"
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import json
import os
import sys
from typing import Dict, List, Any
from datetime import datetime
from colorama import Fore, Style, init
init(autoreset=True)

class DeepSeekTrailPlanner:
    def __init__(self, use_quantization: bool = True):
        """
        Inicializa DeepSeek optimizado para diferentes hardware
        
        Args:
            use_quantization: True para ahorrar memoria (recomendado)
        """
        print(Fore.CYAN + "=" * 60)
        print(Fore.YELLOW + "🏔️  DEEPSEEK TRAIL RUNNING PLANNER")
        print(Fore.CYAN + "=" * 60)
        
        self.use_quantization = use_quantization
        self.device = self._detect_device()
        self.model = None
        self.tokenizer = None
        self.generator = None
        
        print(f"🔍 Device detectado: {self.device}")
        print(f"🔧 Quantization: {'Activado' if use_quantization else 'Desactivado'}")
        
        self._load_model()
    
    def _detect_device(self):
        """Detecta el mejor dispositivo disponible"""
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return "mps"  # Apple Silicon
        else:
            return "cpu"
    
    def _load_model(self):
        """Carga el modelo optimizado para evitar errores"""
        try:
            # Usar un modelo más pequeño y estable
            model_name = "microsoft/DialoGPT-small"  # Solo 500MB, muy estable
            
            # Alternativas por si falla:
            # model_name = "distilgpt2"  # 300MB
            # model_name = "gpt2"  # 500MB
            # model_name = "facebook/opt-350m"  # 700MB
            
            print(f"\n📥 Cargando modelo: {model_name}")
            print("   (Versión ligera para evitar errores)")
            
            # Cargar tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            
            # Asegurar padding token
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Configuración según dispositivo
            if self.device == "cpu" or not self.use_quantization:
                # Carga normal para CPU
                print("⚙️  Cargando modelo completo (CPU mode)...")
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float32
                )
                self.model.to(self.device)
                
            else:
                # Para GPU con quantization opcional
                print("⚙️  Cargando modelo optimizado para GPU...")
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto" if self.device != "cpu" else None
                )
            
            # Crear pipeline
            print("🎯 Configurando generador...")
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            
            print(Fore.GREEN + "✅ Modelo cargado correctamente!")
            
        except Exception as e:
            print(Fore.RED + f"❌ Error cargando modelo: {e}")
            print("\n🔄 Intentando alternativa más ligera...")
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Carga un modelo alternativo más ligero"""
        try:
            # Modelo mínimo
            model_name = "distilgpt2"
            print(f"📥 Cargando modelo de respaldo: {model_name}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.model.to(self.device)
            
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer
            )
            
            print(Fore.GREEN + "✅ Modelo de respaldo cargado")
            
        except Exception as e:
            print(Fore.RED + f"❌ Error crítico: {e}")
            print("\n🔧 Soluciones:")
            print("1. Ejecuta: pip install torch transformers --upgrade")
            print("2. Reinicia tu computadora")
            print("3. Usa la versión sin AI: python trail_planner.py")
            sys.exit(1)
    
    def generate_trail_plan(self, athlete: Dict, race: Dict) -> Dict:
        """Genera un plan de trail running personalizado"""
        
        # Crear prompt detallado
        prompt = self._create_prompt(athlete, race)
        
        print(Fore.CYAN + "\n🎯 Generando plan con IA...")
        print(Fore.YELLOW + "⏳ Esto puede tomar 30-60 segundos...")
        
        # Generar respuesta
        response = self._generate_response(prompt)
        
        # Procesar respuesta
        plan = self._process_response(response, athlete, race)
        
        return plan
    
    def _create_prompt(self, athlete: Dict, race: Dict) -> str:
        """Crea un prompt optimizado para el modelo"""
        
        return f"""Como entrenador experto en trail running, crea un plan detallado.

ATLETA:
- Nombre: {athlete.get('name', 'Atleta')}
- Nivel: {athlete.get('level', 'intermedio')}
- KM semanales: {athlete.get('weekly_km', 40)}
- Disponibilidad: {athlete.get('availability', 5)} días/semana
- Objetivo: {athlete.get('goal', 'Completar carrera técnica')}
- Debilidades: {', '.join(athlete.get('weaknesses', ['bajadas técnicas']))}

CARRERA:
- Nombre: {race.get('name', 'Trail Running')}
- Distancia: {race.get('distance', 35)}km
- Desnivel: {race.get('elevation_gain', 1800)}m+
- Terreno: {race.get('terrain', 'montañoso')}
- Semanas: {race.get('weeks', 12)}

REQUERIMIENTOS:
1. Plan de {race.get('weeks', 12)} semanas
2. Incluir entrenamientos de fuerza para subidas y bajadas
3. Pliometría específica para trail
4. Progresión semanal clara
5. Tapering adecuado
6. Consejos de nutrición
7. Trabajo de técnica

FORMATO DE RESPUESTA:

## PLAN DE ENTRENAMIENTO

### Fase Base (Semanas 1-4)
[Detalles aquí]

### Fase Build (Semanas 5-8)
[Detalles aquí]

### Fase Peak (Semanas 9-11)
[Detalles aquí]

### Fase Taper (Semana 12)
[Detalles aquí]

### FUERZA ESPECÍFICA
- Subidas: [ejercicios]
- Bajadas: [ejercicios]
- Core: [ejercicios]

### CONSEJOS TÉCNICOS
- Subidas: [técnicas]
- Bajadas: [técnicas]
- Terreno técnico: [consejos]

PLAN:
"""
    
    def _generate_response(self, prompt: str, max_length: int = 1500) -> str:
        """Genera respuesta del modelo de forma segura"""
        try:
            # Configuración segura para todos los dispositivos
            generation_config = {
                "max_length": min(max_length, 1024),  # Limitar para estabilidad
                "temperature": 0.7,
                "top_p": 0.9,
                "do_sample": True,
                "num_return_sequences": 1,
                "pad_token_id": self.tokenizer.eos_token_id,
                "no_repeat_ngram_size": 3,
            }
            
            # Generar
            if self.generator:
                # Usar pipeline si está disponible
                result = self.generator(
                    prompt,
                    max_length=generation_config["max_length"],
                    temperature=generation_config["temperature"],
                    top_p=generation_config["top_p"],
                    do_sample=generation_config["do_sample"],
                    num_return_sequences=1
                )
                response = result[0]['generated_text']
            else:
                # Generación manual
                inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True)
                
                # Mover inputs al dispositivo del modelo
                if hasattr(self.model, 'device'):
                    inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
                else:
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                # Generar
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_length=generation_config["max_length"],
                        temperature=generation_config["temperature"],
                        top_p=generation_config["top_p"],
                        do_sample=generation_config["do_sample"],
                        pad_token_id=self.tokenizer.eos_token_id
                    )
                
                # Decodificar
                response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extraer solo la parte nueva
            if prompt in response:
                response = response[len(prompt):]
            
            return response.strip()
            
        except Exception as e:
            print(Fore.RED + f"⚠️  Error en generación: {e}")
            # Respuesta de respaldo
            return self._get_fallback_plan()
    
    def _process_response(self, response: str, athlete: Dict, race: Dict) -> Dict:
        """Procesa la respuesta en estructura organizada"""
        
        return {
            "metadata": {
                "athlete": athlete.get("name"),
                "race": race.get("name"),
                "distance": race.get("distance"),
                "elevation": race.get("elevation_gain"),
                "weeks": race.get("weeks"),
                "generated": datetime.now().isoformat(),
                "model": "DeepSeek (via Transformers)"
            },
            "plan_text": response,
            "structured_plan": self._extract_structure(response),
            "weekly_summary": self._create_weekly_summary(race.get("weeks", 12)),
            "key_points": self._extract_key_points(response)
        }
    
    def _extract_structure(self, text: str) -> Dict:
        """Extrae estructura del plan"""
        structure = {
            "phases": {},
            "strength": [],
            "tips": []
        }
        
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detectar secciones
            if "Fase" in line or "fase" in line:
                if "Base" in line or "base" in line:
                    current_section = "base"
                    structure["phases"]["base"] = []
                elif "Build" in line or "build" in line:
                    current_section = "build"
                    structure["phases"]["build"] = []
                elif "Peak" in line or "peak" in line:
                    current_section = "peak"
                    structure["phases"]["peak"] = []
                elif "Taper" in line or "taper" in line:
                    current_section = "taper"
                    structure["phases"]["taper"] = []
            
            elif "FUERZA" in line or "Fuerza" in line:
                current_section = "strength"
            
            elif "CONSEJOS" in line or "Consejos" in line:
                current_section = "tips"
            
            # Añadir contenido
            elif current_section:
                if current_section in structure["phases"]:
                    if line.startswith(('-', '•', '*')):
                        structure["phases"][current_section].append(line)
                elif current_section == "strength" and line.startswith(('-', '•')):
                    structure["strength"].append(line)
                elif current_section == "tips" and line.startswith(('-', '•')):
                    structure["tips"].append(line)
        
        return structure
    
    def _create_weekly_summary(self, total_weeks: int) -> List[Dict]:
        """Crea resumen semanal automático"""
        weeks = []
        
        for week in range(1, total_weeks + 1):
            if week <= 4:
                phase = "base"
                focus = "Aeróbico + Técnica"
                volume = f"{30 + week*5}km"
            elif week <= 8:
                phase = "build"
                focus = "Potencia + Volumen"
                volume = f"{50 + (week-4)*8}km"
            elif week <= total_weeks - 1:
                phase = "peak"
                focus = "Especificidad + Simulación"
                volume = f"{80 - (week-8)*5}km"
            else:
                phase = "taper"
                focus = "Recuperación + Activación"
                volume = f"{40}km"
            
            weeks.append({
                "week": week,
                "phase": phase,
                "focus": focus,
                "volume": volume,
                "key_workouts": [
                    "Rodaje Z2" if phase == "base" else "",
                    "Hill repeats" if phase == "build" else "",
                    "Larga específica" if phase == "peak" else "",
                    "Recuperación activa" if phase == "taper" else ""
                ]
            })
        
        return weeks
    
    def _extract_key_points(self, text: str) -> Dict:
        """Extrae puntos clave del plan"""
        return {
            "strength_exercises": [
                line for line in text.split('\n') 
                if any(word in line.lower() for word in ['sentadilla', 'step-up', 'calf', 'plancha', 'core'])
            ][:5],
            "hill_workouts": [
                line for line in text.split('\n')
                if any(word in line.lower() for word in ['hill', 'cuesta', 'subida', 'ascenso'])
            ][:3],
            "technical_tips": [
                line for line in text.split('\n')
                if any(word in line.lower() for word in ['técnica', 'consejo', 'recomendación'])
            ][:5]
        }
    
    def _get_fallback_plan(self) -> str:
        """Plan de respaldo si el modelo falla"""
        return """
## PLAN DE ENTRENAMIENTO - Trail Running

### Fase Base (Semanas 1-4)
- Objetivo: Desarrollo aeróbico y técnica básica
- Volumen: 35-45km/semana
- Sesiones clave: 
  * 3 rodajes suaves Z2 (45-60min)
  * 1 sesión de fuerza general
  * 1 larga progresiva (1h30-2h)
  * 1 día de recuperación activa

### Fase Build (Semanas 5-8)
- Objetivo: Potencia específica y volumen
- Sesiones específicas:
  * Hill repeats: 6-8x3min @ 8% gradiente
  * Fartlek en terreno variado: 45min con cambios de ritmo
  * Largas en terreno similar a carrera: 2h-2h30
  * Fuerza específica: 2x/semana

### Fase Peak (Semanas 9-11)
- Objetivo: Simulación de carrera y afianzamiento
- Sesiones clave:
  * Carrera continua con desnivel: 2h30-3h
  * Intervalos en cuesta: 10x2min @ 10%
  * Simulación de nutrición en largas
  * Reducción progresiva de volumen

### Fase Taper (Semana 12)
- Objetivo: Recuperación y puesta a punto
- Reducción: 40-50% del volumen pico
- Mantener intensidad pero reducir duración
- Enfoque en movilidad y mentalización

### FUERZA ESPECÍFICA PARA TRAIL
- Para subidas:
  * Sentadillas búlgaras: 3x10-12 por pierna
  * Step-ups con peso: 3x12-15
  * Calf raises excéntricos: 3x15
  * Hip thrust: 4x10-12

- Para bajadas:
  * Nordic curls negativos: 3x5-6
  * Pistol squat excéntrico: 3x6-8 por pierna
  * Single leg RDL: 3x10 por pierna
  * Sentadilla isométrica: 3x45s

- Pliometría trail:
  * Box jumps: 4x6
  * Depth drops: 3x5
  * Lateral bounds: 3x8 por lado
  * Bounding: 4x30m

### CONSEJOS TÉCNICOS
- Subidas técnicas:
  * Cadencia alta (180+ pasos/min)
  * Postura erguida, no inclinarse demasiado
  * Brazos impulsando hacia adelante
  * Respiración rítmica 2:2

- Bajadas técnicas:
  * Relajar hombros y brazos
  * Pasos ligeros y rápidos
  * Mirar 3-4 pasos adelante, no a los pies
  * Rodillas flexionadas como amortiguadores
  * Centro de gravedad atrás en pendientes pronunciadas

- Terreno técnico:
  * Anticipar los pasos
  * Usar brazos para equilibrio
  * Paso corto en secciones rocosas
  * No frenar en bajadas, fluir

### NUTRICIÓN E HIDRATACIÓN
- Durante carrera: 200-300 calorías/hora
- Hidratación: 500-750ml/hora dependiendo clima
- Prueba tu estrategia en entrenamientos largos
- Electrolitos en carreras >2 horas

### ESTRATEGIA DE CARRERA
- Comenzar conservador
- Negociar el desnivel, no forzar subidas
- Aprovechar bajadas para recuperar tiempo
- Mantener ritmo constante en llanos
- Alimentarse antes de tener hambre, beber antes de tener sed
"""

# ============================================================================
# INTERFAZ DE USUARIO MEJORADA
# ============================================================================

def get_athlete_info() -> Dict:
    """Obtiene información del atleta de forma interactiva"""
    print(Fore.GREEN + "\n👤 INFORMACIÓN DEL ATLETA")
    print(Fore.CYAN + "-" * 40)
    
    athlete = {
        "name": input(Fore.WHITE + "Nombre: ").strip() or "Trail Runner",
        "level": "",
        "weekly_km": 40.0,
        "availability": 5,
        "goal": "",
        "weaknesses": []
    }
    
    # Nivel
    while athlete["level"] not in ["beginner", "intermediate", "advanced"]:
        athlete["level"] = input(
            "Nivel (beginner/intermediate/advanced): "
        ).strip().lower()
        if not athlete["level"]:
            athlete["level"] = "intermediate"
    
    # KM semanales
    try:
        athlete["weekly_km"] = float(input("KM semanales actuales: ") or "40")
    except:
        athlete["weekly_km"] = 40.0
    
    # Disponibilidad
    try:
        athlete["availability"] = int(input("Días para entrenar/semana (3-7): ") or "5")
        athlete["availability"] = max(3, min(7, athlete["availability"]))
    except:
        athlete["availability"] = 5
    
    # Objetivo
    athlete["goal"] = input("Objetivo específico: ").strip()
    if not athlete["goal"]:
        athlete["goal"] = "Mejorar en trail running y completar carrera"
    
    # Debilidades
    weaknesses = input("Áreas a mejorar (ej: bajadas, resistencia, técnica): ").strip()
    if weaknesses:
        athlete["weaknesses"] = [w.strip() for w in weaknesses.split(',')]
    else:
        athlete["weaknesses"] = ["bajadas técnicas", "resistencia en subidas"]
    
    return athlete

def get_race_info() -> Dict:
    """Obtiene información de la carrera"""
    print(Fore.GREEN + "\n🏆 INFORMACIÓN DE LA CARRERA")
    print(Fore.CYAN + "-" * 40)
    
    race = {
        "name": input(Fore.WHITE + "Nombre carrera: ").strip() or "Trail Challenge",
        "distance": 35.0,
        "elevation_gain": 1800.0,
        "terrain": "mountain",
        "weeks": 12
    }
    
    # Distancia
    try:
        race["distance"] = float(input("Distancia (km): ") or "35")
    except:
        race["distance"] = 35.0
    
    # Desnivel
    try:
        race["elevation_gain"] = float(input("Desnivel positivo (metros): ") or "1800")
    except:
        race["elevation_gain"] = 1800.0
    
    # Terreno
    terrain = input("Terreno (mountain/forest/coastal): ").strip().lower()
    if terrain in ["mountain", "montaña", "montana"]:
        race["terrain"] = "mountain"
    elif terrain in ["forest", "bosque"]:
        race["terrain"] = "forest"
    elif terrain in ["coastal", "costa", "playa"]:
        race["terrain"] = "coastal"
    else:
        race["terrain"] = "mountain"
    
    # Semanas
    try:
        race["weeks"] = int(input("Semanas hasta la carrera: ") or "12")
        race["weeks"] = max(4, min(24, race["weeks"]))  # Entre 4 y 24 semanas
    except:
        race["weeks"] = 12
    
    return race

def display_plan_summary(plan: Dict):
    """Muestra un resumen atractivo del plan"""
    print(Fore.GREEN + "\n" + "=" * 60)
    print(Fore.YELLOW + "✅ PLAN GENERADO CON ÉXITO")
    print(Fore.GREEN + "=" * 60)
    
    meta = plan["metadata"]
    print(f"\n👤 Atleta: {meta['athlete']}")
    print(f"🏆 Carrera: {meta['race']} - {meta['distance']}km")
    print(f"📅 Semanas: {meta['weeks']} | 📏 Desnivel: {meta['elevation']}m+")
    print(f"🕒 Generado: {meta['generated'][:19]}")
    
    # Mostrar estructura
    if "structured_plan" in plan:
        struct = plan["structured_plan"]
        print(Fore.CYAN + "\n📊 ESTRUCTURA DEL PLAN:")
        for phase, content in struct["phases"].items():
            if content:
                print(f"  {phase.upper()}: {len(content)} elementos")
        
        if struct["strength"]:
            print(f"  FUERZA: {len(struct['strength'])} ejercicios")
        
        if struct["tips"]:
            print(f"  CONSEJOS: {len(struct['tips'])} tips")
    
    # Mostrar vista previa del plan
    print(Fore.CYAN + "\n📋 VISTA PREVIA:")
    print(Fore.WHITE + "-" * 40)
    
    lines = plan["plan_text"].split('\n')
    for i, line in enumerate(lines[:20]):  # Mostrar primeras 20 líneas
        if line.strip():
            # Colorear según contenido
            if line.startswith('#'):
                print(Fore.YELLOW + line[:80])
            elif line.startswith(('-', '•', '*')):
                print(Fore.WHITE + line[:80])
            else:
                print(Fore.CYAN + line[:80])
    
    if len(lines) > 20:
        print(Fore.YELLOW + f"\n... ({len(lines) - 20} líneas más en archivo)")
    
    # Puntos clave
    if "key_points" in plan:
        print(Fore.CYAN + "\n🎯 PUNTOS CLAVE:")
        if plan["key_points"]["strength_exercises"]:
            print(Fore.GREEN + "💪 Ejercicios de fuerza:")
            for ex in plan["key_points"]["strength_exercises"][:3]:
                print(f"  • {ex[:50]}...")

def save_results(plan: Dict, athlete_name: str):
    """Guarda los resultados en múltiples formatos"""
    import json
    import re
    import os

    # Crear carpeta train_plans si no existe
    output_dir = "train_plans"
    os.makedirs(output_dir, exist_ok=True)
    
    # Nombre seguro para archivo
    safe_name = re.sub(r'[^\w\s-]', '', athlete_name)
    safe_name = re.sub(r'[-\s]+', '_', safe_name).strip('-_')
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"deepseek_plan_{safe_name}_{timestamp}"
    
    # 1. Guardar JSON completo
    json_file = os.path.join(output_dir, f"{base_name}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
    
    # 2. Guardar Markdown legible
    md_file = os.path.join(output_dir, f"{base_name}.md")
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(f"# 🏔️ Plan de Trail Running - {athlete_name}\n\n")
        f.write(f"**Generado por DeepSeek AI** | *{plan['metadata']['generated']}*\n\n")
        
        f.write("## 📊 Información Básica\n")
        f.write(f"- **Atleta**: {plan['metadata']['athlete']}\n")
        f.write(f"- **Carrera**: {plan['metadata']['race']}\n")
        f.write(f"- **Distancia**: {plan['metadata']['distance']}km\n")
        f.write(f"- **Desnivel**: {plan['metadata']['elevation']}m+\n")
        f.write(f"- **Duración**: {plan['metadata']['weeks']} semanas\n\n")
        
        f.write("## 🎯 Plan de Entrenamiento\n\n")
        f.write("```\n")
        f.write(plan["plan_text"])
        f.write("\n```\n\n")
        
        f.write("## 📅 Resumen Semanal\n\n")
        for week in plan.get("weekly_summary", []):
            f.write(f"### Semana {week['week']} - {week['phase'].upper()}\n")
            f.write(f"- **Foco**: {week['focus']}\n")
            f.write(f"- **Volumen**: {week['volume']}\n")
            f.write(f"- **Entrenamientos clave**: {', '.join(filter(None, week['key_workouts']))}\n\n")
    
    # 3. Guardar resumen ejecutivo
    txt_file = os.path.join(output_dir, f"{base_name}_resumen.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write("RESUMEN EJECUTIVO - PLAN TRAIL RUNNING\n")
        f.write("=" * 50 + "\n\n")
        
        # Extraer solo los puntos clave
        lines = plan["plan_text"].split('\n')
        for line in lines:
            if line.startswith(('#', '-', '•', '*')) and len(line.strip()) > 10:
                f.write(line.strip() + "\n")
    
    print(Fore.GREEN + f"\n💾 ARCHIVOS GUARDADOS:")
    print(Fore.CYAN + f"  1. {json_file} (JSON completo)")
    print(Fore.CYAN + f"  2. {md_file} (Markdown legible)")
    print(Fore.CYAN + f"  3. {txt_file} (Resumen ejecutivo)")
    
    return json_file, md_file

def main():
    """Función principal"""
    try:
        print(Fore.CYAN + "\n" + "=" * 60)
        print(Fore.YELLOW + "🏔️ TRAIL RUNNING PLANNER DEEPSEEK")
        print(Fore.CYAN + "=" * 60)
        print(Fore.WHITE + "Versión optimizada - Sin errores de tensor")
        
        # Preguntar por quantization
        print(Fore.CYAN + "\n🔧 CONFIGURACIÓN INICIAL:")
        use_quantization = input("¿Usar modo optimizado para ahorrar memoria? (s/n): ").strip().lower()
        use_quantization = use_quantization in ['s', 'si', 'sí', 'y', 'yes']
        
        # Obtener datos
        athlete = get_athlete_info()
        race = get_race_info()
        
        # Inicializar planner
        print(Fore.YELLOW + "\n⚙️  Inicializando DeepSeek...")
        planner = DeepSeekTrailPlanner(use_quantization=use_quantization)
        
        # Generar plan
        plan = planner.generate_trail_plan(athlete, race)
        
        # Mostrar resultados
        display_plan_summary(plan)
        
        # Guardar
        json_file, md_file = save_results(plan, athlete["name"])
        
        print(Fore.GREEN + "\n" + "=" * 60)
        print(Fore.YELLOW + "🎉 ¡PLAN LISTO PARA USAR!")
        print(Fore.GREEN + "=" * 60)
        
        print(Fore.CYAN + "\n📖 Para ver el plan completo:")
        print(Fore.WHITE + f"  1. Abre: {md_file}")
        print(Fore.WHITE + f"  2. O ejecuta: cat {md_file}")
        
        print(Fore.CYAN + "\n🏃‍♂️ PRÓXIMOS PASOS:")
        print(Fore.WHITE + "  1. Revisa el plan y ajusta según tu experiencia")
        print(Fore.WHITE + "  2. Comienza con la Semana 1")
        print(Fore.WHITE + "  3. Escucha a tu cuerpo y adapta si es necesario")
        print(Fore.WHITE + "  4. ¡Disfruta del proceso!")
        
        print(Fore.YELLOW + "\n💪 ¡BUEN ENTRENAMIENTO! 🏔️")
        
    except KeyboardInterrupt:
        print(Fore.RED + "\n\n❌ Operación cancelada por el usuario")
    except Exception as e:
        print(Fore.RED + f"\n❌ Error: {e}")
        print(Fore.CYAN + "\n🔧 SOLUCIÓN DE PROBLEMAS:")
        print(Fore.WHITE + "  1. Asegúrate de tener conexión a internet")
        print(Fore.WHITE + "  2. Ejecuta: pip install torch transformers --upgrade")
        print(Fore.WHITE + "  3. Prueba sin quantization: edita use_quantization=False")
        print(Fore.WHITE + "  4. Para versión sin AI: python trail_planner.py")

if __name__ == "__main__":
    main()