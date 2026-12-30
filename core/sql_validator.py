
import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope

from ai.schema_context import get_database_schema_dict


ALLOWED_TABLES = {
    "customers",
    "geolocation",
    "order_items",
    "order_payments",
    "order_reviews",
    "orders",
    "product_category_translation",
    "products",
    "sellers"
}

BLOCKED_FUNCTIONS = {
    "SLEEP",
    "BENCHMARK",
    "LOAD_FILE"
}


def get_source_columns(source, schema):
    """Get available columns from a table or derived query source."""

    if isinstance(source, exp.Table):
        table_name = source.name.lower()

        if table_name not in schema:
            return None

        return schema[table_name]

    if hasattr(source, "expression"):
        outer_columns = getattr(source, "outer_columns", [])

        if outer_columns:
            return {
                column.lower()
                for column in outer_columns
            }

        expression = source.expression

        if isinstance(expression, exp.Subquery):
            expression = expression.this

        if isinstance(expression, exp.Select):
            return {
                selected.alias_or_name.lower()
                for selected in expression.selects
                if selected.alias_or_name
            }

    return None


def find_alias_columns(scope, alias, schema):
    """Find an alias locally or in a correlated parent scope."""

    current_scope = scope

    while current_scope is not None:
        for source_name, source in current_scope.sources.items():

            if source_name.lower() == alias:
                return get_source_columns(source, schema)

        if current_scope.scope_type.name != "SUBQUERY":
            break

        current_scope = current_scope.parent

    return None


def find_unqualified_column(scope, column_name, schema):
    """Resolve an unqualified column in the nearest applicable scope."""

    current_scope = scope

    while current_scope is not None:
        matching_sources = []

        for source_name, source in current_scope.sources.items():

            columns = get_source_columns(source, schema)

            if columns is None:
                return None, "Unable to validate source."

            if column_name in columns:
                matching_sources.append(source_name)

        if matching_sources:

            if len(matching_sources) > 1:
                return None, "ambiguous"

            return True, None

        if current_scope.scope_type.name != "SUBQUERY":
            break

        current_scope = current_scope.parent

    return False, None


def validate_pagination(parsed_query):
    """Ensure LIMIT and OFFSET use non-negative integer literals."""

    for clause_name in ("limit", "offset"):

        clause = parsed_query.args.get(clause_name)

        if clause is None:
            continue

        value = clause.expression

        if not isinstance(value, exp.Literal):
            return False, (
                f"{clause_name.upper()} must be a non-negative integer."
            )

        if value.is_string:
            return False, (
                f"{clause_name.upper()} must be a non-negative integer."
            )

        try:
            number = int(value.this)

        except (ValueError, TypeError):
            return False, (
                f"{clause_name.upper()} must be a non-negative integer."
            )

        if number < 0:
            return False, (
                f"{clause_name.upper()} cannot be negative."
            )

        if str(number) != str(value.this):
            return False, (
                f"{clause_name.upper()} must be a non-negative integer."
            )

    return True, None


def validate_sql(query: str) -> tuple[bool, str]:
    """Validate SQL queries before database execution."""

    try:
        statements = sqlglot.parse(query, read="mysql")

        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        parsed_query = statements[0]

        if not isinstance(parsed_query, (exp.Select, exp.SetOperation)):
            return False, "Only SELECT queries are allowed."

        if parsed_query.find(exp.Into):
            return False, "SELECT INTO operations are not allowed."

        if parsed_query.find(exp.Lock):
            return False, "Locking queries are not allowed."

        pagination_valid, pagination_error = validate_pagination(
            parsed_query
        )

        if not pagination_valid:
            return False, pagination_error

        schema = get_database_schema_dict()

        cte_names = {
            cte.alias_or_name.lower()
            for cte in parsed_query.find_all(exp.CTE)
        }

        for table in parsed_query.find_all(exp.Table):

            table_name = table.name.lower()

            if table.db or table.catalog:
                return False, (
                    "Access to other databases or schemas is not allowed."
                )

            if table_name in cte_names:
                continue

            if table_name not in ALLOWED_TABLES:
                return False, f"Table '{table_name}' is not allowed."

        for function in parsed_query.find_all(exp.Func):

            function_name = function.sql_name().upper()

            if function_name == "ANONYMOUS":
                function_name = function.name.upper()

            if function_name in BLOCKED_FUNCTIONS:
                return False, (
                    f"Function '{function_name}' is not allowed."
                )

        scopes = traverse_scope(parsed_query)

        for scope in scopes:

            for source_name, source in scope.sources.items():

                columns = get_source_columns(source, schema)

                if columns is None:
                    return False, (
                        f"Unable to validate source '{source_name}'."
                    )

            columns_to_validate = list(scope.columns)

            # Collect aliases explicitly defined in this SELECT.
            select_aliases = {
                selected.alias.lower()
                for selected in scope.expression.selects
                if isinstance(selected, exp.Alias)
            }

            # Track HAVING aliases, which MySQL permits.
            having_alias_column_ids = set()

            having = scope.expression.args.get("having")

            if having:

                for column in having.find_all(exp.Column):

                    if column.find_ancestor(exp.Select) is not scope.expression:
                        continue

                    having_alias_column_ids.add(id(column))
                    columns_to_validate.append(column)

            # Track aliases used in GROUP BY and ORDER BY.
            # Only unqualified references matching explicit SELECT aliases
            # are exempted from physical-column validation.
            group_order_alias_column_ids = set()

            for clause_name in ("group", "order"):

                clause = scope.expression.args.get(clause_name)

                if clause is None:
                    continue

                for column in clause.find_all(exp.Column):

                    if column.find_ancestor(exp.Select) is not scope.expression:
                        continue

                    if column.table:
                        continue

                    if column.name.lower() in select_aliases:
                        group_order_alias_column_ids.add(id(column))

            # Validate every remaining column reference.
            for column in columns_to_validate:

                column_name = column.name.lower()
                table_alias = column.table.lower()

                if column_name == "*":
                    continue

                # Qualified column: alias.column
                if table_alias:

                    columns = find_alias_columns(
                        scope,
                        table_alias,
                        schema
                    )

                    if columns is None:
                        return False, (
                            f"Unknown table or alias '{table_alias}'."
                        )

                    if column_name not in columns:
                        return False, (
                            f"Column '{column_name}' does not exist "
                            f"in source '{table_alias}'."
                        )

                else:

                    if (
                        id(column) in having_alias_column_ids
                        and column_name in select_aliases
                    ):
                        continue

                    if id(column) in group_order_alias_column_ids:
                        continue

                    valid, error = find_unqualified_column(
                        scope,
                        column_name,
                        schema
                    )

                    if error == "ambiguous":
                        return False, (
                            f"Column '{column_name}' is ambiguous. "
                            "Please qualify it with a table alias."
                        )

                    if error:
                        return False, error

                    if not valid:
                        return False, (
                            f"Column '{column_name}' does not exist "
                            "in the referenced sources."
                        )

        return True, "SQL query is valid."

    except sqlglot.errors.ParseError as error:
        return False, f"SQL parsing error: {error}"
