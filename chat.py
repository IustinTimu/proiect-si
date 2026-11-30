"""Chatbot în linia de comandă pentru cereri de finanțare. Rulare: python chat.py"""
import asyncio
import os

from openai import APIConnectionError, APIStatusError

from agent_finantare import AgentFinantare
from llm import alege_furnizor


async def main():
    alege_furnizor(os.environ.get("LLM_PROVIDERS", "gemini,ollama").split(","))
    async with AgentFinantare() as agent:
        print(f"Furnizor: {agent.provider} | model: {agent.model}")
        print(f"Fișier de log: {agent.log.path}")
        print("Comenzi: /instrumente, /prompt, /reset, /iesire\n")
        while True:
            try:
                text = input("Tu: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if text == "/iesire":
                break
            if text == "/reset":
                agent.reset()
                print("(conversație nouă)")
                continue
            if text == "/instrumente":
                print("  " + "\n  ".join(t["function"]["name"] for t in agent.tools))
                continue
            if text == "/prompt":
                print(agent.messages[0]["content"])
                continue
            if not text:
                continue
            try:
                print("Agent:", await agent.ask(text), "\n")
            except APIStatusError as e:
                print(f"Eroare HTTP {e.status_code}: {str(e.body or e.message)[:200]}\n")
            except APIConnectionError:
                print("Nu mă pot conecta la model (server oprit sau fără internet).\n")


if __name__ == "__main__":
    asyncio.run(main())
