import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Načtení API klíče z .env
load_dotenv()

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Jednoduchá kalkulačka
def kalkulacka(a, b, operace):
    if operace == "plus":
        return a + b
    elif operace == "minus":
        return a - b
    elif operace == "krat":
        return a * b
    elif operace == "deleno":
        if b == 0:
            return "Nulou nelze dělit"
        return a / b
    else:
        return "Neznámá operace"


# Popis nástroje
tools = [
    {
        "type": "function",
        "function": {
            "name": "kalkulacka",
            "description": "Spočítá příklad se dvěma čísly.",
            "parameters": {
            "type": "object",
            "properties": {
            "a": {"type": "number", "description": "První číslo"},
            "b": {"type": "number", "description": "Druhé číslo"},
            "operace": {
            "type": "string",
            "enum": ["plus", "minus", "krat", "deleno"],
            },
            },
            "required": ["a", "b", "operace"],
            },
        },
    }
]

otazka = input("Zadej příklad (např. Kolik je 25 krát 17?): ")

messages = [
    {"role": "system", "content": "Jsi pomocník na počítání. Vždy použij kalkulačku."},
    {"role": "user", "content": otazka},
]

# Pošleme otázku do LLM
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,
)
message = response.choices[0].message

# Zjistíme, jestli LLM chce použít nástroj
if message.tool_calls:
    messages.append(message)

    for tool_call in message.tool_calls:
        argumenty = json.loads(tool_call.function.arguments)
        print("LLM volá kalkulačku:", argumenty)

        # Spustíme nástroj
        vysledek = kalkulacka(argumenty["a"], argumenty["b"], argumenty["operace"])
        print("Výsledek kalkulačky:", vysledek)

        # Přidáme výsledek do zpráv
        messages.append(
            {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(vysledek),
            }
        )

    # Pošleme výsledek zpět do LLM
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
    )
    message = response.choices[0].message

print("Odpověď LLM:", message.content)
