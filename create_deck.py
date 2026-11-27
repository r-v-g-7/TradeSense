import sys, os
sys.path.insert(0, "C:/Users/Rishab/AppData/Local/hermes/skills/productivity/powerpoint/scripts")
from pptx_create import main

os.environ["PYTHONPATH"] = "C:/Users/Rishab/AppData/Local/hermes/skills/productivity/powerpoint/scripts"
sys.argv = ["pptx_create.py", "tradesense_deck.json", "tradesense_deck.pptx"]
main()
