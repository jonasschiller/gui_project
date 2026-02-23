import customtkinter as ctk
from tkinter import filedialog
from .components import add_info_btn
from .synthetic_population import SyntheticPopulationWindow

class HeaderFrame(ctk.CTkFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app_instance
        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Tool (.jar):").grid(row=0, column=0, padx=10, pady=10)
        self.jar_path_var = ctk.StringVar()
        self.jar_entry = ctk.CTkEntry(self, textvariable=self.jar_path_var, placeholder_text="Select path to the Kotlin tool .jar file")
        self.jar_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        ctk.CTkButton(self, text="Browse", width=100, command=self.browse_jar).grid(row=0, column=2, padx=10, pady=10)

    def browse_jar(self):
        filename = filedialog.askopenfilename(filetypes=[("Jar Files", "*.jar"), ("All Files", "*.*")])
        if filename:
            self.jar_path_var.set(filename)

    def get_jar_path(self):
        return self.jar_path_var.get()


class MandatoryFrame(ctk.CTkFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app_instance
        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Mandatory Arguments", font=("Roboto", 16, "bold")).grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky="w")

        # geojson_area
        self._add_mandatory_label(1, "Area GeoJSON:", "Path to the GeoJSON file that defines the area for which you want to generate mobility demand.\nHelpful websites: https://geojson.io, https://polygons.openstreetmap.fr")
        self.area_geojson_var = ctk.StringVar()
        self.area_geojson_entry = ctk.CTkEntry(self, textvariable=self.area_geojson_var, placeholder_text="Path to Area GeoJSON")
        self.area_geojson_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkButton(self, text="Browse", width=80, command=lambda: self.browse_file(self.area_geojson_var, filetypes=[("GeoJSON", "*.geojson"), ("JSON", "*.json")])).grid(row=1, column=2, padx=10, pady=5)

        # osm_file
        self._add_mandatory_label(2, "OSM File:", "Path to an osm.pbf file that covers the area completely.\nRecommended download: https://download.geofabrik.de/")
        self.osm_file_var = ctk.StringVar()
        self.osm_file_entry = ctk.CTkEntry(self, textvariable=self.osm_file_var, placeholder_text="Path to osm.pbf")
        self.osm_file_entry.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkButton(self, text="Browse", width=80, command=lambda: self.browse_file(self.osm_file_var, filetypes=[("OSM PBF", "*.pbf")])).grid(row=2, column=2, padx=10, pady=5)

    def _add_mandatory_label(self, row, text, help_text):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=row, column=0, padx=10, pady=5, sticky="w")
        lbl = ctk.CTkLabel(frame, text=text)
        lbl.pack(side="left")
        add_info_btn(frame, help_text, self.app)

    def browse_file(self, string_var, filetypes=[("All Files", "*.*")]):
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            string_var.set(filename)

    def get_area_geojson(self):
        return self.area_geojson_var.get()

    def get_osm_file(self):
        return self.osm_file_var.get()


class OptionalFrame(ctk.CTkScrollableFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app_instance
        self.grid_columnconfigure(1, weight=1)
        self.options = {}
        self.current_opt_row = 3

        # -- n_agents vs share_pop (Mutually Exclusive)
        self._add_section_header(0, "Population Size (Mutually Exclusive)")
        self.pop_mode_var = ctk.StringVar(value="n_agents")
        
        self.pop_radio_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.pop_radio_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10)
        
        f1 = ctk.CTkFrame(self.pop_radio_frame, fg_color="transparent")
        f1.pack(side="left", padx=10)
        ctk.CTkRadioButton(f1, text="Number of Agents", variable=self.pop_mode_var, value="n_agents").pack(side="left")
        add_info_btn(f1, "Number of agents to simulate.\nIf populate_buffer_area = y, additional agents are created to populate the buffer area.", self.app)

        f2 = ctk.CTkFrame(self.pop_radio_frame, fg_color="transparent")
        f2.pack(side="left", padx=10)
        ctk.CTkRadioButton(f2, text="Share of Pop (0.0 - 1.0)", variable=self.pop_mode_var, value="share_pop").pack(side="left")
        add_info_btn(f2, "Share of the population to simulate. 0.0 = 0%, 1.0 = 100%\nIf populate_buffer_area = y, additional agents are created to populate the buffer area.", self.app)

        self.pop_value_var = ctk.StringVar(value="1000")
        self.pop_value_entry = ctk.CTkEntry(self, textvariable=self.pop_value_var)
        self.pop_value_entry.grid(row=2, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        # Helper to add simpler options
        self._add_entry_option("n_days", "Days to Simulate (int):", "1", "Number of days to simulate")
        self._add_combobox_option("start_wd", "Start Weekday:", ["UNDEFINED", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"], "UNDEFINED", "First weekday to simulate. If UNDEFINED, all simulated days will be UNDEFINED.")
        self._add_entry_option("out", "Output File:", "output.json", "Output file.\nFormat inferred from ending: .json, .xml (MATSim), .db (SQLite)")
        self._add_combobox_option("routing_mode", "Routing Mode:", ["GRAPHHOPPER", "BEELINE"], "GRAPHHOPPER", "Distance calculation method for destination choice:\n- BEELINE: Euclidean distance\n- GRAPHHOPPER: Routed distance by car")
        
        self._add_file_option("od", "OD Matrix (GeoJSON):", "Path to an OD-Matrix in GeoJSON format. Used to calibrate the model to the area using k-factors.")
        self._add_file_option("census", "Census Data (GeoJSON):", "Path to population data in GeoJSON format.\nShould cover the entire area, but can cover more.")
        self._add_entry_option("grid_precision", "Grid Precision (m):", "150.0", "Allowed average distance between a focus area building and its corresponding TAZ center.\nIncreases quadratically in buffer area.")
        self._add_entry_option("buffer", "Buffer Distance (m):", "0.0", "Distance to buffer the focus area to account for surrounding traffic.")
        self._add_entry_option("seed", "RNG Seed:", "", "RNG seed.")
        
        self._add_path_option("cache_dir", "Cache Directory:", "omosim_cache/", "Cache directory")
        
        self._add_checkbox_option("populate_buffer_area", "Populate Buffer Area", False, "Determines if home locations of agents can be in the buffer area.\nIf 'y', additional agents created to match census proportion.")
        
        self._add_entry_option("distance_matrix_cache_size", "Dist. Matrix Cache Size:", "400000000", "Max entries of distance matrix to precompute (only for GRAPHHOPPER).\nHigh value = high RAM usage/startup time but faster run.")
        
        self._add_combobox_option("mode_choice", "Mode Choice:", ["NONE", "GTFS"], "NONE", "Type of mode choice.\nNONE: Undefined modes.\nGTFS: Logit model with public transit.")
        
        self._add_checkbox_option("return_path_coords", "Return Path Coords", False, "Whether lat/lon coordinates of chosen trip paths are returned.")
        
        # Population File with Synthetic Population Button
        self._add_label_with_info("Population File (JSON/CSV):", "Path to JSON (socio-demographic) or CSV (synthetic population) file.")
        
        pop_file_frame = ctk.CTkFrame(self, fg_color="transparent")
        pop_file_frame.grid(row=self.current_opt_row, column=1, padx=10, pady=2, sticky="ew")
        pop_file_frame.grid_columnconfigure(0, weight=1)
        
        self.options["population_file"] = ctk.StringVar()
        ctk.CTkEntry(pop_file_frame, textvariable=self.options["population_file"]).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkButton(pop_file_frame, text="...", width=40, command=lambda: self.browse_file(self.options["population_file"])).grid(row=0, column=1, padx=(0, 5))
        ctk.CTkButton(pop_file_frame, text="Create Synthetic Population", width=180, command=self.open_synthetic_population_window).grid(row=0, column=2)
        
        self.current_opt_row += 1
        self._add_file_option("activity_group_file", "Activity Group File (JSON):", "Describes activity chains and dwell-time distribution.")
        self._add_entry_option("n_worker", "N Workers (Threads):", "", "Number of parallel coroutines (Default: CPU Cores).")
        
        # GTFS can be zip or folder, so use _add_path_option which uses browse_file (which defaults to *.* but we can improve)
        # However, _add_path_option sets a default. We want _add_file_option but with directory support...
        # Let's customize GTFS option
        self._add_label_with_info("GTFS File (Zip/Dir):", "GTFS for the area. Required for public transit routing.")
        gtfs_frame = ctk.CTkFrame(self, fg_color="transparent")
        gtfs_frame.grid(row=self.current_opt_row, column=1, padx=10, pady=2, sticky="ew")
        gtfs_frame.grid_columnconfigure(0, weight=1)
        self.options["gtfs_file"] = ctk.StringVar()
        ctk.CTkEntry(gtfs_frame, textvariable=self.options["gtfs_file"]).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        # Button to browse file (Zip)
        ctk.CTkButton(gtfs_frame, text="Zip", width=40, command=lambda: self.browse_file(self.options["gtfs_file"], filetypes=[("Zip", "*.zip")])).grid(row=0, column=1, padx=(0, 2))
        # Button to browse folder
        ctk.CTkButton(gtfs_frame, text="Dir", width=40, command=lambda: self.browse_directory(self.options["gtfs_file"])).grid(row=0, column=2)
        self.current_opt_row += 1
        
        self._add_entry_option("mapdata_overture", "Mapdata Overture Release:", "", "Use Overture map data instead of OSM.\nUsage: RELEASE string.")
        self._add_entry_option("matsim_output_crs", "MatSIM Output CRS:", "EPSG:4326", "CRS of MatSIM output.")
        self._add_file_option("shared_office_locations", "Shared Office Locs:", "Locations of shared offices in target region.")
        self._add_file_option("predefined_buildings", "Predefined Buildings (GeoJSON):", "GeoJSON file containing predefined building structures.")

        # Mode Speed Up
        self._add_section_header(self.current_opt_row, "Mode Speed Up (e.g. CAR_DRIVER=0.3)")
        self.current_opt_row += 1
        
        speed_up_info_frame = ctk.CTkFrame(self, fg_color="transparent")
        speed_up_info_frame.grid(row=self.current_opt_row-1, column=1, sticky="w")
        ctk.CTkLabel(speed_up_info_frame, text="Info", font=("Roboto", 10)).pack(side="left")
        add_info_btn(speed_up_info_frame, "Multiply travel time of each trip of the mode by factor.\nExample: CAR_DRIVER=0.3", self.app)

        self.mode_speed_up_textbox = ctk.CTkTextbox(self, height=50, border_width=1, border_color="gray50", corner_radius=6)
        self.mode_speed_up_textbox.grid(row=self.current_opt_row, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        self.current_opt_row += 1

        self._add_file_option("calibration_file_gravity", "Calib. File (Gravity):", "[EXPERIMENTAL] Calibration file for gravity model (destination choice).")
        self._add_file_option("calibration_file_mode_choice", "Calib. File (Mode):", "[EXPERIMENTAL] Calibration file for mode choice.")
        self._add_file_option("calibration_file_route_choice", "Calib. File (Route):", "[EXPERIMENTAL] Calibration file for route choice.")

    def _add_section_header(self, row, text):
        ctk.CTkLabel(self, text=text, font=("Roboto", 14, "bold"), text_color="gray70").grid(row=row, column=0, columnspan=2, padx=10, pady=(15, 5), sticky="w")

    def _add_label_with_info(self, text, help_text):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=self.current_opt_row, column=0, padx=10, pady=2, sticky="w")
        ctk.CTkLabel(frame, text=text).pack(side="left")
        add_info_btn(frame, help_text, self.app)

    def _add_entry_option(self, key, label, default, help_text=""):
        self._add_label_with_info(label, help_text)
        var = ctk.StringVar(value=default)
        ctk.CTkEntry(self, textvariable=var).grid(row=self.current_opt_row, column=1, padx=10, pady=2, sticky="ew")
        self.options[key] = var
        self.current_opt_row += 1

    def _add_combobox_option(self, key, label, values, default, help_text=""):
        self._add_label_with_info(label, help_text)
        var = ctk.StringVar(value=default)
        ctk.CTkComboBox(self, variable=var, values=values).grid(row=self.current_opt_row, column=1, padx=10, pady=2, sticky="ew")
        self.options[key] = var
        self.current_opt_row += 1

    def _add_checkbox_option(self, key, label, default=False, help_text=""):
        var = ctk.BooleanVar(value=default)
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=self.current_opt_row, column=0, columnspan=2, padx=10, pady=5, sticky="w")
        ctk.CTkCheckBox(frame, text=label, variable=var).pack(side="left")
        add_info_btn(frame, help_text, self.app)
        self.options[key] = var
        self.current_opt_row += 1

    def _add_file_option(self, key, label, help_text=""):
        self._add_label_with_info(label, help_text)
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=self.current_opt_row, column=1, padx=10, pady=2, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        var = ctk.StringVar()
        ctk.CTkEntry(frame, textvariable=var).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkButton(frame, text="...", width=40, command=lambda: self.browse_file(var)).grid(row=0, column=1)
        self.options[key] = var
        self.current_opt_row += 1

    def _add_path_option(self, key, label, default, help_text=""):
        self._add_file_option(key, label, help_text)
        self.options[key].set(default)

    def browse_file(self, string_var, filetypes=[("All Files", "*.*")]):
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            string_var.set(filename)

    def open_synthetic_population_window(self):
        SyntheticPopulationWindow(self.app)

    def browse_directory(self, string_var):
        dirname = filedialog.askdirectory()
        if dirname:
            string_var.set(dirname)

    def get_options(self):
        return self.options
    
    def get_pop_mode(self):
        return self.pop_mode_var.get()
    
    def get_pop_value(self):
        return self.pop_value_var.get()

    def get_mode_speed_up(self):
        val = self.mode_speed_up_textbox.get("1.0", "end-1c")
        # Allow comma or newline separation
        return val.replace(',', '\n').split('\n')


class DRTFrame(ctk.CTkFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs, fg_color="transparent")
        self.app = app_instance
        
        # Grid to center the content container
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=0)

        ctk.CTkLabel(self.container, text="DRT Configuration", font=("Roboto", 24, "bold")).pack(pady=(0, 20))

        input_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        input_frame.pack()

        ctk.CTkLabel(input_frame, text="JSON Config:").pack(side="left", padx=10)
        self.json_path_var = ctk.StringVar()
        self.json_entry = ctk.CTkEntry(input_frame, textvariable=self.json_path_var, width=400, placeholder_text="Select DRT JSON configuration file")
        self.json_entry.pack(side="left", padx=10)
        ctk.CTkButton(input_frame, text="Browse", width=100, command=self.browse_json).pack(side="left", padx=10)

    def browse_json(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if filename:
            self.json_path_var.set(filename)

    def get_json_path(self):
        return self.json_path_var.get()


class ResultAnalysisFrame(ctk.CTkFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs, fg_color="transparent")
        self.app = app_instance
        
        # Grid to center content
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=0)

        ctk.CTkLabel(self.container, text="Result Analysis", font=("Roboto", 24, "bold")).pack(pady=(0, 20))

        input_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        input_frame.pack()

        self.result_path_var = ctk.StringVar()
        self.result_entry = ctk.CTkEntry(input_frame, textvariable=self.result_path_var, width=400, placeholder_text="Path to simulation results (.json, .xml, .db)")
        self.result_entry.pack(side="left", padx=10)
        ctk.CTkButton(input_frame, text="Read Result", width=100, command=self.browse_result).pack(side="left", padx=10)

    def browse_result(self):
        filename = filedialog.askopenfilename(filetypes=[
            ("Result Files", "*.json *.xml *.db"), 
            ("JSON", "*.json"), 
            ("XML", "*.xml"), 
            ("SQLite", "*.db"), 
            ("All Files", "*.*")
        ])
        if filename:
            self.result_path_var.set(filename)


class RunConsoleFrame(ctk.CTkFrame):
    def __init__(self, master, run_command, cancel_command, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.run_button = ctk.CTkButton(self, text="RUN SIMULATION", font=("Roboto", 16, "bold"), height=40, fg_color="green", hover_color="darkgreen", command=run_command)
        self.run_button.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.cancel_button = ctk.CTkButton(self, text="CANCEL SIMULATION", font=("Roboto", 16, "bold"), height=40, fg_color="red", hover_color="darkred", command=cancel_command)
        # Initially hidden
        # self.cancel_button.grid(row=0, column=1, padx=10, pady=10, sticky="ew") 
        
        self.console = ctk.CTkTextbox(self, height=150, font=("Consolas", 12))
        self.console.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        self.console.insert("0.0", "Ready to run...\n")

    def set_run_state(self, is_running):
        if is_running:
            self.run_button.grid_remove()
            self.cancel_button.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        else:
            self.cancel_button.grid_remove()
            self.run_button.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

    def log(self, message):
        self.console.insert("end", message + "\n")
        self.console.see("end")

    def insert_text(self, text):
        self.console.insert("end", text)
        self.console.see("end")
