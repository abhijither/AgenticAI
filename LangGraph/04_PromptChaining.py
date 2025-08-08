from langchain_groq import ChatGroq
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from random import random
from dotenv import load_dotenv
load_dotenv()
llm=ChatGroq(model="llama-3.1-8b-instant")

class State(TypedDict):
    topic:str
    story:str
    improved_story:str
    final_story:str

def generate(state:State):
    print("__TOPIC__")
    print(state["topic"])
    topic=state["topic"]
    prompt=[SystemMessage(content="You are a story generator. You need to generate a 2 line story base on the topic provided.")]
    prompt.append(HumanMessage(content=f"Topic={topic}"))
    story=llm.invoke(prompt)
    print("__STORY__")
    print(story)
    return {"story":story}

def improve(state:State):
    prompt=[SystemMessage(content=f"Improve the story provided like a conversation. Topic={state['topic']}"),
            SystemMessage(content=f"Story={state['story']}")]
    story=llm.invoke(prompt)
    print("__IMPROVED STORY__")
    print(story)
    return {"improved_story":story}

def polish(state:State):
    prompt=[SystemMessage(content="Add the topic at the beginning, and a one line summary at the end of the story"),
            SystemMessage(content=f"Topic={state['topic']}"),
            SystemMessage(content=f"Story={state['story']}")]
    story=llm.invoke(prompt)
    print("__Polished story__")
    print(story)
    return {"final_story":story}

def check_quality(state:State) -> Literal["Pass", "Fail"]:
    prompt=[SystemMessage(content="You are a critic. Suggest if the story is relavant to the topic, of if it needs improvement. Respond with Yes or No. Yes if it needs improvement."),
            SystemMessage(content=f"Topic={state['topic']}"),
            SystemMessage(content=f"Story={state['story']}")]
    response=llm.invoke(prompt)

    if response.content == "No" or random() > 0.75:
        return "Pass"
    return "Fail"

stategraph=StateGraph(State)
stategraph.add_node("Generate", generate)
stategraph.add_node("Improve", improve)
stategraph.add_node("Polish", polish)

stategraph.add_edge(START, "Generate")
stategraph.add_conditional_edges("Generate", check_quality, {"Pass":"Improve", "Fail":"Generate"})
stategraph.add_edge("Improve", "Polish")
stategraph.add_edge("Polish",END)

graph=stategraph.compile()
story=graph.invoke({"topic":"Cat and Mouse"})
for item in story:
    print(item)