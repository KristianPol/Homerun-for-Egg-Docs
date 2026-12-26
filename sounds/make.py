# Bat sounds made from nothing but shaped noise: no samples, so nobody else's rights are in them.
import numpy as np, wave, os, sys
SR=48000; out=os.path.dirname(os.path.abspath(sys.argv[0]))
def band(noise,centre,width):
    """Noise through a band whose centre moves over time (state-variable filter, run twice)."""
    for _ in range(2):
        lo=bp=0.0; y=np.empty_like(noise)
        f=2*np.sin(np.pi*np.minimum(centre,SR/6.5)/SR); q=width
        for i,x in enumerate(noise):
            lo+=f[i]*bp; hi=x-lo-q*bp; bp+=f[i]*hi; y[i]=bp
        noise=y*q
    return noise
def swish(seed,length,peak,low,high,sharp,air=.35,body=.5,wobble=0):
    """peak: when the bat is fastest. Pitch and loudness both follow its speed, as with a real bat."""
    r=np.random.default_rng(seed); n=int(SR*length); t=np.arange(n)/SR
    up=np.exp(-((t-peak)/(sharp))**2); down=np.exp(-((t-peak)/(sharp*1.7))**2)
    speed=np.where(t<peak,up,down)
    centre=low+(high-low)*speed
    if wobble: centre*=1+.12*np.sin(2*np.pi*wobble*t)
    main=band(r.standard_normal(n),centre,.55)
    main/=np.abs(main).max()
    hiss=band(r.standard_normal(n),np.minimum(centre*2.6,7300),.9); hiss/=np.abs(hiss).max()
    deep=band(r.standard_normal(n),np.maximum(centre*.33,90),.6); deep/=np.abs(deep).max()
    y=main*speed**1.6+air*hiss*speed**2.6+body*deep*speed**1.2
    fade=int(.006*SR); y[:fade]*=np.linspace(0,1,fade); tail=int(.05*SR); y[-tail:]*=np.linspace(1,0,tail)
    return y
def save(name,y):
    y=np.tanh(1.3*y/np.abs(y).max()); y*=.7/np.abs(y).max()
    w=wave.open(os.path.join(out,name+'.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
    a=np.abs(np.fft.rfft(y))**2; f=np.fft.rfftfreq(len(y),1/SR)
    print(name,f'{len(y)/SR:.2f}s peak at {np.argmax(np.convolve(np.abs(y),np.ones(480)/480,"same"))/SR:.3f}s rms {20*np.log10(np.sqrt((y**2).mean())):.1f}dB centroid {(a*f).sum()/a.sum():.0f}Hz')
# three takes of the full swing, so it never sounds the same twice running
save('bat_swing_1',swish(1,.50,.17,260,1900,.075))
save('bat_swing_2',swish(2,.50,.17,240,1650,.082,.3,.6))
save('bat_swing_3',swish(3,.50,.17,280,2200,.070,.4,.45))
# a big, heavy one for the best hits
save('bat_swing_heavy',swish(4,.75,.26,120,1150,.115,.28,.95))
# short and light: training, where swings come quickly
save('bat_swing_light',swish(5,.30,.10,420,2700,.048,.4,.25))
# the twirl before a swing: two passes of the bat, the second faster
a=swish(6,.85,.20,220,1100,.085,.25,.4); b=swish(7,.85,.52,260,1500,.070,.3,.4)
save('bat_twirl',.7*a+b)
