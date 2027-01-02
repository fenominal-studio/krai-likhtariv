# Край Ліхтарів

Браузерна мальована RPG. Тут лежить готова гра: відкривається `index.html`.

Дерева, кущі, папороть: Anime Nature Free Sample, © Sour Lemon Dev. Звуки: CC0 (Kenney, OpenGameArt, Freesound, Wyzowl). Інструменти музики: GeneralUser GS, S. Christian Collins. Шрифти: Alegreya, Alegreya Sans (SIL OFL). Рушій: three.js (MIT).

### Кеш файлів при оновленнях

Перед публікацією змін моделей, текстур або JS запустіть `python tools/refresh_boot_assets.py`.
Скрипт прив'язує URL світів і основних важких ресурсів до їхнього вмісту. Незмінені файли залишаються в кеші браузера, змінені більше не підміняються застарілим кешем. Самі моделі, текстури й збереження не перепаковуються.

### Оптимізовані істоти (Meshy)

Окремі нові ігрові моделі підготовлені з наданих власником архівів Meshy: спрощена геометрія, компактні атласи, власний скелет/анімації для ігрових істот. Вихідні FBX, високороздільні карти та приватні моделі сторонніх брендів до цього репозиторію не входять.

Підтверджені сторінки оригіналів у Meshy Community:
- [Crystalclaw Crab](https://www.meshy.ai/posts/01a1f784-7b68-77c8-bb72-44bd352a3973) — quachhonghuangciech12.23.
- [Molten Scorpion](https://www.meshy.ai/posts/01a1b747-0b13-71a8-9646-84d927673d97) — sasha.last.shelter3.

Інші джерела надані власником проєкту; їхні вихідні права та авторство не змінюються внаслідок оптимізації. [Умови Meshy](https://www.meshy.ai/terms-of-use).

Нові моделі другої партії (публічні сторінки Meshy, надані власником файли): [Stylized Brown Grizzly Bear](https://www.meshy.ai/posts/stylized-brown-grizzly-bear-01a20ca4-706f-75e8-98d2-c86dc4c2dcaf), [Snow Leopard](https://www.meshy.ai/posts/stylized-snow-leopard-figure-01a20c17-62cb-72b9-a848-98708f158124), [Void Crystal Panther](https://www.meshy.ai/posts/void-crystal-black-panther-01a25bf0-cc85-700c-b660-1af2f716ed05), [Glowing Veined Wild Boar](https://www.meshy.ai/posts/glowing-veined-wild-boar-01a20de2-7dce-721c-a5d8-5aeedd8f8614), [Desert Caravan Camel](https://www.meshy.ai/posts/desert-caravan-ornate-camel-01a24d92-39b7-7572-a12a-5ca9b49cfc34), [Veteran adventurer](https://www.meshy.ai/uk/posts/01a1dbdf-fa44-7093-94c2-5b63e94faa9f), [Dwarf](https://www.meshy.ai/posts/01a1dbe0-2734-7241-a8b9-5bdb8054bce4). Модифікації: мобільна геометрія, текстури, власні рухи; у двох NPC збережено вихідний Mixamo Running. Авторство та ліцензії джерел не змінено.

### Мешканці (Meshy, 01.01.2027)

Вісім наданих власником статичних GLB було спрощено та оснащено скелетами з анімаціями. Вони використовуються для 35 наявних NPC за ролями у п’яти землях; новий набір завантажується лише для поточної землі. Імена, діалоги, завдання та колізії залишені без змін.

Сторінки Meshy, відібрані для цих жителів (візуальне зіставлення; права й умови початкових моделей залишаються чинними):
- [Молода жителька](https://www.meshy.ai/posts/medieval-woman-01a22dbe-8622-747d-b8f1-d0858bf801e2)
- [Фермер](https://www.meshy.ai/uk/posts/medieval-farmer-realistic-3d-game-character-01a191fe-fecb-73e5-8fe2-dd23cb35eea2)
- [Коваль](https://www.meshy.ai/posts/medieval-blacksmith-in-leather-apron-01a1fa8d-56cc-70ea-ac01-2b5f57d84cb1)
- [Літня жителька](https://www.meshy.ai/uk/posts/elderly-peasant-woman-character-01a1f0d6-5467-75c4-ae45-3dd735017c5a)
- [Вартовий](https://www.meshy.ai/posts/medieval-guard-in-yellow-tunic-01a1f461-0310-7604-b064-8ebcb1c1cf5b)
- [Пустельний мешканець](https://www.meshy.ai/posts/desert-nomad-in-dark-robes-01a1ed3a-de35-77b4-b05d-40aea4e799c4)
- [Мешканка / господиня](https://www.meshy.ai/posts/stylized-medieval-peasant-woman-01a1fa8d-567f-726c-9458-29e175f22e9c)
- [Мешканець / писар](https://www.meshy.ai/posts/stylized-medieval-peasant-man-01a1fa8d-5646-7726-abc5-41ff28a7c3fd)

### Бойові рухи та звичайні зустрічі

Тривалість звичайних сутичок підвищено за рівнем і типом ворога в межах фіксованої кривої, без залежності від поточного спорядження героя. Боси, елітні, викликані та явно налаштовані сюжетні вороги зберігають свої параметри. Вхід у бій запускає штатну підготовку першої атаки швидше, але сам момент попадання, радіус і шкода мають попередні правила. Реакцію моделі на отриманий удар прив'язано до фактичної події, а не до короткого лічильника кадрів. `enemy-motion.js` керує візуальними фазами окремих анімованих моделей Meshy; у разі недоступності модуля працює попередній драйвер.

### Лицарі: воїн і темний паладин (01.01.2027)

Воїн тепер лицар без шолома, темний паладин — лицар із мечем і щитом. Обидві статичні моделі Meshy надав власник проєкту; для гри їх спрощено (14 і 15,5 тис. трикутників, один атлас 1024), розділено на тіло, меч і щит, оснащено скелетом, тканиною та рухами. Файл лицаря завантажується лише для обраного класу; якщо він не дійшов, у грі лишається попередній герой.

Рухи перенесено з [Universal Animation Library 1 і 2 Standard](https://quaternius.com) — автор Quaternius, ліцензія CC0. Ноги й таз у бігу пораховано наново (`tools/knights/runs.py`), щоб стопа стояла на землі, а герой не підстрибував. Вихідні права на моделі Meshy внаслідок оптимізації не змінюються. Інструменти: `tools/knights`.

**Нові рухи (02.01.2027).** Воїн тримає дворучний меч: руків'я подовжено на дві руки, обидва кулаки зімкнуті на ньому, стійка, хода, біг, удари, вихор і вміння зроблені під дві руки. Темний паладин має власні удари мечем і щитом. Хода й біг обох лицарів узяті з живих рухів людини: база Carnegie Mellon University, mocap.cs.cmu.edu (створена коштом гранту NSF EIA-0196217, вільна для будь-якого використання), записи 08_01, 127_07, 127_08, 09_04 у BVH-перетворенні B. Hahne. Перекид, падіння, підбирання й використання речей лишилися з бібліотеки Quaternius. Інструменти: `tools/knights/anim`.

### Hero manager update (2027-01-02)
- The **Герой** control opens a single management panel: story orders, dungeon catalog, hunting, pause, combat tactics, stat allocation, talents, abilities and class paths.
- Default automation handles travel, combat, loot and companion healing but does not spend stat/talent points, choose gifts, equip or dismantle equipment. Existing gear and saves are retained. Stats and talents share the existing earned-point budget.
- Three tactics alter the native combat heuristics; arena countdown is respected, and arena fights now start with an autonomous hero.
- Twelve authored chapter moments across five worlds are saved, manually advanced and never replayed after completion; the introduction teaches the actual highlighted manager control.
- Locomotion and footsteps use collision-accepted displacement. Seven resident coats, four creature coats and one outline were refined without editing their mesh, UV, rig or clip data. Ordinary ice golems in worlds 2–3 have improved impact/recovery and body motion.
- Verified in real Chromium/WebGL at mobile viewport 844×390: fresh named hunter completed the first chapter from zero entirely via manager orders (including first boss), advanced both story scenes and reached chapter two. Also verified existing-save stat allocation and tactics, autonomous first arena win, knight gait/stop, and native material comparisons. This is browser QA, not a claim of complete campaign or physical phone certification.

Follow-up QA: all five world modules open the management panel and save stat/tactic choices without JavaScript errors on an 844×390 touch viewport. The Copper Mines trip was tested from an unlocked chapter checkpoint without manual fighting: both levers, boss, chest, battle results, loot ledger and return-to-story all worked. An empty combat timer on boot no longer blocks entry. Slot order also sets the priority of eligible selected abilities once the player manually rearranges them; emergency defensive decisions still take precedence. Native combat fixture verified the selected first slot actually cast before the other skills.

Corrected a reproduced story lock: a distant unrelated living boss could suppress the final story encounter. All five worlds now test only for their own active final opponent, including the final-choice state, avoiding duplicates. Baseline and corrected tests used a genuine manager-playthrough save at the Lightkeeper finale with all beacons lit and a distant active Burkotiy; corrected build spawned exactly one Gasytyel and completed the native boss and quest by autoplay.

Northern manager-navigation QA found a real stall at the n5 signal fire: the hero was at approximately (-131,32) and the target plateau at (-159,44), 19 metres higher. The local-path latch now yields to the hierarchical mountain route on significant elevation changes; exhausted local searches invalidate stale route/field caches and retry a bounded number of times rather than immediately requiring manual movement. Collision/slope checks remain unchanged. Verified both the genuine stalled checkpoint (lit the fire and advanced to the next objective) and re-ran the northern story from entry through all five chapters to n6 without manual navigation.

### Розвиток героя й тактики менеджера (02.01.2027)

- Заміна спорядження більше не є ігровою механікою. Розвиток відбувається через характеристики, таланти, ранги здібностей і зачарування; старе спорядження збережень не змінюється.
- Зважена тактика використовує базові характеристики. Обережна отримує −6% шкоди прямих ударів та −16% отриманої шкоди; наступальна отримує +12% і +14% відповідно. Ці модифікатори працюють у ввімкненому автобої. Мисливець в обережній тактиці раніше лікує супутника й резервує для цього ресурс.
- Вісім активних здібностей мають по три ранги. Сувої, які вже перевищують запас для всіх невивчених рангів, можна обміняти на жаринки; нові надлишкові сувої одразу перетворюються на матеріали. Старий запас не вилучається без вибору гравця.
- Рухи ворогів зберігають фазу кроку при зміні ходи на біг, реакція на удар під час руху не зупиняє ноги, а зупинка чи перерваний замах переходять у стійку плавніше. Геометрія та анімаційні дані моделей не замінюються.
- Для повторної перевірки автобою всіх класів: `python tools/manager_smoke.py` (Playwright + Chromium). Окремий клас і тактика: `--hero hunter --tactic assault`. Тест створює лише синтетичні локальні збереження, не торкаючись збережень гравців.
- Екрани керування в сенсорному режимі мають зони натискання щонайменше 44×44 CSS-пікселі. На малих екранах першими видно дії розвитку та пріоритети здібностей; списки ресурсів і зачарувань прокручуються окремо. Під час повороту гри в портретній орієнтації горизонтальний рух пальця прокручує відповідну панель, а коротке торкання залишається натисканням.

### Інтерактивні епізоди героя-менеджера

- Після сюжетного розділу герой завершує поточний бій і збирання здобичі, показує підсумок та чекає наступного наказу. Тактика і розвиток лишаються вибором гравця; підсумок зберігається під час перезавантаження.
- У Мідних Копальнях та інших сюжетних підземеллях кінцева скриня має логічний замок. Підказки поступово ускладнюються, повторні спроби вільні; бонус скрині можна отримати лише раз на підземелля.
- Окремі світові випробування не потребують ручного переміщення героя: порядок рун, мелодія дзвонів, налагодження шестерень, підготовка тактики, кам'яні ряди, знаки стихій і світлові шляхи. Герой повертається до первинної сюжетної дії після успіху. Складність зростає за землею, помилки не забирають нагороди чи прогрес.
- У меню «Герой → Мініігри» доступне тренування без ігрової нагороди.
