# dashboard/models.py

from django.db import models

class SimulacaoBurnout(models.Model):
    """
    Modelo para persistir os dados das simulações de burnout.
    Armazena tanto os inputs brutos quanto os resultados processados pelo motor fuzzy.
    """
    
    # Opções para a classificação de risco
    RISCO_CHOICES = [
        ('Baixo', 'Baixo'),
        ('Médio', 'Médio'),
        ('Alto', 'Alto'),
    ]

    # Identificação (pode ser um nome, matrícula ou anônimo)
    identificador_aluno = models.CharField(
        max_length=100, 
        verbose_name="Identificador do Aluno",
        help_text="Nome ou matrícula para acompanhamento acadêmico"
    )

    # --- INPUTS (Variáveis Independentes) ---
    stress_level = models.FloatField(verbose_name="Nível de Estresse")
    anxiety_score = models.FloatField(verbose_name="Score de Ansiedade")
    depression_score = models.FloatField(verbose_name="Score de Depressão")
    exam_pressure = models.FloatField(verbose_name="Pressão de Provas")
    study_hours = models.FloatField(verbose_name="Horas de Estudo/Dia")
    
    sleep_hours = models.FloatField(verbose_name="Horas de Sono")
    social_support = models.FloatField(verbose_name="Suporte Social")
    physical_activity = models.FloatField(verbose_name="Atividade Física/Semana")

    # --- OUTPUTS (Variáveis Dependentes do Motor Fuzzy) ---
    burnout_score = models.FloatField(verbose_name="Burnout Score")
    mental_health_index = models.FloatField(verbose_name="Índice de Saúde Mental")
    dropout_risk = models.FloatField(verbose_name="Risco de Evasão")
    
    risk_level = models.CharField(
        max_length=10, 
        choices=RISCO_CHOICES,
        verbose_name="Classificação de Risco"
    )

    # --- METADADOS ---
    data_simulacao = models.DateTimeField(auto_now_add=True, verbose_name="Data da Simulação")

    class Meta:
        verbose_name = "Simulação de Burnout"
        verbose_name_plural = "Simulações de Burnout"
        ordering = ['-data_simulacao']

    def __str__(self):
        return f"{self.identificador_aluno} - {self.risk_level} ({self.data_simulacao.strftime('%d/%m/%Y')})"