
import logging

import sqlglot
from sqlglot import exp

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from core.sql_validator import validate_sql
from database.readonly_connection import readonly_engine


logger = logging.getLogger(__name__)

MAX_ROWS = 1000
MAX_EXECUTION_TIME_MS = 10000

TIMEOUT_ERROR_CODE = 3024


def apply_row_limit(parsed_query):
    """Preserve smaller user limits and enforce the maximum row limit."""

    limit_clause = parsed_query.args.get("limit")

    if limit_clause is None:
        parsed_query.set(
            "limit",
            exp.Limit(
                expression=exp.Literal.number(MAX_ROWS + 1)
            )
        )
        return

    requested_limit = int(limit_clause.expression.this)

    if requested_limit > MAX_ROWS:
        limit_clause.set(
            "expression",
            exp.Literal.number(MAX_ROWS + 1)
        )


def get_database_error_message(error):
    """Convert technical database errors into user-friendly messages."""

    original_error = getattr(error, "orig", None)

    error_code = None

    if original_error and getattr(original_error, "args", None):
        error_code = original_error.args[0]

    if error_code == TIMEOUT_ERROR_CODE:
        return (
            "Query execution timed out. "
            "Please try a simpler query."
        )

    return (
        "The query could not be executed. "
        "Please check your question and try again."
    )


def execute_sql(query: str) -> dict:
    """Validate and safely execute a read-only SQL query."""

    # Step 1: Validate the SQL query.
    is_valid, message = validate_sql(query)

    if not is_valid:
        return {
            "success": False,
            "error": message
        }

    try:
        # Step 2: Parse the SQL query.
        parsed_query = sqlglot.parse_one(query, read="mysql")

        # Step 3: Apply the maximum row limit.
        apply_row_limit(parsed_query)

        limited_query = parsed_query.sql(dialect="mysql")

        # Step 4: Execute using the read-only connection.
        with readonly_engine.connect() as connection:

            # Configure the MySQL execution timeout.
            connection.execute(
                text(
                    f"SET SESSION max_execution_time = "
                    f"{MAX_EXECUTION_TIME_MS}"
                )
            )

            # Execute the validated query.
            result = connection.execute(text(limited_query))

            columns = list(result.keys())

            rows = [
                dict(row._mapping)
                for row in result.fetchmany(MAX_ROWS)
            ]

            truncated = result.fetchone() is not None

            return {
                "success": True,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "truncated": truncated
            }

    except SQLAlchemyError as error:

        # Keep detailed technical information in the terminal.
        logger.exception("Database query execution failed.")

        return {
            "success": False,
            "error": get_database_error_message(error)
        }

    except sqlglot.errors.ParseError:

        logger.exception("SQL parsing failed during execution.")

        return {
            "success": False,
            "error": (
                "The generated SQL could not be processed. "
                "Please try rephrasing your question."
            )
        }

    except Exception:

        logger.exception("Unexpected SQL executor error.")

        return {
            "success": False,
            "error": (
                "Something went wrong while processing your query. "
                "Please try again."
            )
        }
