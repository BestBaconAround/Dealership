# Boxwell: a dealership website demo

A scroll-driven showroom for a made-up four-wheel-drive dealer. Serve the folder (or open `index.html`) to run it. There is no build step and nothing to install.

- **Showroom film**: scrolling turns the lights on, repaints a car, drives it up, walks round it and reveals the line-up.
- **Cars**: filters, sorting, price or monthly budget, saved cars, and a page for each car with its own link (such as `#f3-ember`).
- **Payments and trade-in**: a trade-in estimate comes off every monthly figure.
- **Test drives, 48-hour holds and questions** arrive in the **Owner** view, where prices and status can be changed. Any sign-in works.

It is a front-end demo. Everything is saved only in the visitor's own browser and no messages are sent. The dealership, cars, prices, rates and people are invented.

## Making it yours

Everything about the business is in `js/data.js`: name, address, hours, tax, rates and cars. Photos are `img/stock-<car id>-1.webp` (front), `-2` (side) and `-3` (rear). The name also appears in `index.html`.

## The pictures

The cars and showroom are modelled in code in Blender, not photographed.

    pip install bpy pillow
    python3 source/blender/render.py FRAMES stills   # then: stock, film (about an hour in total on 4 cores)
    python3 source/build_images.py FRAMES            # needs ffmpeg
