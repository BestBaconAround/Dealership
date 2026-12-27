# Boxwell after dark: the second dealership design

A demo website for a used-car lot, set at dusk. The first design is a separate folder, `dealership/`. Serve this folder (or open `index.html`); there is no build step and nothing to install.

- **Film**: scrolling flies in over the lot, then visits a 2020 Honda Civic, a 2021 Toyota Sienna and a 2012 Ford F-150, inside and out. "Play the film" scrolls for you.
- **Find a car**: set three dials and a roller door lifts on the best match.
- **Drag race**: a quarter mile from each car's own times, with or without a 3,000 lb trailer.
- **Upgrades**: optional extras per car, with the price and the monthly difference. Three or more get 10% off. They follow the car into payments, bookings and the owner view.
- **Payments, trade-in, test drives, 48-hour holds and questions** work as in the first design.
- **Owner sign-in** (footer): leads, stock, and upgrade prices. Any name and password work.

It is a front-end demo: everything is saved only in the visitor's own browser and no messages are sent. The dealership, prices, mileage, upgrades, rates and people are made up. Not affiliated with Honda, Ford or Toyota.

## Making it yours

Everything about the business is in `js/data.js`: name, address, hours, tax, rates, cars, upgrades and the discount. Photos are `img/stock-<car id>-1.webp` (front), `-2` (side), `-3` (rear), and `img/race-<car id>.webp`. The inventory filters appear once there are six or more cars.

## The pictures

Modelled in code in Blender, not photographed. The cars are close likenesses. The interiors are one generic cabin in three colors, not the real ones.

    pip install bpy pillow
    SIGN_FONT=bold.ttf python3 source/blender/film.py FRAMES film   # then: stock, race (about 40 minutes in total on 4 cores)
    python3 source/build_images.py FRAMES                           # needs ffmpeg
