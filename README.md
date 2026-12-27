<div dir="rtl">

# StockVision

پلتفرم هوشمند مدیریت و نظارت بر انبار. دوربین کارتن‌ها را هنگام عبور از یک خط مجازی می‌شمارد، ورود و خروج ثبت می‌شود و داشبورد موجودی و مغایرت را نشان می‌دهد.

**هدف نسخه اول:** ۱۰ کارتن وارد می‌شود، ۳ کارتن خارج می‌شود و داشبورد عدد ۷ را نشان می‌دهد.

## ساختار

| پوشه | کار | تکنولوژی |
|---|---|---|
| `backend/` | منطق انبار، موجودی و API | Django REST Framework، PostgreSQL، Redis |
| `ai-service/` | تشخیص، ردیابی و شمارش عبور از خط | YOLO، ByteTrack |
| `frontend/` | داشبورد فارسی | Next.js، TypeScript، Tailwind |
| `infra/` | تنظیمات Nginx | |

مسیر داده: دوربین یا ویدئو ← `ai-service` ← `POST /api/events/ingest/` ← `backend` ← `frontend`

## اجرا

پیش‌نیاز: Docker Desktop

</div>

```bash
cp .env.example .env        # then change the secrets
docker compose up -d --build
docker compose exec backend python manage.py createsuperuser
```

<div dir="rtl">

- داشبورد: http://localhost
- پنل ادمین: http://localhost/admin/
- مستندات API: http://localhost/api/docs/

برای شروع، در پنل ادمین یک انبار، یک کالا و یک دوربین بسازید. اگر از جلوی دوربین فقط یک نوع کالا رد می‌شود، `default product` را پر کنید تا موجودی خودکار به‌روز شود. اگر خالی بماند، رویداد در داشبورد منتظر می‌ماند تا اپراتور کالا را انتخاب کند.

## توسعه

### کار روی فرانت، بدون Docker

پیش‌نیاز: Python 3.12 یا جدیدتر و Node.js 22. به PostgreSQL و Redis نیازی نیست؛ جنگو از یک فایل SQLite استفاده می‌کند.

**۱. بک‌اند** (ترمینال اول، از پوشه اصلی پروژه):

</div>

```bash
copy .env.example .env          # Linux/macOS: cp .env.example .env
cd backend
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # sample data
python manage.py createsuperuser
python manage.py runserver      # http://localhost:8000
```

<div dir="rtl">

**۲. فرانت** (ترمینال دوم، از پوشه اصلی پروژه):

</div>

```bash
cd frontend
npm install
npm run dev                     # http://localhost:3000
```

<div dir="rtl">

فرانت خودش به `http://localhost:8000` وصل می‌شود. با کاربری که ساختید وارد http://localhost:3000 شوید. دفعه‌های بعد فقط فعال کردن `.venv`، `runserver` و `npm run dev` لازم است.

- مستندات API: http://localhost:8000/api/docs/
- برای شروع دوباره با داده تمیز، `runserver` را ببندید، فایل `backend/db.sqlite3` را پاک کنید و از `migrate` ادامه دهید.
- اگر آدرس بک‌اند فرق دارد، در `frontend/.env.local` بنویسید: `BACKEND_URL=http://...`

### کار روی بک‌اند و AI

**بک‌اند** (با PostgreSQL و Redis، مثل نسخه نهایی):

</div>

```bash
docker compose up -d db redis   # and uncomment DATABASE_URL and REDIS_URL in .env
cd backend
python -m venv .venv
.venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
python manage.py runserver  # stop the backend container first: docker compose stop backend
```

<div dir="rtl">

**سرویس AI** با Python 3.12 و مستقیم روی سیستم دارای GPU اجرا می‌شود. برای GTX 1080 آخرین نسخه آماده PyTorch نسخه 2.14 با CUDA 12.6 است؛ نسخه‌های جدیدتر این کارت را پشتیبانی نمی‌کنند:

</div>

```bash
cd ai-service
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install torch==2.14.0 torchvision==0.29.0 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements-dev.txt
python -m stockvision_ai.main
```

<div dir="rtl">

منبع تصویر، مدل، کلاس‌ها و جای خط شمارش با متغیرهای `AI_` در `.env` تنظیم می‌شوند. جهت پیش‌فرض ورود برای خط عمودی از راست به چپ تصویر است و با `AI_REVERSE_DIRECTION=true` برعکس می‌شود.

مدل‌های آماده YOLO کلاس «کارتن» ندارند. تا وقتی مدل خودتان آموزش ندیده، می‌توانید کل مسیر را با یک ویدئوی دیگر امتحان کنید:

</div>

```bash
AI_WEIGHTS=yolo26n.pt
AI_CLASSES=["person"]
```

<div dir="rtl">

## قدم‌های بعدی

1. جمع‌آوری ویدئوی واقعی و دیتاست کارتن و پالت، آموزش مدل
2. سنجش دقت شمارش و FPS روی GTX 1080
3. اتصال دوربین RTSP و ذخیره تصویر هر رویداد
4. تبدیل مدل به RKNN و تست روی Orange Pi 5 Plus
5. ثبت سفارش و مقایسه آن با تعداد بارگیری‌شده

## لایسنس YOLO

کتابخانه Ultralytics با لایسنس AGPL-3.0 منتشر شده است. برای فروش محصول بدون انتشار کد، لایسنس Enterprise لازم است: https://www.ultralytics.com/license

</div>
