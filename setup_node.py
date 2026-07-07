import os
import sys
import urllib.request
import zipfile

NODE_VERSION = "22.14.0"
ZIP_URL = f"https://nodejs.org/dist/v{NODE_VERSION}/node-v{NODE_VERSION}-win-x64.zip"
TARGET_DIR = os.path.join(os.path.dirname(__file__), ".node-portable")
ZIP_PATH = os.path.join(TARGET_DIR, "node.zip")

def report_progress(block_num, block_size, total_size):
    read_so_far = block_num * block_size
    if total_size > 0:
        percent = min(100, read_so_far * 100 // total_size)
        sys.stdout.write(f"\rDownloading Node.js: {percent}% ({read_so_far // (1024*1024)}MB / {total_size // (1024*1024)}MB)")
    else:
        sys.stdout.write(f"\rDownloading Node.js: {read_so_far // 1024} KB")
    sys.stdout.flush()

def main():
    import shutil
    if os.path.exists(TARGET_DIR):
        print(f"Cleaning existing portable Node.js installation...")
        try:
            shutil.rmtree(TARGET_DIR)
        except Exception as e:
            print(f"Warning: Could not remove {TARGET_DIR} entirely: {e}. Proceeding.")
            
    os.makedirs(TARGET_DIR, exist_ok=True)
    print(f"Created directory: {TARGET_DIR}")

    # Step 1: Download zip
    print(f"Starting download from: {ZIP_URL}")
    try:
        urllib.request.urlretrieve(ZIP_URL, ZIP_PATH, report_progress)
        print("\nDownload finished successfully.")
    except Exception as e:
        print(f"\nError downloading Node.js: {e}")
        sys.exit(1)

    # Step 2: Extract zip
    print("Extracting archive...")
    try:
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(TARGET_DIR)
        print("Extraction completed.")
    except Exception as e:
        print(f"Error extracting zip: {e}")
        sys.exit(1)

    # Step 3: Clean up zip file
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
        print("Removed downloaded zip archive.")

    # Step 4: Create batch scripts in workspace root
    root_dir = os.path.dirname(os.path.abspath(__file__))
    node_folder_name = f"node-v{NODE_VERSION}-win-x64"
    node_bin_dir = os.path.join(TARGET_DIR, node_folder_name)
    
    # Check if node.exe exists in expected location
    if not os.path.exists(os.path.join(node_bin_dir, "node.exe")):
        print(f"Warning: node.exe not found at {os.path.join(node_bin_dir, 'node.exe')}")
    else:
        print("node.exe verified in portable folder.")

    # Create npm.bat
    npm_bat_path = os.path.join(root_dir, "npm.bat")
    npm_content = f"""@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "NODE_PATH=%SCRIPT_DIR%.node-portable\\{node_folder_name}"
set "PATH=%NODE_PATH%;%PATH%"
"%NODE_PATH%\\npm.cmd" %*
"""
    with open(npm_bat_path, "w", encoding="utf-8") as f:
        f.write(npm_content)
    print(f"Created wrapper: {npm_bat_path}")

    # Create npx.bat
    npx_bat_path = os.path.join(root_dir, "npx.bat")
    npx_content = f"""@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "NODE_PATH=%SCRIPT_DIR%.node-portable\\{node_folder_name}"
set "PATH=%NODE_PATH%;%PATH%"
"%NODE_PATH%\\npx.cmd" %*
"""
    with open(npx_bat_path, "w", encoding="utf-8") as f:
        f.write(npx_content)
    print(f"Created wrapper: {npx_bat_path}")

    # Create node.bat
    node_bat_path = os.path.join(root_dir, "node.bat")
    node_content = f"""@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "NODE_PATH=%SCRIPT_DIR%.node-portable\\{node_folder_name}"
set "PATH=%NODE_PATH%;%PATH%"
"%NODE_PATH%\\node.exe" %*
"""
    with open(node_bat_path, "w", encoding="utf-8") as f:
        f.write(node_content)
    print(f"Created wrapper: {node_bat_path}")

    print("\nNode.js local bootstrapping is complete!")

if __name__ == "__main__":
    main()
