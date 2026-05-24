from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph

load_dotenv()
load_dotenv(".env.local", override=True)

from langgraph.graph import END, START, StateGraph, MessagesState
from chains import revisor, first_responder
from tool_executor import execute_tools

_MAX_ITERATIONS = 2

def draft_node(state: MessagesState):
    """Draft the initial response"""
    response = first_responder.invoke({'messages': state['messages']})
    return {'messages': [response]}


def revise_node(state: MessagesState):
    """Revise the answer based on the draft response"""
    response = revisor.invoke({'messages': state['messages']})
    return {'messages': [response]}


def event_loop(state: MessagesState) -> Literal["execute_tools", END]:
    """Determine whether to continue or end based on iteration count."""
    count_tools_visits = sum(
        isinstance(item, ToolMessage) for item in state['messages']
    )

    if count_tools_visits > _MAX_ITERATIONS:
        return END

    return "execute_tools"

def build_graph() -> CompiledStateGraph:
    builder = StateGraph(MessagesState)
    builder.add_node("draft", draft_node)
    builder.add_node("execute_tools", execute_tools)
    builder.add_node("revise", revise_node)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "execute_tools")
    builder.add_edge("execute_tools", "revise")
    builder.add_conditional_edges("revise", event_loop, {"execute_tools": "execute_tools", END: END})

    return builder.compile()


if __name__ == "__main__":
    print('Reflexion agent')
    graph = build_graph()
    print(graph.get_graph().draw_mermaid())
    user_message = input('Please enter your topic you would like to know about: ')

    response = graph.invoke(
        {
            'messages': [
                {
                    'role': 'user',
                    'content': user_message
                }
            ]
        }
    )
    last_message = response['messages'][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        print(last_message.tool_calls[0]['args']['answer'])

    print(response)
