# خوارزمية ملء المضلعات المحدبة بخط المسح (Convex Polygon Scan-Line Fill)

## 🎯 الهدف من الخوارزمية (Goal)
تلوين المساحة الداخلية لأي مضلع محدب (Convex Polygon) معطى بقائمة رؤوس مرتبة `[(x0, y0), (x1, y1), ...]` عن طريق مسحه صفاً أفقياً تلو الآخر (Scan-Line by Scan-Line).

**استخدامها في اللعبة**:
- ملء **قطع جسم الثعبان** (مربعات متدرجة الحجم).
- ملء **الطعام الإضافي** (شكل معين دوّار ونابض).
- ملء **خلفية نافذة التوقف / نهاية اللعبة**.

---

## 🧠 شرح الخوارزمية خطوة بخطوة

1. إذا كان عدد الرؤوس أقل من 3، لا يمكن تكوين مضلع فنتوقف.
2. نحدد النطاق الرأسي للمضلع:
   - `y_min = ceil(min(y))`
   - `y_max = floor(max(y))`
3. لكل خط مسح أفقي `y` من `y_min` إلى `y_max`:
   - نختبر تقاطع الخط `y` مع كل ضلع `((x1, y1), (x2, y2))` من أضلاع المضلع.
   - نستخدم **شرط الفترة نصف المفتوحة (Half-open interval)**:
     `(y1 <= y < y2) or (y2 <= y < y1)`
     وذلك لسببين مهمين:
     1. تجنب القسمة على صفر مع الأضلاع الأفقية (`y1 == y2`).
     2. تجنب احتساب الرأس المشترك بين ضلعين مرتين.
   - نحسب نقطة التقاطع الأفقية:
     `x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)`
4. نرتب نقاط التقاطع تصاعدياً (`xs.sort()`).
5. بما أن المضلع **محدب**، يكون لخط المسح تقاطعان على الأكثر (يسار ويمين)، فنملأ البكسلات بين `ceil(xs[0])` و`floor(xs[-1])` عبر `draw_horizontal_span`.

---

## 🔀 مخطط التدفق (Flowchart)

```mermaid
flowchart TD
    A["بداية: vertices"] --> B{"هل len(vertices) < 3؟"}
    B -- نعم --> Z["توقف"]
    B -- لا --> C["احسب y_min و y_max"]
    C --> D["لكل y من y_min إلى y_max"]
    D --> E["احسب تقاطعات الأضلاع مع خط المسح y"]
    E --> F{"هل عدد التقاطعات >= 2؟"}
    F -- لا --> G["انتقل إلى y التالي"]
    F -- نعم --> H["رتب التقاطعات واملأ من ceil(xs[0]) إلى floor(xs[-1])"]
    H --> G
    G --> I{"هل انتهى النطاق y_max؟"}
    I -- لا --> D
    I -- نعم --> Z2["نهاية"]
```

---

## 💻 الجزء المرتبط من الكود (Connected Code)

### 1. تنفيذ الخوارزمية: `graphics/polygon.py` (الأسطر 13–44)
```python
def _scanline_intersections(vertices: Sequence[Point], y: int) -> list[float]:
    """Compute sorted x-intersections of scan-line y with polygon edges."""
    n = len(vertices)
    intersections: list[float] = []
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        # Half-open interval test avoids double-counting shared vertices.
        if (y1 <= y < y2) or (y2 <= y < y1):
            intersections.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    intersections.sort()
    return intersections
```

### 2. تغليفها كـ Shape: `graphics/shapes.py` (الأسطر 77–84)
كلاس `ConvexPolygon` يطبق بروتوكول `Drawable`.

### 3. استدعاؤها في اللعبة: `renderer.py`
- `_build_food_shapes(...)` (السطر 144): ملء المعين الدوار للطعام الإضافي.
- `_build_snake_body_shapes(...)` (السطر 160): ملء كل قطعة من جسم الثعبان.
- `_draw_overlay(...)` (السطر 263): ملء خلفية مربع حوار `PAUSED` / `GAME OVER`.

---

## 📖 تعليمات للمذاكرة والمراجعة
- **لماذا الشرط `(y1 <= y < y2) or (y2 <= y < y1)` مهم؟** إذا قارنا `<=` من الطرفين، فإن الرأس المشترك بين ضلعين سيُحسب مرتين، مما قد يفسد قاعدة التكافؤ (Parity Rule).
- **الفرق عن General Scan-Line Fill**: في المضلع المحدب نملأ بين أول تقاطع وآخر تقاطع فقط؛ أما في المضلع العام (المقعر) فنملأ بين كل زوج تقاطعات `(xs[0]..xs[1], xs[2]..xs[3], ...)`.
