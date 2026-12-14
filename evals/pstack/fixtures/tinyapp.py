import os

def load_config():
    path = os.environ.get("APP_CONFIG", "config.json")
    with open(path) as f:
        return f.read()

def main():
    cfg = load_config()
    print(cfg.upper())

if __name__ == "__main__":
    main()
