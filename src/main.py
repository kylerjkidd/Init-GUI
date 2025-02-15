# src/main.py
import tkinter
import customtkinter
from app import App

def main():
    # Set initial theme settings
    customtkinter.set_appearance_mode("Light")
    customtkinter.set_default_color_theme("blue")
    
    try:
        # Create and run the application
        app = App()
        app.mainloop()
    except Exception as e:
        print(f"Error running application: {e}")

if __name__ == "__main__":
    main()