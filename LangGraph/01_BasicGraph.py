import random, io
from PIL import Image
from dotenv import load_dotenv
from pydantic import BaseModel
#from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages


load_dotenv()

class State(BaseModel):
    name:str
    msg:str

def play_game(state:State):
    print("__Play Game__")
    return {"msg":f"{state.name} wants to play"}

def random_play(state:State):
    print("__Random Play__")
    if random.random() > 0.3:
        return "Cricket"
    else:
        return "Chess"

def cricket(state:State):
    print("__Cricket__")
    return {"msg":f"{state.msg} Cricket!"}

def chess(state:State):
    print("__Chess__")
    return {"msg":f"{state.msg} Chess!"}

stateGraph=StateGraph(State)
stateGraph.add_node("Play Game", play_game)
stateGraph.add_node("Cricket", cricket)
stateGraph.add_node("Chess", chess)

stateGraph.add_edge(START, "Play Game")
stateGraph.add_conditional_edges("Play Game", random_play, {"Cricket":"Cricket", "Chess":"Chess"})
stateGraph.add_edge("Cricket", END)
stateGraph.add_edge("Chess", END)

graph=stateGraph.compile()

#display(Image(graph.get_graph().draw_mermaid_png()))  # To display graph in jupyter notebook.
#img_bytes = graph.get_graph().draw_mermaid_png()      # To display the graph as an additional pop-up in .py file
#img = Image.open(io.BytesIO(img_bytes))
#img.show()

result=graph.invoke({"name":"Abhijith", "msg":""})

print(result)