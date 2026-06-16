import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler


def process_excel(file_bytes_io) -> pd.DataFrame:
    """
    Pipeline de detecção de anomalias financeiras v2.
    
    Camadas:
    1. Feature Engineering enriquecido (z-scores, ranks, desvios, log)
    2. Normalização global (StandardScaler)
    3. Ensemble: Isolation Forest + Local Outlier Factor
    4. Limiar dinâmico via IQR (adaptativo ao tamanho do dataset)
    """
    try:
        df = pd.read_excel(file_bytes_io)

        df = df.dropna()
        if df.empty:
            raise ValueError("Documento vazio após limpezas.")

        df.columns = [str(c).lower().strip() for c in df.columns]

        # ==============================================================
        # DETECCAO AUTOMATICA DE COLUNAS
        # ==============================================================
        orcam_col = [c for c in df.columns if 'orcamento' in c.replace('ç', 'c') or 'budget' in c]
        gasto_col = [c for c in df.columns if 'gasto' in c or 'despesa' in c]
        setor_col = [c for c in df.columns if 'setor' in c or 'area' in c or 'departamento' in c]
        motivo_col = [c for c in df.columns if 'motivo' in c or 'cargo' in c]

        orcam_key = orcam_col[0] if orcam_col else None
        gasto_key = gasto_col[0] if gasto_col else None
        setor_key = setor_col[0] if setor_col else None
        motivo_key = motivo_col[0] if motivo_col else None

        import re
        def extract_nums(val):
            s = str(val).lower().replace(' mil', '000').replace(',', '.')
            num = re.sub(r'[^\d.]', '', s)
            return float(num) if num else 0.0

        if orcam_key:
            df[orcam_key] = df[orcam_key].apply(extract_nums)
        if gasto_key:
            df[gasto_key] = df[gasto_key].apply(extract_nums)

        # ==============================================================
        # CAMADA 1: FEATURE ENGINEERING ENRIQUECIDO
        # ==============================================================
        numeric_features = []

        # --- Features existentes (melhoradas) ---

        # Proporção gasto/orçamento
        if orcam_key and gasto_key:
            df['perc_orcamento'] = df[gasto_key] / (df[orcam_key] + 1)
            numeric_features.append('perc_orcamento')

        # Z-Score por setor (quão fora da média do grupo)
        if setor_key and gasto_key:
            df['z_score_setor'] = df.groupby(setor_key)[gasto_key].transform(
                lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-5)
            )
            numeric_features.append('z_score_setor')

        # Z-Score por motivo/cargo
        if motivo_key and gasto_key:
            df['z_score_motivo'] = df.groupby(motivo_key)[gasto_key].transform(
                lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-5)
            )
            numeric_features.append('z_score_motivo')

        # --- Features NOVAS ---

        # Desvio absoluto do orçamento (quanto estourou em %)
        if orcam_key and gasto_key:
            df['desvio_orcamento'] = (df[gasto_key] - df[orcam_key]) / (df[orcam_key] + 1)
            numeric_features.append('desvio_orcamento')

        # Rank percentual do gasto dentro do setor (0.0 = menor, 1.0 = maior)
        if setor_key and gasto_key:
            df['rank_setor'] = df.groupby(setor_key)[gasto_key].transform(
                lambda x: x.rank(pct=True)
            )
            numeric_features.append('rank_setor')

        # Log do gasto (comprime extremos, melhora distribuicao)
        if gasto_key:
            df['log_gasto'] = np.log1p(df[gasto_key])
            numeric_features.append('log_gasto')

        # Razao do gasto em relacao a media global
        if gasto_key:
            media_global = df[gasto_key].mean()
            df['ratio_media_global'] = df[gasto_key] / (media_global + 1e-5)
            numeric_features.append('ratio_media_global')

        # Fallback: se nenhuma feature engenheirada foi criada, usar colunas numéricas brutas
        if not numeric_features:
            numeric_features = df.select_dtypes(include=['number']).columns.tolist()
            if not numeric_features:
                raise ValueError("Nenhuma coluna numérica encontrada.")

        # ==============================================================
        # CAMADA 2: NORMALIZACAO GLOBAL (StandardScaler)
        # ==============================================================
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(df[numeric_features])

        # ==============================================================
        # CAMADA 3: ENSEMBLE — Isolation Forest + LOF
        # ==============================================================

        # Modelo 1: Isolation Forest (detecçao global de isolamento)
        iso_forest = IsolationForest(contamination="auto", random_state=42, n_estimators=200)
        iso_forest.fit(X_scaled)
        scores_if = iso_forest.decision_function(X_scaled)

        # Modelo 2: Local Outlier Factor (detecçao local de densidade)
        n_neighbors = min(20, max(5, len(df) // 10))  # Adapta ao tamanho do dataset
        lof = LocalOutlierFactor(n_neighbors=n_neighbors, contamination="auto", novelty=False)
        preds_lof = lof.fit_predict(X_scaled)
        scores_lof = lof.negative_outlier_factor_

        # Normalizar scores de ambos os modelos para [0, 1] para poder combinar
        def normalize_scores(scores):
            s_min, s_max = scores.min(), scores.max()
            if s_max - s_min < 1e-10:
                return np.zeros_like(scores)
            return (scores - s_min) / (s_max - s_min)

        scores_if_norm = normalize_scores(scores_if)
        scores_lof_norm = normalize_scores(scores_lof)

        # Score combinado (media ponderada: IF tem peso 0.6, LOF tem peso 0.4)
        combined_scores = 0.6 * scores_if_norm + 0.4 * scores_lof_norm

        # ==============================================================
        # CAMADA 4: LIMIAR DINAMICO VIA IQR
        # ==============================================================
        # Quanto MENOR o score combinado, MAIS anomalo

        Q1 = np.percentile(combined_scores, 25)
        Q3 = np.percentile(combined_scores, 75)
        IQR = Q3 - Q1

        # Fator 2.0 = equilibrado (aprovado pelo usuario)
        FATOR_SENSIBILIDADE = 2.0
        threshold = Q1 - FATOR_SENSIBILIDADE * IQR

        # Garantir que o threshold nao seja negativo (evita marcar tudo)
        threshold = max(threshold, 0.0)

        is_anomalia = combined_scores < threshold

        # Guardar scores para classificacao de risco
        df['escore_desvio'] = combined_scores

        # ==============================================================
        # CAMADA 5: CLASSIFICACAO DE RISCO MELHORADA
        # ==============================================================
        median_score = np.median(combined_scores)

        def categorizar_risco(row):
            score = row['escore_desvio']
            if score < threshold:
                return "ALTO"
            elif score < median_score:
                return "MEDIO"
            return "BAIXO"

        df['is_anomalia'] = is_anomalia
        df['grau_risco'] = df.apply(categorizar_risco, axis=1)

        # ==============================================================
        # LIMPEZA: Remover features temporarias do output
        # ==============================================================
        temp_cols = [
            'perc_orcamento', 'z_score_setor', 'z_score_motivo',
            'desvio_orcamento', 'rank_setor', 'log_gasto', 'ratio_media_global'
        ]
        cols_to_drop = [c for c in temp_cols if c in df.columns]
        df = df.drop(columns=cols_to_drop)

        # Log de diagnostico no terminal
        n_anomalias = int(is_anomalia.sum())
        print(f"[Safepay ML] {len(df)} registros | {len(numeric_features)} features | "
              f"Threshold={threshold:.4f} | Anomalias={n_anomalias} ({n_anomalias/len(df)*100:.2f}%)")

        return df

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise ValueError(f"Falha de ML: {e}")
