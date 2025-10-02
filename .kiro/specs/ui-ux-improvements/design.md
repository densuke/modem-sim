# Technical Design: UI/UX Improvements

## Overview
**Purpose**: This feature improves the user experience of the Modem Simulator by refining the user interface flow.
**Users**: Students, researchers, and developers using the simulator will benefit from a more intuitive and less confusing interface.
**Impact**: This feature modifies the frontend logic to guide the user through the simulation steps and simplifies the default UI layout.

### Goals
- Prevent users from using stale simulation results by managing button states.
- Simplify the UI by hiding advanced and infrequently used settings by default.
- Guide the user through the correct sequence of operations: Encode -> (Add Noise) -> Decode.

### Non-Goals
- This design does not cover any changes to the backend API or simulation logic.
- It does not introduce new simulation parameters or features.

## Architecture

### Existing Architecture Analysis
The project follows a decoupled frontend/backend architecture. The frontend consists of static HTML, CSS, and JavaScript files (`static/`) that communicate with a Python FastAPI backend via a REST API. The existing `script.js` handles all UI logic, event handling, and API calls in a single script. This design will extend the existing JavaScript logic without altering the overall architecture.

### Technology Stack and Design Decisions
This feature aligns with the existing technology stack (`HTML`, `CSS`, `JavaScript`) as defined in `tech.md`. No new dependencies are required.

**Key Design Decisions**:
- **Decision**: Use vanilla JavaScript and direct DOM manipulation for all UI changes.
- **Context**: The existing frontend is built with plain JavaScript, and the required changes (disabling buttons, toggling visibility) are simple DOM manipulations.
- **Alternatives**:
    1.  **Introduce a UI framework (e.g., React, Vue)**: Overkill for the current scope. It would require a significant refactor and add complexity.
    2.  **Use a lightweight library (e.g., Alpine.js)**: Could simplify state management but adds an unnecessary dependency for a small set of features.
- **Selected Approach**: We will add new functions to the existing `script.js` to manage UI state. This approach is the most consistent with the current implementation, requires minimal changes, and has no performance overhead.
- **Trade-offs**: This approach maintains simplicity but may become harder to manage if the UI complexity grows significantly in the future.

## System Flows

### Flow 1: Parameter Change and Re-Encoding
This diagram shows the user flow when a simulation parameter is changed.

```mermaid
graph TD
    A[User changes a parameter <br> e.g., BPS, Error Correction] --> B{UI detects change};
    B --> C[Disable 'Decode' and 'Play' buttons];
    C --> D[User clicks 'Encode'];
    D --> E[Encoding completes successfully];
    E --> F[Enable 'Decode' and 'Play' buttons];
```

### Flow 2: Toggling Frequency Settings
This diagram shows the flow for showing and hiding the advanced frequency settings.

```mermaid
graph TD
    subgraph Default State
        A[Frequency settings are hidden]
    end
    A --> B[User clicks 'Toggle Frequency Settings' button];
    B --> C[Show frequency settings];
    C --> D[User clicks 'Toggle Frequency Settings' button again];
    D --> A;
```

## Requirements Traceability

| Requirement | Requirement Summary | Components | Interfaces/Functions |
| :--- | :--- | :--- | :--- |
| 1.1 | Disable buttons on parameter change | `script.js` | `updateButtonStates()`, `handleParameterChange()` |
| 1.2 | Enable buttons after successful encoding | `script.js` | `updateButtonStates()` |
| 1.3 | Set initial button state on page load | `script.js` | `DOMContentLoaded` listener |
| 2.1 | Hide frequency settings on page load | `index.html`, `script.js` | `toggleFrequencySettings()` |
| 2.2 | Show frequency settings on button click | `index.html`, `script.js` | `toggleFrequencySettings()` |
| 2.3 | Hide frequency settings on second click | `script.js` | `toggleFrequencySettings()` |

## Components and Interfaces

### `static/index.html`
**Responsibility**: Defines the structure of the user interface.

**Modifications**:
1.  Add a new button to control the visibility of frequency settings.
    ```html
    <button id="toggle-freq-btn">Advanced Frequency Settings</button>
    ```
2.  Wrap the frequency input labels in a container with an ID for easy access.
    ```html
    <div id="freq-settings" class="hidden">
        <label>Freq (0): <input type="number" id="freq-zero" value="1070"></label>
        <label>Freq (1): <input type="number" id="freq-one" value="1270"></label>
    </div>
    ```
3.  Add a `hidden` class to `style.css` to control visibility (`display: none;`).

### `static/script.js`
**Responsibility**: Handles all user interactions, state management, and API communication.

**New Functions**:
```javascript
/**
 * Updates the enabled/disabled state of action buttons based on UI state.
 * @param {object} states - An object like { decode: false, play: false }.
 */
function updateButtonStates(states);

/**
 * Handles the logic for toggling the visibility of frequency settings.
 */
function toggleFrequencySettings();

/**
 * An event handler that calls updateButtonStates whenever a simulation
 * parameter is changed by the user.
 */
function handleParameterChange();
```

**Modifications to Existing Logic**:
1.  **`DOMContentLoaded` listener**:
    - Add event listeners to all simulation parameter inputs (`bps`, `sample-rate`, `snr-db`, etc.) that trigger `handleParameterChange`.
    - Add a click listener to the new `#toggle-freq-btn`.
    - Call `updateButtonStates` to set the initial state of the buttons.
    - Call `toggleFrequencySettings` to ensure frequency settings are initially hidden.
2.  **`encodeBtn` click listener**:
    - On successful encoding, call `updateButtonStates({ decode: true, play: true })` to enable the next actions.
    - On failure, call `updateButtonStates({ decode: false, play: false })`.

## Testing Strategy
- **Manual E2E Tests**:
    1.  **Button State Flow**:
        - Load the page and verify that 'Decode' and 'Play' buttons are disabled.
        - Change the 'BPS' value. Verify the buttons remain disabled.
        - Click 'Encode'. After it succeeds, verify 'Decode' and 'Play' are enabled.
        - Change the 'Error Correction' method. Verify 'Decode' and 'Play' become disabled again.
    2.  **Frequency Toggle Flow**:
        - Load the page and verify the frequency inputs are not visible.
        - Click the 'Advanced Frequency Settings' button. Verify the inputs appear.
        - Click the button again. Verify the inputs disappear.
