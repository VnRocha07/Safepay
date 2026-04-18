import urllib.parse
import pandas as pd
from sklearn.ensemble import IsolationForest
import io

def process_excel(file_bytes_io) -> pd.DataFrame:
    try:
        df = pd.read_excel(file_bytes_io)
        
        df = df.dropna()
        if df.empty:
            raise ValueError("Documento vazio após limpezas.")
            
        df.columns = [str(c).lower().strip() for c in df.columns]
        
        orcam_col = [c for c in df.columns if 'orcamento' in c.replace('ç', 'c') or 'budget' in c]
        gasto_col = [c for c in df.columns if 'gasto' in c or 'despesa' in c]
        
        orcam_key = orcam_col[0] if orcam_col else None
        gasto_key = gasto_col[0] if gasto_col else None
        
        def extract_nums(val):
            import re
            s = str(val).lower().replace(' mil', '000').replace(',', '.')
            num = re.sub(r'[^\d.]', '', s)
            return float(num) if num else 0.0
            
        if orcam_key: df[orcam_key] = df[orcam_key].apply(extract_nums)
        if gasto_key: df[gasto_key] = df[gasto_key].apply(extract_nums)

        # Analise aprofundada por grupos (evita falsos positivos ancorados em valores absolutos)
        setor_col = [c for c in df.columns if 'setor' in c or 'area' in c or 'departamento' in c]
        motivo_col = [c for c in df.columns if 'motivo' in c or 'cargo' in c]
        
        setor_key = setor_col[0] if setor_col else None
        motivo_key = motivo_col[0] if motivo_col else None
        
        numeric_features = []
        
        # Proporcao simples do proprio gasto frente ao seu orcamento
        if orcam_key and gasto_key:
            df['perc_orcamento'] = df[gasto_key] / (df[orcam_key] + 1)
            numeric_features.append('perc_orcamento')
            
        # Calcular z-score (desvio padrao da media) para cada setor e motivo
        if setor_key and gasto_key:
            df['z_score_setor'] = df.groupby(setor_key)[gasto_key].transform(lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-5))
            numeric_features.append('z_score_setor')
            
        if motivo_key and gasto_key:
            df['z_score_motivo'] = df.groupby(motivo_key)[gasto_key].transform(lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-5))
            numeric_features.append('z_score_motivo')
        
        if not numeric_features:
            numeric_features = df.select_dtypes(include=['number']).columns.tolist()
            if not numeric_features:
                 raise ValueError("Nenhuma coluna numerica encontrada.")
                 
        # Preve 5% de anomalias (ja que temos aproximadamente 5 em 102 que corresponde a 0.05)
        model = IsolationForest(contamination=0.05, random_state=42)
        
        # Treina apenas com os recursos relativos (Z-Sores e Percentuais) ignorando quantia absoluta que distorce
        preds = model.fit_predict(df[numeric_features])
        scores = model.decision_function(df[numeric_features])
        
        df['escore_desvio'] = scores
        df['is_anomalia'] = preds == -1
        
        def categorizar_risco(row):
            if row['is_anomalia']:
                return "ALTO"
            elif row['escore_desvio'] < 0.05:
                return "MEDIO"
            return "BAIXO"
            
        df['grau_risco'] = df.apply(categorizar_risco, axis=1)
        
        # Limpar variaveis de suporte temporarias pra n poluir excel final
        cols_to_drop = [c for c in ['perc_orcamento', 'z_score_setor', 'z_score_motivo'] if c in df.columns]
        df = df.drop(columns=cols_to_drop)
        
        return df

    except Exception as e:
        raise ValueError(f"Falha de ML: {e}")
