import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
NARR = "am_michael"
SPEED = 1.05
LINES = {
    "L0": "In this world... everyone gets a pet dragon!",
    "L1": "On your birthday, a magic egg falls from the sky... and crack! A dragon pops out!",
    "L1b": "Zoomy got a lightning dragon. Blaze got a fire dragon!",
    "L1c": "Titan's dragon is as big as a house!",
    "L2": "Everyone... except Noob.",
    "L2b": "His egg didn't hatch. Nothing!",
    "L3": "He kept it warm. He sang to it. He even read it bedtime stories!",
    "L3b": "Still nothing.",
    "L4": "Everyone laughed. Noob's pet is a rock!",
    "L5": "But one night, Noob hugged his egg and said...",
    "L5b": "I don't care if you never hatch. You're still my best friend.",
    "L6": "Then... the egg started to glow!",
    "L6b": "Crack!",
    "L7": "Out came the rarest dragon in the whole world. A rainbow dragon!",
    "L7b": "Fire. Lightning. Ice. It can do it all!",
    "L8": "Now Noob has the coolest dragon in this world!",
    "L9": "What color would your dragon be? Comment below!",
}
