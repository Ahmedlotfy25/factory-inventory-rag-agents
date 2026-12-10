import asyncio
from llama_index.core.agent.workflow import AgentInput, ToolCall
from multi_agent import workflow

MAX_ITERATIONS = 12  # حد أقصى للخطوات عشان ما يدخلش في loop


async def ask(question: str):
    handler = workflow.run(user_msg=question, max_iterations=MAX_ITERATIONS)
    last_agent = None
    async for ev in handler.stream_events():
        if isinstance(ev, AgentInput) and ev.current_agent_name != last_agent:
            last_agent = ev.current_agent_name
            print(f"\n[agent] {last_agent}")
        elif isinstance(ev, ToolCall):
            print(f"   [tool] {ev.tool_name}({ev.tool_kwargs})")
    return await handler


async def main():
    print("Factory purchasing assistant. Type 'exit' to quit.")
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit", "quit", ""}:
            break
        print("\nAnswer:", await ask(q))


if __name__ == "__main__":
    asyncio.run(main())
