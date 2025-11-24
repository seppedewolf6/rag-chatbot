# app/main.py
import os
import subprocess
from app.init_db import init_db

def main():
    os.environ["DATABASE_URL"] = "postgresql+psycopg2://aiuser:aipassword@localhost:6432/aichatbot"

    print("Stap 1: Tabellen aanmaken...")
    init_db()

    print("Stap 2: Games seeden vanuit JSON...")
    seed_script = os.path.join(os.path.dirname(__file__), "seed_games_from_json.py")
    subprocess.run(["python", seed_script], check=True)

    print("Stap 3: Platform info seeden...")
    platform_seed_script = os.path.join(os.path.dirname(__file__), "seed_platform_info.py")
    subprocess.run(["python", platform_seed_script], check=True)

    print("Database volledig geïnitialiseerd en gesynchroniseerd.")

if __name__ == "__main__":
    main()
