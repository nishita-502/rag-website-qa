# rag_agent.py
from indexing import build_vector_store

# Build or load vector DB first
vector_store, model = build_vector_store()

from langchain.tools import tool

@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve information to help answer a query."""
    retrieved_docs = vector_store.similarity_search(query, k=2)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs

#Given our tool, we can construct the agent:

from langchain.agents import create_agent


tools = [retrieve_context]
# If desired, specify custom instructions
prompt = (
    "You have access to a tool that retrieves context from a blog post. "
    "Use the tool to help answer user queries."
)
agent = create_agent(model, tools, system_prompt=prompt)

#LETS TEST THIS OUT, We construct a question that would typically require an iterative sequence of retrieval steps to answer:
query = (
    "What is the standard method for Task Decomposition?\n\n"
    "Once you get the answer, look up common extensions of that method."
)

for event in agent.stream(
    {"messages": [{"role": "user", "content": query}]},
    stream_mode="values",
):
    event["messages"][-1].pretty_print()
    
#Generates a query to search for a standard method for task decomposition;
# Receiving the answer, generates a second query to search for common extensions of it;
# Having received all necessary context, answers the question.