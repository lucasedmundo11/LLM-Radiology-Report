"""Análise estatística: detecção de erros, comparação entre pares, concordância e estabilidade."""
from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import cohen_kappa_score, roc_auc_score
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.proportion import proportion_confint

from . import config
from .prompts import ITEM_TO_ERROR, ITEMS, SCORES

Z = stats.norm.ppf(0.975)


# --------------------------------------------------------------------------- carga

def load_results(run_dir: Path, eval_set: pd.DataFrame) -> pd.DataFrame:
    """Concatena os JSONL de todos os modelos de `run_dir` e junta com o conjunto de avaliação."""
    frames = [pd.read_json(p, lines=True) for p in sorted(Path(run_dir).glob("*.jsonl"))]
    if not frames:
        raise FileNotFoundError(run_dir)
    res = pd.concat(frames, ignore_index=True)
    meta = eval_set[["item_id", "note_id", "modality", "variant", "error_type", "label"]]
    return res.merge(meta, on="item_id", how="inner")


# --------------------------------------------------------------------------- IC e testes

def wilson(k: int, n: int) -> tuple[float, float, float]:
    if n == 0:
        return (np.nan, np.nan, np.nan)
    lo, hi = proportion_confint(k, n, method="wilson")
    return k / n, lo, hi


def _midrank(x: np.ndarray) -> np.ndarray:
    return stats.rankdata(x)


def delong_cov(y: np.ndarray, scores: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """AUCs e matriz de covariância de DeLong (Sun & Xu, 2014) para k scores correlacionados."""
    y = np.asarray(y).astype(bool)
    pos, neg = np.where(y)[0], np.where(~y)[0]
    m, n = len(pos), len(neg)
    k = len(scores)
    aucs, v01, v10 = np.zeros(k), np.zeros((k, m)), np.zeros((k, n))
    for r, s in enumerate(scores):
        s = np.asarray(s, float)
        tx, ty, tz = _midrank(s[pos]), _midrank(s[neg]), _midrank(np.concatenate([s[pos], s[neg]]))
        aucs[r] = (tz[:m].sum() - m * (m + 1) / 2) / (m * n)
        v01[r] = (tz[:m] - tx) / n
        v10[r] = 1.0 - (tz[m:] - ty) / m
    s01 = np.atleast_2d(np.cov(v01))
    s10 = np.atleast_2d(np.cov(v10))
    return aucs, s01 / m + s10 / n


def auc_ci(y, s) -> tuple[float, float, float]:
    a, cov = delong_cov(y, [s])
    se = float(np.sqrt(cov[0, 0]))
    return a[0], max(0.0, a[0] - Z * se), min(1.0, a[0] + Z * se)


def delong_test(y, s1, s2) -> tuple[float, float]:
    """Diferença de AUC (s2 − s1) e p-valor bicaudal."""
    a, cov = delong_cov(y, [s1, s2])
    var = cov[0, 0] + cov[1, 1] - 2 * cov[0, 1]
    d = a[1] - a[0]
    if var <= 0:
        return d, 1.0
    return d, 2 * stats.norm.sf(abs(d) / np.sqrt(var))


# --------------------------------------------------------------------------- tabelas

def detection_table(res: pd.DataFrame) -> pd.DataFrame:
    """Tab. 2 — por modelo: parse, Se, Esp, F1, AUROC (com IC95%) e discriminação pareada."""
    rows = []
    for model, g in res.groupby("model", sort=False):
        ok = g[g.parse_ok.astype(bool)]
        pos, neg = ok[ok.label == 1], ok[ok.label == 0]
        se = wilson(int(pos.has_error.astype(bool).sum()), len(pos))
        sp = wilson(int((~neg.has_error.astype(bool)).sum()), len(neg))
        tp, fp = se[0] * len(pos), (1 - sp[0]) * len(neg)
        prec = tp / (tp + fp) if tp + fp else np.nan
        f1 = 2 * prec * se[0] / (prec + se[0]) if prec + se[0] else np.nan
        auc = auc_ci(ok.label.values, ok.score.astype(float).values) if ok.label.nunique() == 2 else (np.nan,) * 3
        # discriminação pareada: P(score perturbado > score original do MESMO laudo); empates = 0,5
        w = ok.pivot_table(index="note_id", columns="variant", values="score", aggfunc="first").dropna()
        pair = ((w.perturbado > w.original) + 0.5 * (w.perturbado == w.original)).mean() if len(w) else np.nan
        rows.append({"model": model, "n": len(g), "parse_ok": len(ok) / len(g),
                     "sens": se[0], "sens_lo": se[1], "sens_hi": se[2],
                     "spec": sp[0], "spec_lo": sp[1], "spec_hi": sp[2], "f1": f1,
                     "auroc": auc[0], "auroc_lo": auc[1], "auroc_hi": auc[2], "paired_discrim": pair})
    return pd.DataFrame(rows)


def by_error_type(res: pd.DataFrame) -> pd.DataFrame:
    """Fig. 1 — por modelo × tipo de erro: Se (qualquer alerta) e Se do tipo correto (localização)."""
    pert = res[(res.label == 1) & res.parse_ok.astype(bool)].copy()
    err_to_item = {v: k for k, v in ITEM_TO_ERROR.items()}

    def typed(r):
        item = err_to_item[r.error_type]
        v = r.get(item)
        return bool(v) if v is not None and not (isinstance(v, float) and np.isnan(v)) else np.nan

    pert["typed_hit"] = pert.apply(typed, axis=1)
    out = pert.groupby(["model", "error_type"]).agg(
        n=("has_error", "size"), sens=("has_error", lambda s: s.astype(bool).mean()),
        typed_sens=("typed_hit", "mean")).reset_index()
    return out


def by_modality(res: pd.DataFrame) -> pd.DataFrame:
    ok = res[res.parse_ok.astype(bool)]
    rows = []
    for (m, mod), g in ok.groupby(["model", "modality"]):
        auc = roc_auc_score(g.label, g.score.astype(float)) if g.label.nunique() == 2 else np.nan
        rows.append({"model": m, "modality": mod, "auroc": auc,
                     "sens": g[g.label == 1].has_error.astype(bool).mean(),
                     "spec": 1 - g[g.label == 0].has_error.astype(bool).mean()})
    return pd.DataFrame(rows)


def pair_tests(res: pd.DataFrame, pairs=config.PAIRS) -> pd.DataFrame:
    """Tab. 3 — geral × especializado: McNemar exato (acerto por item) e DeLong (AUROC), Bonferroni."""
    rows = []
    for a, b in pairs:
        ga = res[(res.model == a) & res.parse_ok.astype(bool)].set_index("item_id")
        gb = res[(res.model == b) & res.parse_ok.astype(bool)].set_index("item_id")
        ids = ga.index.intersection(gb.index)
        if len(ids) == 0:
            continue
        ga, gb = ga.loc[ids], gb.loc[ids]
        ca = ga.has_error.astype(bool) == ga.label.astype(bool)
        cb = gb.has_error.astype(bool) == gb.label.astype(bool)
        tab = [[int((ca & cb).sum()), int((ca & ~cb).sum())], [int((~ca & cb).sum()), int((~ca & ~cb).sum())]]
        p_mc = mcnemar(tab, exact=True).pvalue
        d_auc, p_auc = delong_test(ga.label.values, ga.score.astype(float).values, gb.score.astype(float).values)
        rows.append({"geral": a, "especializado": b, "n": len(ids), "acc_geral": ca.mean(), "acc_espec": cb.mean(),
                     "b_so_geral": tab[0][1], "c_so_espec": tab[1][0], "p_mcnemar": p_mc,
                     "delta_auroc": d_auc, "p_delong": p_auc})
    out = pd.DataFrame(rows)
    if len(out):
        k = len(out) * 2
        out["p_mcnemar_bonf"] = (out.p_mcnemar * k).clip(upper=1)
        out["p_delong_bonf"] = (out.p_delong * k).clip(upper=1)
    return out


def krippendorff_alpha(res: pd.DataFrame, score: str = "consistency", only_originals: bool = True) -> float:
    import krippendorff
    d = res[res.parse_ok.astype(bool)]
    if only_originals:
        d = d[d.label == 0]
    w = d.pivot_table(index="model", columns="item_id", values=score, aggfunc="first")
    w = w.dropna(how="all")
    if len(w) < 2:
        return np.nan
    return float(krippendorff.alpha(reliability_data=w.values.astype(float), level_of_measurement="ordinal"))


def agreement_table(res: pd.DataFrame) -> pd.DataFrame:
    """Tab. 4a — κ de Cohen par a par em has_error (todos os itens)."""
    d = res[res.parse_ok.astype(bool)].pivot_table(index="item_id", columns="model", values="has_error",
                                                    aggfunc="first")
    models = list(d.columns)
    k = pd.DataFrame(np.eye(len(models)), index=models, columns=models)
    for a, b in combinations(models, 2):
        x = d[[a, b]].dropna().astype(bool)
        k.loc[a, b] = k.loc[b, a] = cohen_kappa_score(x[a], x[b]) if len(x) else np.nan
    return k


def stability_table(res_v1: pd.DataFrame, res_para: pd.DataFrame) -> pd.DataFrame:
    """Tab. 4b — teste-reteste com prompt parafraseado: κ em has_error e Spearman no score."""
    rows = []
    for m, gp in res_para.groupby("model"):
        g1 = res_v1[res_v1.model == m].set_index("item_id")
        gp = gp.set_index("item_id")
        ids = g1.index.intersection(gp.index)
        a, b = g1.loc[ids], gp.loc[ids]
        ok = a.parse_ok.astype(bool) & b.parse_ok.astype(bool)
        a, b = a[ok], b[ok]
        rows.append({"model": m, "n": int(ok.sum()),
                     "agree": (a.has_error.astype(bool) == b.has_error.astype(bool)).mean(),
                     "kappa": cohen_kappa_score(a.has_error.astype(bool), b.has_error.astype(bool)),
                     "spearman_score": stats.spearmanr(a.score, b.score).statistic})
    return pd.DataFrame(rows)


def convergent_validity(res: pd.DataFrame, metrics: pd.DataFrame) -> pd.DataFrame:
    """Spearman entre notas do LLM (originais) e métricas determinísticas do mesmo laudo."""
    d = res[(res.label == 0) & res.parse_ok.astype(bool)].merge(
        metrics[["note_id", "hedges_per_100w", "flesch", "n_core_sections", "impression_words"]], on="note_id")
    rows = []
    for m, g in d.groupby("model"):
        for llm_col, det_col in [("language", "hedges_per_100w"), ("language", "flesch"),
                                 ("impression_quality", "impression_words"), ("consistency", "n_core_sections")]:
            x = g[[llm_col, det_col]].dropna()
            if len(x) > 10 and x[llm_col].nunique() > 1:
                r = stats.spearmanr(x[llm_col], x[det_col])
                rows.append({"model": m, "llm": llm_col, "det": det_col, "rho": r.statistic, "p": r.pvalue, "n": len(x)})
    return pd.DataFrame(rows)


def cost_table(res: pd.DataFrame) -> pd.DataFrame:
    # mediana: robusta a pausas do sistema (ex.: suspensão da máquina inflando o tempo de parede de 1–2 itens)
    return res.groupby("model").agg(s_per_report=("wall_seconds", "median"), gen_s=("gen_seconds", "median"),
                                    out_tokens=("output_tokens", "median"),
                                    prompt_tokens=("prompt_tokens", "median")).reset_index()


def power_table() -> pd.DataFrame:
    """Cálculo amostral usado na metodologia (reproduz os números do artigo)."""
    zb = stats.norm.ppf(0.8)
    rows = []
    for p in (0.7, 0.8, 0.9):
        rows.append({"analise": f"IC95 proporção p={p}", "n_para_±5pp": int(np.ceil(Z**2 * p * (1 - p) / 0.05**2)),
                     "meia_largura_n300_pp": 100 * Z * np.sqrt(p * (1 - p) / 300),
                     "meia_largura_n60_pp": 100 * Z * np.sqrt(p * (1 - p) / 60)})
    zB = stats.norm.ppf(1 - 0.05 / 12)
    for pd_, d in [(0.2, 0.1)]:
        n = (Z * np.sqrt(pd_) + zb * np.sqrt(pd_ - d**2)) ** 2 / d**2
        nB = (zB * np.sqrt(pd_) + zb * np.sqrt(pd_ - d**2)) ** 2 / d**2
        rows.append({"analise": f"McNemar Δ={d}, discordância={pd_}, poder 80%", "n": round(n), "n_bonferroni6": round(nB)})
    return pd.DataFrame(rows)


def simulated_sanity(eval_set: pd.DataFrame, seed: int = config.SEED) -> pd.DataFrame:
    """Sanidade: juiz aleatório (AUROC≈0,5) e oráculo (AUROC=1) passando pelo mesmo código."""
    rng = np.random.default_rng(seed)
    base = eval_set[["item_id"]].copy()
    rand = base.assign(model="random", parse_ok=True, score=rng.random(len(base)))
    rand["has_error"] = rand.score > 0.5
    orac = base.assign(model="oracle", parse_ok=True, score=eval_set.label.values.astype(float),
                       has_error=eval_set.label.values.astype(bool))
    for d in (rand, orac):
        for k in ITEMS:
            d[k] = None
        for k in SCORES:
            d[k] = None
    res = pd.concat([rand, orac]).merge(eval_set[["item_id", "note_id", "modality", "variant", "error_type", "label"]],
                                        on="item_id")
    return detection_table(res)


def by_length(res: pd.DataFrame, eval_set: pd.DataFrame, bins: int = 3) -> pd.DataFrame:
    """AUROC e Se/Esp por tercil de tamanho do laudo ORIGINAL (viés de comprimento)."""
    orig_len = eval_set[eval_set.variant == "original"].set_index("note_id").text.str.len()
    tercil = pd.qcut(orig_len, bins, labels=[f"T{i+1}" for i in range(bins)])
    d = res[res.parse_ok.astype(bool)].assign(tercil=lambda x: x.note_id.map(tercil))
    rows = []
    for (m, t), g in d.groupby(["model", "tercil"], observed=True):
        rows.append({"model": m, "tercil": t, "n": len(g),
                     "auroc": roc_auc_score(g.label, g.score.astype(float)) if g.label.nunique() == 2 else np.nan,
                     "sens": g[g.label == 1].has_error.astype(bool).mean(),
                     "spec": 1 - g[g.label == 0].has_error.astype(bool).mean()})
    out = pd.DataFrame(rows)
    out.attrs["limites_caracteres"] = orig_len.groupby(tercil, observed=True).agg(["min", "max"]).to_dict("index")
    return out


def detectability_ceiling(audit: pd.DataFrame) -> pd.DataFrame:
    """Teto de detectabilidade por tipo de erro, a partir da auditoria das perturbações."""
    rows = [{"error_type": "lateralidade", "detectavel": audit.side_in_findings.dropna().astype(bool).mean()},
            {"error_type": "omissao", "detectavel": audit.omitted_supported_by_findings.dropna().astype(bool).mean()},
            {"error_type": "insercao", "detectavel": 1.0}, {"error_type": "ortografia", "detectavel": 1.0},
            {"error_type": "outros", "detectavel": 1.0}]
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- robustez (análise adversarial, docs/06)

FUNCTIONAL_LLMS = ["huatuo-grader-8b", "gemma3-4b", "phi3.5-mini", "mediphi-clinical", "qwen3-8b"]


def add_ensemble(res: pd.DataFrame, members=FUNCTIONAL_LLMS, name: str = "ensemble-5") -> pd.DataFrame:
    """Juiz combinado: score = média dos ranks percentuais dos membros; has_error = voto da maioria.
    Membros fixados a priori (LLMs com AUROC > baseline); MedGemma e Prometheus ficam de fora por estarem no acaso."""
    ok = res[res.parse_ok.astype(bool) & res.model.isin(members)]
    sc = ok.pivot_table(index="item_id", columns="model", values="score", aggfunc="first").dropna()
    he = ok.pivot_table(index="item_id", columns="model", values="has_error", aggfunc="first").loc[sc.index]
    meta = res.drop_duplicates("item_id").set_index("item_id").loc[sc.index,
                                                                   ["note_id", "modality", "variant", "error_type", "label"]]
    ens = meta.assign(model=name, score=sc.rank(pct=True).mean(axis=1),
                      has_error=he.astype(float).sum(axis=1) > len(members) / 2, parse_ok=True).reset_index()
    return pd.concat([res, ens], ignore_index=True)


def cluster_bootstrap_auc(res: pd.DataFrame, B: int = 1000, seed: int = config.SEED) -> pd.DataFrame:
    """IC95% do AUROC reamostrando LAUDOS (cada laudo contribui com o original e o perturbado),
    respeitando a dependência do desenho pareado que o DeLong ignora."""
    rng = np.random.default_rng(seed)
    rows = []
    for m, g in res[res.parse_ok.astype(bool)].groupby("model", sort=False):
        by = {n: x for n, x in g.groupby("note_id")}
        notes = np.array(list(by))
        y_n = [by[n].label.values for n in notes]
        s_n = [by[n].score.astype(float).values for n in notes]
        boots = []
        for _ in range(B):
            ix = rng.integers(0, len(notes), len(notes))
            y, s = np.concatenate([y_n[i] for i in ix]), np.concatenate([s_n[i] for i in ix])
            if len(set(y)) == 2:
                boots.append(roc_auc_score(y, s))
        rows.append({"model": m, "auroc": roc_auc_score(g.label, g.score.astype(float)),
                     "boot_lo": np.percentile(boots, 2.5), "boot_hi": np.percentile(boots, 97.5)})
    return pd.DataFrame(rows)


def sens_at_spec(res: pd.DataFrame, target: float = 0.90) -> pd.DataFrame:
    """Se no limiar mais baixo que garante Esp ≥ alvo (ponto de operação comparável entre modelos)."""
    rows = []
    for m, g in res[res.parse_ok.astype(bool)].groupby("model", sort=False):
        neg, pos = g[g.label == 0].score.astype(float), g[g.label == 1].score.astype(float)
        cands = np.unique(np.concatenate([neg.values, [neg.max() + 1]]))
        thr = next(t for t in cands if (neg <= t).mean() >= target)  # flag = score > thr
        rows.append({"model": m, "thr": thr, "spec": (neg <= thr).mean(), "sens": (pos > thr).mean(),
                     "n_niveis_score": g.score.nunique()})
    return pd.DataFrame(rows)


def sensitivity_checks(res: pd.DataFrame, smoke_notes: set[str]) -> pd.DataFrame:
    """AUROC completo vs. sem os laudos usados no ajuste do prompt (smoke) vs. ITT (falha de parse = sem erro)."""
    rows = []
    for m, g in res.groupby("model", sort=False):
        ok = g[g.parse_ok.astype(bool)]
        ns = ok[~ok.note_id.isin(smoke_notes)]
        itt = g.has_error.where(g.parse_ok.astype(bool), False).astype(bool)
        rows.append({"model": m, "auroc": roc_auc_score(ok.label, ok.score.astype(float)),
                     "auroc_sem_smoke": roc_auc_score(ns.label, ns.score.astype(float)), "n_sem_smoke": len(ns),
                     "sens_itt": itt[g.label == 1].mean(), "spec_itt": 1 - itt[g.label == 0].mean()})
    return pd.DataFrame(rows)


def krippendorff_table(res: pd.DataFrame, scores=None) -> pd.DataFrame:
    """α ordinal nas notas 1–5 dos originais: todos os modelos que emitem notas vs. sem avaliadores constantes."""
    scores = scores or ["consistency", "answers_indication", "language", "impression_quality"]
    d = res[res.parse_ok.astype(bool) & (res.label == 0)]
    rows = []
    for s in scores:
        has = d[d[s].notna()]
        raters = sorted(has.model.unique())
        varying = [m for m in raters if has[has.model == m][s].nunique() > 1]
        rows.append({"nota": s, "alpha_todos": krippendorff_alpha(res[res.model.isin(raters)], s), "avaliadores": ", ".join(raters),
                     "alpha_sem_constantes": krippendorff_alpha(res[res.model.isin(varying)], s),
                     "excluidos": ", ".join(sorted(set(raters) - set(varying)))})
    return pd.DataFrame(rows)


def swap_table(res_main: pd.DataFrame, res_swap: pd.DataFrame) -> pd.DataFrame:
    """Troca de prompt (H2): mesmo modelo com template nativo vs. trocado; e Qwen3 × Huatuo no MESMO template."""
    def g(r, m):
        x = r[(r.model == m) & r.parse_ok.astype(bool)].set_index("item_id")
        return x
    cells = {("qwen3-8b", "generic"): g(res_main, "qwen3-8b"), ("huatuo-grader-8b", "huatuo"): g(res_main, "huatuo-grader-8b"),
             ("qwen3-8b", "huatuo"): g(res_swap, "qwen3-8b"), ("huatuo-grader-8b", "generic"): g(res_swap, "huatuo-grader-8b")}
    rows = []
    comps = [("mesmo template genérico", ("qwen3-8b", "generic"), ("huatuo-grader-8b", "generic")),
             ("mesmo template Huatuo", ("qwen3-8b", "huatuo"), ("huatuo-grader-8b", "huatuo")),
             ("Qwen3: genérico → Huatuo", ("qwen3-8b", "generic"), ("qwen3-8b", "huatuo")),
             ("Huatuo: Huatuo → genérico", ("huatuo-grader-8b", "huatuo"), ("huatuo-grader-8b", "generic"))]
    for name, a, b in comps:
        A_, B_ = cells[a], cells[b]
        if A_.empty or B_.empty:
            continue
        ids = A_.index.intersection(B_.index)
        y = A_.loc[ids].label.values
        auc_a, auc_b = roc_auc_score(y, A_.loc[ids].score.astype(float)), roc_auc_score(y, B_.loc[ids].score.astype(float))
        d, p = delong_test(y, A_.loc[ids].score.astype(float).values, B_.loc[ids].score.astype(float).values)
        rows.append({"comparacao": name, "A": "/".join(a), "B": "/".join(b), "n": len(ids),
                     "auroc_A": auc_a, "auroc_B": auc_b, "delta_B_menos_A": d, "p_delong": p,
                     "sens_A": A_.loc[ids][y == 1].has_error.astype(bool).mean(), "sens_B": B_.loc[ids][y == 1].has_error.astype(bool).mean(),
                     "spec_A": 1 - A_.loc[ids][y == 0].has_error.astype(bool).mean(), "spec_B": 1 - B_.loc[ids][y == 0].has_error.astype(bool).mean()})
    return pd.DataFrame(rows)
