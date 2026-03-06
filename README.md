# البوت الطبي الذكي - Medical RAG Assistant

مساعد طبي عربي مبني بتقنية **RAG** لقراءة المعرفة الطبية من ملفات `PDF` و`JSON` ثم توليد إجابات عربية دقيقة مع مصادر.

## لماذا هذا المشروع مميز

- تصميم عملي موجّه للإنتاج: فصل واضح بين الواجهة، سلسلة الاستدلال، الاسترجاع، السلامة، والفهرسة.
- استرجاع هجين قوي: `FAISS` + `BM25` + `Flashrank` (مع fallback تلقائي عند الفشل).
- واجهة دردشة عربية (RTL) مع تجربة استخدام مباشرة من `Streamlit`.
- اعتبارات سلامة واضحة: كشف عبارات الطوارئ + تنبيه طبي ثابت.
- قابلية توسع: إضافة بيانات جديدة من الواجهة وإعادة بناء الفهرس بدون تعديل الكود.

## المعمارية

```text
User -> Streamlit UI (app.py)
     -> Safety Layer (src/safety.py)
     -> History-aware RAG Chain (src/chains.py)
     -> Hybrid Retriever (src/retrievers.py)
         -> FAISS vector index
         -> BM25 lexical index
         -> Optional Flashrank reranker
     -> Arabic answer + citations + disclaimer
```

## الميزات الأساسية

- دردشة عربية بواجهة يمين-إلى-يسار.
- الإجابة من السياق المسترجع فقط.
- إعادة صياغة السؤال حسب سياق المحادثة (History-aware).
- دعم رفع الملفات الطبية من الشريط الجانبي.
- إعادة بناء قاعدة المعرفة بضغطة زر.
- عرض المصادر المستعملة في كل إجابة.

## هيكل المشروع

```text
app.py
src/
  app_state.py
  chains.py
  config.py
  index_store.py
  ingestion.py
  retrievers.py
  safety.py
  utils.py
scripts/
  build_index.py
  cli_query.py
  eval_rag.py
  test_groq.py
data/
vectorstore/db_faiss/
```

## المتطلبات

- Python 3.9+
- مفتاح Groq API في متغير `GROQ_API_KEY`
- اتصال إنترنت لطلبات Groq وتحميل نماذج الـ embeddings في أول تشغيل

## التشغيل السريع

1. إنشاء بيئة افتراضية وتفعيلها:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. تثبيت الاعتمادات:

```powershell
pip install -r requirements.txt
```

3. تجهيز ملف البيئة:

```powershell
Copy-Item .env.example .env
```

ثم ضع المفتاح داخل `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
```

4. بناء الفهرس:

```powershell
python scripts/build_index.py
```

5. تشغيل التطبيق:

```powershell
streamlit run app.py
```

## تنسيق البيانات المدعوم

- `PDF`: يتم تحميل الصفحات تلقائيًا.
- `JSON`: يدعم عناصر دوائية مثل:
  - `tradeName`
  - `composition`
  - `manufacturer`
  - `form`
  - `strength`
  - `medicalInfo` (indications, dosage, warnings, ...)

## سكربتات مفيدة

- اختبار الاتصال بـ Groq:

```powershell
python scripts/test_groq.py
```

- الاستعلام من الطرفية:

```powershell
python scripts/cli_query.py
```

- تقييم جودة RAG:

```powershell
python scripts/eval_rag.py
```

## الإعدادات القابلة للتخصيص

كل الثوابت المهمة داخل `src/config.py`:

- مسارات البيانات والفهرس.
- نموذج embeddings.
- إعدادات التقسيم (`chunk_size`, `chunk_overlap`).
- إعدادات المسترجع (`BM25_K`, `FAISS_K`, الأوزان).
- نماذج Groq وإعدادات التوليد.

## السلامة الطبية

- المشروع مساعد معلوماتي وليس بديلًا عن الطبيب.
- عند رصد عبارات طوارئ، يعطي تنبيهًا فوريًا ويوجه للمساعدة العاجلة.
- جميع الإجابات تتضمن تنبيهًا طبيًا ثابتًا.

## استكشاف الأخطاء

- `FAISS index not found`: شغّل `python scripts/build_index.py`.
- أخطاء Groq: تحقق من قيمة `GROQ_API_KEY` داخل `.env`.
- بطء أول تشغيل: بسبب تنزيل نموذج embeddings.
- فشل إعادة الترتيب: التطبيق يعود تلقائيًا إلى المسترجع الأساسي.

## ملاحظات النشر على GitHub

- تم إعداد `.gitignore` لتجنب رفع:
  - البيئة الافتراضية وملفات الكاش.
  - الأسرار (`.env`).
  - الفهارس والبيانات المحلية الكبيرة (`vectorstore`, ملفات بيانات حساسة).
- استخدم `.env.example` كمرجع آمن لمتغيرات البيئة.
