"""Internal sound-effects guide. No voices or music. Timing comes from the episode plan."""
import wave
import numpy as np
from stills import plan, root

RATE=48000
SPF=RATE//24

def noise(rng,n,width):
    # Moving-average low pass. Normalize by variance so beds can crossfade.
    y=rng.standard_normal(n+width).cumsum()
    return (y[width:]-y[:-width])/np.sqrt(width)

def guide(folder):
    rng=np.random.default_rng(519)
    mix=np.zeros((3240*SPF,2),dtype=np.float32)
    # Keep a continuous, stereo room floor through cuts. Fade between rail and rain.
    for left in range(0,len(mix),RATE*3):
        segment=mix[left:left+RATE*3]
        t=(left+np.arange(len(segment)))/RATE
        rain=np.interp(t*24,[0,205,220,405,426,755,780,1020,1040,1450,1470,1710,1730,2340,2360,3240],
                       [.15,.15,1,1,.15,.15,1,1,.2,.2,1,1,.1,.1,1,1])
        amp=.014*(.86+.14*np.sin(t*2.7))
        for ch in range(2):
            bed=noise(rng,len(t),110)+.31*noise(rng,len(t),21)+rain*.29*noise(rng,len(t),4)
            fade=np.minimum(1,np.minimum(np.arange(len(t)),np.arange(len(t))[::-1])/400)
            segment[:,ch]=amp*bed*fade
    def sound(frame,name,level=1):
        # Reuse the very same impact for the flashback.
        r=np.random.default_rng(566 if name=='radio_hit' else frame+100)
        t=np.arange(RATE//2)/RATE
        if name in ('gate_beep','notification','plan_chime','horn_boundary'):
            freq={'gate_beep':1190,'notification':900,'plan_chime':730,'horn_boundary':384}[name]
            sig=np.sin(t*freq*2*np.pi)*np.minimum(1,500*t)*np.exp(-15*t)*.14
            if name=='horn_boundary':sig+=np.sin(t*2*np.pi*481)*np.exp(-9*t)*.094
        elif name in ('cloth_pre','clip_mask','fabric_tight','shoe_scuff','radio_scrape','cloth_twitch','brake_air','belt_brush','door_slide','inhale','breath','brake','radio_static','speaker_break','door_close','bus_fold'):
            w=4 if name in ('radio_static','speaker_break') else 20
            sig=.048*noise(r,len(t),w)*np.sin(np.pi*t*2)**2
        else:
            freq=135 if name in ('foot_contact','fall_impact','taxi_thud','body_bump','arm_grab','shoe_land','brake_stop') else 760
            sig=.105*noise(r,len(t),14)*np.exp(-68*t)
            sig+=.16*np.sin(2*np.pi*freq*t)*np.exp(-35*t)
            if name in ('radio_hit','rail_ring','latch','strap_hit','clip_button'):
                sig+=.08*np.sin(2*np.pi*2210*t)*np.exp(-25*t)
                sig+=np.roll(sig,2700)*.51
        start=frame*SPF
        mix[start:start+len(t)]+=sig[:,None]*level*np.array([.95,1.])
    for shot in plan['shots']:
        for e in shot['audioEvents']:
            name=e['event']
            if name in ('rail_ring','case_hit','body_bump','scrub_stop','radio_hit','horn_boundary','shoe_land',
                       'bus_fold','brake_air','door_slide','belt_brush','radio_scrape','cloth_pre','arm_grab','clip_mask',
                       'unlock','taxi_thud','brake','foot_contact','shoe_scuff','fall_impact','brake_stop','door_close',
                       'notification','plan_chime','gate_beep','radio_static','ptt_click','speaker_break','latch',
                       'cloth_twitch','fabric_tight','clip_button','strap_hit') or name.startswith('knock_'):
                sound(e['frame'],name)
    for start,end,gap in [(3,24,7),(424,467,11),(770,825,7),(938,1030,7),(2617,2684,13),(2720,2750,16),(2772,2806,12)]:
        for frame in range(start,end,gap):sound(frame,'foot_contact',.42)
    # Silence before the final black frame. Leave headroom for future narration.
    mix[3237*SPF:3239*SPF]*=np.linspace(1,0,2*SPF)[:,None]
    mix[3239*SPF:]=0
    with wave.open(str(folder/'effects.wav'),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE',''))
        out.writeframes((np.clip(mix*1.65,-.91,.91)*32767).astype('<i2').tobytes())

if __name__=='__main__':guide(root/'motion_pass03')
