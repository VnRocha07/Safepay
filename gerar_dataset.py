import pandas as pd
import random

def generate_test_data():
    setores = ['TI', 'RH', 'Marketing', 'Engenharia', 'Vendas', 'Operacoes']
    motivos = {
        'TI': ['Licencas Software', 'Servidores AWS', 'Equipamentos'],
        'RH': ['Folha Salarial', 'Beneficios', 'Treinamento'],
        'Marketing': ['Trafego Pago', 'Eventos', 'Branding da Marca'],
        'Engenharia': ['Pecas', 'Ferramentas de Medicao', 'Prototipagem'],
        'Vendas': ['Comissoes', 'Viagens Corporativas', 'Jantares com Clientes'],
        'Operacoes': ['Logistica', 'Manutencao Predial', 'Insumos Basicos']
    }
    orcamentos = {
        'TI': 150000,
        'RH': 500000,
        'Marketing': 80000,
        'Engenharia': 200000,
        'Vendas': 100000,
        'Operacoes': 300000
    }

    data = []
    
    # 97 linhas normais
    for i in range(1, 98):
        setor = random.choice(setores)
        motivo = random.choice(motivos[setor])
        orc = orcamentos[setor]
        
        # gasto normal entre 1% e 15% do orcamento, condizente
        gasto = round(random.uniform(0.01, 0.15) * orc, 2)
        
        # alguns casos especificos de folha salarial dentro do padrao normal da empresa
        if motivo == 'Folha Salarial':
            gasto = round(random.uniform(2000, 4500), 2)
            
        data.append({
            'ID': 1000 + i,
            'Setor': setor,
            'Motivo': motivo,
            'Orcamento_Anual': orc,
            'Gasto_Lancado': gasto
        })
        
    # 5 anomalias escondidas no meio 
    anomalias = [
        # Anomalia 1: Gasto com folha salarial muito diferente da media corporativa
        {'ID': 1098, 'Setor': 'RH', 'Motivo': 'Folha Salarial', 'Orcamento_Anual': 500000, 'Gasto_Lancado': 18500.00},
        # Anomalia 2: Gasto estourado de trafego pago 
        {'ID': 1099, 'Setor': 'Marketing', 'Motivo': 'Trafego Pago', 'Orcamento_Anual': 80000, 'Gasto_Lancado': 79000.00}, 
        # Anomalia 3: Servidor aws um pouco mais alto e fora do grupo comum
        {'ID': 1100, 'Setor': 'TI', 'Motivo': 'Servidores AWS', 'Orcamento_Anual': 150000, 'Gasto_Lancado': 65000.00},
        # Anomalia 4: Viagens de vendas que fogem do historico
        {'ID': 1101, 'Setor': 'Vendas', 'Motivo': 'Viagens Corporativas', 'Orcamento_Anual': 100000, 'Gasto_Lancado': 31000.00},
        # Anomalia 5: Insumos muito baixo e estranho pro setor
        {'ID': 1102, 'Setor': 'Operacoes', 'Motivo': 'Insumos Basicos', 'Orcamento_Anual': 300000, 'Gasto_Lancado': 40.00} 
    ]
    
    data.extend(anomalias)
    random.shuffle(data)
    
    df = pd.DataFrame(data)
    df.to_excel('dataset_teste.xlsx', index=False)
    print("Sucesso! O arquivo dataset_teste.xlsx foi gerado com 102 linhas, possuindo anomalias ocultas baseadas no Motivo.")

if __name__ == '__main__':
    generate_test_data()
