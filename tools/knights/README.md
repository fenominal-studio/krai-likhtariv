# Лицарі (воїн і темний паладин)

- `patch.py`, `sys.js` – як лицарі вставляються в гру (підміна тіла воїна й темного паладина, метал у шейдері, зброя за спиною чи в руках).
- `rigs.py`, `skin.py`, `pack.py`, `g/*.py` – як зі статичної моделі зроблено ігрову: спрощення сітки, скелет, ваги, тканина на ланцюгах, один атлас на тіло, меч і щит.
- `mot.py`, `clips.py`, `g/warp.py` – перенесення рухів на ці скелети (з них лишилися перекид, падіння, підбирання, використання).
- `anim/` – теперішні рухи: `loco.py` (хода й біг із записів людини), `sw2.py` (меч за ключовими позами, обидві кисті на руків'ї, руки не проходять крізь тулуб), `warrior.py` і `dark.py` (самі пози), `great.py` (дворучний меч із довгого), `fist.py` (ліва кисть стиснута в кулак), `kit.py` (читання й запис файла лицаря), `jit.py` (пошук ривків).
- `embed.py` – вставити `sys.js` і нові відбитки файлів у всі `game*.js`; після нього запускати `tools/refresh_boot_assets.py`.
- Готові файли гри: `knights.js`, `lycar1.kn.gz` (воїн), `lycar2.kn.gz` (темний паладин), `lycar*.nor.webp` (рельєф, лише для комп'ютера).

Вихідні архіви Meshy і бібліотека рухів сюди не покладені.

## Як перезібрати рухи

```
mkdir base && git show bf01ed6:lycar1.kn.gz > base/lycar1.kn.gz && git show bf01ed6:lycar2.kn.gz > base/lycar2.kn.gz
git clone --depth 1 https://github.com/una-dinosauria/cmu-mocap ../cmu-mocap
cd tools/knights/anim && CMU=../../../../cmu-mocap/data python warrior.py && CMU=../../../../cmu-mocap/data python dark.py
cd ../../.. && python tools/knights/embed.py && python tools/refresh_boot_assets.py
```

Потрібні numpy і scipy. Кожна поза в `warrior.py`/`dark.py` — рядок «час, поза»: таз, груди, стопи, де меч і куди дивиться клинок; руки рахуються самі.
