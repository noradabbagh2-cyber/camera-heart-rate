# Build log

## 2026-12-16: setup

- Added `ppg_step1.py` (plots average red brightness per frame) and `requirements.txt`.
- Added to the starter script: an error message for unreadable videos, and a printout of the red min/max to catch a maxed-out camera.
- Tested with Claude Code on a synthetic 72 bpm video: the strongest frequency in the signal was 72 bpm. No real finger video yet.

- Claude Code added a 0.7-3.5 Hz band-pass filter in `ppg_step2.py` and ran it on IMG_9474.MOV. The drift is gone; larger swings remain where the finger moved. No peak detection or bpm in the script yet.

## 2026-12-17: week 1 results (decision: no more recordings for now)

- Four recordings, no re-takes. Two match the wrist count (videos 1 and 2, within 3 bpm); the two fast ones fail (video 3 reads 100 vs 140; video 4 reads 81 vs a guessed 105-110).
- Video 4's reference is a guess, so it is not counted as an accuracy result.
- Video 3 is the fast-heart-rate test with a real count. It failed, and that goes in the write-up as is.
- Likely cause (not confirmed): the later videos are brighter and less steady than video 1, so finger placement or movement. Idea for later: make the script say "bad signal" instead of showing a wrong number.

## Recordings

| Video | Wrist count (bpm) | Script result (bpm) | Notes |
|-------|-------------------|---------------------|-------|
| 1     | 91                | 88                  | IMG_9474.MOV, 60 fps. Clear beats; jumps near 2, 14 and 24 s. From `ppg_step3.py` (peak detection added by Claude Code); 88-90 bpm across the peak settings tried. |
| 2     | about 88          | 88                  | IMG_9475.MOV. Matches, but the signal is noisy: other peak settings gave 88-124. Count matched to this video by Claude Code; confirm. |
| 3     | 140               | 100                 | IMG_9476.MOV. Failed, about 40 bpm low. Noisy signal; other peak settings gave 100-111. Only the first 10 s of the red channel showed a rhythm near 148 bpm. Count matched to this video by Claude Code; confirm. |
| 4     | about 100 at end; guessed 105-110 at start | 81 | IMG_9478.MOV. Failed. Red swung 100-195 (video 1: 75-81), with a big jump near 14 s; other peak settings gave 81-118. Sample frames are brighter and change more than video 1, so finger placement or movement is the likely cause (not confirmed). |
