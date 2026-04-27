from datetime import datetime
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Rehab Quest: Casos biofísicos",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# ESTILO
# ============================================================

st.markdown(
    """
    <style>
    .block-container {padding-top:1.2rem;padding-bottom:3rem;}
    [data-testid="stSidebar"] {background:linear-gradient(180deg,#0f172a,#1e3a8a);}
    [data-testid="stSidebar"] * {color:white;}
    .hero{
      background:radial-gradient(circle at top left,rgba(14,165,233,.28),transparent 35%),
                 linear-gradient(135deg,#f8fafc,#eef6ff 58%,#fff);
      border:1px solid #dbeafe;border-radius:32px;padding:30px;
      box-shadow:0 18px 45px rgba(15,23,42,.10);margin-bottom:18px;
    }
    .hero h1{font-size:clamp(2.1rem,5vw,4.5rem);line-height:.92;letter-spacing:-.06em;margin:0 0 14px;color:#0f172a;}
    .hero p{font-size:1.05rem;color:#334155;line-height:1.62;max-width:1180px;}
    .pill{display:inline-block;padding:8px 12px;border-radius:999px;background:#e0f2fe;color:#075985;border:1px solid #bae6fd;margin:0 6px 8px 0;font-weight:900;font-size:.84rem;}
    .card{background:white;border:1px solid #e2e8f0;border-radius:26px;padding:22px;box-shadow:0 13px 32px rgba(15,23,42,.07);margin-bottom:14px;}
    .title{font-size:2rem;font-weight:950;letter-spacing:-.045em;line-height:1;color:#0f172a;margin-bottom:10px;}
    .tiny{color:#64748b;font-size:.76rem;text-transform:uppercase;letter-spacing:.12em;font-weight:950;}
    .score-card{background:linear-gradient(135deg,#0f172a,#1d4ed8);color:white;border-radius:26px;padding:24px;box-shadow:0 16px 38px rgba(29,78,216,.25);margin-bottom:14px;}
    .score-number{font-size:4.4rem;line-height:.9;font-weight:1000;letter-spacing:-.07em;}
    .metric{border:1px solid #e2e8f0;background:#f8fafc;border-radius:18px;padding:14px 16px;margin-bottom:10px;}
    .metric strong{color:#0f172a;font-size:1.22rem;}
    .good{background:#ecfdf5;color:#14532d;border:1px solid #bbf7d0;border-radius:18px;padding:16px;}
    .warn{background:#fffbeb;color:#78350f;border:1px solid #fde68a;border-radius:18px;padding:16px;}
    .bad{background:#fef2f2;color:#7f1d1d;border:1px solid #fecaca;border-radius:18px;padding:16px;}
    .svgbox{background:linear-gradient(180deg,#f8fafc,#eef6ff);border:1px solid #dbeafe;border-radius:28px;padding:14px;min-height:430px;display:flex;align-items:center;justify-content:center;}
    .component-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:10px;margin-top:8px;}
    .component{border:1px solid #dbeafe;background:#f8fbff;border-radius:16px;padding:12px;}
    .component strong{display:block;color:#1d4ed8;margin-bottom:4px;}
    .case-text{font-size:1.02rem;line-height:1.65;color:#334155;}
    .learn-box{
        background:linear-gradient(135deg,#eff6ff,#ffffff);
        border:1px solid #bfdbfe;
        border-radius:22px;
        padding:18px;
        margin-bottom:14px;
    }
    .learn-box h3{margin-top:0;color:#0f172a;}
    .learning-list{margin:0;padding-left:1.1rem;color:#334155;line-height:1.55;}
    .score-row{
        margin-top:12px;
        padding-top:8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# UTILIDADES
# ============================================================

def clamp(x, low=0, high=100):
    return max(low, min(high, x))


def score_0_5(value):
    return round(clamp(value) / 20, 1)


def score_label(score):
    if score >= 4.5:
        return "Lectura biofísica excelente"
    if score >= 3.5:
        return "Buena estabilización del caso"
    if score >= 2.5:
        return "Comprensión parcial"
    if score >= 1.5:
        return "Hipótesis inestable"
    return "Lectura insuficiente del caso"


def box_class(score):
    if score >= 3.5:
        return "good"
    if score >= 2.0:
        return "warn"
    return "bad"


def metric_bar(name, value, color="#2563eb"):
    value = clamp(value)
    return f"""
    <div class="metric">
        <div class="tiny">{name}</div>
        <strong>{value:.1f}%</strong>
        <svg viewBox="0 0 420 22" width="100%" height="22">
            <rect x="0" y="4" width="420" height="14" rx="7" fill="#e2e8f0"/>
            <rect x="0" y="4" width="{4.2*value:.1f}" height="14" rx="7" fill="{color}"/>
        </svg>
    </div>
    """


def variable_influence_text(case_name):
    """Texto breve que muestra al estudiante qué aprende con las variables."""
    if case_name.startswith("Caso 1"):
        return [
            "Cómo carga y brazo de palanca aumentan torque y resistencia mecánica.",
            "Cómo la presión intraabdominal estabiliza el tronco, pero también incrementa demanda interna.",
            "Cómo base de soporte, rigidez y control postural regulan equilibrio y riesgo de sobrecarga.",
        ]
    if case_name.startswith("Caso 2"):
        return [
            "Cómo el sprint exige energía, flujo de aire, perfusión y retrocontrol cardiorrespiratorio.",
            "Cómo los metabolitos, la temperatura y la reserva energética explican fatiga y pérdida de eficiencia.",
            "Cómo fuerza/potencia y aporte de oxígeno compiten contra la demanda máxima.",
        ]
    if case_name.startswith("Caso 3"):
        return [
            "Cómo la baja glucosa altera energía, atención, excitabilidad neuromuscular y estabilidad.",
            "Cómo la respuesta adrenérgica intenta compensar, pero también produce temblor y sudoración.",
            "Cómo el retrocontrol hormonal sostiene la función cuando el combustible cae.",
        ]
    if case_name.startswith("Caso 4"):
        return [
            "Cómo aceleración cefálica y flujo de endolinfa alteran la señal vestibular.",
            "Cómo el conflicto visual-vestibular y el retardo correctivo explican mareo e inestabilidad.",
            "Cómo base de soporte, control ocular y control postural compensan la pérdida de orientación.",
        ]
    if case_name.startswith("Caso 5"):
        return [
            "Cómo frecuencia respiratoria, profundidad y CO₂ explican síntomas pese a saturación normal.",
            "Cómo tensión torácica y ruido interoceptivo aumentan la sensación de falta de aire.",
            "Cómo el retrocontrol respiratorio puede estabilizar o amplificar el bucle ansioso.",
        ]
    return []


# ============================================================
# CASOS
# ============================================================

CASES = {
    "Caso 1. Levantamiento de una carga pesada": {
        "emoji": "🏋️",
        "system": "Musculoesquelético + cardiopulmonar",
        "text": (
            "Un hombre de 32 años, sin antecedente de enfermedad, levanta desde el suelo una caja de 25 kg. "
            "Para hacerlo, flexiona tronco, ajusta la base de soporte, toma aire antes del esfuerzo, activa la musculatura "
            "del tronco y miembros inferiores y luego eleva la carga hasta la cintura. Durante la maniobra refiere sensación "
            "de esfuerzo intenso, aumento de la presión abdominal y necesidad de estabilizar el cuerpo para no perder el equilibrio."
        ),
        "variables": {
            "Carga externa": (0, 100, 70, "Peso relativo de la tarea."),
            "Fuerza muscular requerida": (0, 100, 76, "Tensión necesaria para elevar y controlar la carga."),
            "Brazo de palanca del tronco": (0, 100, 68, "A mayor distancia de la carga, mayor torque."),
            "Presión intraabdominal": (0, 100, 72, "Ayuda a estabilizar el tronco durante el esfuerzo."),
            "Base de soporte": (0, 100, 58, "Aumenta estabilidad si está bien organizada."),
            "Rigidez/estabilidad del tronco": (0, 100, 66, "Control segmentario para transferir fuerza."),
            "Demanda ventilatoria": (0, 100, 48, "Aumenta por esfuerzo y maniobra respiratoria."),
            "Control postural": (0, 100, 65, "Corrección del equilibrio durante la elevación."),
        },
        "target": {
            "Gradiente": 45,
            "Flujo": 50,
            "Presión": 78,
            "Resistencia": 72,
            "Energía": 82,
            "Temperatura": 42,
            "Membrana": 35,
            "Retroalimentación": 75,
        },
        "function": "Generar fuerza suficiente para elevar la carga, estabilizar la columna y conservar equilibrio sin sobrecargar tejidos.",
        "expected": (
            "El fenómeno dominante es mecánico: carga, torque, resistencia y presión intraabdominal. "
            "La retroalimentación postural sostiene la estabilidad; la energía aumenta por la demanda muscular."
        ),
    },
    "Caso 2. Sprint con disnea en un jugador universitario": {
        "emoji": "🏃",
        "system": "Cardiopulmonar + musculoesquelético",
        "text": (
            "Un estudiante de 21 años realiza un sprint máximo de 60 metros. En los primeros segundos logra alta aceleración, "
            "pero al final presenta respiración agitada, taquicardia, sensación de quemazón muscular y dificultad para sostener el ritmo. "
            "Refiere que, aunque intenta seguir, siente que el cuerpo ya no responde con la misma eficiencia."
        ),
        "variables": {
            "Carga metabólica": (0, 100, 88, "Demanda energética del sprint máximo."),
            "Fuerza/potencia muscular": (0, 100, 82, "Producción de fuerza rápida."),
            "Flujo de aire": (0, 100, 76, "Ventilación necesaria para sostener intercambio."),
            "Radio vascular funcional": (0, 100, 72, "Perfusión muscular durante ejercicio intenso."),
            "Acumulación de metabolitos": (0, 100, 78, "Relacionada con quemazón y fatiga."),
            "Reserva energética": (0, 100, 42, "Capacidad para sostener el ritmo."),
            "Temperatura muscular": (20, 42, 38, "Aumenta con contracciones rápidas."),
            "Retrocontrol cardiorrespiratorio": (0, 100, 78, "Ajuste de ventilación y frecuencia cardíaca."),
        },
        "target": {
            "Gradiente": 68,
            "Flujo": 84,
            "Presión": 62,
            "Resistencia": 60,
            "Energía": 90,
            "Temperatura": 72,
            "Membrana": 48,
            "Retroalimentación": 82,
        },
        "function": "Sostener aporte de oxígeno, perfusión y potencia muscular frente a una demanda energética máxima.",
        "expected": (
            "Predominan energía, flujo y retroalimentación. La ventilación y perfusión aumentan, pero la fatiga aparece cuando "
            "la demanda supera la reserva y se acumulan metabolitos."
        ),
    },
    "Caso 3. Hipoglucemia durante práctica clínica": {
        "emoji": "🍬",
        "system": "Endocrino-metabólico + neuromuscular",
        "text": (
            "Una estudiante de 20 años llega a práctica hospitalaria sin haber desayunado. Después de varias horas presenta temblor, "
            "sudoración, debilidad, dificultad para concentrarse, palidez y sensación de inestabilidad. Refiere hambre intensa y nota "
            "que le cuesta responder con rapidez a tareas motoras sencillas."
        ),
        "variables": {
            "Disponibilidad de glucosa": (0, 100, 28, "Combustible inmediato disponible."),
            "Demanda cerebral": (0, 100, 72, "Necesidad energética para concentración."),
            "Demanda muscular": (0, 100, 58, "Necesidad para tareas motoras."),
            "Respuesta adrenérgica": (0, 100, 76, "Temblor, sudoración, palidez y alerta."),
            "Flujo sanguíneo compensatorio": (0, 100, 55, "Distribución de recursos."),
            "Excitabilidad neuromuscular": (0, 100, 48, "Respuesta motora ante baja energía."),
            "Retrocontrol hormonal": (0, 100, 80, "Corrección mediante glucagón/catecolaminas."),
            "Estabilidad postural": (0, 100, 38, "Se reduce por déficit energético y temblor."),
        },
        "target": {
            "Gradiente": 58,
            "Flujo": 55,
            "Presión": 42,
            "Resistencia": 52,
            "Energía": 92,
            "Temperatura": 38,
            "Membrana": 50,
            "Retroalimentación": 86,
        },
        "function": "Mantener energía cerebral y neuromuscular suficiente para atención, respuesta motora y estabilidad.",
        "expected": (
            "El problema central es energético-metabólico. La baja disponibilidad de glucosa compromete concentración y control motor; "
            "el sistema endocrino intenta compensar mediante retroalimentación hormonal y respuesta adrenérgica."
        ),
    },
    "Caso 4. Vértigo al girar rápidamente la cabeza": {
        "emoji": "🌀",
        "system": "Vestibulococlear + neuromuscular",
        "text": (
            "Una mujer de 27 años gira rápidamente sobre sí misma en una actividad recreativa. Al detenerse, percibe que el entorno "
            "sigue moviéndose, pierde estabilidad por unos segundos y presenta dificultad para enfocar visualmente un punto fijo. "
            "Refiere sensación de mareo y necesidad de ampliar la base de soporte para no caer."
        ),
        "variables": {
            "Aceleración cefálica": (0, 100, 82, "Movimiento inicial que desplaza endolinfa."),
            "Flujo de endolinfa": (0, 100, 78, "Puede continuar por inercia al detenerse."),
            "Sensibilidad vestibular": (0, 100, 70, "Respuesta de células ciliadas."),
            "Conflicto visual-vestibular": (0, 100, 82, "El entorno parece moverse aunque el cuerpo se detuvo."),
            "Retardo correctivo": (0, 100, 62, "Demora para estabilizar mirada y postura."),
            "Base de soporte": (0, 100, 64, "Estrategia para evitar caída."),
            "Control ocular": (0, 100, 42, "Dificultad para fijar la mirada."),
            "Control postural": (0, 100, 46, "Estabilidad reducida durante el mareo."),
        },
        "target": {
            "Gradiente": 62,
            "Flujo": 88,
            "Presión": 55,
            "Resistencia": 60,
            "Energía": 42,
            "Temperatura": 30,
            "Membrana": 72,
            "Retroalimentación": 90,
        },
        "function": "Restaurar orientación espacial, estabilizar mirada y ajustar postura tras conflicto vestibular.",
        "expected": (
            "El fenómeno clave es vestibular: flujo de endolinfa, transducción mecanoeléctrica y retroalimentación sensoriomotora. "
            "El conflicto visual-vestibular explica mareo e inestabilidad."
        ),
    },
    "Caso 5. Compensación respiratoria en ansiedad aguda": {
        "emoji": "😮‍💨",
        "system": "Cardiopulmonar + neurovegetativo",
        "text": (
            "Una estudiante de 23 años, antes de una exposición oral, inicia respiración rápida y superficial, sensación de opresión torácica, "
            "hormigueo distal, mareo y percepción de falta de aire, aunque la saturación periférica es normal. Aumenta su frecuencia cardíaca "
            "y refiere que “entre más intenta controlar la respiración, peor se siente”."
        ),
        "variables": {
            "Frecuencia respiratoria": (0, 100, 86, "Respiración rápida."),
            "Profundidad respiratoria": (0, 100, 32, "Respiración superficial."),
            "Paso de aire": (0, 100, 70, "No necesariamente está obstruido."),
            "CO₂ disponible": (0, 100, 34, "Puede bajar con hiperventilación."),
            "Activación simpática": (0, 100, 82, "Aumento de FC y alerta corporal."),
            "Tensión torácica": (0, 100, 72, "Sensación de opresión y resistencia percibida."),
            "Ruido interoceptivo": (0, 100, 84, "Atención excesiva a sensaciones corporales."),
            "Retrocontrol respiratorio": (0, 100, 48, "Control voluntario ineficiente o inestable."),
        },
        "target": {
            "Gradiente": 72,
            "Flujo": 78,
            "Presión": 65,
            "Resistencia": 70,
            "Energía": 58,
            "Temperatura": 34,
            "Membrana": 44,
            "Retroalimentación": 92,
        },
        "function": "Recuperar ritmo ventilatorio estable, reducir oscilación del control respiratorio y mejorar percepción corporal.",
        "expected": (
            "No parece un problema primario de oxigenación: la saturación es normal. El eje central es el control respiratorio e interoceptivo. "
            "La respiración rápida y superficial altera CO₂, aumenta síntomas y amplifica la retroalimentación ansiosa."
        ),
    },
}


COMPONENTS = [
    "Gradiente", "Flujo", "Presión", "Resistencia",
    "Energía", "Temperatura", "Membrana", "Retroalimentación"
]


# ============================================================
# MODELO DE LECTURA DEL ESTUDIANTE
# Versión 2: cada variable entra al menos en un componente y en la función.
# ============================================================

def component_model(case_name, v):
    c = {k: 0 for k in COMPONENTS}

    if case_name.startswith("Caso 1"):
        c["Gradiente"] = 0.18*v["Demanda ventilatoria"] + 0.12*v["Fuerza muscular requerida"] + 0.10*v["Presión intraabdominal"] + 0.08*v["Carga externa"] + 18
        c["Flujo"] = 0.22*v["Demanda ventilatoria"] + 0.14*v["Control postural"] + 0.10*v["Base de soporte"] + 0.08*v["Presión intraabdominal"] + 18
        c["Presión"] = 0.52*v["Presión intraabdominal"] + 0.16*v["Carga externa"] + 0.12*v["Rigidez/estabilidad del tronco"] + 14
        c["Resistencia"] = 0.32*v["Carga externa"] + 0.25*v["Brazo de palanca del tronco"] + 0.20*v["Rigidez/estabilidad del tronco"] + 0.08*(100-v["Base de soporte"])
        c["Energía"] = 0.34*v["Carga externa"] + 0.30*v["Fuerza muscular requerida"] + 0.16*v["Brazo de palanca del tronco"] + 0.08*v["Demanda ventilatoria"] + 8
        c["Temperatura"] = 0.14*v["Fuerza muscular requerida"] + 0.12*v["Carga externa"] + 0.08*v["Rigidez/estabilidad del tronco"] + 18
        c["Membrana"] = 0.12*v["Fuerza muscular requerida"] + 0.08*v["Demanda ventilatoria"] + 0.08*v["Presión intraabdominal"] + 16
        c["Retroalimentación"] = 0.34*v["Control postural"] + 0.23*v["Base de soporte"] + 0.16*v["Rigidez/estabilidad del tronco"] + 0.10*v["Brazo de palanca del tronco"] + 8

    elif case_name.startswith("Caso 2"):
        c["Gradiente"] = 0.24*v["Flujo de aire"] + 0.20*v["Carga metabólica"] + 0.12*v["Radio vascular funcional"] + 0.08*v["Acumulación de metabolitos"] + 10
        c["Flujo"] = 0.30*v["Flujo de aire"] + 0.28*v["Radio vascular funcional"] + 0.16*v["Retrocontrol cardiorrespiratorio"] + 0.08*v["Carga metabólica"] + 8
        c["Presión"] = 0.18*v["Flujo de aire"] + 0.14*v["Fuerza/potencia muscular"] + 0.08*v["Radio vascular funcional"] + 24
        c["Resistencia"] = 0.23*v["Acumulación de metabolitos"] + 0.18*(100-v["Reserva energética"]) + 0.16*v["Carga metabólica"] + 0.08*v["Temperatura muscular"]
        c["Energía"] = 0.42*v["Carga metabólica"] + 0.22*v["Fuerza/potencia muscular"] + 0.25*(100-v["Reserva energética"]) + 0.12*v["Acumulación de metabolitos"] + 5
        c["Temperatura"] = 0.38*v["Temperatura muscular"] + 0.20*v["Carga metabólica"] + 0.10*v["Fuerza/potencia muscular"]
        c["Membrana"] = 0.14*v["Acumulación de metabolitos"] + 0.12*v["Carga metabólica"] + 0.08*v["Temperatura muscular"] + 18
        c["Retroalimentación"] = 0.38*v["Retrocontrol cardiorrespiratorio"] + 0.15*v["Flujo de aire"] + 0.14*v["Carga metabólica"] + 0.08*v["Acumulación de metabolitos"] + 16

    elif case_name.startswith("Caso 3"):
        c["Gradiente"] = 0.28*(100-v["Disponibilidad de glucosa"]) + 0.16*v["Demanda cerebral"] + 0.08*v["Flujo sanguíneo compensatorio"] + 10
        c["Flujo"] = 0.32*v["Flujo sanguíneo compensatorio"] + 0.12*v["Respuesta adrenérgica"] + 0.08*v["Retrocontrol hormonal"] + 20
        c["Presión"] = 0.16*v["Respuesta adrenérgica"] + 0.14*v["Flujo sanguíneo compensatorio"] + 0.08*v["Demanda cerebral"] + 18
        c["Resistencia"] = 0.20*v["Respuesta adrenérgica"] + 0.18*(100-v["Excitabilidad neuromuscular"]) + 0.10*(100-v["Estabilidad postural"]) + 18
        c["Energía"] = 0.46*(100-v["Disponibilidad de glucosa"]) + 0.23*v["Demanda cerebral"] + 0.18*v["Demanda muscular"] + 0.08*(100-v["Excitabilidad neuromuscular"]) + 5
        c["Temperatura"] = 0.14*v["Respuesta adrenérgica"] + 0.10*v["Demanda muscular"] + 0.08*v["Flujo sanguíneo compensatorio"] + 18
        c["Membrana"] = 0.16*(100-v["Disponibilidad de glucosa"]) + 0.13*v["Excitabilidad neuromuscular"] + 0.08*v["Demanda muscular"] + 18
        c["Retroalimentación"] = 0.42*v["Retrocontrol hormonal"] + 0.25*v["Respuesta adrenérgica"] + 0.12*(100-v["Disponibilidad de glucosa"]) + 0.08*v["Demanda cerebral"] + 8

    elif case_name.startswith("Caso 4"):
        c["Gradiente"] = 0.20*v["Aceleración cefálica"] + 0.16*v["Sensibilidad vestibular"] + 0.10*v["Flujo de endolinfa"] + 20
        c["Flujo"] = 0.48*v["Flujo de endolinfa"] + 0.18*v["Aceleración cefálica"] + 0.08*v["Conflicto visual-vestibular"] + 8
        c["Presión"] = 0.24*v["Aceleración cefálica"] + 0.18*v["Flujo de endolinfa"] + 0.08*v["Sensibilidad vestibular"] + 15
        c["Resistencia"] = 0.18*v["Flujo de endolinfa"] + 0.18*v["Retardo correctivo"] + 0.12*v["Conflicto visual-vestibular"] + 20
        c["Energía"] = 0.12*v["Control postural"] + 0.10*v["Base de soporte"] + 0.08*v["Control ocular"] + 24
        c["Temperatura"] = 0.08*v["Flujo de endolinfa"] + 0.06*v["Aceleración cefálica"] + 20
        c["Membrana"] = 0.36*v["Sensibilidad vestibular"] + 0.16*v["Flujo de endolinfa"] + 0.08*v["Aceleración cefálica"] + 18
        c["Retroalimentación"] = 0.30*v["Conflicto visual-vestibular"] + 0.25*v["Retardo correctivo"] + 0.18*(100-v["Control ocular"]) + 0.14*(100-v["Control postural"]) + 0.08*v["Base de soporte"] + 8

    elif case_name.startswith("Caso 5"):
        c["Gradiente"] = 0.32*(100-v["CO₂ disponible"]) + 0.16*v["Frecuencia respiratoria"] + 0.08*v["Profundidad respiratoria"] + 16
        c["Flujo"] = 0.34*v["Frecuencia respiratoria"] + 0.18*v["Paso de aire"] + 0.16*v["Profundidad respiratoria"] + 0.08*v["Tensión torácica"] + 8
        c["Presión"] = 0.26*v["Tensión torácica"] + 0.16*v["Frecuencia respiratoria"] + 0.10*v["Profundidad respiratoria"] + 20
        c["Resistencia"] = 0.27*v["Tensión torácica"] + 0.25*v["Ruido interoceptivo"] + 0.12*(100-v["Profundidad respiratoria"]) + 0.08*(100-v["Paso de aire"])
        c["Energía"] = 0.22*v["Activación simpática"] + 0.12*v["Frecuencia respiratoria"] + 0.08*v["Tensión torácica"] + 22
        c["Temperatura"] = 0.10*v["Activación simpática"] + 0.08*v["Frecuencia respiratoria"] + 0.06*v["Tensión torácica"] + 18
        c["Membrana"] = 0.12*(100-v["CO₂ disponible"]) + 0.11*v["Activación simpática"] + 0.08*v["Paso de aire"] + 18
        c["Retroalimentación"] = 0.38*v["Ruido interoceptivo"] + 0.24*v["Activación simpática"] + 0.25*(100-v["Retrocontrol respiratorio"]) + 0.18*v["Frecuencia respiratoria"] + 0.08*(100-v["CO₂ disponible"])

    return {k: clamp(vv) for k, vv in c.items()}


def function_metrics(case_name, v, components):
    """Versión 2: cada variable tiene entrada directa en la función del sistema o submétricas."""
    if case_name.startswith("Caso 1"):
        stability = clamp(
            0.28*v["Base de soporte"] + 0.30*v["Control postural"] + 0.24*v["Rigidez/estabilidad del tronco"]
            + 0.10*v["Presión intraabdominal"] - 0.08*v["Brazo de palanca del tronco"] + 10
        )
        mechanical_load = clamp(
            0.34*v["Carga externa"] + 0.27*v["Brazo de palanca del tronco"] + 0.16*v["Fuerza muscular requerida"]
            + 0.08*v["Presión intraabdominal"] + 8
        )
        respiratory_support = clamp(0.35*v["Demanda ventilatoria"] + 0.25*v["Presión intraabdominal"] + 0.10*v["Base de soporte"] + 20)
        risk = clamp(0.34*mechanical_load + 0.20*(100-stability) + 0.14*v["Presión intraabdominal"] + 0.10*v["Carga externa"])
        function = clamp(0.38*stability + 0.28*v["Fuerza muscular requerida"] + 0.12*respiratory_support - 0.28*risk + 38)
        return {"Estabilidad": stability, "Carga mecánica": mechanical_load, "Soporte respiratorio": respiratory_support, "Riesgo de sobrecarga": risk, "Función del sistema": function}

    if case_name.startswith("Caso 2"):
        supply = clamp(0.27*v["Flujo de aire"] + 0.28*v["Radio vascular funcional"] + 0.22*v["Retrocontrol cardiorrespiratorio"] + 0.08*v["Temperatura muscular"] + 12)
        fatigue = clamp(0.30*v["Acumulación de metabolitos"] + 0.28*(100-v["Reserva energética"]) + 0.21*v["Carga metabólica"] + 0.08*v["Temperatura muscular"])
        power = clamp(0.42*v["Fuerza/potencia muscular"] + 0.15*v["Reserva energética"] + 0.10*v["Radio vascular funcional"] + 15)
        performance = clamp(0.30*power + 0.30*supply - 0.32*fatigue + 0.10*v["Flujo de aire"] + 35)
        return {"Aporte cardiorrespiratorio": supply, "Fatiga": fatigue, "Potencia útil": power, "Función del sistema": performance}

    if case_name.startswith("Caso 3"):
        energy = clamp(0.52*v["Disponibilidad de glucosa"] + 0.16*v["Flujo sanguíneo compensatorio"] + 0.08*v["Retrocontrol hormonal"] + 8)
        compensation = clamp(0.30*v["Retrocontrol hormonal"] + 0.26*v["Respuesta adrenérgica"] + 0.12*v["Flujo sanguíneo compensatorio"] + 12)
        motor = clamp(0.30*energy + 0.25*v["Excitabilidad neuromuscular"] + 0.18*v["Estabilidad postural"] - 0.14*v["Demanda muscular"] + 25)
        cognition_load = clamp(0.38*v["Demanda cerebral"] + 0.25*(100-v["Disponibilidad de glucosa"]) + 0.12*v["Respuesta adrenérgica"])
        function = clamp(0.30*energy + 0.25*motor + 0.18*compensation - 0.24*cognition_load + 40)
        return {"Energía disponible": energy, "Compensación hormonal": compensation, "Respuesta motora": motor, "Carga cognitiva": cognition_load, "Función del sistema": function}

    if case_name.startswith("Caso 4"):
        sensory_conflict = clamp(0.34*v["Conflicto visual-vestibular"] + 0.28*v["Flujo de endolinfa"] + 0.18*v["Retardo correctivo"] + 0.10*v["Aceleración cefálica"])
        vestibular_signal = clamp(0.26*v["Sensibilidad vestibular"] + 0.22*v["Flujo de endolinfa"] + 0.15*v["Aceleración cefálica"] - 0.16*sensory_conflict + 30)
        gaze = clamp(0.38*v["Control ocular"] + 0.18*vestibular_signal - 0.24*sensory_conflict - 0.16*v["Retardo correctivo"] + 45)
        posture = clamp(0.28*v["Base de soporte"] + 0.30*v["Control postural"] + 0.14*vestibular_signal - 0.22*sensory_conflict + 35)
        function = clamp(0.38*gaze + 0.38*posture + 0.16*vestibular_signal - 0.18*sensory_conflict + 12)
        return {"Conflicto sensorial": sensory_conflict, "Señal vestibular útil": vestibular_signal, "Estabilización visual": gaze, "Estabilidad postural": posture, "Función del sistema": function}

    if case_name.startswith("Caso 5"):
        ventilation_pattern = clamp(0.31*v["Frecuencia respiratoria"] + 0.20*v["Paso de aire"] + 0.18*v["Profundidad respiratoria"] + 0.08*v["Tensión torácica"] + 10)
        co2_instability = clamp(0.42*(100-v["CO₂ disponible"]) + 0.20*v["Frecuencia respiratoria"] + 0.16*(100-v["Profundidad respiratoria"]) + 0.06*v["Paso de aire"])
        anxiety_loop = clamp(0.34*v["Ruido interoceptivo"] + 0.26*v["Activación simpática"] + 0.20*(100-v["Retrocontrol respiratorio"]) + 0.12*v["Tensión torácica"])
        thoracic_load = clamp(0.34*v["Tensión torácica"] + 0.15*v["Frecuencia respiratoria"] + 0.12*(100-v["Profundidad respiratoria"]) + 0.08*(100-v["Paso de aire"]) + 10)
        function = clamp(100 - 0.27*co2_instability - 0.29*anxiety_loop - 0.14*thoracic_load + 0.22*v["Retrocontrol respiratorio"] + 0.08*v["Profundidad respiratoria"] + 12)
        return {"Patrón ventilatorio": ventilation_pattern, "Inestabilidad CO₂": co2_instability, "Bucle interoceptivo": anxiety_loop, "Carga torácica percibida": thoracic_load, "Función del sistema": function}

    return {"Función del sistema": 0}


def similarity_score(predicted, target):
    errors = [abs(predicted[k] - target[k]) for k in COMPONENTS]
    mean_error = sum(errors) / len(errors)
    return clamp(100 - mean_error * 1.2)


# ============================================================
# SVG
# ============================================================

def case_svg(case_name, values, components, function):
    score = score_0_5(function.get("Función del sistema", 50))
    accent = "#16a34a" if score >= 3.5 else "#d97706" if score >= 2 else "#dc2626"

    if case_name.startswith("Caso 1"):
        load = values["Carga externa"]
        trunk = values["Brazo de palanca del tronco"]
        pressure = values["Presión intraabdominal"]
        stability = function["Estabilidad"]
        return f"""
        <div class="svgbox"><svg viewBox="0 0 760 500" width="100%">
          <rect x="150" y="390" width="470" height="22" rx="11" fill="#cbd5e1"/>
          <g transform="translate(330,230) rotate({18+trunk*.25})">
            <circle cx="0" cy="-80" r="28" fill="#fde68a" stroke="#ca8a04" stroke-width="4"/>
            <rect x="-24" y="-45" width="48" height="115" rx="20" fill="#60a5fa" stroke="#2563eb" stroke-width="4"/>
            <line x1="-15" y1="65" x2="-75" y2="145" stroke="#1f2937" stroke-width="12" stroke-linecap="round"/>
            <line x1="15" y1="65" x2="80" y2="145" stroke="#1f2937" stroke-width="12" stroke-linecap="round"/>
            <line x1="-20" y1="-15" x2="-105" y2="35" stroke="#1f2937" stroke-width="11" stroke-linecap="round"/>
            <line x1="20" y1="-15" x2="105" y2="35" stroke="#1f2937" stroke-width="11" stroke-linecap="round"/>
          </g>
          <rect x="{495+trunk*.5}" y="{275-load*.8}" width="105" height="{70+load*.65}" rx="15" fill="#fecaca" stroke="#dc2626" stroke-width="5"/>
          <ellipse cx="380" cy="300" rx="{35+pressure*.45}" ry="{18+pressure*.15}" fill="#fed7aa" stroke="#d97706" stroke-width="4"/>
          <ellipse cx="365" cy="410" rx="{55+stability*.7}" ry="16" fill="#bfdbfe"/>
          <text x="245" y="470" font-size="25" font-weight="900" fill="{accent}">Función: {score}/5</text>
        </svg></div>"""

    if case_name.startswith("Caso 2"):
        flow = values["Flujo de aire"]
        vascular = values["Radio vascular funcional"]
        fatigue = function["Fatiga"]
        return f"""
        <div class="svgbox"><svg viewBox="0 0 760 500" width="100%">
          <g transform="translate(150,250)">
            <circle cx="0" cy="-90" r="28" fill="#fde68a" stroke="#ca8a04" stroke-width="4"/>
            <path d="M0 -55 C55 -20,85 15,130 45" stroke="#2563eb" stroke-width="18" fill="none" stroke-linecap="round"/>
            <line x1="55" y1="0" x2="10" y2="115" stroke="#1f2937" stroke-width="14" stroke-linecap="round"/>
            <line x1="100" y1="25" x2="185" y2="105" stroke="#1f2937" stroke-width="14" stroke-linecap="round"/>
            <line x1="65" y1="-18" x2="15" y2="40" stroke="#1f2937" stroke-width="12" stroke-linecap="round"/>
            <line x1="90" y1="-5" x2="160" y2="-50" stroke="#1f2937" stroke-width="12" stroke-linecap="round"/>
          </g>
          <path d="M340 145 C430 105,535 120,620 170" stroke="#0ea5e9" stroke-width="{8+flow*.14}" fill="none" stroke-linecap="round"/>
          <path d="M325 295 C430 360,540 350,645 285" stroke="#dc2626" stroke-width="{8+vascular*.14}" fill="none" stroke-linecap="round"/>
          <circle cx="610" cy="118" r="{18+fatigue*.15}" fill="#fecaca" stroke="#dc2626" stroke-width="4"/>
          <text x="570" y="124" font-size="17" font-weight="900" fill="#991b1b">fatiga</text>
          <text x="245" y="470" font-size="25" font-weight="900" fill="{accent}">Función: {score}/5</text>
        </svg></div>"""

    if case_name.startswith("Caso 3"):
        glucose = values["Disponibilidad de glucosa"]
        adr = values["Respuesta adrenérgica"]
        motor = function["Respuesta motora"]
        return f"""
        <div class="svgbox"><svg viewBox="0 0 760 500" width="100%">
          <rect x="90" y="155" width="145" height="105" rx="32" fill="#fef3c7" stroke="#d97706" stroke-width="5"/>
          <text x="118" y="215" font-size="24" font-weight="900" fill="#92400e">glucosa</text>
          <rect x="95" y="282" width="{glucose*2.0}" height="30" rx="15" fill="#f59e0b"/>
          <circle cx="420" cy="170" r="{22+adr*.18}" fill="#fecaca" stroke="#dc2626" stroke-width="5"/>
          <text x="370" y="176" font-size="18" font-weight="900" fill="#991b1b">alerta</text>
          <path d="M235 205 C320 160,420 235,535 205" stroke="#ef4444" stroke-width="12" fill="none" stroke-linecap="round"/>
          <rect x="535" y="145" width="130" height="120" rx="35" fill="#dbeafe" stroke="#2563eb" stroke-width="5"/>
          <text x="556" y="207" font-size="22" font-weight="900" fill="#1e3a8a">cerebro</text>
          <path d="M300 360 C390 {310-motor*.25},490 {410+motor*.10},610 340" stroke="#7c3aed" stroke-width="{6+motor*.10}" fill="none"/>
          <text x="245" y="470" font-size="25" font-weight="900" fill="{accent}">Función: {score}/5</text>
        </svg></div>"""

    if case_name.startswith("Caso 4"):
        endo = values["Flujo de endolinfa"]
        conflict = function["Conflicto sensorial"]
        base = values["Base de soporte"]
        return f"""
        <div class="svgbox"><svg viewBox="0 0 760 500" width="100%">
          <circle cx="270" cy="210" r="105" fill="#e0f2fe" stroke="#0284c7" stroke-width="5"/>
          <path d="M220 210 C245 {150-endo*.25},320 {150+endo*.18},350 210 C320 {280+endo*.18},245 {280-endo*.18},220 210" fill="none" stroke="#7c3aed" stroke-width="{8+endo*.11}"/>
          <path d="M420 {210-conflict*.7} C500 {150+conflict*.4},600 {270-conflict*.3},675 {205+conflict*.55}" stroke="#dc2626" stroke-width="6" fill="none" stroke-dasharray="14 10"/>
          <g transform="translate(470,300)">
            <circle cx="0" cy="-80" r="26" fill="#fde68a" stroke="#ca8a04" stroke-width="4"/>
            <rect x="-22" y="-45" width="44" height="100" rx="18" fill="#60a5fa" stroke="#2563eb" stroke-width="4"/>
            <line x1="-10" y1="55" x2="{-45-base*.4}" y2="125" stroke="#1f2937" stroke-width="11" stroke-linecap="round"/>
            <line x1="10" y1="55" x2="{45+base*.4}" y2="125" stroke="#1f2937" stroke-width="11" stroke-linecap="round"/>
          </g>
          <text x="245" y="470" font-size="25" font-weight="900" fill="{accent}">Función: {score}/5</text>
        </svg></div>"""

    if case_name.startswith("Caso 5"):
        fr = values["Frecuencia respiratoria"]
        depth = values["Profundidad respiratoria"]
        co2 = values["CO₂ disponible"]
        loop = function["Bucle interoceptivo"]
        return f"""
        <div class="svgbox"><svg viewBox="0 0 760 500" width="100%">
          <path d="M250 105 C180 80,135 135,135 230 C135 330,210 365,285 330" fill="#dbeafe" stroke="#2563eb" stroke-width="5"/>
          <path d="M450 105 C520 80,565 135,565 230 C565 330,490 365,415 330" fill="#dbeafe" stroke="#2563eb" stroke-width="5"/>
          <path d="M350 75 V220" stroke="#0f172a" stroke-width="{8+depth*.08}" stroke-linecap="round"/>
          <path d="M185 235 C275 {185-fr*.32},430 {185-fr*.32},520 235" stroke="#0ea5e9" stroke-width="{8+fr*.10}" fill="none" stroke-linecap="round"/>
          <rect x="300" y="360" width="{60+co2*2.0}" height="28" rx="14" fill="#22c55e"/>
          <text x="305" y="350" font-size="18" font-weight="900" fill="#166534">CO₂ disponible</text>
          <circle cx="570" cy="140" r="{20+loop*.18}" fill="#fecaca" stroke="#dc2626" stroke-width="5"/>
          <text x="520" y="146" font-size="17" font-weight="900" fill="#991b1b">bucle</text>
          <text x="245" y="470" font-size="25" font-weight="900" fill="{accent}">Función: {score}/5</text>
        </svg></div>"""

    return ""


# ============================================================
# ESTADO
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []
if "student_name" not in st.session_state:
    st.session_state.student_name = ""


# ============================================================
# INTERFAZ
# ============================================================

with st.sidebar:
    st.markdown("## 🧩 Rehab Quest")
    st.markdown("### Casos biofísicos")
    st.write("Elige un caso, ajusta variables físicas y observa cómo se alteran los 8 componentes.")
    st.divider()
    st.session_state.student_name = st.text_input(
        "Nombre del estudiante o grupo",
        value=st.session_state.student_name,
    ).strip()

    case_name = st.radio(
        "Caso",
        list(CASES.keys()),
        format_func=lambda x: f"{CASES[x]['emoji']} {x}",
    )

    st.divider()
    if st.button("🧹 Reiniciar historial", use_container_width=True):
        st.session_state.history = []
        st.rerun()


case = CASES[case_name]

st.markdown(
    f"""
    <div class="hero">
      <span class="pill">Casos</span>
      <span class="pill">Biofísica aplicada</span>
      <span class="pill">Rehabilitación</span>
      <span class="pill">8 componentes</span>
      <span class="pill">Puntaje 0 a 5</span>
      <h1>{case['emoji']} Rehab Quest:<br>casos biofísicos</h1>
      <p>
      El estudiante interpreta una situación funcional o clínica y modifica variables físicas concretas.
      El objetivo es comprender cómo cambian gradiente, flujo, presión, resistencia, energía, temperatura,
      membrana y retroalimentación, y cómo esos cambios afectan la función del sistema dominante.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Arriba: caso + aprendizaje al mismo nivel que variables
top_left, top_right = st.columns([1.02, .98], gap="large")

with top_left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="tiny">Caso seleccionado</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="title">{case["emoji"]} {case_name}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="case-text">{case["text"]}</div>', unsafe_allow_html=True)
    st.markdown(f"**Sistema dominante:** {case['system']}")
    st.markdown(f"**Función esperada del sistema:** {case['function']}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="learn-box">', unsafe_allow_html=True)
    st.markdown("### 🧠 Lo que el estudiante está aprendiendo")
    points = "".join([f"<li>{p}</li>" for p in variable_influence_text(case_name)])
    st.markdown(f'<ul class="learning-list">{points}</ul>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with top_right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 🎛️ Variables físicas que el estudiante ajusta")
    values = {}
    cols = st.columns(2)
    for i, (name, params) in enumerate(case["variables"].items()):
        low, high, default, help_text = params
        with cols[i % 2]:
            values[name] = st.slider(
                name,
                min_value=low,
                max_value=high,
                value=default,
                step=1,
                help=help_text,
            )
    st.markdown("</div>", unsafe_allow_html=True)

components = component_model(case_name, values)
func = function_metrics(case_name, values, components)
interpretation_score = similarity_score(components, case["target"])
function_score = func["Función del sistema"]
global_score = clamp(0.60 * interpretation_score + 0.40 * function_score)
score = score_0_5(global_score)

st.divider()

# Medio: figura + componentes/función
mid_left, mid_right = st.columns([.95, 1.05], gap="large")

with mid_left:
    st.markdown(case_svg(case_name, values, components, func), unsafe_allow_html=True)

with mid_right:
    tabs = st.tabs(["📊 8 componentes", "🧠 Función del sistema", "🧩 Interpretación"])
    with tabs[0]:
        colors = ["#2563eb", "#0891b2", "#7c3aed", "#dc2626", "#d97706", "#f59e0b", "#16a34a", "#0f766e"]
        html = ""
        for i, name in enumerate(COMPONENTS):
            html += metric_bar(name, components[name], colors[i % len(colors)])
        st.markdown(html, unsafe_allow_html=True)

    with tabs[1]:
        html_func = ""
        func_colors = ["#2563eb", "#dc2626", "#16a34a", "#7c3aed", "#d97706"]
        for i, (name, value) in enumerate(func.items()):
            html_func += metric_bar(name, value, func_colors[i % len(func_colors)])
        st.markdown(html_func, unsafe_allow_html=True)

    with tabs[2]:
        st.markdown(
            f"""
            <div class="{box_class(score)}">
            <strong>{score_label(score)} — {score}/5.</strong><br><br>
            <strong>Lectura esperada:</strong> {case["expected"]}<br><br>
            <strong>Interpretación del intento:</strong> tu configuración logró una similitud de
            {interpretation_score:.1f}/100 frente al patrón biofísico esperado y una función sistémica de
            {function_score:.1f}/100.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### Preguntas de discusión")
        st.markdown(
            """
            1. ¿Qué variable física explica mejor la alteración principal del caso?
            2. ¿Qué componente aumentó más: flujo, presión, resistencia, energía o retroalimentación?
            3. ¿Qué sistema intenta compensar el problema?
            4. ¿Qué pasaría si se exagera la compensación?
            5. ¿Cómo traducirías esta lectura a una decisión de rehabilitación?
            """
        )

st.divider()

# Abajo: puntaje y registro
score_left, score_right = st.columns([.9, 1.1], gap="large")
with score_left:
    st.markdown(
        f"""
        <div class="score-card">
          <div class="tiny" style="color:#bfdbfe">Puntaje global de éxito</div>
          <div class="score-number">{score}/5</div>
          <div style="font-size:1.1rem;font-weight:900;margin-top:8px">{score_label(score)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with score_right:
    st.markdown("### ✅ Cierre del intento")
    st.write(
        "El puntaje combina la lectura de los 8 componentes biofísicos con la función del sistema dominante. "
        "Úsalo como retroalimentación formativa, no como nota aislada."
    )
    if st.button("✅ Registrar intento", type="primary", use_container_width=True):
        row = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estudiante_grupo": st.session_state.student_name or "Sin nombre",
            "caso": case_name,
            "sistema": case["system"],
            "puntaje_0_5": score,
            "clasificacion": score_label(score),
            "puntaje_interpretacion_0_100": round(interpretation_score, 1),
            "puntaje_funcion_0_100": round(function_score, 1),
        }
        for k, v in values.items():
            row[f"variable_{k}"] = v
        for k, v in components.items():
            row[f"componente_{k}"] = round(v, 1)
        for k, v in func.items():
            row[f"funcion_{k}"] = round(v, 1)

        st.session_state.history.append(row)
        st.success(f"Intento registrado: {score}/5 — {score_label(score)}")

st.divider()

st.markdown("## 🏁 Historial de intentos")

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇️ Descargar resultados CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="resultados_rehab_quest_casos.csv",
        mime="text/csv",
        use_container_width=True,
    )

    avg = round(df["puntaje_0_5"].mean(), 2)
    best = df.sort_values("puntaje_0_5", ascending=False).iloc[0]
    report = f"""# Reporte Rehab Quest: Casos biofísicos

Fecha: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Estudiante o grupo: {st.session_state.student_name or "Sin nombre"}

## Resumen

- Intentos registrados: {len(df)}
- Promedio: {avg}/5
- Mejor caso: {best["caso"]}
- Mejor puntaje: {best["puntaje_0_5"]}/5 ({best["clasificacion"]})

## Interpretación

El puntaje integra dos dimensiones:
1. Aproximación a la lectura esperada de los 8 componentes biofísicos.
2. Conservación o deterioro de la función del sistema dominante.

## Uso docente

Pedir al estudiante que justifique por escrito por qué ajustó cada variable y cómo esa variable altera la función del sistema.
"""
    st.download_button(
        "⬇️ Descargar reporte Markdown",
        data=report.encode("utf-8"),
        file_name="reporte_rehab_quest_casos.md",
        mime="text/markdown",
        use_container_width=True,
    )
else:
    st.info("Aún no hay intentos registrados.")

st.markdown(
    """
    <p style="color:#475569;font-size:.92rem;line-height:1.55">
    Nota didáctica: esta app usa modelos simplificados para enseñanza. No pretende diagnosticar ni estimar valores fisiológicos reales.
    Su finalidad es promover razonamiento biofísico aplicado en estudiantes de rehabilitación.
    </p>
    """,
    unsafe_allow_html=True,
)
