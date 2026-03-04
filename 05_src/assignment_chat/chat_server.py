from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from langchain_core.messages import SystemMessage,  HumanMessage

from dotenv import load_dotenv
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.logger import get_logger
from langchain_core.messages import  HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
import gradio as gr


from dotenv import load_dotenv
import os

from assignment_chat.instructions import return_instructions
from assignment_chat.species import creature_query
from assignment_chat.news_search import recent_news

from assignment_chat.observations import recent_observation

from utils.logger import get_logger
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.secrets'))

_logs = get_logger(__name__)
tools = [creature_query, recent_observation, recent_news]

llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key="any_value",
    base_url="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")},
)


def course_chat(message: str, history: list[dict]) -> str:
    langchain_messages = []
    n = 0
    _logs.debug(f"History: {history}")
    for msg in history:
        if msg['role'] == 'user':
            langchain_messages.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'assistant':
            langchain_messages.append(AIMessage(content=msg['content']))
            n += 1
    langchain_messages.append(HumanMessage(content=message))

    graph = get_graph()
    result = graph.invoke({"messages": langchain_messages})
    return result["messages"][-1].content

chat = gr.ChatInterface(
    fn=course_chat,
)


# @traceable(run_type="llm")
def call_model(state: MessagesState):
    """LLM decides whether to call a tool or not"""
    response =llm.bind_tools(tools).invoke([SystemMessage(content=return_instructions())] + state["messages"])
    return {
        "messages": [response]
    }

def get_graph():
    
    builder = StateGraph(MessagesState)
    builder.add_node(call_model)
    builder.add_node(ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model",
        tools_condition,
    )
    builder.add_edge("tools", "call_model")
    graph = builder.compile()
    return graph


if __name__ == "__main__":
    _logs.info('Starting the Creatures...')
    chat.launch()







