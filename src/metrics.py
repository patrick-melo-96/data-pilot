import pandas as pd


def _filter_completed(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    filtered = df[df["status"] == "concluido"].copy()
    if categoria and categoria != "Todas":
        filtered = filtered[filtered["categoria"] == categoria]
    return filtered


def receita_total(df: pd.DataFrame, categoria: str | None = None) -> float:
    completed = _filter_completed(df, categoria)
    return round(float(completed["receita"].sum()), 2)


def total_pedidos(df: pd.DataFrame, categoria: str | None = None) -> int:
    completed = _filter_completed(df, categoria)
    return int(completed["pedido_id"].nunique())


def ticket_medio(df: pd.DataFrame, categoria: str | None = None) -> float:
    pedidos = total_pedidos(df, categoria)
    if pedidos == 0:
        return 0.0
    return round(receita_total(df, categoria) / pedidos, 2)


def clientes_unicos(df: pd.DataFrame, categoria: str | None = None) -> int:
    completed = _filter_completed(df, categoria)
    return int(completed["cliente"].nunique())


def receita_media_por_cliente(df: pd.DataFrame, categoria: str | None = None) -> float:
    clientes = clientes_unicos(df, categoria)
    if clientes == 0:
        return 0.0
    return round(receita_total(df, categoria) / clientes, 2)


def taxa_cancelamento(df: pd.DataFrame, categoria: str | None = None) -> float:
    base = df.copy()
    if categoria and categoria != "Todas":
        base = base[base["categoria"] == categoria]
    total = int(base["pedido_id"].nunique())
    if total == 0:
        return 0.0
    cancelados = int(base[base["status"] == "cancelado"]["pedido_id"].nunique())
    return round((cancelados / total) * 100, 2)


def receita_mensal(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    completed = _filter_completed(df, categoria)
    if completed.empty:
        return pd.DataFrame(columns=["mes", "receita"])
    completed["mes"] = completed["data"].dt.to_period("M").astype(str)
    grouped = completed.groupby("mes", as_index=False)["receita"].sum()
    return grouped.sort_values("mes")
