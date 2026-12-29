from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq 
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

def generate_chat_title(user_message: str):

    prompt = f"""
    Generate a short, meaningful title for this conversation.

    Rules:
    - Maximum 5 words.
    - Capture the main topic.
    - No explanations.
    - Return only the title.

    User message: {user_message}
    """

    response = llm.invoke(prompt)

    return response.content.strip().strip('"')

class ChatState(TypedDict):
    message:Annotated[list[BaseMessage],add_messages]

def chat_node(state:ChatState):
    message=state["message"]
    response=llm.invoke(message)
    return {"message":[response]}

checkpoint=MemorySaver()
graph=StateGraph(ChatState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot=graph.compile(checkpointer=checkpoint)





