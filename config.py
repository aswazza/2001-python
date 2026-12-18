import os
import pathlib
from urllib.parse import quote_plus

import connexion
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from swagger_ui_bundle import swagger_ui_path

basedir = pathlib.Path(__file__).parent.resolve()
load_dotenv(basedir / ".env")

database_url = os.getenv("DATABASE_URL", "").strip()

if database_url:
    USE_SQLITE = database_url.startswith("sqlite:")
    database_uri = database_url
else:
    server = os.getenv("SQL_SERVER", "")
    database = os.getenv("SQL_DATABASE", "")
    username = os.getenv("SQL_USERNAME", "")
    password = os.getenv("SQL_PASSWORD", "")
    sql_settings = (server, database, username, password)

    if any(sql_settings):
        if not all(sql_settings):
            raise RuntimeError(
                "SQL Server configuration is incomplete. Set SQL_SERVER, "
                "SQL_DATABASE, SQL_USERNAME, and SQL_PASSWORD, or provide "
                "DATABASE_URL."
            )
        driver = os.getenv("SQL_ODBC_DRIVER")
        if not driver:
            import pyodbc

            installed_drivers = pyodbc.drivers()
            driver = next(
                (
                    candidate
                    for candidate in (
                        "ODBC Driver 18 for SQL Server",
                        "ODBC Driver 17 for SQL Server",
                        "SQL Server",
                    )
                    if candidate in installed_drivers
                ),
                None,
            )
            if driver is None:
                raise RuntimeError(
                    "No SQL Server ODBC driver was found. Install ODBC Driver "
                    "17 or 18 for SQL Server, or set SQL_ODBC_DRIVER."
                )

        def odbc_value(value):
            return "{" + value.replace("}", "}}") + "}"

        odbc_connection = (
            f"DRIVER={odbc_value(driver)};"
            f"SERVER={odbc_value(server)};"
            f"DATABASE={odbc_value(database)};"
            f"UID={odbc_value(username)};"
            f"PWD={odbc_value(password)};"
            f"TrustServerCertificate="
            f"{os.getenv('SQL_TRUST_SERVER_CERTIFICATE', 'no')};"
            f"Encrypt={os.getenv('SQL_ENCRYPT', 'yes')};"
        )
        database_uri = (
            "mssql+pyodbc:///?odbc_connect="
            f"{quote_plus(odbc_connection)}"
        )
        USE_SQLITE = False
    else:
        sqlite_path = os.getenv("SQLITE_DB_PATH", str(basedir / "people.db"))
        database_uri = f"sqlite:///{sqlite_path}"
        USE_SQLITE = True

connex_app = connexion.App(
    __name__,
    specification_dir=basedir,
    options={"swagger_path": str(swagger_ui_path)},
)
app = connex_app.app
app.config["SQLALCHEMY_DATABASE_URI"] = database_uri
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

db = SQLAlchemy(app)
ma = Marshmallow(app)
