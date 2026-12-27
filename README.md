# HEXA Detail Atelier: website demo

A scroll-driven car detailing site. Open `index.html` to run it. Keep the `img/` folder beside it.

Looking for the car dealership version? It is in [`dealership/`](dealership/).

- Scroll to wash, inspect, polish and pick up the car.
- **Book a detail** takes a booking. **Owner** opens the leads dashboard, and any username and password work.
- It is a front-end demo. Bookings are saved only in the visitor's own browser, and no texts or emails are sent.

## How it was made

The scroll "video" is a stack of still frames drawn on a canvas. Scroll position picks the frame, so it plays forwards and backwards with the wheel.

1. **Scene.** The studio and SUV are modelled in code in Blender (`source/blender/scene.py`), with three lighting moods (night, day, sunset) and a mud amount that can be turned on or off.
2. **Matching stills.** Dirty, clean, night and sunset are rendered from the same camera, so one can replace another with nothing shifting.
3. **Wash and polish wipes.** The page draws the dirty image, then the clean one clipped to a moving edge. The water and polish streaks are drawn live on that edge.
4. **Camera moves.** The drive forward, the dive to the hood, the droplet and the sunset pull-back are rendered frame sequences. Extra in-between frames are interpolated for smoothness.
5. **Interface.** Headlines, booking panel, text alert, sign-in and leads dashboard are ordinary HTML, CSS and JavaScript in `source/site/index.src.html`.
6. **Build.** `source/site/build.py` packs images and fonts into the single `hexa.html`, and writes the web version (`index.html` and `img/`) to `site/web/`.

To change wording, colours or layout, edit `index.src.html` and rebuild. To change the car, paint or room, edit `scene.py` and re-render (about 35 minutes on a 4-core machine). The scripts expect the project at `/root/hexa` (`R` in `build.py`), with frames in `blender/f`. In this repo the frames are in `source/blender/frames`.
