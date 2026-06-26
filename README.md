# 📸 Comprehensive Histogram Equalization Tool / ابزار جامع متعادل‌سازی هیستوگرام تصاویر

[English](#english) | [فارسی](#فارسی)

---

## 🎯 Project Showcase / ویترین پروژه

<p align="center">
  <img src="sample.png" alt="Project Dashboard" width="850">
</p>

---

## English

Hey there! 👋 Welcome to my Image Processing project.

Have you ever looked at a photo that was too dark, too washed out, or lacked contrast? This tool is designed to fix exactly that. It takes any image (whether it's a modern color photo or a classic grayscale medical/scientific image) and automatically spreads out its pixel intensities to bring out hidden details using **Histogram Equalization**.

What makes this script special is that it doesn't just process the image—it acts as a **diagnostic dashboard**, giving you high-resolution graphs of exactly what happened to the pixels behind the scenes.

### ✨ Key Features

- **Smart Auto-Detection:** You don't need to tell the script if an image is color or black-and-white. It detects it on the fly and routes it through the correct mathematical pipeline.
- **Deep Visual Analytics:** For every image, it generates a full analysis suite containing:
  - The Original vs. Equalized image.
  - Before & After histograms (how pixel intensities are distributed).
  - Cumulative Distribution Function (CDF) curves.
  - The exact **Mapping Function** (the transformation curve showing how input brightness was mapped to output brightness).
- **Clean & Fast:** Equipped with a CLI interface (`argparse`), error tracking, and a smooth progress bar (`tqdm`) for batch processing.

### 📁 Project Structure

<pre>
├── input/               # Drop your raw images here (.jpg, .png, .tif)
├── output/              # Where the magic happens (Auto-generated)
│   ├── adjusted/        # Just the enhanced images
│   ├── histograms/      # Pixel distribution graphs
│   ├── cdf/             # Cumulative probability curves
│   ├── mapping/         # Transformation curves
│   └── results/         # Complete side-by-side diagnostic dashboards
├── main.py              # The brain of the project
├── requirements.txt     # Necessary libraries
├── sample.png           # <-- Project showcase image for GitHub
└── README.md            # Multi-language documentation
</pre>

### 🚀 How to Run It

1. **Install Dependencies:**
   <pre>pip install -r requirements.txt</pre>

2. **Process Your Images:**
   Drop your images into the <code>input</code> folder and run:
   <pre>python main.py --input input --output output</pre>

---

## فارسی

سلام! 👋 به پروژه پردازش تصویر من خوش آمدید.

تا حالا شده با عکسی مواجه بشید که خیلی تاریک باشه، بیش از حد روشن باشه یا کنتراست پایینی داشته باشه؟ این ابزار دقیقاً برای حل همین مشکل ساخته شده. برنامه تمام تصاویر ورودی (چه عکس‌های رنگی مدرن و چه تصاویر خاکستری و پزشکی قدیمی) رو می‌گیره و با توزیع یکنواخت شدت روشنایی پیکسل‌ها (**Histogram Equalization**)، جزئیات مخفی شده در دل تصویر رو بیرون می‌کشه.

ویژگی اصلی این پروژه اینه که فقط عکس رو تغییر نمیده؛ بلکه مثل یک **داشبورد تحلیلی و مهندسی** عمل می‌کنه و با نمودارهای باکیفیت بهتون نشون میده که پشت صحنه چه اتفاقی برای پیکسل‌ها افتاده.

### ✨ قابلیت‌های اصلی

- **تشخیص هوشمند نوع تصویر:** نیازی نیست به برنامه بگید عکستون رنگیه یا سیاه‌وسفید؛ خودش در لحظه فرمت رو تشخیص میده و مسیر ریاضی درست رو براش انتخاب می‌کنه.
- **آنالیز بصری عمیق:** برای هر تک عکس، یک تصویر داشبورد کامل خروجی میده که شامل موارد زیره:
  - مقایسه کنار هم تصویر اصلی و تصویر بهبودیافته.
  - هیستوگرام قبل و بعد (نحوه توزیع فراوانی پیکسل‌ها).
  - نمودارهای تابع توزیع تجمعی (CDF).
  - **تابع نگاشت (Mapping Function):** منحنی دقیقی که نشون میده چطور شدت روشنایی ورودی به خروجی تبدیل شده.
- **ساختار تمیز و کاربرپسند:** بهره‌گیری از واسط خط فرمان (<code>argparse</code>)، مدیریت خطاها و نوار پیشرفت (<code>tqdm</code>) برای پردازش سریع دسته جمعی تصاویر.

### 🚀 نحوه اجرا

۱. **نصب کتابخانه‌های مورد نیاز:**
   <pre>pip install -r requirements.txt</pre>

۲. **پردازش تصاویر:**
   عکس‌های خودتون رو داخل فولدر <code>input</code> بریزید و دستور زیر رو اجرا کنید:
   <pre>python main.py --input input --output output</pre>

---

### 🛠️ Tech Stack / تکنولوژی‌های مورد استفاده

- **Core:** Python
- **Image Processing:** OpenCV, NumPy
- **Data Visualization:** Matplotlib
- **UX:** Tqdm