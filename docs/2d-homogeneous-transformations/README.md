# التحويلات الهندسية المتجانسة ثنائية الأبعاد (2D Homogeneous Transformations 3×3)

## 🎯 الهدف من الخوارزمية (Goal)
تطبيق عمليات **النقل (Translation)** و**التحجيم (Scaling)** و**التدوير (Rotation)** على نقاط ثنائية الأبعاد `(x, y)` بصيغة موحدة باستخدام **مصفوفات `3 × 3`**، مما يسمح بدمج عدة تحويلات في مصفوفة واحدة عبر ضرب المصفوفات (`mat_multiply`).

**استخدامها في اللعبة**:
1. **تدوير ونقل عيني الثعبان** (`mat_translate * mat_rotate`) لتتجه دائماً نحو اتجاه الحركة (`RIGHT`, `DOWN`, `LEFT`, `UP`).
2. **تحجيم ونقل قطع جسم الثعبان** (`mat_translate * mat_scale`) لتتقلص تدريجياً نحو الذيل.
3. **تدوير وتحجيم ونقل الطعام الإضافي** (`mat_translate * mat_rotate * mat_scale`) لإعطاء تأثير دوران ونبض مستمر حول مركز الخلية.

---

## 🧠 شرح المصفوفات والترتيب الرياضي

لتمثيل نقطة ثنائية الأبعاد `(x, y)` بالإحداثيات المتجانسة نكتبها كمتجه عمودي `[x, y, 1]ᵀ`:

- **النقل (Translation)** بمقدار `(tx, ty)`:
  ```text
  [ 1  0  tx ]
  [ 0  1  ty ]
  [ 0  0   1 ]
  ```
- **التحجيم (Scaling)** بمقدار `(sx, sy)`:
  ```text
  [ sx  0  0 ]
  [  0 sy  0 ]
  [  0  0  1 ]
  ```
- **التدوير (Rotation)** بزاوية `θ` بالراديان:
  ```text
  [ cosθ  -sinθ  0 ]
  [ sinθ   cosθ  0 ]
  [   0      0   1 ]
  ```

> **قاعدة مهمة جداً (ترتيب الضرب)**:
> عند تركيب التحويلات (`M = T * R * S`) وتطبيقها على نقطة في المركز المحلي `(0, 0)`، يتم التنفيذ من **اليمين إلى اليسار**:
> 1. أولاً: التحجيم `S` حول نقطة الأصل المحلية.
> 2. ثانياً: التدوير `R` حول نقطة الأصل المحلية.
> 3. ثالثاً: النقل `T` إلى الموقع النهائي `(cx, cy)` على الشاشة.

---

## 🔀 مخطط التدفق (Flowchart)

```mermaid
flowchart TD
    A["نقاط محلية حول (0, 0) مثل UNIT_DIAMOND"] --> B["أنشئ مصفوفة التحجيم S = mat_scale(sx, sy)"]
    B --> C["أنشئ مصفوفة التدوير R = mat_rotate(angle)"]
    C --> D["أنشئ مصفوفة النقل T = mat_translate(cx, cy)"]
    D --> E["ادمج المصفوفات: M = T * (R * S)"]
    E --> F["طبّق M على كل نقطة عبر transform_points()"]
    F --> G["مرر النقاط الناتجة إلى ConvexPolygon أو MidpointEllipse"]
```

---

## 💻 الجزء المرتبط من الكود (Connected Code)

### 1. تنفيذ المصفوفات: `graphics/transforms.py` (الأسطر 13–56)
- `mat_identity()`, `mat_translate(tx, ty)`, `mat_scale(sx, sy)`, `mat_rotate(angle_rad)`
- `mat_multiply(a, b)`: ضرب مصفوفتين `3×3`.
- `transform_points(points, matrix)`: ضرب كل نقطة بالمصفوفة مع القسمة على `w` إذا لزم الأمر.

### 2. تطبيقاتها في `renderer.py`
1. **الطعام الإضافي (`_build_food_shapes`, الأسطر 139–144)**:
```python
matrix = mat_multiply(
    mat_translate(bx, by),
    mat_multiply(mat_rotate(angle), mat_scale(pulse, pulse)),
)
verts = transform_points(UNIT_DIAMOND, matrix)
```
2. **جسم الثعبان (`_build_snake_body_shapes`, الأسطر 158–160)**:
```python
matrix = mat_multiply(mat_translate(cx, cy), mat_scale(half, half))
shapes.append(ConvexPolygon(transform_points(UNIT_SQUARE, matrix), color))
```
3. **عيون الثعبان (`_build_snake_head_shapes`, الأسطر 172–174)**:
```python
angle = DIRECTION_ANGLES[game.direction]
eye_matrix = mat_multiply(mat_translate(hx, hy), mat_rotate(angle))
eye_centers = transform_points([(3.0, -4.0), (3.0, 4.0)], eye_matrix)
```

---

## 📖 تعليمات للمذاكرة والمراجعة
- لماذا نستخدم مصفوفات `3×3` بدلاً من `2×2` لتمثيل نقاط `2D`؟ لأن النقل (Translation) عملية جمع وليس ضرباً، وباستخدام الإحداثي الثالث المتجانس `w = 1` تتحول عملية النقل إلى ضرب مصفوفات أيضاً.
- لاحظ أن محور `Y` في الشاشة يتجه **للأسفل**، لذا فإن زاوية موجبة في `mat_rotate` تدور الشكل **مع عقارب الساعة** بصرياً على الشاشة (مثل `DOWN: +π/2`).
