"""
============================================================
 Sistema Fuzzy — Saúde Mental Estudantil & Burnout
============================================================
Baseado na Análise Exploratória: eda-mental-health-index-burnout-score-risk.ipynb

╔══════════════════════════════════════════════════════════╗
║  TOP RISK AMPLIFIERS (correlação positiva com burnout)   ║
║  1. stress_level        — nível de estresse   (r = +0.753)║
║  2. anxiety_score       — ansiedade           (r = +0.668)║
║  3. depression_score    — depressão           (r = +0.643)║
║  4. exam_pressure       — pressão de provas   (r = +0.434)║
║  5. study_hours_per_day — horas de estudo/dia (r = +0.335)║
╠══════════════════════════════════════════════════════════╣
║  TOP PROTECTIVE FACTORS (correlação negativa c/ burnout) ║
║  1. sleep_hours         — horas de sono       (r = -0.371)║
║  2. social_support      — suporte social      (r = -0.230)║
║  3. physical_activity   — atividade física    (r = -0.110)║
╠══════════════════════════════════════════════════════════╣
║  OUTPUTS                                                 ║
║  • burnout_score        (0=sem burnout, 10=burnout total)║
║  • mental_health_index  (0=péssima, 10=excelente)        ║
║  • dropout_risk         (0=sem risco, 10=risco máximo)   ║
╠══════════════════════════════════════════════════════════╣
║  Arquitetura: Sistema Mamdani, defuzz por centróide/MoM/SoM.║
║  MFs triangulares derivadas dos quantis do EDA ajustadas.║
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
stress      = ctrl.Antecedent(x, "stress_level")        # r = 0.753
anxiety     = ctrl.Antecedent(x, "anxiety_score")       # r = 0.668
depression  = ctrl.Antecedent(x, "depression_score")    # r = 0.643
exam_press  = ctrl.Antecedent(x, "exam_pressure")       # r = 0.434
study_hrs   = ctrl.Antecedent(x, "study_hours_per_day") # r = 0.335

# ── PROTECTIVE FACTORS (maior valor = maior proteção)
sleep       = ctrl.Antecedent(x, "sleep_hours")         # r = -0.371
support     = ctrl.Antecedent(x, "social_support")      # r = -0.230
physical    = ctrl.Antecedent(x, "physical_activity")   # r = -0.110

# ── OUTPUTS
burnout     = ctrl.Consequent(x, "burnout_score")
mh_index    = ctrl.Consequent(x, "mental_health_index")
dropout     = ctrl.Consequent(x, "dropout_risk")


# ─────────────────────────────────────────────────────────────────────
# 2. FUNÇÕES DE PERTINÊNCIA (MFs)
# ─────────────────────────────────────────────────────────────────────

# ── Risk Amplifiers: low / medium / high  (quanto mais alto, pior)
for var in [stress, anxiety, depression, exam_press, study_hrs]:
    var["low"]    = fuzz.trimf(x, [0.0, 0.0, 4.0])
    var["medium"] = fuzz.trimf(x, [2.5, 5.0, 7.5])
    var["high"]   = fuzz.trimf(x, [6.0, 10.0, 10.0])

# ── Protective Factors: poor / moderate / good  (quanto mais alto, melhor)
for var in [sleep, support, physical]:
    var["poor"]     = fuzz.trimf(x, [0.0, 0.0, 4.0])
    var["moderate"] = fuzz.trimf(x, [2.5, 5.0, 7.5])
    var["good"]     = fuzz.trimf(x, [6.0, 10.0, 10.0])

# ── Burnout Score (Apertando o "low" para forçar resultados mais próximos de 0)
burnout["low"]    = fuzz.trimf(x, [0.0, 0.0, 3.5])      
burnout["medium"] = fuzz.trimf(x, [2.0, 4.5, 6.5])      
burnout["high"]   = fuzz.trimf(x, [5.5, 7.5, 10.0]) 

# ── Mental Health Index (Puxando o "good" para forçar resultados maiores, ex: 8 a 9.8)
mh_index["poor"]     = fuzz.trimf(x, [0.0, 0.0, 5.0])  
mh_index["moderate"] = fuzz.trimf(x, [4.0, 6.5, 8.5])   
mh_index["good"]     = fuzz.trimf(x, [7.5, 10.0, 10.0])

# ── Dropout Risk (Como a maioria na planilha é zero ou quase zero, o "low" tem que ser muito estreito)
dropout["low"]    = fuzz.trimf(x, [0.0, 0.0, 2.0])      # cobre a grande massa ≤ 2
dropout["medium"] = fuzz.trimf(x, [1.0, 3.0, 5.0])      # transição entre 2 e 5
dropout["high"]   = fuzz.trimf(x, [4.0, 5.5, 10.0]) 

# ── Mudança de Método de Defuzzificação para atingir as "pontas" absolutas (0.0 e 10.0)
#burnout.defuzzify_method = 'som'   # Smallest of Maximum (traz o valor mais perto de 0)
#mh_index.defuzzify_method = 'mom'  # Mean of Maximum
#dropout.defuzzify_method = 'som'   # Smallest of Maximum


# ─────────────────────────────────────────────────────────────────────
# 3. BASE DE REGRAS
# ─────────────────────────────────────────────────────────────────────

# ════════════════════════════════════════════════════════════════
# 3A. BURNOUT SCORE
# ════════════════════════════════════════════════════════════════
rules_burnout = [
    # ── ALTO Burnout ─────────────────────────────────────────────
    ctrl.Rule(stress["high"] & anxiety["high"] & depression["high"], burnout["high"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & support["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & exam_press["high"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(anxiety["high"] & depression["high"] & study_hrs["high"], burnout["high"]),
    ctrl.Rule(stress["high"] & study_hrs["high"] & support["poor"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(anxiety["high"] & exam_press["high"] & physical["poor"], burnout["high"]),
    ctrl.Rule(depression["high"] & study_hrs["high"] & support["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & physical["poor"] & sleep["poor"], burnout["high"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & exam_press["high"] & physical["poor"], burnout["high"]),

    # ── MÉDIO Burnout ────────────────────────────────────────────
    ctrl.Rule(stress["high"] & anxiety["medium"] & sleep["moderate"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"], burnout["medium"]),
    ctrl.Rule(stress["medium"] & depression["medium"] & support["moderate"], burnout["medium"]),
    ctrl.Rule(exam_press["high"] & stress["medium"] & support["moderate"], burnout["medium"]),
    ctrl.Rule(study_hrs["high"] & anxiety["medium"] & sleep["moderate"], burnout["medium"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["moderate"], burnout["medium"]),
    ctrl.Rule(depression["medium"] & anxiety["medium"] & physical["moderate"], burnout["medium"]),
    ctrl.Rule(exam_press["high"] & study_hrs["high"] & stress["medium"], burnout["medium"]),
    ctrl.Rule(anxiety["medium"] & exam_press["medium"] & physical["poor"], burnout["medium"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["good"] & physical["poor"], burnout["medium"]),
    ctrl.Rule(depression["medium"] & sleep["moderate"], burnout["medium"]),
    ctrl.Rule(study_hrs["high"] & exam_press["high"] & anxiety["medium"], burnout["medium"]),

    # ── BAIXO Burnout ────────────────────────────────────────────
    ctrl.Rule(stress["low"] & sleep["good"] & support["good"] & physical["good"], burnout["low"]),
    ctrl.Rule(stress["low"] & anxiety["low"] & sleep["good"], burnout["low"]),
    ctrl.Rule(depression["low"] & stress["low"] & support["good"], burnout["low"]),
    ctrl.Rule(exam_press["low"] & study_hrs["low"] & stress["low"], burnout["low"]),
    ctrl.Rule(stress["medium"] & sleep["good"] & support["good"] & physical["good"], burnout["low"]),
    ctrl.Rule(stress["low"] & anxiety["low"] & depression["low"] & physical["good"], burnout["low"]),
    ctrl.Rule(stress["low"] & anxiety["low"], burnout["low"]),
    ctrl.Rule(depression["low"] & anxiety["low"] & physical["good"] & sleep["good"], burnout["low"]),

    # ── REGRAS DE COBERTURA GERAL (FALLBACK) ─────────────────────
    ctrl.Rule(stress["high"], burnout["high"]),
    ctrl.Rule(stress["medium"], burnout["medium"]),
    ctrl.Rule(stress["low"], burnout["low"]),
]

# ════════════════════════════════════════════════════════════════
# 3B. MENTAL HEALTH INDEX
# ════════════════════════════════════════════════════════════════
rules_mh = [
    # ── Índice BOM ───────────────────────────────────────────────
    ctrl.Rule(stress["low"] & anxiety["low"] & depression["low"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(stress["low"] & sleep["good"] & support["good"], mh_index["good"]),
    ctrl.Rule(anxiety["low"] & depression["low"] & physical["good"] & support["good"], mh_index["good"]),
    ctrl.Rule(stress["medium"] & sleep["good"] & support["good"] & anxiety["low"], mh_index["good"]),
    ctrl.Rule(stress["low"] & exam_press["low"] & sleep["good"] & physical["good"], mh_index["good"]),
    ctrl.Rule(depression["low"] & anxiety["low"] & study_hrs["medium"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(stress["low"] & anxiety["low"] & sleep["good"], mh_index["good"]),
    ctrl.Rule(exam_press["low"] & depression["low"] & support["good"] & physical["good"], mh_index["good"]),

    # ── Índice MODERADO ──────────────────────────────────────────
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["medium"] & depression["medium"] & support["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["good"], mh_index["moderate"]),
    ctrl.Rule(exam_press["high"] & study_hrs["high"] & sleep["moderate"] & support["moderate"], mh_index["moderate"]),
    ctrl.Rule(anxiety["medium"] & physical["moderate"] & sleep["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["low"] & sleep["poor"] & support["moderate"], mh_index["moderate"]),
    ctrl.Rule(depression["medium"] & study_hrs["medium"] & support["moderate"], mh_index["moderate"]),
    ctrl.Rule(stress["high"] & sleep["moderate"] & support["good"], mh_index["moderate"]),
    ctrl.Rule(anxiety["high"] & sleep["good"] & support["good"] & depression["low"], mh_index["moderate"]),
    ctrl.Rule(exam_press["medium"] & study_hrs["medium"] & physical["moderate"], mh_index["moderate"]),
    ctrl.Rule(depression["low"] & stress["medium"], mh_index["moderate"]),
    ctrl.Rule(physical["good"] & stress["medium"] & anxiety["medium"], mh_index["moderate"]),

    # ── Índice RUIM ──────────────────────────────────────────────
    ctrl.Rule(stress["high"] & anxiety["high"] & depression["high"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(depression["high"] & support["poor"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & depression["high"] & support["poor"], mh_index["poor"]),
    ctrl.Rule(anxiety["high"] & depression["high"] & physical["poor"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(stress["high"] & exam_press["high"] & study_hrs["high"] & sleep["poor"], mh_index["poor"]),
    ctrl.Rule(depression["high"] & study_hrs["high"] & physical["poor"], mh_index["poor"]),

    # ── REGRAS DE COBERTURA GERAL (FALLBACK) ─────────────────────
    ctrl.Rule(stress["high"], mh_index["poor"]),
    ctrl.Rule(stress["medium"], mh_index["moderate"]),
    ctrl.Rule(stress["low"], mh_index["good"]),
]

# ════════════════════════════════════════════════════════════════
# 3C. DROPOUT RISK
# ════════════════════════════════════════════════════════════════
rules_dropout = [
    # ── ALTO Risco de Evasão ──────────────────────────────────────
    ctrl.Rule(stress["high"] & anxiety["high"] & depression["high"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(stress["high"] & support["poor"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(depression["high"] & anxiety["high"] & support["poor"], dropout["high"]),
    ctrl.Rule(exam_press["high"] & study_hrs["high"] & stress["high"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(stress["high"] & depression["high"] & physical["poor"] & sleep["poor"], dropout["high"]),
    ctrl.Rule(anxiety["high"] & exam_press["high"] & support["poor"] & study_hrs["high"], dropout["high"]),
    ctrl.Rule(stress["high"] & anxiety["high"] & support["poor"] & physical["poor"], dropout["high"]),

    # ── MÉDIO Risco de Evasão ─────────────────────────────────────
    ctrl.Rule(stress["high"] & sleep["moderate"] & support["moderate"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & anxiety["medium"] & sleep["poor"], dropout["medium"]),
    ctrl.Rule(depression["medium"] & support["moderate"] & exam_press["high"], dropout["medium"]),
    ctrl.Rule(exam_press["high"] & study_hrs["high"] & sleep["moderate"], dropout["medium"]),
    ctrl.Rule(stress["medium"] & depression["medium"] & support["poor"], dropout["medium"]),
    ctrl.Rule(anxiety["medium"] & study_hrs["high"] & sleep["poor"], dropout["medium"]),
    ctrl.Rule(stress["high"] & sleep["good"] & support["moderate"] & anxiety["medium"], dropout["medium"]),
    ctrl.Rule(exam_press["medium"] & stress["medium"] & physical["poor"], dropout["medium"]),
    ctrl.Rule(depression["medium"], dropout["medium"]),

    # ── BAIXO Risco de Evasão ─────────────────────────────────────
    ctrl.Rule(stress["low"] & anxiety["low"] & sleep["good"] & support["good"], dropout["low"]),
    ctrl.Rule(stress["low"] & depression["low"] & support["good"] & physical["good"], dropout["low"]),
    ctrl.Rule(exam_press["low"] & study_hrs["low"] & sleep["good"], dropout["low"]),
    ctrl.Rule(stress["medium"] & sleep["good"] & support["good"] & anxiety["low"], dropout["low"]),
    ctrl.Rule(stress["low"] & anxiety["low"] & sleep["moderate"] & support["moderate"], dropout["low"]),
    ctrl.Rule(depression["low"] & anxiety["low"] & physical["good"] & sleep["good"], dropout["low"]),
    ctrl.Rule(stress["low"] & sleep["good"], dropout["low"]),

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
    """Classifica o nível de risco com base no burnout score (Ajustado para os dados)."""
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

    for k, v in inputs.items(): burnout_sim.input[k] = v
    burnout_sim.compute()
    results["burnout_score"] = round(burnout_sim.output["burnout_score"], 3)

    for k, v in inputs.items(): mh_sim.input[k] = v
    mh_sim.compute()
    results["mental_health_index"] = round(mh_sim.output["mental_health_index"], 3)

    for k, v in inputs.items(): dropout_sim.input[k] = v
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
        print(f"    Stress Level        : {inputs['stress_level']:.1f} / 10  [r = 0.753]")
        print(f"    Anxiety Score       : {inputs['anxiety_score']:.1f} / 10  [r = 0.668]")
        print(f"    Depression Score    : {inputs['depression_score']:.1f} / 10  [r = 0.643]")
        print(f"    Exam Pressure       : {inputs['exam_pressure']:.1f} / 10  [r = 0.434]")
        print(f"    Study Hours/Day     : {inputs['study_hours_per_day']:.1f} / 10  [r = 0.335]")
        print("  🛡️  PROTECTIVE FACTORS (Fatores Protetores):")
        print(f"    Sleep Hours         : {inputs['sleep_hours']:.1f} / 10  [r = -0.371]")
        print(f"    Social Support      : {inputs['social_support']:.1f} / 10  [r = -0.230]")
        print(f"    Physical Activity   : {inputs['physical_activity']:.1f} / 10  [r = -0.110]")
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
        "stress_level\n(Risk Amp. #1 r = 0.753)":
            (stress, risk_terms, risk_labels, risk_colors),
        "anxiety_score\n(Risk Amp. #2 r = 0.668)":
            (anxiety, risk_terms, risk_labels, risk_colors),
        "depression_score\n(Risk Amp. #3 r = 0.643)":
            (depression, risk_terms, risk_labels, risk_colors),
        "exam_pressure\n(Risk Amp. #4 r = 0.434)":
            (exam_press, risk_terms, risk_labels, risk_colors),
        "study_hours_per_day\n(Risk Amp. #5 r = 0.335)":
            (study_hrs, risk_terms, risk_labels, risk_colors),
        "sleep_hours\n(Protective #1 r = -0.371)":
            (sleep, prot_terms, prot_labels, prot_colors),
        "social_support\n(Protective #2 r = -0.230)":
            (support, prot_terms, prot_labels, prot_colors),
        "physical_activity\n(Protective #3 r = -0.110)":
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
        "Sleep Hours":       0.371,
        "Social Support":    0.230,
        "Physical Activity": 0.110,
    }
    risk_amp = {
        "Stress Level":        0.753,
        "Anxiety Score":       0.668,
        "Depression Score":    0.643,
        "Exam Pressure":       0.434,
        "Study Hours Per Day": 0.335,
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