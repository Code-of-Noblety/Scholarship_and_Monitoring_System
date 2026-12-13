"""schema.sql (what MySQL runs) and the SQLAlchemy models must describe the same tables."""

from pathlib import Path

import sqlglot
from sqlglot import exp

from app.extensions import db

SCHEMA = Path(__file__).resolve().parents[2] / "database" / "schema.sql"


def parse_schema():
    tables = {}
    for statement in sqlglot.parse(SCHEMA.read_text(), read="mysql"):
        if not (isinstance(statement, exp.Create) and statement.kind == "TABLE"):
            continue
        name = statement.this.this.name
        columns = {}
        for definition in statement.this.expressions:
            if isinstance(definition, exp.ColumnDef):
                # "NULL" is parsed as a NotNullColumnConstraint with allow_null=True
                not_null = any(
                    isinstance(c.kind, exp.NotNullColumnConstraint) and not c.kind.args.get("allow_null")
                    for c in definition.args.get("constraints", []))
                columns[definition.name] = not_null
        foreign_keys = {
            (fk.expressions[0].name, fk.args["reference"].this.this.name)
            for fk in statement.find_all(exp.ForeignKey)
        }
        tables[name] = {"columns": columns, "fks": foreign_keys}
    return tables


def test_same_tables(app):
    assert set(parse_schema()) == set(db.metadata.tables)


def test_same_columns_and_nullability(app):
    problems = []
    schema = parse_schema()

    for name, table in db.metadata.tables.items():
        sql_columns = schema[name]["columns"]
        if set(sql_columns) != {c.name for c in table.columns}:
            problems.append(f"{name}: columns differ {set(sql_columns) ^ {c.name for c in table.columns}}")
            continue
        for column in table.columns:
            if column.primary_key:
                continue
            if sql_columns[column.name] != (not column.nullable):
                problems.append(f"{name}.{column.name}: NOT NULL differs")

    assert not problems, "\n".join(problems)


def test_same_foreign_keys(app):
    schema = parse_schema()
    for name, table in db.metadata.tables.items():
        model_fks = {(fk.parent.name, fk.column.table.name) for fk in table.foreign_keys}
        sql_fks = {(c, t) for c, t in schema[name]["fks"]}
        assert model_fks == sql_fks, f"{name}: {model_fks ^ sql_fks}"
