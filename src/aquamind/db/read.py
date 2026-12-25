"""V09-03: read API records back from the database. Queries are fixed, values are bound."""

from aquamind.db import load

# table -> (date column, identifier column)
TABLES = {"source": (None, "source_id"), "drought_monthly": ("month", "zone_id"),
          "dam_observation": ("date", "dam_id"), "forecast": ("target_month", "zone_id")}


def records(table, identifier=None, start=None, end=None):
    """Records in file order; None when the identifier is unknown."""
    date_column, id_column = TABLES[table]
    clauses, values = ["record IS NOT NULL"], []
    if identifier is not None:
        clauses.append(f"{id_column} = %s")
        values.append(identifier)
    with load.connect() as connection:
        if identifier is not None and not connection.execute(
                f"SELECT 1 FROM {table} WHERE {id_column} = %s LIMIT 1", (identifier,)).fetchone():
            return None
        for operator, limit in ((">=", start), ("<=", end)):
            if limit is not None:
                clauses.append(f"{date_column} {operator} %s")
                values.append(limit)
        query = f"SELECT record FROM {table} WHERE {' AND '.join(clauses)} ORDER BY ord"
        return [row[0] for row in connection.execute(query, values)]


def counts():
    with load.connect() as connection:
        return {name: connection.execute(
            f"SELECT count(*) FROM {name} WHERE record IS NOT NULL").fetchone()[0]
            for name in TABLES}
