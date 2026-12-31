import json
import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd

import metrics

load_dotenv()

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "receita_total",
            "description": "Calcula a receita total considerando apenas pedidos concluídos. Use para perguntas sobre faturamento ou receita total.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional). Omita para considerar todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_pedidos",
            "description": "Conta o número de pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_medio",
            "description": "Calcula o ticket médio por pedido concluído (receita total dividida pelo número de pedidos). Não confundir com receita média por cliente.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "clientes_unicos",
            "description": "Conta a quantidade de clientes únicos com pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_media_por_cliente",
            "description": "Calcula a receita média por cliente único em pedidos concluídos (receita total dividida por clientes únicos).",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Calcula a taxa percentual de pedidos cancelados sobre o total de pedidos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (opcional).",
                    }
                },
            },
        },
    },
]


def _execute_tool(name: str, args: dict, df: pd.DataFrame):
    categoria = args.get("categoria")
    dispatch = {
        "receita_total": metrics.receita_total,
        "total_pedidos": metrics.total_pedidos,
        "ticket_medio": metrics.ticket_medio,
        "clientes_unicos": metrics.clientes_unicos,
        "receita_media_por_cliente": metrics.receita_media_por_cliente,
        "taxa_cancelamento": metrics.taxa_cancelamento,
    }
    func = dispatch.get(name)
    if func is None:
        return {"erro": f"Ferramenta desconhecida: {name}"}
    return func(df, categoria=categoria)


def ask_agent(question: str, df: pd.DataFrame) -> tuple[str, list[dict]]:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not api_key:
        return (
            "Chave OPENROUTER_API_KEY não configurada. Copie .env.example para .env e adicione sua chave.",
            [],
        )

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    messages = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um assistente de análise de vendas. "
                "Responda sempre em português, usando apenas os números retornados pelas ferramentas. "
                "Nunca invente valores."
            ),
        },
        {"role": "user", "content": question},
    ]

    called_tools: list[dict] = []
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tool_call in msg.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments or "{}")
                result = _execute_tool(fn_name, fn_args, df)
                called_tools.append({"name": fn_name, "args": fn_args, "result": result})
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps({"resultado": result}, ensure_ascii=False),
                    }
                )

            final_response = client.chat.completions.create(
                model=model,
                messages=messages,
            )
            return final_response.choices[0].message.content or "", called_tools

        return msg.content or "", called_tools
    except Exception as exc:
        return (
            f"Não foi possível obter resposta do OpenRouter no momento (limite de uso ou instabilidade do modelo gratuito). Detalhe: {exc}",
            called_tools,
        )
