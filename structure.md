# Project Structure

This document describes the structure of the **Kotlin Tool Runner GUI** project.

## Directory Overview

- **Root**: Contains the main entry point `main.py` and project configuration files.
- **src/**: Contains the source code for the Python GUI application.
- **DUT-Synthetic-Population/**: Contains scripts related to synthetic population generation.
- **tests/**: Contains automated tests for the application, including UI structure verification.
- **omosim_cache/**: (Generated) Cache directory for simulation data.

## Key Files

### Root
- `main.py`: Entry point for the application. Initializes and runs the `App`.
- `requirements.txt`: Python dependencies.

### src/
- `app.py`: Main application class (`App`). Sets up the main window, grid layout, and orchestrates the UI sections.
- `ui_sections.py`: Contains the detached UI sections (Header, Mandatory, Optional, Footer, Console) to keep `app.py` clean.
- `components.py`: Reusable UI components, such as the `InfoOverlay` for tooltips.
- `synthetic_population.py`: Logic and UI for generating synthetic populations using CTAB-GAN.
- `__init__.py`: Package initialization.

### DUT-Synthetic-Population/
- `generate.py`: Script to generate synthetic population data.
- `data_preparation.py`: (If present) Data preprocessing scripts.
- `ctabgan_synthesizer.py`: (If present) CTAB-GAN model implementation.

## Design Patterns

- **Modular UI**: The UI is broken down into separate classes (Frames) in `ui_sections.py` to improve readability and maintainability.
- **Tkinter/CustomTkinter**: The GUI is built using `customtkinter` for a modern look.
- **Component-Based**: Reusable widgets like `InfoOverlay` are separated into `components.py`.
