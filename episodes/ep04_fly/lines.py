import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
NARR = "am_michael"
SPEED = 1.05
LINES = {
    "L0": "In this world... everyone can fly!",
    "L1": "Kids fly to school. Zoomy is the fastest!",
    "L1b": "SkyKid can do ten loops in a row!",
    "L1c": "Titan flies around carrying his whole house!",
    "L2": "Everyone... except Noob.",
    "L2b": "He jumps... and falls flat on his face!",
    "L3": "He tried paper wings. Crash!",
    "L3b": "He tried a giant fan. Crash again!",
    "L4": "Everyone laughed. Noob, just stay on the ground!",
    "L5": "So Noob did something else. Every day, he climbed.",
    "L5b": "Trees. Walls. Even mountains!",
    "L6": "Then one day, a giant storm came!",
    "L6b": "The wind was so strong, nobody could fly!",
    "L6c": "And his friends were stuck on top of the tallest tower!",
    "L7": "But Noob doesn't need to fly. He climbs!",
    "L7b": "Up, up, up... all the way to the top!",
    "L8": "He tied a rope, and everyone slid down safely!",
    "L9": "When the storm was gone, his friends lifted him into the sky. Noob was flying!",
    "L10": "Would you rather fly or climb? Comment below!",
}
