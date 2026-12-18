"""
Step 1: see your heartbeat in a phone video.

How to use:
    python ppg_step1.py my_finger_video.mov

What it does:
    Each heartbeat pushes a little more blood into your fingertip, which
    absorbs a little more light. With the flash shining through your finger,
    the video gets slightly darker on every beat. This script measures the
    average red brightness of each frame and plots it over time, so the
    rise and fall you see is your pulse.
"""

import sys

import cv2                       # reads video files frame by frame
import numpy as np               # fast math on arrays of numbers
import matplotlib.pyplot as plt  # plotting

video_path = sys.argv[1]
video = cv2.VideoCapture(video_path)

fps = video.get(cv2.CAP_PROP_FPS)  # frames per second, usually 30
red_means = []                     # one brightness value per frame

while True:
    ok, frame = video.read()       # ok is False when the video ends
    if not ok:
        break
    red = frame[:, :, 2]           # OpenCV stores color as Blue, Green, Red, so index 2 is red
    red_means.append(red.mean())   # average red brightness of the whole frame

video.release()

# Stop with a clear message if the file name is wrong or the video can't be decoded
if not red_means or fps <= 0:
    sys.exit(f"Could not read any video from: {video_path}")

signal = np.array(red_means)
time = np.arange(len(signal)) / fps   # convert frame numbers to seconds

print(f"Frames: {len(signal)}, frame rate: {fps:.1f} fps, length: {time[-1]:.1f} s")

# If red sits near 255 the camera is maxed out and the pulse gets clipped
print(f"Red brightness: min {signal.min():.1f}, max {signal.max():.1f} (scale 0-255)")

plt.figure(figsize=(12, 4))
plt.plot(time, signal)
plt.xlabel("Time (s)")
plt.ylabel("Average red brightness")
plt.title("Raw fingertip signal (each small wave should be one heartbeat)")
plt.tight_layout()
plt.show()

# Next step (this week): filter this signal to 0.7-3.5 Hz with scipy.signal.butter
# and filtfilt, then find the peaks with scipy.signal.find_peaks.

# --- Step 2: band-pass filter. Write your code below this line. ---
from scipy.signal import butter, filtfilt

# Band-pass filter: keep only 0.7-3.5 Hz (42 to 210 beats per minute).
# 3 is the filter order; fs is the number of samples (frames) per second.
b, a = butter(3, [0.7, 3.5], btype="bandpass", fs=fps)

# filtfilt runs the filter forward, then backward, so beats don't shift in time
filtered = filtfilt(b, a, signal)

# More blood means a darker frame, so flip the signal to make each beat point up
pulse = -filtered

plt.figure(figsize=(12, 4))
plt.plot(time, pulse)
plt.xlabel("Time (s)")
plt.ylabel("Filtered signal")
plt.title("Filtered pulse (0.7-3.5 Hz)")
plt.tight_layout()
plt.show()

# --- Step 3: find each beat and turn the spacing into beats per minute ---
from scipy.signal import find_peaks

# distance: peaks must be at least 0.4 s apart (so this can't read above 150 bpm)
# prominence: a peak must stand out this much, which skips small bumps.
#             0.15 was picked by looking at one video, so re-check it on others.
peaks, _ = find_peaks(pulse, distance=fps * 0.4, prominence=0.15)

intervals = np.diff(time[peaks])    # seconds between one beat and the next
bpm = 60 / np.median(intervals)     # median, so a few bad gaps don't skew it

print(f"Peaks found: {len(peaks)}")
print(f"Heart rate: {bpm:.0f} bpm")

plt.figure(figsize=(12, 4))
plt.plot(time, pulse)
plt.plot(time[peaks], pulse[peaks], "ro")   # red dot on each detected beat
plt.xlabel("Time (s)")
plt.ylabel("Filtered signal")
plt.title(f"Detected beats: {bpm:.0f} bpm")
plt.tight_layout()
plt.show()
