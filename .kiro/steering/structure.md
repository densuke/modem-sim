# Project Structure Steering Document

## 1. Root Directory Organization

The root directory contains the main application logic, tests, configuration files, and frontend assets.

- **`/modem_sim`**: The core Python package containing all backend logic for the simulation.
- **`/tests`**: Unit and integration tests for the `modem_sim` package, using the pytest framework.
- **`/static`**: Frontend files (HTML, CSS, JavaScript) for the web-based user interface.
- **`/.kiro`**: Contains steering and specification documents for development guidance.
- **`main.py`**: The main FastAPI application entry point.
- **`pyproject.toml`**: Project metadata and dependencies, managed by `uv`.
- **`.gitignore`**: Specifies files and directories to be ignored by Git.
- **`README.md`**: Main project documentation.

## 2. Subdirectory Structures

### `/modem_sim`
This package holds the core logic of the modem simulation, broken down by functionality.

- `encoder.py`: Handles the conversion from text to a bitstream and then to a waveform (modulation).
- `decoder.py`: Handles the conversion from a waveform back to a bitstream (demodulation) and then to text.
- `noise.py`: Contains functions for adding different types of noise (e.g., AWGN, impulse noise) to the waveform.
- `error_correction.py`: Implements error correction and detection codes, such as Hamming codes and CRC for V.42.

### `/tests`
This directory mirrors the structure of the `modem_sim` package for testing purposes.

- `test_encoder.py`: Tests for the encoding logic.
- `test_decoder.py`: Tests for the decoding logic.
- `test_noise.py`: Tests for the noise generation functions.
- `test_error_correction.py`: Tests for the error correction algorithms.

### `/static`
Contains all client-side files for the web interface.

- `index.html`: The main HTML file for the user interface.
- `style.css`: CSS for styling the UI.
- `script.js`: JavaScript for UI interactivity and communication with the backend API.

## 3. Code Organization Patterns

- **Functional Modularity**: The backend code is organized into modules based on their function within the data transmission chain (e.g., `encoder`, `decoder`, `noise`). This promotes separation of concerns.
- **Stateless Functions**: Most simulation logic is implemented as pure, stateless functions that take data, process it, and return the result. This makes them easy to test and reason about.
- **API Layer**: `main.py` serves as the API layer, exposing the simulation functionalities to the frontend via FastAPI endpoints.

## 4. File Naming Conventions

- **Python Modules**: Lowercase with underscores (e.g., `error_correction.py`).
- **Test Files**: Prefixed with `test_` followed by the module name (e.g., `test_encoder.py`).
- **Static Files**: Standard web conventions (`index.html`, `style.css`, `script.js`).

## 5. Import Organization

- Imports are organized according to PEP 8 standards, grouped into:
    1. Standard library imports (e.g., `typing`).
    2. Third-party library imports (e.g., `numpy`, `fastapi`).
    3. Local application/library specific imports.
- The `ruff` tool is configured to enforce this ordering automatically.

## 6. Key Architectural Principles

- **Decoupled Frontend/Backend**: The frontend (in `/static`) is completely decoupled from the backend (`main.py` and `modem_sim/`). They communicate solely through the FastAPI REST API.
- **Simulation Pipeline**: The overall process follows a clear pipeline: Text -> Bits -> Waveform -> (Noise) -> Waveform -> Bits -> Text. Each stage is handled by a dedicated module.
- **Configurability via API**: Simulation parameters (like SNR, bps, frequencies) are not hardcoded but are passed as arguments through the API, allowing for flexible control from the UI.
