import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
NARR = "am_michael"
SPEED = 1.05
LINES = {
    "L0": "In this world... everyone is born with a superpower!",
    "L1": "The second you spawn, you get one. Super speed. Flying. Fire hands!",
    "L1b": "This kid can turn into a giant!",
    "L2": "Everyone... except Noob.",
    "L2b": "No power. Nothing!",
    "L3": "He couldn't fly. He couldn't run fast. He couldn't even jump high!",
    "L3b": "He fell off the very first obby!",
    "L4": "Everyone laughed at him.",
    "L5": "But one day, a superpowered kid fell off a giant tower...",
    "L5b": "and Noob jumped in to save him!",
    "L6": "When their hands touched... something crazy happened!",
    "L6b": "Noob got his power!",
    "L7": "Noob's secret power was copying every power he touched!",
    "L7b": "Speed. Flying. Fire. Giant. All of them!",
    "L8": "Now he's the strongest player in this world!",
    "L9": "What power would you want? Comment below!",
}
