import customtkinter as ctk
from tkinter import filedialog, messagebox
import subprocess
import os
import threading

class SyntheticPopulationWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Create Synthetic Population")
        self.geometry("600x400")
        self.attributes("-topmost", True)
        
        # Make modal? 
        self.grab_set() # Optional: makes it modal (blocks main window) - let's keep it non-modal for now or let user decide.
        # User asked for "another window", usually non-modal is friendlier but modal prevents confusion. 
        # Let's stick to standard dependent window.
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0) # Title/Info
        self.grid_rowconfigure(1, weight=1) # Content
        self.grid_rowconfigure(2, weight=0) # Action
        
        # Main Container
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, rowspan=3, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(1, weight=1)

        current_row = 0
        
        # Header
        ctk.CTkLabel(self.main_frame, text="Synthetic Population Creator", font=("Roboto", 18, "bold")).grid(row=current_row, column=0, columnspan=3, pady=(10, 20))
        current_row += 1

        # 1. CTAB-GAN Model File
        ctk.CTkLabel(self.main_frame, text="CTAB-GAN Model (.pkl):").grid(row=current_row, column=0, sticky="w", padx=10, pady=10)
        self.model_path_var = ctk.StringVar()
        self.model_entry = ctk.CTkEntry(self.main_frame, textvariable=self.model_path_var, placeholder_text="Path to saved CTAB-GAN model")
        self.model_entry.grid(row=current_row, column=1, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(self.main_frame, text="Browse", width=80, command=self.browse_model).grid(row=current_row, column=2, padx=10, pady=10)
        current_row += 1

        # 2. Number of Agents
        ctk.CTkLabel(self.main_frame, text="Number of Agents:").grid(row=current_row, column=0, sticky="w", padx=10, pady=10)
        self.n_agents_var = ctk.StringVar(value="1000")
        self.n_agents_entry = ctk.CTkEntry(self.main_frame, textvariable=self.n_agents_var)
        self.n_agents_entry.grid(row=current_row, column=1, sticky="ew", padx=10, pady=10)
        current_row += 1

        # 3. Output File Location
        ctk.CTkLabel(self.main_frame, text="Output File (.csv):").grid(row=current_row, column=0, sticky="w", padx=10, pady=10)
        self.output_path_var = ctk.StringVar()
        self.output_entry = ctk.CTkEntry(self.main_frame, textvariable=self.output_path_var, placeholder_text="Path to save synthetic population")
        self.output_entry.grid(row=current_row, column=1, sticky="ew", padx=10, pady=10)
        ctk.CTkButton(self.main_frame, text="Save As", width=80, command=self.browse_output).grid(row=current_row, column=2, padx=10, pady=10)
        current_row += 1

        # Spacer
        self.main_frame.grid_rowconfigure(current_row, weight=1)
        current_row += 1

        # Action Button
        self.generate_btn = ctk.CTkButton(self.main_frame, text="Generate Population", fg_color="green", hover_color="darkgreen", height=40, command=self.generate_population)
        self.generate_btn.grid(row=current_row, column=0, columnspan=3, sticky="ew", padx=20, pady=20)
        
    def browse_model(self):
        filename = filedialog.askopenfilename(filetypes=[("Pickle Files", "*.pkl"), ("All Files", "*.*")])
        if filename:
            self.model_path_var.set(filename)

    def browse_output(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if filename:
            self.output_path_var.set(filename)

    def generate_population(self):
        model_path = self.model_path_var.get()
        n_agents = self.n_agents_var.get()
        output_path = self.output_path_var.get()

        if not model_path or not n_agents or not output_path:
            messagebox.showerror("Error", "Please fill in all fields.")
            self.lift() # Bring back to top after message box
            return

        # Disable button to prevent double clicks
        self.generate_btn.configure(state="disabled", text="Generating...")
        
        def run_generation():
            try:
                # Path to script
                # Assuming this file is in src/, project root is one up
                project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                script_dir = os.path.join(project_root, "DUT-Synthetic-Population")
                script_path = os.path.join(script_dir, "generate_agents.py")
                
                if not os.path.exists(script_path):
                     raise FileNotFoundError(f"Script not found: {script_path}")

                cmd = [
                    "python", 
                    "generate_agents.py",
                    "--n", n_agents,
                    "--model_path", model_path,
                    "--output", output_path
                ]
                
                # Run subprocess
                # We set cwd to script_dir because the script uses relative path "./CTAB-GAN-Plus"
                process = subprocess.run(
                    cmd, 
                    cwd=script_dir,
                    capture_output=True,
                    text=True,
                    check=True
                )
                
                print(process.stdout) # Log to console for main app
                self.after(0, lambda: messagebox.showinfo("Success", f"Population generated successfully!\n\n{process.stdout.strip().splitlines()[-1]}"))
                
            except subprocess.CalledProcessError as e:
                print(e.stderr)
                self.after(0, lambda: messagebox.showerror("Error", f"Generation failed:\n{e.stderr}"))
            except Exception as e:
                print(e)
                self.after(0, lambda: messagebox.showerror("Error", f"An unexpected error occurred:\n{str(e)}"))
            finally:
                 self.after(0, lambda: self.generate_btn.configure(state="normal", text="Generate Population"))
                 self.after(0, self.lift)

        threading.Thread(target=run_generation, daemon=True).start()
