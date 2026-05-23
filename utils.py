from langchain_core.messages import HumanMessage, SystemMessage
from config import llm


def call_llm(system: str, user: str) -> str:
    messages = [
        SystemMessage(content=system),
        HumanMessage(content=user),
    ]
    response = llm.invoke(messages)
    return response.content.strip()


def log(state: dict, msg: str) -> None:
    state["pipeline_log"].append(msg)
    print(f"  [LOG] {msg}")