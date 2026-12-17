"""Original procedural guide effects. All cue positions are local 24 fps frames."""
import wave
import numpy as np

RATE = 48000


def sound_design(out):
    cues = []
    def synth(name, sid, frame, kind, gain, duration, stem='sfx', **params):
        cues.append(dict(id=name, shot_id=sid, offset_frames=frame, stem=stem, gain_db=gain,
                         synth=kind, synth_params=params, duration_frames=duration,
                         provenance={'status':'OWN_ORIGINAL'}))

    synth('river_city','S01',0,'crowd_rumble',-16,144,'ambience',seed=19)
    synth('station','S02',0,'crowd_rumble',-15,980,'ambience',seed=831)
    synth('pulse','S03',12,'tense_drone',-16,820,'bgm')
    synth('card_a','S02',45,'bts_chime',-24,9)
    synth('card_b','S02',84,'bts_chime',-25,9,freq1_hz=705,freq2_hz=940)
    synth('reveal','S04',14,'end_stinger',-13,32,'bgm')
    synth('stumble','S07',49,'impact',-15,11,seed=271)
    synth('alert','S08',16,'phone_buzz',-21,15)
    synth('warning','S08',31,'bts_chime',-26,23,freq1_hz=815,freq2_hz=611)
    synth('tail','S08',116,'end_stinger',-14,28,'bgm')

    # Heel and toe landings, panned as the source moves past the camera.
    fx = np.zeros((RATE*48, 2))
    rng = np.random.default_rng(831)
    def sound(shot, frame, length, level, pan=0., whoosh=False, echo=False):
        start = ((shot-1)*144+frame)*2000
        n = round(length*RATE)
        t = np.arange(n)/RATE
        noise = rng.standard_normal(n)
        if whoosh:
            amp = np.sin(np.pi*t/length)**2
            signal = np.convolve(noise,np.ones(36)/6,mode='same')*amp
        else:
            hz = rng.uniform(90,136)
            signal = (np.sin(2*np.pi*(hz*t+1.6*(1-np.exp(-42*t))))+
                      np.convolve(noise,np.ones(10)/4,mode='same')*.56)
            signal *= np.minimum(t/.003,1)*np.exp(-t*25)
        signal *= level
        for delay, decay in ([(0,1),(.065,.28),(.14,.13)] if echo else [(0,1)]):
            a = start+round(delay*RATE)
            fx[a:a+n] += signal[:,None]*np.array([1-pan,1+pan])*decay
    sound(1,0,5.9,.022,-.2,True)
    sound(3,2,5.3,.021,.24,True)
    sound(4,5,.51,.041,-.2,True)
    for shot, first, last, step in [(4,90,140,8),(5,1,143,7.44),(6,1,143,7.44),(7,0,41,10)]:
        for i,f in enumerate(np.arange(first,last,step)):
            gain = .07*(1-.60*f/144 if shot==6 else 1)
            sound(shot,round(f),.26,gain,(-1)**i*.12,echo=shot==6)
    for f in (26,60,96,131):
        sound(5,f-4,.33,.063,0,True)
    sound(7,42,.58,.04,0,True)
    sound(7,55,.2,.10,-.25)
    with wave.open(str(out/'foley.wav'),'wb') as wav:
        wav.setparams((2,2,RATE,0,'NONE','not compressed'))
        wav.writeframes((np.clip(fx,-1,1)*32767).astype('<i2').tobytes())
    cues.append(dict(id='movement',stem='sfx',path='cp2/foley.wav',start_frame=0,
                     provenance={'status':'OWN_ORIGINAL'}))
    return cues
