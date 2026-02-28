import uvicorn
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 60)
    print("  🌾 SYSALIM — Système d'Alerte Précoce")
    print("  Projet 2 — Cours Python | Bénin")
    print("=" * 60)
    print()
    print("  🚀 API sur http://localhost:8002")
    print("  📚 Swagger  : http://localhost:8002/docs")
    print()
    print("  Interface : python frontend\\interface.py")
    print("=" * 60)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )