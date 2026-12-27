"""Original hospital beds and Foley for the queue pilot, stereo 48 kHz."""
import numpy as np
from scipy.signal import butter, sosfilt


def render(asset, n):
    rate = 48000
    rng = np.random.default_rng(2407)
    t = np.arange(n)/rate

    def band(lo, hi):
        filt = butter(3, [lo, hi], fs=rate, btype='bandpass', output='sos')
        x = sosfilt(filt, rng.standard_normal(n))
        return x/x.std()

    def tone(hz):
        return np.sin(2*np.pi*hz*t)

    if asset == 'waiting_room':
        # Ventilation and layers of indistinct, speech-shaped activity.
        x = .55*band(90,380)+.13*band(900,3800)+.22*tone(100)
        y = x.copy()
        for i in range(9):
            env = np.interp(t, np.arange(0,26,.14), rng.random(186)**3)
            murmur = band(170+i*24,690+i*75)*env*(.6+.4*tone(2.8+i*.21))
            x += murmur*(1-i/10)
            y += murmur*(.2+i/10)
        stereo = np.column_stack((x,y))
    elif asset == 'ticket_printer':
        feed = np.clip(np.minimum(t,.44-t)*55,0,1)
        x = feed*((.6+.4*tone(39))*band(1200,5600)+.7*tone(596)+.45*tone(1192))
        x += 3*band(350,3400)*np.exp(-np.abs(t-.451)*170)
        stereo = np.column_stack((x,.82*x))
    elif asset == 'chair_slide':
        x = band(160,1150)*np.sin(np.pi*t/t[-1])**2
        x += .75*np.sin(2*np.pi*(470*t-210*t*t))*np.exp(-90*(t-.18)**2)
        x += 2*band(75,230)*np.exp(-120*np.abs(t-.41))
        stereo = np.column_stack((x,.72*x))
    elif asset == 'warm_pad':
        # One sustained voicing, slow swell, no sampled recordings.
        stereo = np.column_stack([sum((tone(hz+detune)+.16*tone(2*hz))/((i+1)**.6)
            for i,hz in enumerate((146.832,220,277.183,329.628,369.994)))
            for detune in (-.17,.17)])
        stereo *= (.75-.25*np.cos(2*np.pi*t/t[-1]))[:,None]
    else:
        raise ValueError(asset)
    return stereo*(.78/np.max(np.abs(stereo)))
