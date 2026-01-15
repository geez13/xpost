# Packaging Guide for Windows

This guide explains how to package your X Automation App into a standalone `.exe` file for Windows.

## Option 1: Using GitHub Actions (Recommended for Mac Users)
Since you are developing on macOS, the easiest way to get a Windows executable is to let GitHub build it for you.

1.  **Push your code to GitHub.**
2.  Go to the **Actions** tab in your repository.
3.  Select the **Build Windows App** workflow from the sidebar (if it doesn't run automatically).
4.  Click **Run workflow**.
5.  Once the build finishes, click on the workflow run.
6.  Scroll down to the **Artifacts** section and download `XPostBot-Windows`.
7.  Extract the zip file. You will see an `XPostBot` folder.
8.  Inside, run `XPostBot.exe`.

## Option 2: Building Locally on a Windows Machine
If you have access to a Windows PC, you can build it manually.

### Prerequisites
1.  Install Python 3.10+.
2.  Install dependencies:
    ```powershell
    pip install -r requirements.txt
    pip install pyinstaller
    ```

### Building
Run the following command in PowerShell/Command Prompt:

```powershell
pyinstaller XPostBot_Windows.spec
```

### Output
The application will be in `dist\XPostBot\XPostBot.exe`.
