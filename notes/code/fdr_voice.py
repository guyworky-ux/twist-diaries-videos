# Channel voice for FiveDownRanks (user's choice 2026-12-07): Blend 1 - Energy
import os, numpy as np
SPEED=1.16
def voice():
    here=os.path.dirname(os.path.abspath(__file__))
    for p in [os.path.join(here,'fdr_voice_blend1.npy'),os.path.join(here,'..','fdr_voice_blend1.npy'),'code/fdr_voice_blend1.npy','fdr_voice_blend1.npy','../fdr_voice_blend1.npy']:
        if os.path.exists(p): return np.load(p)
    raise FileNotFoundError('fdr_voice_blend1.npy - copy it from notes/code/')
