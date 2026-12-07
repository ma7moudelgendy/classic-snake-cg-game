# توثيق مشروع لعبة الثعبان الكلاسيكية (Classic Nokia Snake - Computer Graphics)

مرحباً بك في الدليل الشامل لمشروع **لعبة الثعبان الكلاسيكية (Classic Nokia Snake)** المبنية بلغة Python ومكتبة Pygame، مع تطبيق عملي كامل لخوارزميات **الرسوميات الحاسوبية (Computer Graphics)** من الصفر باستخدام رسم البكسل المباشر (`surface.set_at`) بدون الاعتماد على دوال الرسم الجاهزة في Pygame.

---

## 🎯 الهدف من المشروع (Project Goal)

1. **تطبيق عملي لخوارزميات الرسوميات الحاسوبية**: رسم كل عناصر اللعبة (الشبكة، الحدود، رأس الثعبان، جسمه، عيونه، الطعام، والطعام الإضافي) باستخدام خوارزميات Rasterization و2D Transformations المكتوبة يدوياً.
2. **فصل المنطق عن الرسم (Separation of Concerns)**: فصل قواعد اللعبة (`game.py`) تماماً عن طبقة الرسم (`renderer.py` و`graphics/`).
3. **تصميم نظيف وقابل للتوسيع (SOLID Principles)**: إمكانية إضافة أي شكل أو خوارزمية جديدة عبر بروتوكول `Drawable` بدون تعديل الكود القائم.

---

## 📚 فهرس التوثيق (Documentation Index)

### 1. المعمارية وبنية الكود (Codebase Architecture)
- [التوثيق الشامل لبنية المشروع والملفات](codebase-architecture/README.md) — شرح تفصيلي لـ `main.py` و`game.py` و`renderer.py` و`graphics/` و`test_snake.py` وكيفية ترابطها.

### 2. خوارزميات الرسوميات الحاسوبية (Computer Graphics Algorithms)
| الخوارزمية | المجلد | مكان الاستخدام في اللعبة | الملفات المرتبطة |
|---|---|---|---|
| **DDA Line Algorithm** | [docs/dda-line](dda-line/README.md) | شبكة الخلفية وخط الفاصل العلوي للـ HUD | `graphics/lines.py`, `renderer.py` |
| **Bresenham's Line Algorithm** | [docs/bresenham-line](bresenham-line/README.md) | إطار ساحة اللعب (2px) وإطار نافذة Pause / Game Over | `graphics/lines.py`, `renderer.py` |
| **Midpoint Circle Algorithm** | [docs/midpoint-circle](midpoint-circle/README.md) | رأس الثعبان، الطعام العادي، ولمعة الطعام | `graphics/circle.py`, `renderer.py` |
| **Midpoint Ellipse Algorithm** | [docs/midpoint-ellipse](midpoint-ellipse/README.md) | عينا الثعبان البيضاويتان حسب اتجاه الحركة | `graphics/ellipse.py`, `renderer.py` |
| **Convex Polygon Scan-Line Fill** | [docs/convex-polygon-scanline-fill](convex-polygon-scanline-fill/README.md) | قطع جسم الثعبان المتدرجة، المعين الإضافي، وخلفية نافذة التوقف | `graphics/polygon.py`, `renderer.py` |
| **2D Homogeneous Transformations** | [docs/2d-homogeneous-transformations](2d-homogeneous-transformations/README.md) | تدوير العيون، تحجيم وتدريج الجسم، تدوير ونبض الطعام الإضافي | `graphics/transforms.py`, `renderer.py` |

---

## ▶️ طريقة التشغيل والاختبار

```powershell
# تشغيل اللعبة
python main.py

# تشغيل الاختبارات (11 اختباراً)
$env:SDL_VIDEODRIVER="dummy"; python -m unittest test_snake.py -v
```

**التحكم داخل اللعبة:**
- الأسهم أو `W A S D`: تحريك الثعبان
- `P`: إيقاف مؤقت / استئناف
- `Space` أو `Enter`: إعادة اللعب عند الخسارة (`Game Over`)
- `Esc`: الخروج من اللعبة
