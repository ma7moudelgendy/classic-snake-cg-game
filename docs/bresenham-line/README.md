# خوارزمية Bresenham لرسم الخطوط (Bresenham's Line Algorithm)

## 🎯 الهدف من الخوارزمية (Goal)
رسم خط مستقيم متصل بين نقطتين `(x0, y0)` و`(x1, y1)` باستخدام **الأعداد الصحيحة فقط (Integer Arithmetic)** وبدون أي قسمة أو أرقام عشرية داخل الحلقة، مما يجعلها سريعة ودقيقة.

**استخدامها في اللعبة**:
- رسم **إطار ساحة اللعب** بسُمك `2px`.
- رسم **إطار نافذة التوقف أو نهاية اللعبة** (`PAUSED` / `GAME OVER`).

---

## 🧠 شرح الخوارزمية خطوة بخطوة

1. نقرّب نقطتي البداية والنهاية إلى أعداد صحيحة.
2. نحسب المسافات المطلقة: `dx = |x1 - x0|` و`dy = |y1 - y0|`.
3. نحدد اتجاه الحركة على كل محور (`sx` و`sy` بقيمة `+1` أو `-1`) لتغطية جميع الأثمان الثمانية (All 8 Octants).
4. نهيئ معامل الخطأ الابتدائي: `err = dx - dy`.
5. في كل تكرار:
   - نرسم البكسل الحالي `(x0, y0)`.
   - إذا وصلنا إلى `(x1, y1)` نتوقف.
   - نحسب `e2 = 2 * err`:
     - إذا كان `e2 > -dy`: نخصم `dy` من `err` ونتحرك على `x` بمقدار `sx`.
     - إذا كان `e2 < dx`: نضيف `dx` إلى `err` ونتحرك على `y` بمقدار `sy`.

---

## 🔀 مخطط التدفق (Flowchart)

```mermaid
flowchart TD
    A["بداية: (x0, y0), (x1, y1)"] --> B["احسب dx, dy واتجاهي الحركة sx, sy"]
    B --> C["err = dx - dy"]
    C --> D["ارسم البكسل (x0, y0)"]
    D --> E{"هل x0 == x1 و y0 == y1؟"}
    E -- نعم --> F["نهاية"]
    E -- لا --> G["e2 = 2 * err"]
    G --> H{"هل e2 > -dy؟"}
    H -- نعم --> I["err -= dy و x0 += sx"]
    H -- لا --> J{"هل e2 < dx؟"}
    I --> J
    J -- نعم --> K["err += dx و y0 += sy"]
    J -- لا --> D
    K --> D
```

---

## 💻 الجزء المرتبط من الكود (Connected Code)

### 1. تنفيذ الخوارزمية: `graphics/lines.py` (الأسطر 35–63)
```python
def draw_line_bresenham(
    surface: pygame.Surface,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: Color,
) -> None:
    """Draw a line from (x0, y0) to (x1, y1) using Bresenham's Line Algorithm."""
    x0, y0 = int(round(x0)), int(round(y0))
    x1, y1 = int(round(x1)), int(round(y1))

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        plot_pixel(surface, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
```

### 2. تغليفها كـ Shape: `graphics/shapes.py` (الأسطر 36–45)
كلاس `BresenhamLine` يطبق بروتوكول `Drawable` ويستدعي `draw_line_bresenham`.

### 3. استدعاؤها في اللعبة: `renderer.py`
- `_build_rectangle_border(...)` (الأسطر 93–105): يبني 4 خطوط `BresenhamLine` لكل طبقة سُمك.
- يُستخدم في `_get_background()` (السطر 228) لرسم إطار ساحة اللعب، وفي `_draw_overlay()` (السطر 264) لرسم إطار مربع الحوار.

---

## 📖 تعليمات للمذاكرة والمراجعة
- **الفرق الجوهري عن DDA**: Bresenham لا تستخدم القسمة أو الأرقام العشرية داخل الحلقة، لذلك هي المعيار الأسرع في العتاد والرسوميات منخفضة المستوى.
- **ملاحظة مهمة**: استخدام `err = dx - dy` و`e2 = 2 * err` صيغة موحدة ذكية تغنيك عن كتابة حالتين منفصلتين للميل `|m| <= 1` و`|m| > 1`.
