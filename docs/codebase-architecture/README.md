# التوثيق الشامل لبنية المشروع (Codebase Architecture)

يشرح هذا الملف بنية المشروع الكاملة، مسؤولية كل وحدة برمجية، تدفق البيانات بين الوحدات، وكيفية تطبيق مبادئ **SOLID** عملياً.

---

## 1. هيكل المجلدات والملفات

```text
classic-snake-cg-game/
├── graphics/                    # حزمة خوارزميات الرسوميات الحاسوبية
│   ├── __init__.py              # تصدير الواجهة العامة للحزمة
│   ├── pixel.py                 # رسم البكسل والخطوط الأفقية (اللبنة الأساسية)
│   ├── lines.py                 # خوارزميتا DDA و Bresenham
│   ├── circle.py                # خوارزمية Midpoint Circle
│   ├── ellipse.py               # خوارزمية Midpoint Ellipse
│   ├── polygon.py               # خوارزمية Convex Polygon Scan-Line Fill
│   ├── transforms.py            # مصفوفات التحويل الهندسي 3×3
│   └── shapes.py                # بروتوكول Drawable والأشكال القابلة للتوسيع
├── game.py                      # منطق اللعبة الصافي (بدون Pygame أو رسم)
├── renderer.py                  # طبقة الرسم التي تحول حالة اللعبة إلى أشكال Drawable
├── main.py                      # نقطة التشغيل وحلقة اللعبة الرئيسية
└── test_snake.py                # اختبارات الوحدة للخوارزميات والمنطق والرسم
```

---

## 2. مخطط ترابط الوحدات (Dependency & Data Flow)

```mermaid
flowchart TD
    Main["main.py (Game Loop & Input)"] --> Game["game.py (SnakeGame State)"]
    Main --> Renderer["renderer.py (SnakeRenderer)"]
    Renderer --> Game
    Renderer --> Graphics["graphics/__init__.py"]
    Graphics --> Shapes["graphics/shapes.py (Drawable)"]
    Graphics --> Transforms["graphics/transforms.py (3x3 Matrices)"]
    Shapes --> Lines["graphics/lines.py"]
    Shapes --> Circle["graphics/circle.py"]
    Shapes --> Ellipse["graphics/ellipse.py"]
    Shapes --> Polygon["graphics/polygon.py"]
    Lines --> Pixel["graphics/pixel.py"]
    Circle --> Pixel
    Ellipse --> Pixel
    Polygon --> Pixel
    Transforms --> Pixel
```

---

## 3. شرح تفصيلي لكل ملف

### أ. `game.py` — منطق اللعبة الصافي (Pure Domain Logic)
- **المسؤولية**: إدارة حالة الشبكة (`24×20`)، موقع الثعبان، الاتجاه، التصادم مع الجدران أو النفس، توليد الطعام والطعام الإضافي، وحساب النقاط.
- **الاستقلالية**: لا يستورد `pygame` ولا `graphics` ولا `renderer` إطلاقاً، مما يجعل اختباره سريعاً ومعزولاً.
- **أهم الدوال والخصائص في `SnakeGame`**:
  - `reset()`: تهيئة الثعبان بطول 3 خلايا في المنتصف وتوليد أول طعام.
  - `set_direction(new_dir)`: منع الانعكاس المباشر بزاوية 180 درجة (`dx + cur_dx == 0 and dy + cur_dy == 0`).
  - `step()`: التقدم خطوة واحدة (تحديث الرأس، فحص التصادم، أكل الطعام، تحديث عداد الطعام الإضافي).
  - `_spawn_free_cell()`: اختيار خلية عشوائية فارغة بعيداً عن جسم الثعبان والطعام.

### ب. `renderer.py` — طبقة العرض والرسوميات (Rendering Layer)
- **المسؤولية**: قراءة حالة `SnakeGame` وتحويلها إلى قائمة من الأشكال (`list[Drawable]`) تُرسم عبر `render_shapes()`.
- **تحسين الأداء (Background Caching)**: الخلفية الثابتة (الشبكة المرسومة بـ DDA + الإطار المرسوم بـ Bresenham) تُرسم مرة واحدة فقط وتُحفظ في `self._bg_cache` لتفادي إعادة رسم آلاف البكسلات في كل إطار.
- **مكونات `renderer.py`**:
  - `RenderConfig`: يحسب أبعاد النافذة ويحول إحداثيات الشبكة `(col, row)` إلى مركز البكسل `(cx, cy)` عبر `cell_center()`.
  - `_build_grid_lines()` و`_build_rectangle_border()`: بناء الشبكة والحدود.
  - `_build_food_shapes()`: بناء الطعام العادي (دائرة) والطعام الإضافي (معين متحرك بمصفوفات 3×3).
  - `_build_snake_body_shapes()`: بناء قطع الجسم بتدرج الحجم من الرأس للذيل.
  - `_build_snake_head_shapes()`: بناء الرأس الدائري والعيون البيضاوية المدورة حسب الاتجاه.
  - `SnakeRenderer.render()`: دمج الخلفية + شريط النقاط (HUD) + الأشكال + نافذة التوقف/نهاية اللعبة.

### ج. `main.py` — نقطة الدخول وحلقة اللعبة (Entry Point)
- **المسؤولية**: تشغيل Pygame بمعدل `60 FPS` مع خطوة حركة مستقلة تبدأ من `140 ms` وتتسارع بمقدار `3 ms` مع كل طعام حتى حد أدنى `65 ms` (`compute_step_interval_ms`).
- **الدوال**:
  - `handle_keydown(key, game)`: ترجمة ضغطات المفاتيح إلى أوامر اتجاه أو إيقاف أو إعادة تشغيل.
  - `process_events(game)`: قراءة طابور أحداث Pygame.
  - `main()`: حلقة الإدخال ← التحديث ← الرسم.

### د. `graphics/` — حزمة الخوارزميات والأشكال
- مبنية على مبدأ **المسؤولية الواحدة (SRP)** ومبدأ **الانفتاح والانغلاق (OCP)**:
  - `pixel.py` هو الأساس المشترك (`plot_pixel`, `draw_horizontal_span`).
  - كل خوارزمية في ملف مستقل بدون أي تداخل أو اعتماد دائري.
  - `shapes.py` يعرّف بروتوكول `Drawable` ودالة `render_shapes(surface, shapes)`.

---

## 4. كيف تضيف شكلاً أو خوارزمية جديدة بدون تعديل الكود القائم؟

بفضل بروتوكول `Drawable` في `graphics/shapes.py`، يكفي إنشاء كلاس جديد يطبّق دالة `draw(self, surface: pygame.Surface) -> None`:

```python
from graphics import Color, plot_pixel, render_shapes

class StarShape:
    def __init__(self, cx: int, cy: int, color: Color) -> None:
        self.cx = cx
        self.cy = cy
        self.color = color

    def draw(self, surface) -> None:
        plot_pixel(surface, self.cx, self.cy, self.color)
        # ... بقية منطق الرسم

# يُمرر مباشرة إلى render_shapes بدون أي تعديل في graphics/ أو renderer.py
```

---

## 5. الاختبارات (`test_snake.py`)
تغطي الاختبارات:
1. دقة كل خوارزمية رسم على سطح Pygame (`TestGraphicsPrimitives`).
2. دقة التحويلات الهندسية 3×3 (`test_homogeneous_transformations`).
3. قابلية التوسيع عبر `CustomCrossShape` (`test_open_closed_drawable_shapes`).
4. منطق الحركة ومنع الانعكاس وأكل الطعام والتصادم والرسم خارج الشاشة (`TestSnakeGameAndRenderer`).
