# dashboard/views.py

from django.shortcuts import render
from django.http import JsonResponse
import json
import sys
import os
from .models import SimulacaoBurnout

# Adicionar o diretório fuzzyf.py ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Importar a função de inferência fuzzy
try:
    from fuzzyf import run_inference
except ImportError:
    run_inference = None

def index(request):
    """
    Renderiza a página principal do Sistema Fuzzy (Dashboard SPA).
    O Django vai procurar o arquivo em: dashboard/templates/dashboard/index.html
    """
    return render(request, 'dashboard/index.html')


def fuzzy_inference(request):
    """
    Endpoint de Inferência Fuzzy.
    Recebe os 8 parâmetros via POST e executa fuzzyf.py para garantir consistência.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            if run_inference is None:
                return JsonResponse({
                    'status': 'erro',
                    'mensagem': 'Módulo fuzzyf não pôde ser carregado.'
                }, status=500)
            
            # Extrair os 8 parâmetros dos inputs
            stress_val = float(data.get('stress_level', 5.0))
            anxiety_val = float(data.get('anxiety_score', 5.0))
            depression_val = float(data.get('depression_score', 5.0))
            exam_val = float(data.get('exam_pressure', 5.0))
            study_val = float(data.get('study_hours_per_day', 5.0))
            sleep_val = float(data.get('sleep_hours', 6.0))
            support_val = float(data.get('social_support', 5.0))
            physical_val = float(data.get('physical_activity', 5.0))
            
            # Executar a inferência fuzzy (same código do fuzzyf.py)
            results = run_inference(
                stress_val=stress_val,
                anxiety_val=anxiety_val,
                depression_val=depression_val,
                exam_val=exam_val,
                study_val=study_val,
                sleep_val=sleep_val,
                support_val=support_val,
                physical_val=physical_val,
                verbose=False  # Não printa no console
            )
            
            # Retornar os resultados em JSON
            return JsonResponse({
                'status': 'sucesso',
                'burnout_score': results['burnout_score'],
                'mental_health_index': results['mental_health_index'],
                'dropout_risk': results['dropout_risk'],
                'risk_level': results['risk_level']
            })
            
        except Exception as e:
            return JsonResponse({
                'status': 'erro',
                'mensagem': f'Erro na inferência: {str(e)}'
            }, status=400)
    
    return JsonResponse({
        'status': 'erro',
        'mensagem': 'Apenas requisições POST são aceitas.'
    }, status=405)


def salvar_simulacao(request):
    """
    Endpoint (API) para receber os dados calculados pelo JavaScript no frontend
    e salvá-los no banco de dados para futuras análises acadêmicas.
    """
    if request.method == 'POST':
        try:
            # Pega os dados enviados pelo JavaScript (via fetch/AJAX)
            data = json.loads(request.body)
            
            # Salva no banco de dados usando o modelo que criamos
            simulacao = SimulacaoBurnout.objects.create(
                identificador_aluno=data.get('identificador_aluno', 'Anônimo'),
                
                # Inputs
                stress_level=data.get('stress_level', 0.0),
                anxiety_score=data.get('anxiety_score', 0.0),
                depression_score=data.get('depression_score', 0.0),
                exam_pressure=data.get('exam_pressure', 0.0),
                study_hours=data.get('study_hours', 0.0),
                sleep_hours=data.get('sleep_hours', 0.0),
                social_support=data.get('social_support', 0.0),
                physical_activity=data.get('physical_activity', 0.0),
                
                # Outputs do Fuzzy
                burnout_score=data.get('burnout_score', 0.0),
                mental_health_index=data.get('mental_health_index', 0.0),
                dropout_risk=data.get('dropout_risk', 0.0),
                risk_level=data.get('risk_level', 'Indefinido')
            )
            
            return JsonResponse({
                'status': 'sucesso', 
                'mensagem': 'Simulação salva com sucesso no banco de dados!'
            })
            
        except Exception as e:
            return JsonResponse({'status': 'erro', 'mensagem': str(e)}, status=400)
            
    return JsonResponse({'status': 'erro', 'mensagem': 'Apenas requisições POST são aceitas.'}, status=405)