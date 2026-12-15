"""Original stereo synthesis. Contact events come directly from gait.js."""
import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 48000


def mix(out, cues):
    rng = np.random.default_rng(247)
    t = np.arange(15 * RATE) / RATE
    bed = np.zeros((len(t), 2))

    def noise(n, low, high):
        filt = signal.butter(2, [low, high], btype="bandpass", fs=RATE, output="sos")
        a = signal.sosfilt(filt, rng.normal(size=n))
        return a / np.std(a)

    def add(at, data, pan=0.0):
        start = round(at*RATE)
        block = bed[start:start+len(data)]
        block += data[:len(block), None] * np.sqrt([1-pan, 1+pan])

    # Rain bed, low train rumble and a slowly beating interval.
    for side in range(2):
        bed[:, side] = (.016*noise(len(t), 1400, 9500) + .019*noise(len(t), 75, 450)
                        + .025*np.sin(2*np.pi*(54.9+side*.25)*t))
    for at in rng.uniform(0, 15, 142):
        u = t[:3700]
        add(at, .043*np.sin(2*np.pi*rng.uniform(970, 2800)*(u+3*u*u))*np.exp(-82*u), rng.uniform(-.97, .97))
    bed *= 1 - .63*np.exp(-((t[:, None]-4.29)/.83)**2)

    for hit in cues:
        u = t[:13920]
        z = hit['z']
        level = (.68 if z else 1) * (.86 + hit['lift']*.0035)
        tone = 62 if z else 92
        thump = np.sin(2*np.pi*(tone*u+1.8*(1-np.exp(-94*u))))*np.exp(-24*u)
        splash = noise(len(u), 450, 5100)*np.exp(-19*u)*(1-np.exp(-98*u))
        add(hit['t'], level*(.31*thump+.092*splash), -.44 if z else .29)

    # Rattle from the carriage and twin chime.
    for at, hz, gain in [(3, 201, .21),(3.06, 319, .13),(3.24, 183, .10),
                         (4.45, 659, .078),(4.72, 494, .087)]:
        u = t[:RATE]
        add(at, gain*sum(np.sin(2*np.pi*hz*r*u)/r for r in (1, 2.33, 4.71))
            * np.exp(-6*u)*(1-np.exp(-420*u)), -.49)
    for at, length, freq in [(4.94, 1.52, 51),(7.96, .92, 65),(10.52, 1.12, 49),(14.21, .78, 44)]:
        u = t[:int(RATE*length)]
        add(at, .21*np.sin(2*np.pi*(freq*u+2.6*(1-np.exp(-28*u))))*np.exp(-3.3*u))
    for at in (5.86, 7.28, 10.93, 13.69):
        u = t[:RATE]
        rasp = noise(len(u), 95, 470)*(.66+.34*np.sin(u*148))
        add(at, .065*rasp*np.hanning(len(u))**2, -.48)
    for at in (3.21, 8.03, 9.32, 10.29, 11.44, 12.17, 12.95, 13.73, 14.52):
        u = t[:16700]
        add(at, .055*noise(len(u), 355, 1750)*np.hanning(len(u))**2, .32)
    for at in np.arange(8.05, 15, .32):
        u = t[:14600]
        add(at, .108*np.sin(2*np.pi*82.4*u)*np.exp(-12*u))
    bed *= (np.clip((15-t)*13, 0, 1)*np.clip(t*100, 0, 1))[:, None]
    wavfile.write(out, RATE, (bed*(29200/np.max(abs(bed)))).astype('int16'))
