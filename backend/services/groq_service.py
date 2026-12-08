import os
import json
from groq import AsyncGroq
from prompts.templates import DATA_INSIGHTS_PROMPT, CHAT_PROMPT
from dotenv import load_dotenv

load_dotenv()

def _get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")
    return AsyncGroq(api_key=api_key)

async def generate_insights(dataset_name: str, columns: list, summary_stats: dict, missing_values: dict):
    prompt = DATA_INSIGHTS_PROMPT.format(
        dataset_name=dataset_name,
        columns=columns,
        summary_stats=json.dumps(summary_stats, default=str),
        missing_values=json.dumps(missing_values, default=str)
    )

    if not os.getenv("GROQ_API_KEY"):
        missing = [str(column) for column, count in missing_values.items() if count]
        numeric_columns = [
            str(column)
            for column, stats in summary_stats.items()
            if isinstance(stats, dict) and isinstance(stats.get("mean"), (int, float))
        ]
        return {
            "insights": [
                f"Detected {len(columns)} columns and {len(numeric_columns)} numeric columns."
            ],
            "anomalies": [
                f"Missing values detected in: {', '.join(missing)}."
            ] if missing else ["No missing values were detected."],
            "recommendations": [
                "Configure GROQ_API_KEY to enable AI-written insights and conversational answers."
            ],
            "chart_suggestions": [],
        }

    try:
        response = await _get_client().chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a data analyst AI. Always output valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception:
        return {
            "insights": ["The dataset is ready for analysis."],
            "anomalies": ["AI-generated anomaly detection is temporarily unavailable."],
            "recommendations": ["Review the summary statistics and chart visualizations."],
            "chart_suggestions": [],
        }

async def generate_response(query: str, dataset_context: dict):
    prompt = CHAT_PROMPT.format(
        dataset_context=json.dumps(dataset_context, default=str) if dataset_context else "No dataset context provided.",
        query=query
    )
    
    response = await _get_client().chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a helpful data analyst AI."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )
    
    return response.choices[0].message.content
