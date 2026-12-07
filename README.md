# 🐍 لعبة الثعبان الكلاسيكية بالرسوميات الحاسوبية (Classic Nokia Snake - Computer Graphics)

ملف شامل يشرح **اللعبة كاملة من البداية للنهاية**، كيف تعمل أجزاؤها معاً، وماذا تفعل **كل خوارزمية من خوارزميات الرسوميات الحاسوبية** داخلها.

> 📖 **للشرح التفصيلي الكامل في ملف واحد** (يشمل شرح كل ملف وكل دالة والمعادلات الرياضية ومخططات التدفق): راجع **[FULL_GUIDE.md](FULL_GUIDE.md)**.

---

## 1. فكرة اللعبة وقواعدها

اللعبة مستوحاة من لعبة **Nokia 3310 Snake** الكلاسيكية:
- يتحرك الثعبان داخل شبكة مكونة من **`24 × 20`** خلية (`DEFAULT_COLS = 24`, `DEFAULT_ROWS = 20`).
- يبدأ الثعبان بطول **3 خلايا** في منتصف الساحة متجهاً لليمين، وتُمنع الحركة المعاكسة بزاوية `180°` حتى لا يصطدم برقبته مباشرة.
- عند أكل **الطعام العادي** يزيد الطول بمقدار 1 وتزيد النقاط بمقدار `+1`.
- بعد أكل كل **5 أطعمة عادية** يظهر **طعام إضافي (Bonus Food)** لفترة محدودة (`35` خطوة)، وإذا أكله الثعبان يحصل على **`+3` نقاط**.
- تزداد سرعة اللعبة تدريجياً كلما أكلت طعاماً أكثر (تبدأ من `140ms` لكل خطوة وتتسارع بمقدار `3ms` حتى حد أقصى للسرعة `65ms`).
- تنتهي اللعبة (`Game Over`) عند **الاصطدام بالجدار** أو **الاصطدام بجسم الثعبان نفسه**.

---

## 2. ماذا تفعل كل خوارزمية داخل اللعبة؟

> **ملاحظة مهمة**: لا تستخدم اللعبة دوال الرسم الجاهزة في Pygame للأشكال (`pygame.draw.*`)، بل يتم رسم كل بكسل يدوياً عبر `surface.set_at` داخل `graphics/pixel.py`.

| الخوارزمية | أين توجد في الكود؟ | ماذا ترسم داخل اللعبة؟ |
|---|---|---|
| **DDA Line Algorithm** | `graphics/lines.py` ← `draw_line_dda` | **1.** خطوط **الشبكة الخلفية** (`24×20`) بلون باهت.<br>**2.** **الخط الفاصل** أسفل شريط النقاط العلوي (HUD). |
| **Bresenham's Line Algorithm** | `graphics/lines.py` ← `draw_line_bresenham` | **1.** **إطار ساحة اللعب** بسُمك `2px`.<br>**2.** **إطار نافذة التوقف / نهاية اللعبة** (`PAUSED` / `GAME OVER`). |
| **Midpoint Circle Algorithm** | `graphics/circle.py` ← `draw_circle_midpoint` | **1.** **رأس الثعبان** الدائري المملوء.<br>**2.** **الطعام العادي** مع نقطة إضاءة بيضاء صغيرة.<br>**3.** النقطة المركزية داخل **الطعام الإضافي**. |
| **Midpoint Ellipse Algorithm** | `graphics/ellipse.py` ← `draw_ellipse_midpoint` | **عينا الثعبان** البيضاويتان فوق الرأس الدائري (تتبدل أبعادهما بين أفقي وعمودي حسب اتجاه الحركة). |
| **Convex Polygon Scan-Line Fill** | `graphics/polygon.py` ← `fill_convex_polygon_scanline` | **1.** **قطع جسم الثعبان** (مربعات مملوءة متدرجة اللون والحجم).<br>**2.** **الطعام الإضافي** (شكل معين مملوء).<br>**3.** **خلفية نافذة التوقف / نهاية اللعبة**. |
| **2D Homogeneous Transformations (`3×3`)** | `graphics/transforms.py` ← `mat_translate`, `mat_scale`, `mat_rotate`, `mat_multiply`, `transform_points` | **1.** **تدوير ونقل العيون** (`T * R`) لتتجه دائماً نحو اتجاه حركة الثعبان.<br>**2.** **تحجيم ونقل قطع الجسم** (`T * S`) لتتقلص تدريجياً من الرأس نحو الذيل.<br>**3.** **تدوير وتحجيم ونقل الطعام الإضافي** (`T * R * S`) ليدور وينبض باستمرار. |

---

## 3. خريطة الشاشة: كيف تظهر الخوارزميات أمامك؟

```mermaid
flowchart LR
    subgraph Arena["ساحة اللعب (SnakeRenderer)"]
        BG["الخلفية الثابتة (Cached)"]
        HUD["شريط النقاط العلوي"]
        Snake["الثعبان"]
        Food["الطعام"]
        Overlay["نافذة PAUSED / GAME OVER"]
    end

    BG -->|"DDA Line"| Grid["خطوط الشبكة والخط الفاصل"]
    BG -->|"Bresenham Line"| Border["إطار الساحة (2px)"]
    Snake -->|"Midpoint Circle"| Head["الرأس الدائري"]
    Snake -->|"3x3 Rotate+Translate + Midpoint Ellipse"| Eyes["العينان حسب الاتجاه"]
    Snake -->|"3x3 Scale+Translate + Scan-Line Fill"| Body["قطع الجسم المتدرجة"]
    Food -->|"Midpoint Circle"| NormalFood["الطعام العادي + اللمعة"]
    Food -->|"3x3 Translate+Rotate+Scale + Scan-Line Fill"| BonusFood["المعين الإضافي الدوار النابض"]
    Overlay -->|"Scan-Line Fill + Bresenham Line"| Dialog["خلفية وإطار مربع الحوار"]
```

---

## 4. كيف يترابط الكود من التشغيل حتى الرسم؟

```text
classic-snake-cg-game/
├── main.py          # حلقة اللعبة الرئيسية، قراءة لوحة المفاتيح، وتوقيت الخطوات
├── game.py          # منطق اللعبة الصافي (الشبكة، الحركة، التصادم، النقاط)
├── renderer.py      # تحويل حالة SnakeGame إلى أشكال Drawable ورسمها
├── graphics/        # حزمة خوارزميات الرسوميات (كل خوارزمية في ملف مستقل)
│   ├── pixel.py     # plot_pixel و draw_horizontal_span
│   ├── lines.py     # DDA و Bresenham
│   ├── circle.py    # Midpoint Circle
│   ├── ellipse.py   # Midpoint Ellipse
│   ├── polygon.py   # Convex Polygon Scan-Line Fill
│   ├── transforms.py# مصفوفات 3×3 للتحويلات الهندسية
│   └── shapes.py    # بروتوكول Drawable والأشكال القابلة للتوسيع
├── test_snake.py    # 11 اختبار وحدة للخوارزميات والمنطق والرسم
└── docs/            # توثيق تفصيلي بالعربية لكل خوارزمية ومخطط تدفقها
```

### دورة الإطار الواحد (Frame Cycle):
1. **`main.py`** يقرأ ضغطات المفاتيح (`process_events` / `handle_keydown`) ويمرر الاتجاه الجديد إلى `SnakeGame`.
2. عند اكتمال مؤقت الخطوة (`compute_step_interval_ms`)، يستدعي `main.py` دالة `game.step()` في **`game.py`** لتحديث موقع الثعبان وفحص الأكل والتصادم.
3. بعدها يستدعي `main.py` دالة `renderer.render(screen, game, elapsed_sec)` في **`renderer.py`**.
4. يقوم **`SnakeRenderer`**:
   - بلصق الخلفية المخزنة مسبقاً (`_bg_cache` المرسومة بـ DDA وBresenham).
   - بكتابة النقاط وحالة المكافأة في الـ HUD.
   - ببناء قائمة الأشكال (`Drawable`) للطعام وجسم الثعبان ورأسه وعيونه، ثم رسمها دفعة واحدة عبر `render_shapes()`.

---

## 5. التشغيل والاختبار

```powershell
# تشغيل اللعبة
python main.py

# تشغيل جميع الاختبارات (11 اختباراً)
$env:SDL_VIDEODRIVER="dummy"; python -m unittest test_snake.py -v
```

**أزرار التحكم:**
- **الأسهم** أو **`W A S D`**: تغيير الاتجاه
- **`P`**: إيقاف مؤقت / استئناف
- **`Space`** أو **`Enter`**: إعادة البدء بعد `Game Over`
- **`Esc`**: إغلاق اللعبة

---

## 6. التوثيق التفصيلي للمذاكرة (Study Docs)

لشرح كل خوارزمية بالتفصيل الرياضي ومخطط التدفق وأرقام الأسطر في الكود، راجع مجلد [docs/](docs/README.md):
- [التوثيق الشامل لبنية المشروع](docs/codebase-architecture/README.md)
- [خوارزمية DDA](docs/dda-line/README.md)
- [خوارزمية Bresenham](docs/bresenham-line/README.md)
- [خوارزمية Midpoint Circle](docs/midpoint-circle/README.md)
- [خوارزمية Midpoint Ellipse](docs/midpoint-ellipse/README.md)
- [خوارزمية Convex Polygon Scan-Line Fill](docs/convex-polygon-scanline-fill/README.md)
- [التحويلات الهندسية 3×3](docs/2d-homogeneous-transformations/README.md)
