"""
============================================================
 Sistema Fuzzy — Saúde Mental Estudantil & Burnout
============================================================
Baseado na Análise Exploratória: eda-mental-health-index-burnout-score-risk.ipynb

╔══════════════════════════════════════════════════════════╗
║  TOP RISK AMPLIFIERS (correlação positiva com burnout)   ║
║  1. stress_level        — nível de estresse   (r = +0.780)║
║  2. anxiety_score       — ansiedade           (r = +0.730)║
║  3. depression_score    — depressão           (r = +0.658)║
║  4. exam_pressure       — pressão de provas   (r = +0.362)║
║  5. study_hours_per_day — horas de estudo/dia (r = +0.263)║
╠══════════════════════════════════════════════════════════╣
║  TOP PROTECTIVE FACTORS (correlação negativa c/ burnout) ║
║  1. sleep_hours         — horas de sono       (r = -0.459)║
║  2. social_support      — suporte social      (r = -0.330)║
║  3. physical_activity   — atividade física    (r = -0.124)║
╠══════════════════════════════════════════════════════════╣
║  OUTPUTS                                                 ║
║  • burnout_score        (0=sem burnout, 10=burnout total)║
║  • mental_health_index  (0=péssima, 10=excelente)        ║
║  • dropout_risk         (0=sem risco, 10=risco máximo)   ║
╠══════════════════════════════════════════════════════════╣
║  Arquitetura: Sistema Mamdani, defuzz por centróide/MoM/SoM.║
║  MFs triangulares calibradas contra 200 análises do      ║
║  especialista (amostra2.xlsx). Fronteiras ajustadas pelos ║
║  quantis e importância de variáveis por Random Forest.   ║
╚══════════════════════════════════════════════════════════╝
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")


# ─────────────────────────────────────────────────────────────────────
# 1. UNIVERSOS DE DISCURSO  (resolução 0.1 para precisão adequada)
# ─────────────────────────────────────────────────────────────────────
x = np.arange(0, 10.1, 0.1)

# ── RISK AMPLIFIERS (maior valor = maior risco)
stress      = ctrl.Antecedent(x, "stress_level")        # r = 0.780
anxiety     = ctrl.Antecedent(x, "anxiety_score")       # r = 0.730
depression  = ctrl.Antecedent(x, "depression_score")    # r = 0.658
exam_press  = ctrl.Antecedent(x, "exam_pressure")       # r = 0.362
study_hrs   = ctrl.Antecedent(x, "study_hours_per_day") # r = 0.263

# ── PROTECTIVE FACTORS (maior valor = maior proteção)
sleep       = ctrl.Antecedent(x, "sleep_hours")         # r = -0.459
support     = ctrl.Antecedent(x, "social_support")      # r = -0.330
physical    = ctrl.Antecedent(x, "physical_activity")   # r = -0.124

# ── OUTPUTS
burnout     = ctrl.Consequent(x, "burnout_score")
mh_index    = ctrl.Consequent(x, "mental_health_index")
dropout     = ctrl.Consequent(x, "dropout_risk")


# ─────────────────────────────────────────────────────────────────────
# 2. FUNÇÕES DE PERTINÊNCIA (MFs)
# ─────────────────────────────────────────────────────────────────────
# Fronteiras calibradas contra 200 análises do especialista (amostra2.xlsx):
#   • stress domina burnout (importância RF=66%) e MHI (importância RF=91%)
#   • stress "low"   ≤ 5.0  (burnout permanece < 3 quando stress < 5.77)
#   • stress "high"  ≥ 6.0  (stress 6-7 produz burnout médio ≈ 4.0)
#   • depression "high" ≥ 3.5 (principal preditor de dropout, r=0.700)
#   • sleep "good"   ≥ 6.0  (protetora com r=-0.459, Q25 Low risk = 5.62)
#   • support "good" ≥ 5.0  (segunda protetora para dropout, r=-0.427)
#   • Limiares de burnout: Low ≤ 3.0 / Medium 3.0-6.0 / High > 6.0
#     (validados pelos dados: Low max=2.99, Medium min=3.03, High min=6.58)

# ── Risk Amplifiers: low / medium / high  (quanto mais alto, pior)
# stress: limiares derivados da curva burnout=0.785*stress−1.53
#   stress=5.0 → burnout≈2.43 (ainda Low), stress=6.0 → burnout≈3.18 (Medium)
stress["low"]    = fuzz.trimf(x, [0.0, 0.0, 5.0])
stress["medium"] = fuzz.trimf(x, [3.5, 5.0, 7.5])
stress["high"]   = fuzz.trimf(x, [6.0, 10.0, 10.0])

# anxiety: Q25 Low=1.6, Q75 Low=3.6, Q25 Medium=3.8, Q25 High=4.9
anxiety["low"]    = fuzz.trimf(x, [0.0, 0.0, 3.0])
anxiety["medium"] = fuzz.trimf(x, [1.5, 3.5, 6.0])
anxiety["high"]   = fuzz.trimf(x, [4.5, 10.0, 10.0])

# depression: domina dropout (RF=49%) — Low quase todo ≤2, High risk ≥1.28
#   Q75 Low=1.6, Q25 Medium=1.4, Q75 Medium=3.2, High min=1.28
depression["low"]    = fuzz.trimf(x, [0.0, 0.0, 2.5])
depression["medium"] = fuzz.trimf(x, [1.0, 2.5, 4.5])
depression["high"]   = fuzz.trimf(x, [3.5, 10.0, 10.0])

# exam_pressure e study_hours: menor correlação — MFs simétricas mais largas
exam_press["low"]    = fuzz.trimf(x, [0.0, 0.0, 4.5])
exam_press["medium"] = fuzz.trimf(x, [3.0, 5.5, 8.0])
exam_press["high"]   = fuzz.trimf(x, [6.5, 10.0, 10.0])

study_hrs["low"]    = fuzz.trimf(x, [0.0, 0.0, 4.5])
study_hrs["medium"] = fuzz.trimf(x, [3.0, 5.5, 8.0])
study_hrs["high"]   = fuzz.trimf(x, [7.0, 10.0, 10.0])

# ── Protective Factors: poor / moderate / good  (quanto mais alto, melhor)
# sleep: r=-0.459 (protetora mais forte); Q25 Low=5.62, Q25 Medium=4.87
#   stress(5-6] → burnout≈2.44 → sono bom mitiga; High risk max sleep=5.72
sleep["poor"]     = fuzz.trimf(x, [0.0, 0.0, 4.5])
sleep["moderate"] = fuzz.trimf(x, [3.5, 5.5, 7.5])
sleep["good"]     = fuzz.trimf(x, [6.0, 10.0, 10.0])

# support: r=-0.330 para burnout, r=-0.427 para dropout
#   Q25 Low=4.0, Q25 Medium=3.0, High max=6.43
support["poor"]     = fuzz.trimf(x, [0.0, 0.0, 3.5])
support["moderate"] = fuzz.trimf(x, [2.0, 4.5, 7.0])
support["good"]     = fuzz.trimf(x, [5.0, 10.0, 10.0])

# physical: menor correlação — MFs simétricas mais largas
physical["poor"]     = fuzz.trimf(x, [0.0, 0.0, 4.0])
physical["moderate"] = fuzz.trimf(x, [2.0, 5.0, 8.0])
physical["good"]     = fuzz.trimf(x, [6.0, 10.0, 10.0])

# ── Burnout Score
# Calibrado pelos dados: Low max=2.99, Medium 3.03-5.70, High 6.58-7.30
# "low"   centro em 1.5 (média Low risk = 1.18, mediana = 1.00)
# "medium" centro em 4.0 (média Medium risk = 4.11, mediana = 3.99)
# "high"  centro em 7.5 (média High risk = 6.93, max = 7.30)
burnout["low"]    = fuzz.trimf(x, [0.0, 0.0, 3.0])
burnout["medium"] = fuzz.trimf(x, [2.0, 4.0, 6.0])
burnout["high"]   = fuzz.trimf(x, [5.5, 7.5, 10.0])

# ── Mental Health Index
# stress domina 91% da variância: mhi ≈ −0.771*stress + 10.334
# "good"     centro em 8.0  (stress 0-2 → MHI≈9.14, stress 3-4 → MHI≈7.76)
# "moderate" centro em 6.0  (stress 5-6 → MHI≈6.03)
# "poor"     centro em 4.5  (stress 7-8 → MHI≈4.52, High risk mean=4.50)
mh_index["poor"]     = fuzz.trimf(x, [0.0, 0.0, 6.0])
mh_index["moderate"] = fuzz.trimf(x, [4.0, 6.0, 8.0])
mh_index["good"]     = fuzz.trimf(x, [6.5, 10.0, 10.0])

# ── Dropout Risk
# Calibrado: Low mean=1.03, Medium mean=2.46, High mean=4.76
# depression é o preditor dominante (RF=49%): dep>4 → dropout≈4.37
# "low"    centro em 1.0  (Low risk mean=1.03)
# "medium" centro em 3.0  (Medium risk mean=2.46, stress 6-7 → dropout≈2.72)
# "high"   centro em 5.5  (High risk mean=4.76, dep>4 → dropout≈4.37)
dropout["low"]    = fuzz.trimf(x, [0.0, 0.0, 2.5])
dropout["medium"] = fuzz.trimf(x, [1.5, 3.0, 5.0])
dropout["high"]   = fuzz.trimf(x, [3.5, 5.5, 10.0])

# ── Mudança de Método de Defuzzificação para atingir as "pontas" absolutas (0.0 e 10.0)
#burnout.defuzzify_method = 'som'   # Smallest of Maximum (traz o valor mais perto de 0)
#mh_index.defuzzify_method = 'mom'  # Mean of Maximum
#dropout.defuzzify_method = 'som'   # Smallest of Maximum


# ─────────────────────────────────────────────────────────────────────
# 3. BASE DE REGRAS
# ─────────────────────────────────────────────────────────────────────
# Observações-chave calibradas nos 200 dados do especialista:
#   • stress é o preditor DOMINANTE: stress<5.77 → burnout≤3 (Low risk)
#   • stress(5-6]: burnout≈2.44 → ainda Low se proteção adequada
#   • stress(6-7]: burnout≈4.0  → Medium risk
#   • stress(7-8]: burnout≈5.41 → Medium/High risk
#   • 4 casos High: stress 6.78-7.70, burnout 6.58-7.30, sleep 3.0-5.72
#   • depression domina dropout (RF=49%): dep>4 → dropout≈4.37
#   • support é segundo preditor de dropout (r=-0.427)
#   • sleep é protetora mais forte (r=-0.459): sono≥6 mitiga stress médio
#   • MHI quase inteiramente determinado por stress (RF=91%)

# ════════════════════════════════════════════════════════════════
# 3A. BURNOUT SCORE
# ════════════════════════════════════════════════════════════════
rules_burnout = [
    # ── ALTO Burnout ─────────────────────────────────────────────
    # High risk: stress 6.78-7.70, anxiety 4.51-7.10, sleep 3.0-5.72
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["moderate"], burnout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & support["poor"], burnout["high"]),
    # stress muito alto com qualquer combinação negativa
    ctrl.Rule(stress["high"] & sleep["poor"] & support["poor"], burnout["high"]),

    # ── MÉDIO Burnout ────────────────────────────────────────────
    # stress(6-7] → burnout≈4.0 (Medium risk); stress(7-8] → burnout≈5.41
    ctrl.Rule(stress["high"] & sleep["good"] & support["good"], burnout["medium"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["moderate"], burnout["medium"]),
    ctrl.Rule(stress["high"] & anxiety["low"] & sleep["good"], burnout["medium"]),
    ctrl.Rule(stress["high"] & anxiety["medium"] & sleep["good"], burnout["medium"]),
    # stress médio-alto com proteção fraca
    ctrl.Rule(stress["medium"] & anxiety["high"] & sleep["poor"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["high"] & support["poor"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & depression["high"] & sleep["poor"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & depression["high"] & support["poor"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["poor"] & support["poor"], burnout["medium"]),

    # ── BAIXO Burnout ────────────────────────────────────────────
    # stress baixo → burnout baixo (150 casos Low: stress 0-6.92, mediana=4.12)
    ctrl.Rule(stress["low"] & anxiety["low"], burnout["low"]),
    ctrl.Rule(stress["low"] & sleep["good"], burnout["low"]),
    ctrl.Rule(stress["low"] & sleep["moderate"], burnout["low"]),
    ctrl.Rule(stress["low"] & depression["low"], burnout["low"]),
    # stress médio compensado por proteção boa (stress 5-6 → burnout≈2.44, ainda Low)
    ctrl.Rule(stress["medium"] & sleep["good"] & support["good"], burnout["low"]),
    ctrl.Rule(stress["medium"] & sleep["good"] & support["moderate"], burnout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["low"] & sleep["good"], burnout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["low"] & depression["low"], burnout["low"]),
    ctrl.Rule(stress["medium"] & depression["low"] & sleep["good"], burnout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["good"] & support["good"], burnout["low"]),

    # ── REGRAS DE COBERTURA GERAL (FALLBACK) ─────────────────────
    ctrl.Rule(stress["high"], burnout["high"]),
    ctrl.Rule(stress["medium"], burnout["medium"]),
    ctrl.Rule(stress["low"], burnout["low"]),
]

# ════════════════════════════════════════════════════════════════
# 3B. MENTAL HEALTH INDEX
# ════════════════════════════════════════════════════════════════
# stress domina 91% da variância: mhi ≈ −0.771*stress + 10.334
# stress(0-2] → MHI≈9.14; stress(5-6] → MHI≈6.03; stress(7-8] → MHI≈4.52
rules_mh = [
    # ── Índice BOM ───────────────────────────────────────────────
    # stress baixo quase sempre → MHI alto; mediana Low risk MHI=7.47
    ctrl.Rule(stress["low"] & anxiety["low"], mh_index["good"]),
    ctrl.Rule(stress["low"] & depression["low"], mh_index["good"]),
    ctrl.Rule(stress["low"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(stress["low"] & sleep["moderate"], mh_index["good"]),
    # stress médio + proteção boa ainda mantém MHI bom (stress 5-6 → MHI≈6-7)
    ctrl.Rule(stress["medium"] & anxiety["low"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(stress["medium"] & depression["low"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(stress["medium"] & anxiety["low"] & support["good"], mh_index["good"]),
    ctrl.Rule(stress["medium"] & depression["low"] & support["good"], mh_index["good"]),

    # ── Índice MODERADO ──────────────────────────────────────────
    # stress médio sem boa proteção; stress alto com proteção forte
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["poor"], mh_index["moderate"]),
    ctrl.Rule(stress["medium"] & depression["medium"], mh_index["moderate"]),
    ctrl.Rule(stress["medium"] & sleep["poor"] & support["poor"], mh_index["moderate"]),
    # stress alto mas com sono bom ou suporte bom (algumas exceções Medium risk → MHI≈6-7.6)
    ctrl.Rule(stress["high"] & sleep["good"] & support["good"], mh_index["moderate"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["high"] & anxiety["low"] & sleep["good"], mh_index["moderate"]),

    # ── Índice RUIM ──────────────────────────────────────────────
    # stress alto + fatores de risco: High risk MHI range 3.91-4.75
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["moderate"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & depression["high"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & depression["high"] & support["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & sleep["poor"] & support["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & anxiety["medium"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & depression["medium"] & sleep["poor"], mh_index["poor"]),

    # ── REGRAS DE COBERTURA GERAL (FALLBACK) ─────────────────────
    ctrl.Rule(stress["high"], mh_index["poor"]),
    ctrl.Rule(stress["medium"], mh_index["moderate"]),
    ctrl.Rule(stress["low"], mh_index["good"]),
]

# ════════════════════════════════════════════════════════════════
# 3C. DROPOUT RISK
# ════════════════════════════════════════════════════════════════
# depression preditor dominante (RF=49%): dep>4 → dropout≈4.37
# stress segundo preditor (RF=15%), support terceiro (RF=12%)
# High risk dropout: mean=4.76 (min=3.77, max=5.38)
# Medium risk dropout: mean=2.46 (range 0.02-4.50)
rules_dropout = [
    # ── ALTO Risco de Evasão ──────────────────────────────────────
    # dep>4 → dropout≈4.37; High risk: dep 1.28-4.52, stress 6.78-7.70
    ctrl.Rule(depression["high"] & support["poor"], dropout["high"]),
    ctrl.Rule(depression["high"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & support["poor"], dropout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & depression["medium"] & support["poor"], dropout["high"]),

    # ── MÉDIO Risco de Evasão ─────────────────────────────────────
    # Medium risk dropout: mean=2.46, stress(6-7] → dropout≈2.72
    # depression(3-4] → dropout≈2.78; dep(4-5] → dropout≈4.37
    ctrl.Rule(stress["high"] & depression["medium"] & support["poor"], dropout["medium"]),
    ctrl.Rule(stress["high"] & depression["medium"] & sleep["moderate"], dropout["medium"]),
    ctrl.Rule(stress["high"] & depression["medium"] & sleep["poor"], dropout["medium"]),
    ctrl.Rule(stress["high"] & anxiety["medium"] & support["poor"], dropout["medium"]),
    ctrl.Rule(stress["high"] & anxiety["medium"] & sleep["poor"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & depression["high"] & support["moderate"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & depression["medium"] & support["poor"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & depression["medium"] & sleep["poor"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["high"] & support["poor"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & support["poor"] & sleep["poor"], dropout["medium"]),

    # ── BAIXO Risco de Evasão ─────────────────────────────────────
    # Low risk mean=1.03; stress baixo → dropout baixo
    ctrl.Rule(stress["low"] & anxiety["low"] & depression["low"], dropout["low"]),
    ctrl.Rule(stress["low"] & sleep["good"], dropout["low"]),
    ctrl.Rule(stress["low"] & support["good"], dropout["low"]),
    ctrl.Rule(stress["low"] & depression["low"], dropout["low"]),
    ctrl.Rule(stress["low"] & anxiety["low"], dropout["low"]),
    # stress médio com boa proteção e baixa depressão → dropout baixo
    ctrl.Rule(stress["medium"] & sleep["good"] & support["good"], dropout["low"]),
    ctrl.Rule(stress["medium"] & sleep["good"] & support["moderate"] & depression["low"], dropout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["low"] & sleep["good"], dropout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["low"] & depression["low"] & support["moderate"], dropout["low"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & support["good"], dropout["low"]),

    # ── REGRAS DE COBERTURA GERAL (FALLBACK) ─────────────────────
    ctrl.Rule(stress["high"], dropout["high"]),
    ctrl.Rule(stress["medium"], dropout["medium"]),
    ctrl.Rule(stress["low"], dropout["low"]),
]


# ─────────────────────────────────────────────────────────────────────
# 4. SISTEMAS DE CONTROLE FUZZY
# ─────────────────────────────────────────────────────────────────────
burnout_ctrl  = ctrl.ControlSystem(rules_burnout)
mh_ctrl       = ctrl.ControlSystem(rules_mh)
dropout_ctrl  = ctrl.ControlSystem(rules_dropout)

burnout_sim   = ctrl.ControlSystemSimulation(burnout_ctrl)
mh_sim        = ctrl.ControlSystemSimulation(mh_ctrl)
dropout_sim   = ctrl.ControlSystemSimulation(dropout_ctrl)


# ─────────────────────────────────────────────────────────────────────
# 5. FUNÇÃO DE INFERÊNCIA
# ─────────────────────────────────────────────────────────────────────
def classify_risk(score: float) -> str:
    """Classifica o nível de risco com base no burnout score (Ajustado para os dados).
    Limiares validados: Low max=2.99, Medium 3.03-5.70, High min=6.58."""
    if score <= 3:
        return "Low"
    elif score <= 6:
        return "Medium"
    else:
        return "High"


def run_inference(
    stress_val:     float,
    anxiety_val:    float,
    depression_val: float,
    exam_val:       float,
    study_val:      float,
    sleep_val:      float,
    support_val:    float,
    physical_val:   float,
    verbose: bool = True,
) -> dict:
    
    inputs = {
        "stress_level":        np.clip(stress_val,     0, 10),
        "anxiety_score":       np.clip(anxiety_val,    0, 10),
        "depression_score":    np.clip(depression_val, 0, 10),
        "exam_pressure":       np.clip(exam_val,       0, 10),
        "study_hours_per_day": np.clip(study_val,      0, 10),
        "sleep_hours":         np.clip(sleep_val,      0, 10),
        "social_support":      np.clip(support_val,    0, 10),
        "physical_activity":   np.clip(physical_val,   0, 10),
    }

    results = {}

    # --- BURNOUT SCORE ---
    for k, v in inputs.items(): 
        try:
            burnout_sim.input[k] = v
        except ValueError:
            pass # Ignora as variáveis que não estão nas regras de burnout
    burnout_sim.compute()
    results["burnout_score"] = round(burnout_sim.output["burnout_score"], 3)

    # --- MENTAL HEALTH INDEX ---
    for k, v in inputs.items(): 
        try:
            mh_sim.input[k] = v
        except ValueError:
            pass # Ignora as variáveis que não estão nas regras de MH
    mh_sim.compute()
    results["mental_health_index"] = round(mh_sim.output["mental_health_index"], 3)

    # --- DROPOUT RISK ---
    for k, v in inputs.items(): 
        try:
            dropout_sim.input[k] = v
        except ValueError:
            pass # Ignora as variáveis que não estão nas regras de dropout
    dropout_sim.compute()
    results["dropout_risk"] = round(dropout_sim.output["dropout_risk"], 3)

    results["risk_level"] = classify_risk(results["burnout_score"])

    if verbose:
        rl = results["risk_level"]
        risk_icon = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}.get(rl, "⚪")
        print("\n" + "═" * 60)
        print("  RESULTADO DA INFERÊNCIA FUZZY")
        print("═" * 60)
        print("  📊 RISK AMPLIFIERS (Amplificadores de Risco):")
        print(f"    Stress Level        : {inputs['stress_level']:.1f} / 10  [r = 0.780]")
        print(f"    Anxiety Score       : {inputs['anxiety_score']:.1f} / 10  [r = 0.730]")
        print(f"    Depression Score    : {inputs['depression_score']:.1f} / 10  [r = 0.658]")
        print(f"    Exam Pressure       : {inputs['exam_pressure']:.1f} / 10  [r = 0.362]")
        print(f"    Study Hours/Day     : {inputs['study_hours_per_day']:.1f} / 10  [r = 0.263]")
        print("  🛡️  PROTECTIVE FACTORS (Fatores Protetores):")
        print(f"    Sleep Hours         : {inputs['sleep_hours']:.1f} / 10  [r = -0.459]")
        print(f"    Social Support      : {inputs['social_support']:.1f} / 10  [r = -0.330]")
        print(f"    Physical Activity   : {inputs['physical_activity']:.1f} / 10  [r = -0.124]")
        print("─" * 60)
        print("  🎯 SAÍDAS PROCESSADAS:")
        print(f"    Burnout Score       : {results['burnout_score']:.3f} / 10")
        print(f"    Mental Health Index : {results['mental_health_index']:.3f} / 10")
        print(f"    Dropout Risk        : {results['dropout_risk']:.3f} / 10")
        print(f"    Risk Level          : {risk_icon} {results['risk_level']}")
        print("═" * 60)

    return results


# ─────────────────────────────────────────────────────────────────────
# 6. VISUALIZAÇÃO
# ─────────────────────────────────────────────────────────────────────
COLORS = {
    "teal":    "#2EC4B6",
    "coral":   "#E71D36",
    "amber":   "#FF9F1C",
    "indigo":  "#5C5CFF",
    "rose":    "#E84A7F",
    "slate":   "#3D405B",
    "green":   "#06A77D",
    "purple":  "#9B5DE5",
}
RISK_PALETTE = {"Low": "#2EC4B6", "Medium": "#FF9F1C", "High": "#E71D36"}


def plot_membership_functions():
    """Plota as funções de pertinência de todas as variáveis."""
    risk_terms   = ["low",   "medium",  "high"]
    risk_labels  = ["Low",   "Medium",  "High"]
    risk_colors  = [COLORS["teal"], COLORS["amber"], COLORS["coral"]]

    prot_terms   = ["poor",    "moderate",  "good"]
    prot_labels  = ["Poor",    "Moderate",  "Good"]
    prot_colors  = [COLORS["coral"], COLORS["amber"], COLORS["teal"]]

    variables = {
        "stress_level\n(Risk Amp. #1 r = 0.780)":
            (stress, risk_terms, risk_labels, risk_colors),
        "anxiety_score\n(Risk Amp. #2 r = 0.730)":
            (anxiety, risk_terms, risk_labels, risk_colors),
        "depression_score\n(Risk Amp. #3 r = 0.658)":
            (depression, risk_terms, risk_labels, risk_colors),
        "exam_pressure\n(Risk Amp. #4 r = 0.362)":
            (exam_press, risk_terms, risk_labels, risk_colors),
        "study_hours_per_day\n(Risk Amp. #5 r = 0.263)":
            (study_hrs, risk_terms, risk_labels, risk_colors),
        "sleep_hours\n(Protective #1 r = -0.459)":
            (sleep, prot_terms, prot_labels, prot_colors),
        "social_support\n(Protective #2 r = -0.330)":
            (support, prot_terms, prot_labels, prot_colors),
        "physical_activity\n(Protective #3 r = -0.124)":
            (physical, prot_terms, prot_labels, prot_colors),
        "burnout_score (output)":
            (burnout, risk_terms, risk_labels, risk_colors),
        "mental_health_index (output)":
            (mh_index, prot_terms, prot_labels, prot_colors),
        "dropout_risk (output)":
            (dropout, risk_terms, risk_labels, risk_colors),
    }

    fig, axes = plt.subplots(4, 3, figsize=(16, 16))
    fig.suptitle(
        "Funções de Pertinência — Todos os Fatores EDA\n"
        "Risk Amplifiers  ·  Protective Factors  ·  Outputs",
        fontsize=14, fontweight="bold", y=1.01,
    )
    fig.patch.set_facecolor("#FDFFFC")

    for i, ax in enumerate(axes.flat):
        if i >= len(variables):
            ax.set_visible(False)
            continue
            
        title = list(variables.keys())[i]
        var, terms, labels, colors = variables[title]
        
        ax.set_facecolor("#F7F7F7")
        for term, label, color in zip(terms, labels, colors):
            mf_vals = var[term].mf
            ax.plot(x, mf_vals, lw=2, label=label, color=color)
            ax.fill_between(x, mf_vals, alpha=0.15, color=color)
        ax.set_title(title, fontsize=9, fontweight="bold")
        ax.set_xlim(0, 10)
        ax.set_ylim(-0.05, 1.15)
        ax.legend(fontsize=7, loc="upper center", ncol=3)
        ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()


def plot_inference_result(results: dict, inputs: dict):
    """Plota os resultados da inferência com as funções de pertinência de saída."""
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.patch.set_facecolor("#FDFFFC")

    output_pairs = [
        ("burnout_score",      burnout,   "Burnout Score",      COLORS["coral"]),
        ("mental_health_index", mh_index, "Mental Health Index", COLORS["teal"]),
        ("dropout_risk",       dropout,   "Dropout Risk",        COLORS["amber"]),
    ]

    for ax, (key, var, title, color) in zip(axes, output_pairs):
        ax.set_facecolor("#F7F7F7")
        val = results[key]

        for i, term in enumerate(var.terms):
            mf_vals = var[term].mf
            term_color = list(COLORS.values())[i]
            ax.plot(x, mf_vals, lw=1.5, alpha=0.6, color=term_color)
            ax.fill_between(x, mf_vals, alpha=0.08, color=term_color)

        ax.axvline(x=val, color=color, lw=2.5, ls="--",
                   label=f"Resultado: {val:.2f}")
        ax.fill_betweenx([0, 1], val - 0.15, val + 0.15,
                         alpha=0.25, color=color)
        ax.set_xlim(0, 10)
        ax.set_ylim(-0.05, 1.2)
        ax.set_title(f"{title}\n{val:.3f} / 10", fontsize=13,
                     fontweight="bold", color=color)
        ax.legend(fontsize=9, loc="upper left")
        ax.grid(alpha=0.3)

    risk_color = RISK_PALETTE[results["risk_level"]]
    fig.suptitle(
        f"Resultado da Inferência Fuzzy  ·  Risco: {results['risk_level']}",
        fontsize=15, fontweight="bold", color=risk_color, y=1.03,
    )
    plt.tight_layout()
    plt.show()


def plot_factor_importance():
    """
    Plota o gráfico de importância dos fatores conforme o EDA
    (replica o Executive Summary Dashboard).
    """
    protective = {
        "Sleep Hours":       0.459,
        "Social Support":    0.330,
        "Physical Activity": 0.124,
    }
    risk_amp = {
        "Stress Level":        0.780,
        "Anxiety Score":       0.730,
        "Depression Score":    0.658,
        "Exam Pressure":       0.362,
        "Study Hours Per Day": 0.263,
    }

    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor("#FDFFFC")
    fig.suptitle(
        "Importância dos Fatores — Correlação com Burnout Score",
        fontsize=14, fontweight="bold",
    )

    # Protective Factors
    ax_left.set_facecolor("#F7F7F7")
    ax_left.barh(
        list(protective.keys()),
        list(protective.values()),
        color=COLORS["teal"], edgecolor="white", height=0.5,
    )
    ax_left.set_title("Top Protective Factors (Valores Absolutos)", fontsize=12,
                       fontweight="bold", color=COLORS["teal"])
    ax_left.set_xlabel("|Pearson Correlation|")
    for spine in ["top", "right"]:
        ax_left.spines[spine].set_visible(False)
    for i, (name, val) in enumerate(protective.items()):
        ax_left.text(val + 0.005, i, f"{val:.3f}", va="center",
                     fontsize=9, color=COLORS["slate"])

    # Risk Amplifiers
    ax_right.set_facecolor("#F7F7F7")
    ax_right.barh(
        list(risk_amp.keys()),
        list(risk_amp.values()),
        color=COLORS["coral"], edgecolor="white", height=0.5,
    )
    ax_right.set_title("Top Risk Amplifiers", fontsize=12,
                        fontweight="bold", color=COLORS["coral"])
    ax_right.set_xlabel("Pearson Correlation")
    for spine in ["top", "right"]:
        ax_right.spines[spine].set_visible(False)
    for i, (name, val) in enumerate(risk_amp.items()):
        ax_right.text(val + 0.005, i, f"{val:.3f}", va="center",
                      fontsize=9, color=COLORS["slate"])

    plt.tight_layout()
    plt.show()


# ─────────────────────────────────────────────────────────────────────
# 7. MODO INTERATIVO DE TERMINAL
# ─────────────────────────────────────────────────────────────────────
INPUT_PROMPTS = [
    ("stress_level",        "Nível de Estresse      ",  "0=Nenhum,   10=Extremo  ", "risk"),
    ("anxiety_score",       "Ansiedade              ",  "0=Mínima,   10=Extrema  ", "risk"),
    ("depression_score",    "Depressão              ",  "0=Mínima,   10=Extrema  ", "risk"),
    ("exam_pressure",       "Pressão de Provas      ",  "0=Nenhuma,  10=Extrema  ", "risk"),
    ("study_hours_per_day", "Horas de Estudo/Dia    ",  "0=Nenhuma,  10=Excessiva", "risk"),
    ("sleep_hours",         "Qualidade do Sono      ",  "0=Péssimo,  10=Ótimo    ", "prot"),
    ("social_support",      "Suporte Social         ",  "0=Nenhum,   10=Forte    ", "prot"),
    ("physical_activity",   "Atividade Física       ",  "0=Sedentário,10=Ativo   ", "prot"),
]


def interactive_mode():
    """Coleta os 8 inputs do usuário e executa a inferência."""
    print("\n" + "─" * 64)
    print("  MODO INTERATIVO — INSIRA VALORES DE 0.0 ATÉ 10.0")
    print("─" * 64)
    print("  📊 RISK AMPLIFIERS (quanto mais alto, maior o risco):")

    vals = {}
    last_type = None
    for key, label, hint, tipo in INPUT_PROMPTS:
        if tipo != last_type and last_type is not None:
            print("\n  🛡️  PROTECTIVE FACTORS (quanto mais alto, maior a proteção):")
        last_type = tipo
        try:
            vals[key] = float(input(f"  {label} ({hint}): "))
        except ValueError:
            print("\n  [!] Entrada inválida. Use apenas números (ex: 5.5).")
            return None

    return run_inference(
        stress_val=vals["stress_level"],
        anxiety_val=vals["anxiety_score"],
        depression_val=vals["depression_score"],
        exam_val=vals["exam_pressure"],
        study_val=vals["study_hours_per_day"],
        sleep_val=vals["sleep_hours"],
        support_val=vals["social_support"],
        physical_val=vals["physical_activity"],
        verbose=True,
    ), vals


if __name__ == "__main__":
    print("\n" + "═" * 64)
    print("  BEM-VINDO AO SISTEMA FUZZY DE SAÚDE MENTAL ESTUDANTIL")
    print("  8 Fatores EDA · Risk Amplifiers + Protective Factors")
    print("═" * 64)

    while True:
        print("\nO que você deseja fazer?")
        print("  [1] Testar meus próprios dados (Modo Interativo — 8 variáveis)")
        print("  [2] Ver importância dos fatores (Executive Summary EDA)")
        print("  [3] Ver Funções de Pertinência de todas as variáveis")
        print("  [4] Sair")

        escolha = input("\nEscolha uma opção (1/2/3/4): ").strip()

        if escolha == "1":
            resultado = interactive_mode()
            if resultado is not None:
                r, user_inputs = resultado
                ver = input("\nDeseja visualizar os gráficos de saída? (s/n): ").strip().lower()
                if ver == "s":
                    print("  Abrindo gráfico... (feche a janela para continuar)")
                    plot_inference_result(r, user_inputs)

        elif escolha == "2":
            print("\n  Gerando gráfico de importância dos fatores (EDA)...")
            plot_factor_importance()

        elif escolha == "3":
            print("\n  Gerando funções de pertinência de todos os 8 fatores...")
            print("  (Feche a janela do gráfico para continuar)")
            plot_membership_functions()

        elif escolha == "4":
            print("\nEncerrando o sistema. Até logo!\n")
            break

        else:
            print("\n  [!] Opção inválida. Tente novamente.")