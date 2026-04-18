# dashboard/admin.py

from django.contrib import admin

# Quando criares modelos no futuro (ex: para guardar as simulações),
# deves importá-los aqui. Exemplo:
# from .models import SimulacaoBurnout

# Alterar o cabeçalho do painel de administração do Django para ficar mais profissional
admin.site.site_header = "Administração - FuzzyBurnout"
admin.site.site_title = "Portal FuzzyBurnout"
admin.site.index_title = "Gestão do Sistema de Inferência"

# ------------------------------------------------------------------------
# EXEMPLO DE COMO REGISTAR UM MODELO NO FUTURO
# ------------------------------------------------------------------------
# Se no ficheiro models.py tu criares uma tabela chamada 'SimulacaoBurnout', 
# usarias o código abaixo para a registar e formatar a visualização no painel:
#
# @admin.register(SimulacaoBurnout)
# class SimulacaoBurnoutAdmin(admin.ModelAdmin):
#     # Quais colunas mostrar na lista
#     list_display = ('aluno_id', 'stress', 'ansiedade', 'burnout_score', 'risk_level', 'data_simulacao')
#     
#     # Filtros laterais
#     list_filter = ('risk_level', 'data_simulacao')
#     
#     # Barra de pesquisa
#     search_fields = ('aluno_id', 'risk_level')
#     
#     # Apenas leitura para não alterarem os resultados fuzzy
#     readonly_fields = ('burnout_score', 'mental_health_index', 'dropout_risk', 'risk_level')