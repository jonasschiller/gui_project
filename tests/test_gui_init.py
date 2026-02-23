import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

import customtkinter as ctk
from src.app import App

def test_gui():
    print("Initializing App...")
    try:
        app = App()
        app.update() # Force UI update to check grid
        
        # Check tabs
        print("Checking tabs...")
        if "Simulation" not in app.tabview._tab_dict:
            print("FAILED: Simulation tab missing")
            return
        if "Result Analysis" not in app.tabview._tab_dict:
            print("FAILED: Result Analysis tab missing")
            return
        
        print("Checking Simulation tab content...")
        # Check if helper frames are parented correctly (by checking if they exist without error)
        if not app.header.winfo_exists():
             print("FAILED: Header frame does not exist")
        
        print("SUCCESS: App initialized with tabs.")
        app.destroy()
    except Exception as e:
        print(f"FAILED: Exception occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gui()
