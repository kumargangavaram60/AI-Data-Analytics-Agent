from fastapi import APIRouter, HTTPException
import pandas as pd
from pydantic import BaseModel
from services.groq_service import generate_response
from database.vector_db import get_memory_db
from database.dataset_store import get_dataset
from services.dataset_query_service import answer_dataset_query

router = APIRouter()


def format_computed_answer(result):
    if not result:
        return None

    operation = result["operation"]
    if operation == "row_count":
        return f"This dataset contains {result['value']:,} rows."
    if operation == "missing_values":
        return (
            f"This dataset has {result['total']:,} missing values in total. "
            f"Missing values by column: {result['values']}."
        )
    if operation == "missing_count":
        return (
            f"The '{result['column']}' column has "
            f"{result['value']:,} missing values."
        )
    if operation in {"sum", "mean", "average", "maximum", "minimum", "max", "min"}:
        label = {
            "sum": "The sum",
            "mean": "The average",
            "average": "The average",
            "maximum": "The maximum",
            "max": "The maximum",
            "minimum": "The minimum",
            "min": "The minimum",
        }[operation]
        value = result["value"]
        formatted_value = f"{value:,.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else f"{value:,}"
        return f"{label} of '{result['column']}' is {formatted_value}."
    if operation in {"top_rows", "bottom_rows"}:
        label = "Top" if operation == "top_rows" else "Bottom"
        return (
            f"{label} {result['limit']} rows by '{result['column']}': "
            f"{result['rows']}"
        )
    return str(result)

class ChatRequest(BaseModel):
    query: str
    dataset_context: dict = None
    dataset_id: str = None

@router.post("/chat")
async def chat_with_data(request: ChatRequest):
    try:
        df = get_dataset(request.dataset_id) if request.dataset_id else None
        computed_result = answer_dataset_query(df, request.query) if df is not None else None

        current_context = request.dataset_context or {}
        if df is not None:
            current_context = dict(current_context)
            current_context["rows_count"] = len(df)
            current_context["full_dataset_available"] = True

            if computed_result is None:
                query_terms = [
                    term.lower()
                    for term in request.query.replace("?", " ").replace(",", " ").split()
                    if len(term) >= 3
                ]
                if query_terms:
                    relevant_rows = df[
                        df.astype(str).apply(
                            lambda row: any(term in " ".join(row).lower() for term in query_terms),
                            axis=1,
                        )
                    ].head(100)
                else:
                    relevant_rows = df.head(100)
                current_context["data_rows_sample"] = relevant_rows.where(
                    pd.notnull(relevant_rows), None
                ).to_dict(orient="records")
        
        if computed_result is not None:
            response = format_computed_answer(computed_result)
            return {"status": "success", "response": response}

        # Search memory only for questions that require the LLM
        memory_db = get_memory_db()
        past_interactions = memory_db.search_memory(request.query, k=2)

        # 2. Build extended context
        extended_context = {
            "current_dataset": current_context,
            "computed_result": computed_result,
            "past_relevant_interactions": [m["data"] for m in past_interactions] if past_interactions else []
        }
        
        # 3. Generate Response
        response = await generate_response(request.query, extended_context)
        
        # 4. Save to memory
        memory_db.add_memory(request.query, response, request.dataset_context)
        
        return {"status": "success", "response": response}
    except Exception as e:
        import traceback
        with open("chat_error_log.txt", "w") as f:
            f.write(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
