from services.unified_agent import UnifiedAgent
import json

def save(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

def main():
    agent = UnifiedAgent()
    data = agent.run()

    save("security_data.json", data)
    print("[OK] Datos unificados guardados")

if __name__ == "__main__":
    main()
