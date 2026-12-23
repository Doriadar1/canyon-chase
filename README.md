# Canyon Chase

**[Play it in your browser](https://doriadar1.github.io/canyon-chase/)**, on a computer or a phone.

![Chasing the thief through the canyon](docs/canyon.jpg)

They stole it. You have one canyon and one tunnel to bring them down before the open sea.

| | Fly | Fire | Boost |
|---|---|---|---|
| Computer | WASD or arrows | Space | Shift |
| Phone | Tilt | Right button | Left button |

Flying close past a rock refills some boost.

![The tunnel](docs/tunnel.jpg)

## How it was made

The whole game was written by Claude (in Claude Code), directed by Dori Adar. There is no game engine and nothing was modelled by hand: every shape comes from a script or a scan.

1. **Real rocks.** The cliffs, boulders and surfaces are free scans of real ones from [Poly Haven](https://polyhaven.com) (`fetch.py`).
2. **Blender builds the canyon.** A script draws the route, shapes the ground and places about 1,800 scanned rocks along it (`world.py`), then packs them in a detailed and a light version (`bake.py`).
3. **The light is worked out ahead of time.** A small path tracer follows sunlight and sky light as they bounce between the rocks, and stores the result for every rock (`light.py`). This is most of why it looks real. It takes about 30 seconds on an NVIDIA card.
4. **The tunnel** is generated in Python, with its own lamps and traced light (`tunnel.py`).
5. **The two ships** are original designs, built in Blender from cross-sections (`ship.py`), with soft shade traced into every seam (`ship_ao.py`).
6. **The browser draws it** with [Three.js](https://threejs.org): motion blur, glow, sun rays and film-like colours (`source/game/src/post.js`).
7. **Every sound is calculated** when you press start. There are no audio files (`sound.js`).
8. **Speed is mostly feel:** a wider view on boost, a camera that lags and leans, streaks, blur at the edges, slow motion on the kill.

![The open sea](docs/sea.jpg)

## Run it yourself

You need [Node](https://nodejs.org). The finished world is included, so Blender is not needed.

```
cd source/game
npm install
npm run setup
npm run dev
```

Then open http://localhost:5188

## Rebuild the world

You need Blender 5.3, an NVIDIA card, and Python with `numpy`, `pillow` and `warp-lang`. Run these from `source`:

```
python build/fetch.py
python build/pack_tex.py
blender --background --python build/world.py
blender --background build/world.blend --python build/bake.py
python build/light.py
python build/tunnel.py
blender --background --python build/ship.py
python build/ship_ao.py
```

After `world.py`, copy `build/track.json` to `game/public/world/`. The other scripts in `build` test the game and take pictures of it.

## Credits

Rock, ground, metal and sky scans: [Poly Haven](https://polyhaven.com), CC0. Drawing library: [Three.js](https://threejs.org), MIT.
