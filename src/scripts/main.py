import sys
import os

# Add project root to sys.path to allow importing from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.lib.ui import WebUI

def main():
    ui = WebUI()
    ui.launch()
    
if __name__ == "__main__":
    main()
