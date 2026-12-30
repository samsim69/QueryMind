
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai.sql_generator import generate_sql
from core.sql_validator import validate_sql
from core.sql_executor import execute_sql


router = APIRouter(prefix="/api", tags=["Query"])


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )

    provider: Literal["gemini", "ollama"] = "gemini"


def convert_value(value):
    """Convert database values into JSON-compatible values."""

    if isinstance(value, Decimal):
        return float(value)

    return value


@router.post("/query")
def run_query(request: QueryRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        # Step 1: Generate SQL
        sql = generate_sql(
            question,
            provider=request.provider
        )

        # Step 2: Validate SQL
        is_valid, validation_message = validate_sql(sql)

        if not is_valid:
            return {
                "success": False,
                "question": question,
                "provider": request.provider,
                "sql": sql,
                "message": validation_message,
                "rows": [],
                "columns": [],
                "row_count": 0,
                "truncated": False
            }

        # Step 3: Execute SQL
        result = execute_sql(sql)

        if not result["success"]:
            return {
                "success": False,
                "question": question,
                "provider": request.provider,
                "sql": sql,
                "message": result["error"],
                "rows": [],
                "columns": [],
                "row_count": 0,
                "truncated": False
            }

        # Step 4: Prepare results for JSON response
        rows = [
            {
                key: convert_value(value)
                for key, value in row.items()
            }
            for row in result["rows"]
        ]

        return {
            "success": True,
            "question": question,
            "provider": request.provider,
            "sql": sql,
            "message": "Query executed successfully.",
            "columns": result["columns"],
            "rows": rows,
            "row_count": result["row_count"],
            "truncated": result["truncated"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing your query."
        )
