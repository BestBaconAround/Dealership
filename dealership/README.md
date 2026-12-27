# Boxwell: a dealership website demo

A scroll-driven showroom for a made-up used car dealer. Serve the folder (or open `index.html`) to run it. There is no build step and nothing to install.

- **Showroom film**: scrolling turns the lights on, brings in each car, drives the truck up, walks round it and reveals the line-up.
- **Cars**: filters, sorting, price or monthly budget, saved cars, and a page for each car with its own link (such as `#f150`).
- **Payments and trade-in**: a trade-in estimate comes off every monthly figure.
- **Test drives, 48-hour holds and questions** arrive in the **Owner** view, where prices and status can be changed. Any sign-in works.

It is a front-end demo. Everything is saved only in the visitor's own browser and no messages are sent. The dealership, listings, prices, rates and people are invented; the car specs match the real models. Not affiliated with Honda, Ford or Toyota.

## Making it yours

Everything about the business is in `js/data.js`: name, address, hours, tax, rates and cars. Photos are `img/stock-<car id>-1.webp` (front), `-2` (side), `-3` (rear), `-4` (nose) and `-5` (headlight). The name also appears in `index.html`.

## The pictures

The cars and showroom are modelled in code in Blender, not photographed.

    pip install bpy pillow
    python3 source/blender/render.py FRAMES stills   # then: stock, film (about an hour in total on 4 cores)
    python3 source/build_images.py FRAMES            # needs ffmpeg
