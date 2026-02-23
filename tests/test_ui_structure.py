import unittest
import customtkinter as ctk
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ui_sections import HeaderFrame, MandatoryFrame, OptionalFrame
from src.app import App

class TestUIStructure(unittest.TestCase):
    class MockApp:
        def show_info_overlay(self, widget, text):
            pass

    @classmethod
    def setUpClass(cls):
        # Initialize root for all tests
        cls.root = ctk.CTk()
        # Mock app instance
        cls.app = cls.MockApp()

    @classmethod
    def tearDownClass(cls):
        cls.root.destroy()

    def test_header_frame_init(self):
        """Test if HeaderFrame initializes and contains key widgets."""
        header = HeaderFrame(self.root, self.app)
        self.assertIsInstance(header, ctk.CTkFrame)
        # Check if entry var exists
        self.assertIsInstance(header.jar_path_var, ctk.StringVar)
        # Check if get_jar_path returns value (initially empty)
        self.assertEqual(header.get_jar_path(), "")

    def test_mandatory_frame_init(self):
        """Test if MandatoryFrame initializes correctly."""
        mandatory = MandatoryFrame(self.root, self.app)
        self.assertIsInstance(mandatory, ctk.CTkFrame)
        self.assertIsInstance(mandatory.area_geojson_var, ctk.StringVar)
        self.assertIsInstance(mandatory.osm_file_var, ctk.StringVar)

    def test_optional_frame_init(self):
        """Test if OptionalFrame initializes and options are accessible."""
        optional = OptionalFrame(self.root, self.app, label_text="Optional")
        self.assertIsInstance(optional, ctk.CTkScrollableFrame)
        
        # Test a few known options
        options = optional.get_options()
        self.assertIn("n_days", options)
        self.assertIn("out", options)
        self.assertEqual(options["n_days"].get(), "1")
        
        # Test pop mode default
        self.assertEqual(optional.get_pop_mode(), "n_agents")

        # Test mode speed up (comma separated)
        optional.mode_speed_up_textbox.insert("1.0", "CAR=0.5, PT=1.2")
        self.assertEqual(optional.get_mode_speed_up(), ["CAR=0.5", " PT=1.2"])



    def test_run_console_frame_init(self):
        """Test if RunConsoleFrame initializes."""
        from src.ui_sections import RunConsoleFrame
        # Need dummy run and cancel commands
        def dummy_run(): pass
        def dummy_cancel(): pass
        footer = RunConsoleFrame(self.root, dummy_run, dummy_cancel)
        self.assertIsInstance(footer, ctk.CTkFrame)

    def test_drt_frame_init(self):
        """Test if DRTFrame initializes correctly."""
        from src.ui_sections import DRTFrame
        drt = DRTFrame(self.root, self.app)
        self.assertIsInstance(drt, ctk.CTkFrame)
        self.assertIsInstance(drt.json_path_var, ctk.StringVar)


if __name__ == '__main__':
    unittest.main()
