"""Posture check: does the body move as one chain? Bend of chest and head forward/sideways, elbows, wrists. python3 posture.py w2|i3 [frames]"""
import sys;sys.path.insert(0,'/root/d7');from act import *
import act
def go(who,fs):
    R=rigs[who] if 'rigs' in globals() else None
    return R
