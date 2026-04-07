from fastapi import FastAPI
from pydantic import BaseModel
from backend.rag import retrieve_answer

app = FastAPI(title="AI Restaurant Assistant")


class QueryRequest(BaseModel):
    query: str
    query_type: str = "general"  # options: menu, inventory, sop, general


@app.post("/query")
def query_endpoint(request: QueryRequest):
    # set source priority based on query_type
    if request.query_type.lower() == 'menu':
        priority = ['menu']
    elif request.query_type.lower() == 'inventory':
        priority = ['inventory']
    elif request.query_type.lower() == 'sop':
        priority = ['SOPs', 'text']
    else:  # general: menu > inventory > SOPs
        priority = ['menu', 'inventory', 'SOPs', 'text']

    answers = retrieve_answer(request.query, top_k=5, source_priority=priority)
    return {"query": request.query, "answers": answers}
