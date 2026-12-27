from app import create_app
from app.database import init_db


app = create_app({"INITIALIZE_DATABASE": False})


if __name__ == "__main__":
    with app.app_context():
        init_db()
    print("RetailInsights database is ready.")
