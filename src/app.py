import customtkinter as ctk
from tkinter import messagebox
import subprocess
import threading
import time
from .components import InfoOverlay
from .ui_sections import HeaderFrame, MandatoryFrame, OptionalFrame, RunConsoleFrame, DRTFrame, ResultAnalysisFrame

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Omosim Visualization")
        self.geometry("1000x800")
        self.after(0, lambda: self.state('zoomed'))
        
        self.active_overlay = None

        # Configure grid for the main window (holds the tabview)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Tabview ---
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.tabview.add("Simulation")
        self.tabview.add("Demand Responsive Transit")
        self.tabview.add("Result Analysis")


        # --- Simulation Tab Configuration ---
        self.sim_tab = self.tabview.tab("Simulation")
        self.sim_tab.grid_columnconfigure(0, weight=1)
        self.sim_tab.grid_rowconfigure(0, weight=0) # Header
        self.sim_tab.grid_rowconfigure(1, weight=0) # Mandatory
        self.sim_tab.grid_rowconfigure(2, weight=1) # Optional (Scrollable)
        self.sim_tab.grid_rowconfigure(3, weight=0) # Run/Console

        # --- Header Section (Jar Selection) ---
        self.header = HeaderFrame(self.sim_tab, self)
        self.header.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        # --- Mandatory Arguments Section ---
        self.mandatory = MandatoryFrame(self.sim_tab, self)
        self.mandatory.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")

        # --- Optional Arguments Section (Scrollable) ---
        self.optional = OptionalFrame(self.sim_tab, self, label_text="Optional Arguments")
        self.optional.grid(row=2, column=0, padx=10, pady=(0, 5), sticky="nsew")

        # --- Footer Section (Run & Console) ---
        self.footer = RunConsoleFrame(self.sim_tab, self.run_tool, self.cancel_tool)
        self.footer.grid(row=3, column=0, padx=10, pady=5, sticky="ew")

        # --- DRT Tab Configuration ---
        self.drt_tab = self.tabview.tab("Demand Responsive Transit")
        self.drt_tab.grid_columnconfigure(0, weight=1)
        self.drt_tab.grid_rowconfigure(0, weight=1)
        
        self.drt_frame = DRTFrame(self.drt_tab, self)
        self.drt_frame.grid(row=0, column=0, sticky="nsew")

        # --- Result Analysis Tab Configuration ---
        self.result_tab = self.tabview.tab("Result Analysis")
        self.result_tab.grid_columnconfigure(0, weight=1)
        self.result_tab.grid_rowconfigure(0, weight=1)
        
        self.result_frame = ResultAnalysisFrame(self.result_tab, self)
        self.result_frame.grid(row=0, column=0, sticky="nsew")



        self.current_process = None

        # Global click listener for dismissing overlay
        self.bind_all("<Button-1>", self.check_click_dismiss)

    def check_click_dismiss(self, event):
        if not self.active_overlay:
            return

        try:
            # Determine if the click target is the button itself or the overlay
            clicked_widget = event.widget
            
            # Check if click is on the button that opened the current overlay
            is_on_button = False
            curr = clicked_widget
            while curr:
                if curr == self.active_overlay.widget:
                    is_on_button = True
                    break
                if not hasattr(curr, "master") or curr.master == curr: break
                curr = curr.master

            if is_on_button:
                # Let the button's command handle the toggle logic
                return

            # Note: We also dismiss if the click is inside the overlay itself,
            # as the user requested "anywhere else" and it's just a static info popup.
            self.dismiss_overlay()
        except Exception:
            # Fallback to dismissal if anything goes wrong during check
            self.dismiss_overlay()

    def dismiss_overlay(self):
        if self.active_overlay:
            try:
                self.active_overlay.destroy()
            except:
                pass
            self.active_overlay = None
            # Store dismissal time to prevent immediate re-opening if events race
            self._last_dismiss_time = time.time()

    def show_info_overlay(self, widget, text):
        # Safety check: if we just dismissed an overlay in this click sequence, 
        # wait a tiny bit before allowing a new one (prevents flickering)
        if hasattr(self, "_last_dismiss_time"):
            if time.time() - self._last_dismiss_time < 0.1:
                return

        if self.active_overlay:
            # If clicking the same button, just close it (toggle behavior)
            if hasattr(self.active_overlay, 'widget') and self.active_overlay.widget == widget:
                self.dismiss_overlay()
                return

            self.dismiss_overlay()
            
        self.active_overlay = InfoOverlay(self, text, widget)


    # --- Running ---

    def log(self, message):
        self.footer.log(message)

    def cancel_tool(self):
        if self.current_process and self.current_process.poll() is None:
            self.log("\nAttempting to cancel process...")
            self.current_process.terminate() # or kill()
            # self.current_process = None # Will be handled in thread
        else:
            self.log("\nNo running process to cancel.")

    def run_tool(self):
        jar_path = self.header.get_jar_path().strip()
        if not jar_path:
            messagebox.showerror("Error", "Please select the Kotlin Tool .jar file.")
            return

        area_geojson = self.mandatory.get_area_geojson().strip()
        osm_file = self.mandatory.get_osm_file().strip()
        
        if not area_geojson or not osm_file:
            messagebox.showerror("Error", "Please provide both Area GeoJSON and OSM File.")
            return

        # Build Command
        cmd = ["java", "-jar", jar_path]
        
        # Mandatory
        cmd.append(area_geojson)
        cmd.append(osm_file)
        
        # Mutually Exclusive Population
        pop_mode = self.optional.get_pop_mode()
        pop_val = self.optional.get_pop_value().strip()
        if pop_val:
            if pop_mode == "n_agents":
                cmd.extend(["--n_agents", pop_val])
            elif pop_mode == "share_pop":
                cmd.extend(["--share_pop", pop_val])

        # Optional
        options = self.optional.get_options()
        for key, var in options.items():
            val = ""
            if isinstance(var, ctk.BooleanVar):
                if var.get(): # Checkbox true
                    cmd.append(f"--{key}")
            else:
                val = str(var.get()).strip()
                if val and val != "UNDEFINED" and val != "":
                     cmd.extend([f"--{key}", val])

        # Speed Up (Textbox)
        speed_up_lines = self.optional.get_mode_speed_up()
        for line in speed_up_lines:
            if line.strip():
                cmd.extend(["--mode_speed_up", line.strip()])

        self.log("-" * 50)
        self.log(f"Executing: {' '.join(cmd)}")
        self.log("-" * 50)
        
        self.footer.set_run_state(True)
        
        def run_thread():
            try:
                # Use shell=False for list args. 
                # Note on Windows with java: sometimes shell=True helps with path resolution if not in PATH, 
                # but cmd list is safer.
                self.current_process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, universal_newlines=True
                )
                for line in self.current_process.stdout:
                    self.footer.insert_text(line)
                self.current_process.wait()
                self.log(f"\nProcess finished with exit code {self.current_process.returncode}")
            except Exception as e:
                self.log(f"\nError starting process: {e}")
            finally:
                self.current_process = None
                self.after(0, lambda: self.footer.set_run_state(False))

        threading.Thread(target=run_thread, daemon=True).start()
