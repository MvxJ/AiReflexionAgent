import json
import uuid

from collections import defaultdict
from langchain_community.tools import TavilySearchResults
from langchain_core.messages import AIMessage, ToolCall, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode

tavily_tool = TavilySearchResults(max_results=5)
tool_node = ToolNode([tavily_tool])


def execute_tools(state: MessagesState, config: RunnableConfig = None) -> dict:
    tool_invocation: AIMessage = state['messages'][-1]

    ids = []
    tool_invocations = []

    for tool_call in tool_invocation.tool_calls:
        print(f"Tool: {tool_call['name']}, Args keys: {list(tool_call['args'].keys())}")
        for query in tool_call["args"]["search_queries"]:
            tool_invocations.append(
                ToolCall(
                    name=tavily_tool.name,
                    args={"query": query},
                    id=str(uuid.uuid4()),
                )
            )
            ids.append(tool_call["id"])

    outputs = tool_node.invoke(
        {"messages": [AIMessage(content="", tool_calls=tool_invocations)]},
        config=config,
    )["messages"]

    outputs_map = defaultdict(dict)
    for id_, output, invocation in zip(ids, outputs, tool_invocations):
        outputs_map[id_][invocation["args"]["query"]] = output.content

    return {
        "messages": [
            ToolMessage(content=json.dumps(mapped_output), tool_call_id=id_)
            for id_, mapped_output in outputs_map.items()
        ]
    }
