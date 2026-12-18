# Camera heart rate

Estimating heart rate from a phone video of a fingertip, using signal processing in Python.

This is an engineering demo, not a medical device. Don't use it to make health decisions.

## How it works

With the phone's flash on and a fingertip resting over the rear camera and flash, each heartbeat sends a little more blood into the finger. The finger absorbs a little more light, and the video gets slightly darker. This is called photoplethysmography (PPG).

The pipeline has three steps, one script each:

| Script | What it does |
|--------|--------------|
| `ppg_step1.py` | Averages the red channel of every frame and plots it over time. |
| `ppg_step2.py` | Adds a Butterworth band-pass filter (order 3, 0.7-3.5 Hz, which is 42-210 bpm) applied with `filtfilt`, so slow drift and fast noise are removed without shifting the beats. The signal is flipped so each beat points up. |
| `ppg_step3.py` | Adds `scipy.signal.find_peaks` to mark each beat, then takes the median time between beats to get beats per minute. |

![Detected beats in a good recording](IMG_9474_peaks.png)

## Results so far

Reference values are my own manual wrist pulse counts over the same 30 seconds as the video. They are not clinical measurements.

| Video | Wrist count (bpm) | Script (bpm) | Outcome |
|-------|-------------------|--------------|---------|
| IMG_9474 | 91 | 88 | Within 3 bpm. Stable across the peak settings tried (88-90). |
| IMG_9475 | about 88 | 88 | Matches, but less reliable: other peak settings gave 88-124. |
| IMG_9476 | 140 | 100 | **Fails**, about 40 bpm low. |
| IMG_9478 | guessed 105-110 | 81 | **Fails**, but the reference is a guess, so it isn't counted as an accuracy result. |

Two of three recordings with a real count match. The fast heart rate recording fails.

![Detected beats in the failed fast recording](IMG_9476_peaks.png)

## Known limitations

- **Finger movement and placement matter a lot.** The good recording is dark, even red and steady. The failed ones are brighter and change more, which suggests different finger placement or movement. This is the likely cause, but I haven't proven it. `frame_comparison.png` shows sample frames from all four videos.
- **The peak settings were chosen by looking at one video.** `prominence=0.15` should be re-checked on other recordings.
- **The script can't read above 150 bpm.** Peaks must be at least 0.4 s apart.
- **It doesn't warn on a bad signal.** It prints a number even when the signal is poor.
- **Small test:** four videos from one person on one phone. This shows the method works under good conditions, and nothing more.

## Run it

You need Python 3 and a video of your fingertip (the videos aren't in this repo).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python ppg_step3.py my_finger_video.mov
```

It prints the frame count and brightness range, shows the raw plot, then the filtered plot, then the detected beats and the heart rate. Close each plot window to see the next.

Recording tips: flash on, fingertip resting lightly over the lens and flash, hand on a table, and hold still for 30 seconds.

## Build log

`BUILD_LOG.md` records what was tried, what failed and what changed.

## Next steps

- Warn when the signal is too noisy to trust.
- Re-test the peak settings on more recordings.
- Wrap it in a web page that processes a video in the browser.

## Credits

I built this with help from Claude Code (an AI coding assistant), which added the filter and peak detection code and ran the tests. The build log notes where.
