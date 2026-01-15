# Packaging Guide for macOS

This guide explains how to package your X Automation App into a standalone `.app` file using `pyinstaller`.

## Prerequisites
Ensure all dependencies are installed and the app runs correctly:
```bash
pip install -r requirements.txt
python main.py
```

## Installation
Install PyInstaller:
```bash
pip install pyinstaller
```

## Creating the App Bundle
Run the following command in your terminal from the project directory:

```bash
pyinstaller --noconfirm --onedir --windowed --name "XPostBot" \
    --add-data "customtkinter:customtkinter/" \
    main.py
```

### Explanation of Arguments:
- `--noconfirm`: Overwrite existing build directories without asking.
- `--onedir`: Create a directory containing the executable (faster startup than `--onefile`).
- `--windowed`: Run as a valid macOS .app (no terminal window opens).
- `--name "XPostBot"`: The name of your application.
- `--add-data "customtkinter:customtkinter/"`: **Crucial**. CustomTkinter requires its theme and image files to be bundled explicitly.
    - *Note*: On some setups, you must use the absolute path to the `customtkinter` package. You can find it by running `pip show customtkinter`.
    - Example: `--add-data "/path/to/.venv/lib/python3.12/site-packages/customtkinter:customtkinter/"`

## Output
After the build completes, you will find your application in:
`dist/XPostBot.app`

You can double-click this `.app` to run your bot.

## Troubleshooting
- **"Application is damaged"**: macOS security might flag self-signed apps. You might need to go to System Settings > Privacy & Security to allow it, or run `xattr -cr dist/XPostBot.app` to remove quarantine attributes.
- **Chrome Driver Issues**: The app uses `webdriver_manager` which downloads drivers at runtime. Ensure the compiled app has internet access or pre-download the driver and bundle it if offline use is required.
