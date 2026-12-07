# Agent s nástroji - LangChain (ReAct agent) + nástroje z MCP serveru

import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

load_dotenv()

# MCP server s nástroji (mcp_server.py) - agent si ho spustí sám
MCP_CONFIG = {
    "mcpServers": {
        "eshop": {
            "command": sys.executable,
            "args": [str(Path(__file__).parent / "mcp_server.py")],
            "env": {"FASTMCP_LOG_LEVEL": "WARNING"},
        },
    }
}


async def main():
    # 1. Načteme nástroje z MCP serveru
    nastroje = await MCPAdapter(MCP_CONFIG).list_tools()
    print("Nástroje:", [n.name for n in nastroje])

    # 2. Vytvoříme agenta: LLM + nástroje
    llm = ChatOpenAI(model="gpt-5.4-nano")
    agent = create_agent(
        llm,
        tools=nastroje,
        system_prompt=(
            "Jsi pomocník e-shopu a odpovídáš česky. "
            "Informace o produktech a objednávkách hledej nástroji. "
            "Každý výpočet udělej kalkulačkou. Nic si nevymýšlej."
        ),
    )

    # 3. Chat - zprávy si pamatujeme, aby se šlo doptat
    zpravy = []
    print("Ptej se na e-shop (konec = q)")

    while True:
        otazka = input("\nTy: ")
        if otazka == "q":
            break

        zpravy.append({"role": "user", "content": otazka})
        pocet_pred = len(zpravy)

        vysledek = await agent.ainvoke({"messages": zpravy})
        zpravy = vysledek["messages"]

        # Vypíšeme, které nástroje agent použil
        for zprava in zpravy[pocet_pred:]:
            if zprava.type == "ai" and zprava.tool_calls:
                for volani in zprava.tool_calls:
                    print("  [nástroj]", volani["name"], volani["args"])

        print("Agent:", zpravy[-1].content)


asyncio.run(main())
