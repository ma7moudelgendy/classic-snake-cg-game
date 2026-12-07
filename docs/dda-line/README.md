# خوارزمية DDA لرسم الخطوط (Digital Differential Analyzer)

## 🎯 الهدف من الخوارزمية (Goal)
تحويل الخط المستقيم الرياضي بين نقطتين `(x0, y0)` و`(x1, y1)` إلى مجموعة متصلة من البكسلات على الشاشة باستخدام خطوات متساوية (`x_inc`, `y_inc`) تعتمد على المحور الأطول (`max(|dx|, |dy|)`).

**استخدامها في اللعبة**:
- رسم **خطوط الشبكة الخلفية (Background Grid)** لساحة اللعب (`24 × 20` خلية).
- رسم **الخط الفاصل** أسفل شريط النقاط (HUD Separator).

---

## 🧠 شرح الخوارزمية خطوة بخطوة

1. نحسب الفرق في الإحداثيات:
   - `dx = x1 - x0`
   - `dy = y1 - y0`
2. نحدد عدد الخطوات `steps = max(|dx|, |dy|)` حتى نضمن عدم وجود فراغات بين البكسلات على أي ميل.
3. إذا كانت `steps == 0` فهذا يعني أن النقطتين متطابقتان، فنرسم نقطة واحدة فقط وننتهي.
4. نحسب مقدار الزيادة في كل خطوة:
   - `x_inc = dx / steps`
   - `y_inc = dy / steps`
5. نبدأ من `(x0, y0)` ونكرر `steps + 1` مرة: نُقرّب `(x, y)` إلى أقرب عدد صحيح (`round`) ونرسم البكسل، ثم نضيف `x_inc` و`y_inc`.

---

## 🔀 مخطط التدفق (Flowchart)

```mermaid
flowchart TD
    A["بداية: (x0, y0), (x1, y1)"] --> B["احسب dx = x1 - x0 و dy = y1 - y0"]
    B --> C["steps = max(abs(dx), abs(dy))"]
    C --> D{"هل steps == 0؟"}
    D -- نعم --> E["ارسم نقطة (x0, y0) وانتهِ"]
    D -- لا --> F["x_inc = dx / steps, y_inc = dy / steps"]
    F --> G["x = x0, y = y0"]
    G --> H["ارسم البكسل (round(x), round(y))"]
    H --> I["x += x_inc, y += y_inc"]
    I --> J{"هل اكتملت steps + 1 خطوة؟"}
    J -- لا --> H
    J -- نعم --> K["نهاية"]
```

---

## 💻 الجزء المرتبط من الكود (Connected Code)

### 1. تنفيذ الخوارزمية: `graphics/lines.py` (الأسطر 10–32)
```python
def draw_line_dda(
    surface: pygame.Surface,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    color: Color,
) -> None:
    """Draw a line from (x0, y0) to (x1, y1) using the DDA Line Algorithm."""
    dx = x1 - x0
    dy = y1 - y0
    steps = int(max(abs(dx), abs(dy)))

    if steps == 0:
        plot_pixel(surface, int(round(x0)), int(round(y0)), color)
        return

    x_inc = dx / steps
    y_inc = dy / steps
    x, y = float(x0), float(y0)
    for _ in range(steps + 1):
        plot_pixel(surface, int(round(x)), int(round(y)), color)
        x += x_inc
        y += y_inc
```

### 2. تغليفها كـ Shape: `graphics/shapes.py` (الأسطر 24–33)
كلاس `DDALine` يطبق بروتوكول `Drawable` ويستدعي `draw_line_dda`.

### 3. استدعاؤها في اللعبة: `renderer.py` (الأسطر 108–122)
دالة `_build_grid_lines(cfg)` تنشئ خطوط الشبكة العمودية والأفقية وخط الفاصل باستخدام `DDALine`، ويتم تخزينها في `_bg_cache` داخل `SnakeRenderer._get_background()` (الأسطر 216–232).

---

## 📖 تعليمات للمذاكرة والمراجعة
- **المميزات**: سهلة الفهم والتنفيذ ولا تحتاج لحساب معادلة المستقيم `y = mx + b` في كل خطوة.
- **العيوب**: تعتمد على عمليات الفاصلة العائمة (`float`) والتقريب (`round`) في كل تكرار، لذا فهي أبطأ قليلاً من `Bresenham`.
- **سؤال شائع**: لماذا نختار `max(|dx|, |dy|)` وليس `|dx|` دائماً؟ لأن الخطوط ذات الميل الكبير (`|dy| > |dx|`) ستظهر متقطعة إذا تحركنا خطوة واحدة على محور `x` فقط.
