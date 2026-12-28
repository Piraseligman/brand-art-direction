"""Test of every part in one frame. Blender -b -P demo.py -- out.png 0.6 40"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scene import *; from parts import *
out,scale,samples=args(); reset((int(1200*scale),int(1200*scale)),samples); q=scale
ground((.05,.05,.055),40)
grass(int(90000*q),-1.5,-.5,-.5,.6,.05,.0022); carpet(int(150000*q),-.45,.45,-.5,.6,.004,wear=lambda x,y:1.05*np.exp(-((x/.14)**2+((y+.05)/.2)**2))+.5*patches(x,y,9)); fb((0,.05,.001),(.9,1.1,.002),mm((.30,.22,.14),.95)); confetti(int(16000*q),.5,1.5,-.5,.6,.045,.05)
sp((-1.0,.95,.22),.22,gold()); lampboard(np.load(sys.argv[-1]) if sys.argv[-1].endswith('.npy') else (np.indices((24,60)).sum(0)%7<3)*1.,(.35,1.1,.55),1.7,power=6); flush()
world((.35,.45,.6),.25); sun((.7,.45,-.5),3.2,(1,.88,.72)); cam((0,-3.1,1.55),(0,.25,.22),42); save(out)
