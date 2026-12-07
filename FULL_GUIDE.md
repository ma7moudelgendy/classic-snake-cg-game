# 📘 الدليل الشامل المفصّل: لعبة الثعبان الكلاسيكية وخوارزميات الرسوميات الحاسوبية

هذا الملف هو المرجع الكامل والشامل للمشروع؛ يشرح **كل تفصيلة في اللعبة**، بدءاً من فكرة اللعبة وقواعدها، مروراً بشرح كل ملف وكل دالة في الكود، وصولاً إلى **الشرح الرياضي والعملي المفصّل لكل خوارزمية من خوارزميات الرسوميات الحاسوبية** وكيف تعمل داخل اللعبة خطوة بخطوة.

---

## المحتويات
1. [نظرة عامة على اللعبة وتصميم الشاشة](#1-نظرة-عامة-على-اللعبة-وتصميم-الشاشة)
2. [البنية المعمارية للمشروع ومبادئ SOLID](#2-البنية-المعمارية-للمشروع-ومبادئ-solid)
3. [شرح الكود ملفاً بملف ودالة بدالة](#3-شرح-الكود-ملفاً-بملف-ودالة-بدالة)
   - [`main.py` — حلقة اللعبة والإدخال والتوقيت](#أ-mainpy--حلقة-اللعبة-والإدخال-والتوقيت)
   - [`game.py` — منطق اللعبة الصافي](#ب-gamepy--منطق-اللعبة-الصافي)
   - [`renderer.py` — طبقة الرسم وتحويل الحالة إلى أشكال](#ج-rendererpy--طبقة-الرسم-وتحويل-الحالة-إلى-أشكال)
   - [`graphics/pixel.py` و `graphics/shapes.py` — البكسل وبروتوكول الأشكال](#د-graphicspixelpy-و-graphicsshapespy--البكسل-وبروتوكول-الأشكال)
4. [الشرح المفصّل لكل خوارزمية ودورها في اللعبة](#4-الشرح-المفصّل-لكل-خوارزمية-ودورها-في-اللعبة)
   - [أولاً: خوارزمية DDA لرسم الخطوط](#أولاً-خوارزمية-dda-لرسم-الخطوط-graphicslinespy)
   - [ثانياً: خوارزمية Bresenham لرسم الخطوط](#ثانياً-خوارزمية-bresenham-لرسم-الخطوط-graphicslinespy)
   - [ثالثاً: خوارزمية Midpoint Circle لرسم وملء الدوائر](#رابعاً--ثالثاً-خوارزمية-midpoint-circle-لرسم-وملء-الدوائر-graphicscirclepy)
   - [رابعاً: خوارزمية Midpoint Ellipse لرسم وملء القطع الناقص](#رابعاً-خوارزمية-midpoint-ellipse-لرسم-وملء-القطع-الناقص-graphicsellipsepy)
   - [خامساً: خوارزمية Convex Polygon Scan-Line Fill](#خامساً-خوارزمية-convex-polygon-scan-line-fill-graphicspolygonpy)
   - [سادساً: التحويلات الهندسية المتجانسة 2D Homogeneous Transformations 3×3](#سادساً-التحويلات-الهندسية-المتجانسة-2d-homogeneous-transformations-33-graphicstransformspy)
5. [مخطط دورة الإطار الواحد الكاملة](#5-مخطط-دورة-الإطار-الواحد-الكاملة)
6. [شرح الاختبارات (`test_snake.py`) وطريقة التشغيل](#6-شرح-الاختبارات-test_snakepy-وطريقة-التشغيل)

---

## 1. نظرة عامة على اللعبة وتصميم الشاشة

اللعبة تحاكي تجربة لعبة **Nokia 3310 Snake** الكلاسيكية، لكن الهدف الهندسي الأساسي منها هو **عدم استخدام دوال الرسم الجاهزة في Pygame** (`pygame.draw.line`, `pygame.draw.circle`, `pygame.draw.rect`, `pygame.draw.polygon`)، بل تنفيذ جميع الأشكال يدوياً على مستوى البكسل الواحد عبر `surface.set_at((x, y), color)` باستخدام خوارزميات الرسوميات الحاسوبية.

### أبعاد النافذة والشبكة (`renderer.py` و `game.py`)
- **عدد الأعمدة (`DEFAULT_COLS`)**: `24` عموداً.
- **عدد الصفوف (`DEFAULT_ROWS`)**: `20` صفاً.
- **حجم الخلية (`CELL_SIZE`)**: `24 × 24` بكسل.
- **مساحة ساحة اللعب الفعلية**:
  - العرض = `24 × 24 = 576` بكسل (`arena_width`).
  - الارتفاع = `20 × 24 = 480` بكسل (`arena_height`).
- **الهوامش وشريط النقاط**:
  - هامش جانبي يمين ويسار (`MARGIN_X = 24` بكسل لكل جانب).
  - شريط النقاط العلوي (`HUD_HEIGHT = 48` بكسل).
  - هامش سفلي (`MARGIN_BOTTOM = 24` بكسل).
- **إجمالي أبعاد نافذة اللعبة**:
  - العرض الكلي = `576 + 2 × 24 = 624` بكسل.
  - الارتفاع الكلي = `48 + 480 + 24 = 552` بكسل.

### لوحة الألوان الكلاسيكية (Nokia 3310 LCD Palette)
- `LCD_BG = (155, 188, 15)` — الأخضر الفاتح لخلفية الشاشة ولمعة الطعام والعيون.
- `LCD_GRID = (139, 172, 15)` — الأخضر المتوسط الفاتح لخطوط الشبكة الخلفية.
- `LCD_MID = (48, 98, 48)` — الأخضر الداكن المتوسط للقطع الزوجية من جسم الثعبان.
- `LCD_DARK = (15, 56, 15)` — الأخضر الداكن جداً للحدود، الرأس، القطع الفردية، الطعام، والنصوص.

---

## 2. البنية المعمارية للمشروع ومبادئ SOLID

تم تصميم المشروع بحيث يكون **سهل الصيانة والتوسيع**:

1. **مبدأ المسؤولية الواحدة (Single Responsibility Principle - SRP)**:
   - `game.py` مسؤول فقط عن منطق اللعبة وقواعدها ولا يعرف أي شيء عن Pygame أو الشاشة.
   - `renderer.py` مسؤول فقط عن تحويل حالة اللعبة إلى أشكال مرسومة.
   - `main.py` مسؤول فقط عن تشغيل النافذة وقراءة لوحة المفاتيح وضبط التوقيت.
   - داخل `graphics/` كل خوارزمية في ملف مستقل (`lines.py`, `circle.py`, `ellipse.py`, `polygon.py`, `transforms.py`, `pixel.py`, `shapes.py`).
2. **مبدأ الانفتاح والانغلاق (Open/Closed Principle - OCP)** و**عكس الاعتمادية (DIP)**:
   - في `graphics/shapes.py` يوجد بروتوكول `Drawable` يحتوي على دالة واحدة `draw(self, surface)`.
   - دالة `render_shapes(surface, shapes)` تستقبل أي كائن يطبّق `Drawable` بدون أن تعرف نوعه الحقيقي، مما يسمح بإضافة أشكال أو خوارزميات جديدة مستقبلاً دون تعديل الكود القائم.

```mermaid
flowchart TD
    Main["main.py<br/>(Loop + Input + Timing)"] --> Game["game.py<br/>(SnakeGame State & Rules)"]
    Main --> Renderer["renderer.py<br/>(SnakeRenderer & RenderConfig)"]
    Renderer --> Game
    Renderer --> GraphicsPkg["graphics/__init__.py"]
    GraphicsPkg --> Shapes["shapes.py (Drawable)"]
    GraphicsPkg --> Transforms["transforms.py (3x3 Matrices)"]
    Shapes --> Lines["lines.py (DDA & Bresenham)"]
    Shapes --> Circle["circle.py (Midpoint Circle)"]
    Shapes --> Ellipse["ellipse.py (Midpoint Ellipse)"]
    Shapes --> Polygon["polygon.py (Scan-Line Fill)"]
    Lines --> Pixel["pixel.py (plot_pixel & spans)"]
    Circle --> Pixel
    Ellipse --> Pixel
    Polygon --> Pixel
    Transforms --> Pixel
```

---

## 3. شرح الكود ملفاً بملف ودالة بدالة

### أ. `main.py` — حلقة اللعبة والإدخال والتوقيت
- **ثوابت التوقيت**:
  - `FPS = 60`: الشاشة تتحدث 60 مرة في الثانية لضمان سلاسة استجابة المفاتيح ونبض/دوران الطعام الإضافي.
  - `BASE_STEP_MS = 140`: في بداية اللعبة يتحرك الثعبان خطوة كل `140` مللي ثانية (~7.1 خطوة/ثانية).
  - `SPEEDUP_PER_FOOD_MS = 3`: مع كل طعام عادي يأكله الثعبان يقل الزمن بمقدار `3ms`.
  - `MIN_STEP_MS = 65`: الحد الأدنى للزمن بين خطوتين (~15.3 خطوة/ثانية) حتى تظل اللعبة قابلة للتحكم.
- **الدوال**:
  - `compute_step_interval_ms(foods_eaten)`: تحسب `max(65, 140 - foods_eaten * 3)`.
  - `handle_keydown(key, game)`:
    - `Esc`: تُرجع `False` لإنهاء البرنامج.
    - الأسهم أو `WASD` (عبر القاموس `KEY_TO_DIRECTION`): تستدعي `game.set_direction(...)`.
    - `P`: تستدعي `game.toggle_pause()`.
    - `Space` أو `Enter` عند `game.game_over == True`: تستدعي `game.reset()`.
  - `process_events(game)`: تمر على طابور أحداث Pygame وتتحقق من `QUIT` و`KEYDOWN`.
  - `main()`:
    1. تهيئ `pygame.init()` وتنشئ `SnakeGame` و`RenderConfig` والنافذة والخطوط و`SnakeRenderer`.
    2. في كل إطار (`60 FPS`) تضيف `dt_ms` إلى `step_accumulator` وإلى `elapsed_sec`.
    3. كلما تجاوز `step_accumulator` قيمة `interval_ms` تستدعي `game.step()` وتطرح `interval_ms` (فصل تام بين سرعة الرسم وسرعة منطق اللعبة).
    4. تستدعي `renderer.render(screen, game, elapsed_sec)` ثم `pygame.display.flip()`.

---

### ب. `game.py` — منطق اللعبة الصافي
- **ثوابت اللعبة**:
  - الاتجاهات الأربعة: `UP = (0, -1)`, `DOWN = (0, 1)`, `LEFT = (-1, 0)`, `RIGHT = (1, 0)`.
  - `BONUS_SPAWN_INTERVAL = 5`: يظهر طعام إضافي كل 5 أطعمة عادية.
  - `BONUS_LIFETIME_TICKS = 35`: يبقى الطعام الإضافي لمدة 35 خطوة قبل أن يختفي.
  - `BONUS_POINTS = 3`: يمنح الطعام الإضافي 3 نقاط.
- **كلاس `SnakeGame`**:
  - `reset()`:
    - يضع الثعبان في منتصف الشبكة بطول 3 خلايا: `[(cx, cy), (cx - 1, cy), (cx - 2, cy)]`.
    - يضبط الاتجاه على `RIGHT`، النقاط على `0`، `foods_eaten = 0`، ويزيل أي طعام إضافي، ثم يولّد الطعام الأول في خلية فارغة.
  - `set_direction(new_dir)`:
    - يتحقق أن `(dx + cur_dx, dy + cur_dy) != (0, 0)` حتى لا ينعكس الثعبان 180 درجة مباشرة على رقبته.
    - يخزن الاتجاه في `_pending_direction` ويطبّقه في بداية `step()` القادمة.
  - `toggle_pause()`: يعكس `self.paused` إذا لم تكن اللعبة منتهية.
  - `step()`:
    1. يتوقف فوراً إذا كانت اللعبة متوقفة (`paused`) أو منتهية (`game_over`).
    2. يعتمد `_pending_direction` ويحسب الرأس القادم عبر `_next_head()`.
    3. يفحص `_is_wall_collision(next_head)` (هل خرج عن `0 <= x < cols` و`0 <= y < rows`) و`_is_self_collision(next_head)` (هل اصطدم بـ `self.snake[:-1]` — لاحظ استثناء آخر قطعة من الذيل لأنها ستغادر مكانها في نفس الخطوة إذا لم يأكل الثعبان!).
    4. إذا وقع تصادم، يضبط `self.game_over = True` ويتوقف.
    5. يدرج الرأس الجديد في المقدمة `self.snake.insert(0, next_head)`.
    6. يستدعي `_handle_food_at(next_head)`؛ إذا لم يأكل الثعبان يحذف الذيل `self.snake.pop()`.
    7. يستدعي `_tick_bonus_food()` لتقليل عداد الطعام الإضافي خطوة واحدة وحذفه عند وصوله للصفر.
  - `_spawn_free_cell()`: يجمع كل الخلايا المشغولة (الثعبان + الطعام + الطعام الإضافي) ويختار خلية عشوائية من الخلايا الفارغة.

---

### ج. `renderer.py` — طبقة الرسم وتحويل الحالة إلى أشكال
- **`RenderConfig`**:
  - تحسب `arena_width`, `arena_height`, `window_width`, `window_height`.
  - دالة `cell_center((col, row))` تحول إحداثي الشبكة إلى مركز البكسل الفعلي:
    - `cx = margin_x + col * cell_size + cell_size / 2.0`
    - `cy = hud_height + row * cell_size + cell_size / 2.0`
- **بناة الأشكال (Shape Builders)**:
  - `_build_grid_lines(cfg)` ← تبني الشبكة وخط الـ HUD باستخدام `DDALine`.
  - `_build_rectangle_border(...)` ← تبني أي إطار مستطيل بسُمك `thickness` باستخدام `BresenhamLine`.
  - `_build_food_shapes(game, cfg, elapsed_sec)` ← تبني الطعام العادي (`MidpointCircle`) والطعام الإضافي (`ConvexPolygon` محول بمصفوفات `3×3` + `MidpointCircle` في المنتصف).
  - `_build_snake_body_shapes(game, cfg)` ← تبني قطع الجسم (`ConvexPolygon` محول بمصفوفات `3×3`).
  - `_build_snake_head_shapes(game, cfg)` ← تبني الرأس (`MidpointCircle`) والعيون (`MidpointEllipse` بمراكز مدورة بـ `3×3`).
- **`SnakeRenderer`**:
  - `_get_background()`: ترسم الخلفية الثابتة (الشبكة + الإطار) **مرة واحدة فقط** وتخزنها في `self._bg_cache` لعدم إعادة رسم آلاف البكسلات في كل إطار.
  - `_draw_hud()`: تعرض `SCORE: X` على اليسار، و`BONUS: T` (أثناء وجود الطعام الإضافي) أو `P: PAUSE` على اليمين.
  - `_draw_overlay()`: ترسم صندوق `PAUSED` أو `GAME OVER` في منتصف الساحة باستخدام `ConvexPolygon` للخلفية و`BresenhamLine` للإطار.
  - `render(surface, game, elapsed_sec)`: تجمع كل الأشكال في قائمة `frame_shapes` وتمررها إلى `render_shapes(surface, frame_shapes)`.

---

### د. `graphics/pixel.py` و `graphics/shapes.py` — البكسل وبروتوكول الأشكال
- `plot_pixel(surface, x, y, color)`: تتحقق من أن `(x, y)` داخل حدود السطح `0 <= x < w` و`0 <= y < h` ثم تستدعي `surface.set_at((x, y), color)`. هذه الدالة هي نقطة الرسم الوحيدة لكل الخوارزميات.
- `draw_horizontal_span(surface, x_start, x_end, y, color)`: ترسم صفاً أفقياً متصلاً من البكسلات عند الصف `y`؛ تُستخدم لملء الدائرة والإهليلجة والمضلع المحدب بكفاءة.
- `Drawable` و`render_shapes` في `graphics/shapes.py`: تغلف الخوارزميات في كلاسات بيانات (`DDALine`, `BresenhamLine`, `MidpointCircle`, `MidpointEllipse`, `ConvexPolygon`)، مما يسمح بوضعها في قائمة واحدة ورسمها بنفس الدالة.

---

## 4. الشرح المفصّل لكل خوارزمية ودورها في اللعبة

---

### أولاً: خوارزمية DDA لرسم الخطوط (`graphics/lines.py`)

#### 1. الهدف والمنطق الرياضي
خوارزمية **Digital Differential Analyzer (DDA)** ترسم خطاً مستقيماً بين `(x0, y0)` و`(x1, y1)` بتقسيم المسافة إلى خطوات متساوية على طول المحور الأطول:
- `dx = x1 - x0`
- `dy = y1 - y0`
- `steps = max(|dx|, |dy|)`
- `x_inc = dx / steps` ، `y_inc = dy / steps`

في كل خطوة نزيد `x += x_inc` و`y += y_inc` ثم نقرّب الناتج لأقرب بكسل صحيح `round(x), round(y)`.

#### 2. مخطط التدفق
```mermaid
flowchart TD
    A["المدخلات: (x0, y0), (x1, y1)"] --> B["dx = x1 - x0, dy = y1 - y0"]
    B --> C["steps = max(|dx|, |dy|)"]
    C --> D{"هل steps == 0؟"}
    D -- نعم --> E["plot_pixel(x0, y0) وانتهِ"]
    D -- لا --> F["x_inc = dx / steps, y_inc = dy / steps"]
    F --> G["حلقة steps + 1 مرة: ارسم (round(x), round(y)) ثم أضف x_inc, y_inc"]
```

#### 3. ماذا تفعل في اللعبة؟
في `renderer.py` داخل `_build_grid_lines(cfg)`:
1. ترسم **23 خطاً عمودياً** و**19 خطاً أفقياً** بلون `LCD_GRID` لتقسيم ساحة اللعب إلى خلايا `24 × 20` واضحة.
2. ترسم **الخط الفاصل الأفقي** بلون `LCD_DARK` عند `y = cfg.hud_height - 8` (أي `y = 40`) لفصل شريط النقاط العلوي عن ساحة اللعب.

---

### ثانياً: خوارزمية Bresenham لرسم الخطوط (`graphics/lines.py`)

#### 1. الهدف والمنطق الرياضي
ترسم خطاً مستقيماً بين نقطتين باستخدام **الأعداد الصحيحة فقط** (بدون أي قسمة أو `float` داخل الحلقة)، عبر تتبع متغير خطأ `err`:
- `dx = |x1 - x0|` ، `dy = |y1 - y0|`
- `sx = +1` إذا `x0 < x1` وإلا `-1`
- `sy = +1` إذا `y0 < y1` وإلا `-1`
- `err = dx - dy`
- في كل خطوة:
  - نرسم `(x0, y0)`.
  - نحسب `e2 = 2 * err`.
  - إذا `e2 > -dy`: نطرح `dy` من `err` ونحرك `x0 += sx`.
  - إذا `e2 < dx`: نضيف `dx` إلى `err` ونحرك `y0 += sy`.

#### 2. ماذا تفعل في اللعبة؟
في `renderer.py` داخل `_build_rectangle_border(x0, y0, x1, y1, color, thickness=2)`:
1. ترسم **إطار ساحة اللعب الخارجي** بسُمك `2px` (عبر رسم مستطيلين متتاليين `t = 0, 1`: أعلى، يمين، أسفل، يسار = 8 خطوط `BresenhamLine`).
2. ترسم **إطار نافذة الحوار** عند التوقف (`PAUSED`) أو الخسارة (`GAME OVER`) في `_draw_overlay()` بسُمك `2px`.

---

### ثالثاً: خوارزمية Midpoint Circle لرسم وملء الدوائر (`graphics/circle.py`)

#### 1. الهدف والمنطق الرياضي
تستغل الخوارزمية **التماثل الثماني للدائرة (8-Way Symmetry)**: نحسب النقاط في ثُمن واحد فقط (`0 <= x <= y`) بدءاً من `(0, r)`، ثم ننعكس على الـ 8 مواضع `(±x, ±y)` و`(±y, ±x)`.
- معامل القرار الابتدائي: `p = 1 - r`.
- في كل خطوة ما دام `x < y`:
  - `x += 1`
  - إذا `p < 0`: `p += 2*x + 1` (نبقى على نفس `y`).
  - وإلا (`p >= 0`): `y -= 1` و`p += 2*(x - y) + 1`.
- **وضع الملء (`fill=True`)**: بدلاً من رسم 8 نقاط منفردة، نرسم 4 خطوط أفقية متماثلة عبر `draw_horizontal_span` عند `yc ± y` (من `xc - x` إلى `xc + x`) وعند `yc ± x` (من `xc - y` إلى `xc + y`).

#### 2. ماذا تفعل في اللعبة؟
1. **رأس الثعبان** (`_build_snake_head_shapes`): دائرة مملوءة بنصف قطر `int(24 * 0.46) = 11` بكسل بلون `LCD_DARK`.
2. **الطعام العادي** (`_build_food_shapes`):
   - دائرة مملوءة بنصف قطر `24 // 3 = 8` بكسل بلون `LCD_DARK`.
   - دائرة صغيرة مملوءة بنصف قطر `2` بكسل عند `(fx - 2, fy - 2)` بلون `LCD_BG` لإعطاء شكل **لمعة/انعاكس ضوئي** كلاسيكي.
3. **مركز الطعام الإضافي**: دائرة صغيرة بنصف قطر `3` بكسل بلون `LCD_BG` داخل المعين الإضافي.

---

### رابعاً: خوارزمية Midpoint Ellipse لرسم وملء القطع الناقص (`graphics/ellipse.py`)

#### 1. الهدف والمنطق الرياضي
تمتلك الإهليلجة **تماثلاً رباعياً فقط** `(±x, ±y)` لأن `rx ≠ ry`. وتنقسم إلى منطقتين حسب ميل المماس:
- **المنطقة 1 (`_ellipse_region_1`)**: عندما `2 * ry² * x < 2 * rx² * y` (الميل أقل من 1)، نتحرك خطوة ثابتة على `x += 1` ونقرر إنقاص `y` باستخدام:
  `p1 = ry² - rx² * ry + 0.25 * rx²`.
- **المنطقة 2 (`_ellipse_region_2`)**: تبدأ من آخر `(x, y)` في المنطقة 1 وتستمر حتى `y == 0`، نتحرك خطوة ثابتة على `y -= 1` ونقرر زيادة `x` باستخدام:
  `p2 = ry² * (x + 0.5)² + rx² * (y - 1)² - rx² * ry²`.
- عند `fill=True` نملأ صفين أفقيين متماثلين عند `yc + y` و`yc - y` بين `xc - x` و`xc + x`.

#### 2. ماذا تفعل في اللعبة؟
في `_build_snake_head_shapes` داخل `renderer.py`:
- ترسم **عيني الثعبان** بلون الخلفية `LCD_BG` فوق الرأس الداكن:
  - إذا كان الثعبان يتحرك أفقياً (`LEFT` أو `RIGHT`): عينان طوليتان `rx = 2, ry = 3`.
  - إذا كان يتحرك عمودياً (`UP` أو `DOWN`): عينان عرضيتان `rx = 3, ry = 2`.

---

### خامساً: خوارزمية Convex Polygon Scan-Line Fill (`graphics/polygon.py`)

#### 1. الهدف والمنطق الرياضي
تملأ أي مضلع محدب عبر مسحه صفاً أفقياً تلو الآخر من `y_min = ceil(min(y))` إلى `y_max = floor(max(y))`:
1. لكل صف `y`، نمر على جميع أضلاع المضلع `((x1, y1), (x2, y2))`.
2. نتحقق بشرط الفترة نصف المفتوحة: `(y1 <= y < y2) or (y2 <= y < y1)` (لمنع القسمة على صفر مع الضلع الأفقي، ومنع تكرار الرأس المشترك).
3. نحسب نقطة التقاطع الأفقية:
   `x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)`.
4. نرتب نقاط التقاطع ونملأ المسافة بين أول تقاطع وآخر تقاطع (`ceil(xs[0])` إلى `floor(xs[-1])`) عبر `draw_horizontal_span`.

#### 2. ماذا تفعل في اللعبة؟
1. **قطع جسم الثعبان** (`_build_snake_body_shapes`): كل قطعة جسم هي مربع محدب بـ 4 رؤوس مملوء بالمسح الأفقي، ويتناوب لونه بين `LCD_DARK` (للقطع الفردية) و`LCD_MID` (للقطع الزوجية) لإعطاء مظهر الحراشف الكلاسيكي.
2. **الطعام الإضافي** (`_build_food_shapes`): معين محدب بـ 4 رؤوس مملوء بلون `LCD_DARK`.
3. **خلفية نافذة التوقف / نهاية اللعبة** (`_draw_overlay`): مستطيل بـ 4 رؤوس مملوء بلون `LCD_BG` ليغطي الشبكة خلف النص.

---

### سادساً: التحويلات الهندسية المتجانسة `2D Homogeneous Transformations 3×3` (`graphics/transforms.py`)

#### 1. الهدف والمنطق الرياضي
نستخدم مصفوفات `3 × 3` لتمثيل التحويلات الهندسية ثنائية الأبعاد ودمجها معاً بضرب المصفوفات (`mat_multiply`) قبل تطبيقها على النقاط (`transform_points`):
- **النقل (`mat_translate(tx, ty)`)**: يحرك النقاط بمقدار `(tx, ty)`.
- **التحجيم (`mat_scale(sx, sy)`)**: يكبّر أو يصغّر الشكل حول نقطة الأصل `(0, 0)`.
- **التدوير (`mat_rotate(angle_rad)`)**: يدور النقاط بزاوية `angle_rad` حول نقطة الأصل `(0, 0)`.

#### 2. التطبيقات الثلاثة المباشرة داخل اللعبة (`renderer.py`):
1. **تدوير ونقل عيني الثعبان** (`_build_snake_head_shapes`):
   - مراكز العيون المحلية عند الاتجاه يميناً هي `[(3.0, -4.0), (3.0, 4.0)]`.
   - نضرب `mat_translate(hx, hy) * mat_rotate(angle)` حيث `angle` من `DIRECTION_ANGLES` (`0`, `π/2`, `π`, `-π/2`).
   - النتيجة: تتحرك العينان تلقائياً لتواجها الاتجاه الذي يسير فيه الثعبان!
2. **تحجيم ونقل قطع جسم الثعبان** (`_build_snake_body_shapes`):
   - نبدأ بمربع وحدة `UNIT_SQUARE` من `-1` إلى `+1`.
   - نحسب معامل التدرج نحو الذيل: `taper = 1.0 - 0.25 * (idx / total)` (يتناقص الحجم تدريجياً حتى 75% عند الذيل).
   - نضرب `mat_translate(cx, cy) * mat_scale(half, half)` ثم نحول الرؤوس الأربعة ونملأها بـ `ConvexPolygon`.
3. **تدوير وتحجيم ونقل الطعام الإضافي** (`_build_food_shapes`):
   - نبدأ بمعين وحدة `UNIT_DIAMOND`.
   - نحسب حجماً نابضاً بموجة جيبية: `pulse = (cell_size * 0.36) * (1.0 + 0.18 * sin(elapsed_sec * 8.0))`.
   - نحسب زاوية دوران مستمرة: `angle = elapsed_sec * 2.5`.
   - ندمج المصفوفات الثلاث: `M = mat_translate(bx, by) * (mat_rotate(angle) * mat_scale(pulse, pulse))`.
   - النتيجة: معين يدور وينبض بسلاسة في مركز خليته.

---

## 5. مخطط دورة الإطار الواحد الكاملة

```mermaid
sequenceDiagram
    participant User as اللاعب
    participant Main as main.py
    participant Game as game.py (SnakeGame)
    participant Rend as renderer.py (SnakeRenderer)
    participant Gfx as graphics/ (Algorithms)

    User->>Main: ضغط سهم / WASD / P / Space
    Main->>Game: set_direction() / toggle_pause() / reset()
    Note over Main: عند اكتمال interval_ms (140ms -> 65ms)
    Main->>Game: step()
    Game->>Game: فحص الجدران والنفس + أكل الطعام + عداد المكافأة
    Main->>Rend: render(screen, game, elapsed_sec)
    Rend->>Gfx: رسم/لصق الخلفية (DDA + Bresenham)
    Rend->>Gfx: تحويل النقاط 3x3 (transform_points)
    Rend->>Gfx: render_shapes(Circle, Ellipse, ConvexPolygon)
    Rend-->>Main: عرض الإطار عبر pygame.display.flip()
```

---

## 6. شرح الاختبارات (`test_snake.py`) وطريقة التشغيل

يحتوي ملف `test_snake.py` على **11 اختبار وحدة** تتحقق من صحة كل جزء بدون الحاجة لفتح نافذة مرئية (عبر `SDL_VIDEODRIVER="dummy"`):
1. `test_dda_line_draws_endpoints_and_midpoint`: يتحقق من رسم نقطتي البداية والنهاية ونقطة المنتصف بخوارزمية DDA.
2. `test_bresenham_line_draws_all_octants`: يتحقق من دقة خط Bresenham المائل.
3. `test_midpoint_circle_perimeter_and_fill`: يتحقق من رسم المحيط فقط عند `fill=False` وملء المركز عند `fill=True`.
4. `test_midpoint_ellipse`: يتحقق من النقاط الحدية الأربعة للإهليلجة.
5. `test_convex_polygon_scanline_fill`: يتحقق من ملء معين محدب وعدم تلوين نقاط خارجه.
6. `test_homogeneous_transformations`: يتحقق من دقة ضرب `T * R * S` على نقطة `(1, 0)`.
7. `test_open_closed_drawable_shapes`: يثبت مبدأ OCP بإضافة شكل جديد `CustomCrossShape` ورسمه عبر `render_shapes` بدون تعديل `graphics/`.
8. `test_movement_and_no_reverse`: يتحقق من الحركة ومنع الانعكاس `180°`.
9. `test_eat_food_grows_and_scores`: يتحقق من زيادة الطول والنقاط عند أكل الطعام.
10. `test_wall_collision_ends_game`: يتحقق من انتهاء اللعبة عند الاصطدام بالجدار.
11. `test_renderer_offscreen`: يتحقق من رسم إطار كامل شامل الطعام الإضافي ونافذة `Game Over` على سطح افتراضي.

### أوامر التشغيل والاختبار
```powershell
# تشغيل اللعبة
python main.py

# تشغيل جميع الاختبارات
$env:SDL_VIDEODRIVER="dummy"; python -m unittest test_snake.py -v
```
