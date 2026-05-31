import sys
sys.path.insert(0, '.')

from main import app
import json

print("Registered routes:")
for route in app.routes:
    if hasattr(route, 'methods') and hasattr(route, 'path'):
        print(f"- Methods: {route.methods}, Path: {route.path}")

print("\nFull app routes details:")
for i, route in enumerate(app.routes):
    print(f"{i}: {type(route).__name__} - {getattr(route, 'path', 'N/A')}")
    if hasattr(route, 'methods'):
        print(f"   Methods: {route.methods}")