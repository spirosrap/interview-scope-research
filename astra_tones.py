"""Render an approximate pitch and loudness contour with no speech samples.

Input is mono, 16 kHz signed PCM. The pitch estimator can track other speakers,
music or a harmonic. Do not interpret its output as speaker-isolated acoustics.
"""
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import find_peaks


def tones(pcm):
    x = np.asarray(pcm)
    if x.ndim != 1 or not x.size or x.dtype != np.int16:
        raise ValueError('expected non-empty mono signed 16-bit samples')
    x = x.astype(float) / 32768
    # 40 ms frames on a 10 ms grid. Use only the RMS and a pitch estimate.
    times = np.arange(0, x.size, 160)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(x, 320), 640)[times]
    frames -= frames.mean(axis=1, keepdims=True)
    level = np.sqrt(np.mean(frames**2, axis=1))
    if level.max() < 1e-5:
        return np.zeros(x.size, dtype=np.int16)
    frames *= np.hanning(640)
    ac = np.fft.irfft(abs(np.fft.rfft(frames, n=1280))**2, axis=1)[:, :231]
    ac /= np.maximum(ac[:, :1], 1e-12)
    hz = np.zeros(len(times))
    for i, corr in enumerate(ac):
        peaks = find_peaks(corr, height=0.30)[0]
        peaks = peaks[peaks >= 36]
        if peaks.size and level[i] > level.max() * 0.02:
            hz[i] = 16000 / peaks[np.argmax(corr[peaks])]
    voiced = hz > 0
    if np.any(voiced):
        hz = np.interp(times, times[voiced], hz[voiced])
    else:
        hz.fill(165)
    samples = np.arange(x.size)
    pitch = np.interp(samples, times, median_filter(hz, size=5))
    envelope = np.interp(samples, times, level / level.max())
    phase = np.cumsum(pitch * (2 * np.pi / 16000))
    return np.rint(24000 * envelope * np.sin(phase)).astype(np.int16)
