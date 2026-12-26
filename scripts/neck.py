"""Pitch of the finished saddle, four telescopes and sliding trunnions.

The central ball is fixed to the frame. Upper ball centres belong to F15.
The lower pins pivot and float a short distance in their bores. Projecting
the upper centre onto each pin gives the unique square position of its
barrel. Angles supplied to the public API are in degrees.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import cos, sin, radians, atan2
import numpy as np
from actuators import Actuator
from placements import at, turn, SIDES
from retainers import DESIGN
from saddle import bearings


LIMITS=DESIGN['neck_pitch']['work_deg']
TOOL=DESIGN['neck_pitch']['pocket_deg']


@dataclass(frozen=True)
class Link:
    rod: str
    sleeve: str
    top: tuple
    foot: tuple
    pin: tuple
    axis: tuple
    length: float

    def solve(self,pitch):
        a,b,e,d=map(np.asarray,(self.top,self.foot,self.pin,self.axis))
        p=pitch[:3,:3]@a+pitch[:3,3]
        creep=e@(p-b)
        q=b+creep*e
        delta=q-p
        length=np.linalg.norm(delta)
        alpha=atan2(e@np.cross(d,delta),d@delta)
        return p,q,length-self.length,creep,alpha

    def matrices(self,pitch):
        p,q,_,_,alpha=self.solve(pitch)
        u,v,w=self.pin
        cross=np.array([[0.,-w,v],[w,0.,-u],[-v,u,0.]])
        r=np.eye(4)
        r[:3,:3]+=sin(alpha)*cross+(1.-cos(alpha))*(cross@cross)
        return {self.rod:at(self.top,p,r),self.sleeve:at(self.foot,q,r)}


@dataclass(frozen=True)
class Mount:
    mode: str
    pivot: tuple
    links: tuple

    def tilt(self,angle):
        return at(self.pivot,self.pivot,turn(0,radians(angle)))

    def poses(self,angle,head=()):
        tilt=self.tilt(angle)
        result={'Frame_15':tilt,**dict.fromkeys(head,tilt)}
        for link in self.links:
            result.update(link.matrices(tilt))
        return result


@lru_cache(None)
def mount(mode):
    if mode not in ('Frame','Combined'):
        raise ValueError('A working neck requires the central ball and all four struts')
    cups=list(bearings(mode))
    links=[]
    for position in ('Front','Rear'):
        for _,side in SIDES:
            leg=Actuator(mode,position,side)
            home=leg.poses
            top,foot=home[leg.rod][:3,3],home[leg.sleeve][:3,3]
            pin=home[leg.sleeve][:3,0]
            axis=leg.axis
            ball=next(q for q in cups if q.female==leg.rod)
            if np.linalg.norm(top-ball.center)>1.e-10 or abs(pin@axis)>1.e-10:
                raise ValueError('Unregistered trunnion '+leg.sleeve)
            links.append(Link(leg.rod,leg.sleeve,tuple(top),tuple(foot),tuple(pin),
                              tuple(axis),float(np.linalg.norm(foot-top))))
    return Mount(mode,next(q for q in cups if q.pin=='central').center,tuple(links))
