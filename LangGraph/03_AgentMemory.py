from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
llm=ChatGroq(model="llama-3.1-8b-instant")

from langgraph.graph import StateGraph, START, END
from IPython.display import Image, display
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from typing_extensions import TypedDict
from typing import Annotated

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_tavily import TavilySearch

def add(a:float, b:float) -> float:
    """Adds 2 floats and returns a float"""
    print(f"__Add__ {a}\t{b}")
    return a + b

def subtract(a:float, b:float) -> float:
    """Subtracts 2 floats and returns a float"""
    print(f"__Subtract__ {a}\t{b}")
    return a - b

def multiply(a:float, b:float) -> float:
    """Multiplies 2 floats and returns a float"""
    print(f"__Multiply__ {a}\t{b}")
    return a * b

tavily=TavilySearch(max_results=2)
wikipedia = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())

tools=[add, multiply, subtract, tavily, wikipedia]
llm_with_tools=llm.bind_tools(tools)

class State(TypedDict):
    messages:Annotated[list[AnyMessage],add_messages]

def tool_calling_llm(state:State):
    return {"messages":[llm_with_tools.invoke(state["messages"])]}

# Build graph
builder = StateGraph(State)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    tools_condition,
)
builder.add_edge("tools", "tool_calling_llm")

from langgraph.checkpoint.memory import MemorySaver
memory=MemorySaver()
config={"configurable":{"thread_id":"1"}}
graph = builder.compile(checkpointer=memory)

messages=graph.invoke({"messages":HumanMessage(content="Add 2 and 2. Then multiply the result by 5. Again add 1927 to this. Now what is special about this resulting number in wikipedia?")},config=config)
for m in messages['messages']:
    m.pretty_print()

messages=graph.invoke({"messages":HumanMessage(content="What happened in Rawalpindi in that year?")},config=config)
for m in messages['messages']:
    m.pretty_print()