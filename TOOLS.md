# TOOLS.md — دليل تسليح الوكلاء

كل أداة هنا **مجانية ومفتوحة المصدر**، وكل واحدة مكتوب جنبها: بتعمل إيه، أمر تركيبها، وإزاي الوكيل يستخدمها في شغله.
الملف ده مرجع الوكلاء، مش مرجع بشري بس: كل قسم فيه أمر جاهز للنسخ.

**التنصيب كله بأمر واحد:**

```bash
bash Tools/install-agent-toolkit.sh --verify
source ~/.agent-toolkit/env.sh
```

السكربت idempotent (يتشغل أكتر من مرة بأمان)، وبينصب كل حاجة جوه `~/.agent-toolkit` من غير ما يلمس بايثون أو نود في النظام.
`--verify` بيشغّل كل أداة على مدخل حقيقي ويطبع PASS/FAIL — مش بيقول "اتنصبت" وخلاص.

**خيارات:**

| الخيار | بيعمل إيه |
|---|---|
| `--verify` | تنصيب + فحص فعلي لكل أداة |
| `--with-heavy` | يضيف أدوات الميديا التقيلة (torch: Demucs، WhisperX، Real-ESRGAN، rembg) |
| `--no-vision` | يتخطى أدوات الوجوه والصور (أخف على الذاكرة) |
| `--offline` | من غير أي تحميل من الشبكة |
| `--prefix PATH` | مكان تنصيب تاني بدل `~/.agent-toolkit` |
| `--vendor-archives DIR` | يفك المستودعات من أرشيف zip محلي بدل ما ينزّلها من GitHub |

**التنصيب من غير إنترنت (من أرشيف محلي):**

```bash
bash Tools/install-agent-toolkit.sh --vendor-archives /path/to/zips --verify
```

---

## 1. مين بياخد إيه

| الشغل | الأدوات |
|---|---|
| **برمجة** | ast-grep · Context7 MCP · Chrome DevTools MCP · ripgrep · addyosmani skills (مراجعة، اختبار، أمان، أداء) |
| **تصميم** | Chrome DevTools MCP (Lighthouse + a11y) · Playwright MCP · مهارات `accessibility-engineering` و`frontend-ui-engineering` · مستودعات awesome-design-md وblender-skills |
| **فيديو** | ffmpeg · yt-dlp · auto-editor · MoviePy · مهارة ffmpeg-skill · (تقيل: Real-ESRGAN، RIFE) |
| **صوت** | faster-whisper · edge-tts · ffmpeg-normalize · (تقيل: WhisperX، DeepFilterNet، Demucs، sherpa-onnx) |
| **صور ووجوه** | InsightFace · OpenCV · Tesseract · (تقيل: rembg، GFPGAN) |
| **مستندات وبيانات** | MarkItDown · pandas · openpyxl · python-docx · pandoc |

---

## 2. الأدوات — بالتفصيل

### 2.1 برمجة

#### ast-grep — بحث وتعديل كود بالبنية
- **بتعمل إيه:** بيدوّر ويعدّل حسب شكل الكود (AST) مش نص. ده الفرق بين تعديل آمن على 50 ملف وتعديل بيكسر الكود.
- **التركيب:** بينزل مع السكربت (`npm i -g --prefix ~/.agent-toolkit/npm @ast-grep/cli`)
- **استخدام الوكيل:**
  ```bash
  ast-grep --pattern 'print($$$A)' --lang python src/          # بحث
  ast-grep scan --rule rule.yml --update-all src/              # تعديل جماعي
  ```
- **الترخيص:** MIT · **الفحص:** PASS (تعديل `print(1)` → `log(1)` اتأكد)

#### Context7 MCP — توثيق مكتبات محدّث
- **بتعمل إيه:** بيجيب توثيق وأمثلة الإصدار الحالي لأي مكتبة، فالوكيل ما يكتبش كود على واجهة قديمة.
- **التركيب:** `npx -y @upstash/context7-mcp` (بيتنصب مع السكربت)
- **استخدام الوكيل:** `resolve-library-id` الأول ← `query-docs` بالمعرّف اللي رجع.
- **الترخيص:** MIT · **الفحص:** PASS (استعلام Next.js رجّع معرّفات حقيقية)

#### Chrome DevTools MCP — تشخيص الويب
- **بتعمل إيه:** 37 أداة: console، طلبات الشبكة، snapshots، Lighthouse، performance trace.
- **التركيب:** `npx -y chrome-devtools-mcp@latest --headless --isolated`
- **استخدام الوكيل:** يفتح الصفحة ← `list_console_messages` للأخطاء ← `lighthouse_audit` للأداء والإتاحة.
- **الترخيص:** Apache-2.0 · **الفحص:** PASS (فتح صفحة حقيقية في Chrome)

#### Playwright MCP — أتمتة متصفح
- **بتعمل إيه:** 25 أداة تنقّل ونماذج، بالـ accessibility tree (أدق للوكيل من الصور).
- **التركيب:** `npx -y @playwright/mcp@latest --headless`
- **الترخيص:** Apache-2.0 · **الفحص:** PASS (25 أداة ظاهرة)

#### ripgrep / fd — بحث سريع في الملفات
- **بتعمل إيه:** بحث نصي وملفات أسرع بكتير من grep/find. متاحين في النظام أصلًا.
- **استخدام الوكيل:** `rg -n 'pattern' --type py` · `fd -e pdf`

### 2.2 صوت

#### faster-whisper — تفريغ صوت لنص
- **بتعمل إيه:** نفس دقة Whisper، أسرع 2–3 مرات وأخف على الرام. شغال على CPU.
- **التركيب:** `pip install faster-whisper` (مع السكربت)
- **استخدام الوكيل:**
  ```bash
  python -c "
  from faster_whisper import WhisperModel
  m=WhisperModel('small',device='cpu',compute_type='int8')
  segs,info=m.transcribe('call.mp3',beam_size=5)
  print(' '.join(s.text for s in segs))"
  ```
  موديل `tiny` للسرعة، `small` للعربي، `medium` لو الجهاز يتحمل.
- **الترخيص:** MIT · **الفحص:** PASS (11 ثانية صوت → نص صح 100% في 2.9 ثانية)

#### edge-tts — نص لكلام
- **بتعمل إيه:** أصوات طبيعية مجانًا بدون مفتاح، وفيه مصري: `ar-EG-SalmaNeural` و`ar-EG-ShakirNeural`.
- **استخدام الوكيل:** `edge-tts --voice ar-EG-ShakirNeural --text "..." --write-media out.mp3`
- **الترخيص:** LGPL-3.0 · **الفحص:** PASS (الأصوات المصرية ظاهرة)

#### ffmpeg-normalize — توحيد مستوى الصوت
- **بتعمل إيه:** يخلي كل المقاطع على نفس المستوى (EBU R128)، مفيش جزء عالي وجزء واطي.
- **استخدام الوكيل:** `ffmpeg-normalize in.mp3 -o out.mp3 -c:a libmp3lame`
- **الترخيص:** MIT

#### الأدوات التقيلة (`--with-heavy`)
WhisperX (توقيت كل كلمة) · DeepFilterNet (إزالة دوشة) · Demucs (فصل الموسيقى) · sherpa-onnx (تمييز المتكلمين) · Piper (كلام بدون إنترنت).
دي بتتنصب من `Workflows/00_setup.sh` وكل واحدة في venv لوحدها، لأن تعارض إصدارات torch بيمنعهم يجتمعوا.

### 2.3 فيديو

#### ffmpeg — المحرك الأساسي
- **بتعمل إيه:** قص، دمج، تحويل، ضغط، استخراج صوت، كابشن.
- **استخدام الوكيل:**
  ```bash
  ffmpeg -y -i in.mp4 -vf "scale=1080:-2" -c:v libx264 -crf 20 out.mp4
  ffmpeg -y -i in.mp4 -vn -ac 1 -ar 16000 audio.wav     # قبل التفريغ
  ```
- **الترخيص:** LGPL-2.1+

#### yt-dlp — تنزيل فيديو وصوت
- **بتعمل إيه:** ينزّل من يوتيوب وألف موقع، ويجيب البيانات الوصفية.
- **استخدام الوكيل:** `yt-dlp -f "bv*+ba/b" -o "%(title)s.%(ext)s" URL`
- **الترخيص:** Unlicense · **الفحص:** PASS

#### auto-editor — قص السكوت
- **بتعمل إيه:** يشيل الوقفات الميتة أوتوماتيك.
- **ملاحظة:** نسخة 29 محتاجة glibc حديث؛ المستودع بيثبت `24w03a` عن قصد.

### 2.4 صور ووجوه

#### InsightFace — التعرف على الوجوه
- **بتعمل إيه:** كشف + بصمة 512 لكل وجه، فتجمّع صور نفس الشخص من الأرشيف.
- **استخدام الوكيل:**
  ```python
  from insightface.app import FaceAnalysis
  app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
  app.prepare(ctx_id=-1, det_size=(640,640))
  faces = app.get(cv2.imread(path))   # لكل وجه: bbox + embedding
  ```
  التجميع: قارن البصمات بالمسافة الجيبية (cosine) — أقل من 0.4 غالبًا نفس الشخص، فوق 0.6 مختلف.
- **الترخيص:** الكود MIT · **الموديلات بحثية غير تجارية** · **الفحص:** PASS (وجه، ثقة 0.888، بصمة 512)

#### Tesseract + ara — OCR عربي
- **بتعمل إيه:** يقرأ نص من صور وفواتير ومستندات ممسوحة.
- **التركيب:** tesseract من النظام + `ara.traineddata` (السكربت بيحمّله)
- **استخدام الوكيل:** `TESSDATA_PREFIX=~/.agent-toolkit/tessdata tesseract img.png - -l ara`
- **الترخيص:** Apache-2.0 · **الفحص:** PASS (3 سطور عربية مطابقة حرف بحرف)

### 2.5 مستندات وبيانات

#### MarkItDown — أي مستند ← ماركداون
- **بتعمل إيه:** PDF / Word / Excel / PowerPoint / HTML ← ماركداون، وهو الشكل اللي الوكيل بيقرأه أحسن.
- **استخدام الوكيل:** `python -m markitdown file.docx`
- **مهم:** التنصيب لازم `markitdown[all]` وإلا بيفشل على docx و PDF.
- **الترخيص:** MIT · **الفحص:** PASS (docx عربي)

#### pandas · openpyxl · python-docx
- **بتعمل إيه:** تحليل بيانات، قراءة وكتابة Excel، وتوليد تقارير Word.
- **استخدام الوكيل:** `pd.read_excel("ledger.xlsx")` → تحليل → `df.to_excel(...)`

---

## 3. سيرفرات MCP

كلها بتتنصب مع السكربت، وإعدادها واحد لأي عميل بيدعم MCP:

```json
{
  "mcpServers": {
    "chrome-devtools": { "command": "npx", "args": ["-y", "chrome-devtools-mcp@latest", "--headless", "--isolated"] },
    "playwright":      { "command": "npx", "args": ["-y", "@playwright/mcp@latest", "--headless"] },
    "context7":        { "command": "npx", "args": ["-y", "@upstash/context7-mcp"] },
    "filesystem":      { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/projects"] }
  }
}
```

**قاعدة أمان:** سيرفر `filesystem` بيتحدد له مسار واحد. ما تديش مسار البيت كله، ولا مسار فيه أسرار.
**اختبار سيرفر قبل ما تعتمد عليه:**
```bash
python ~/.agent-toolkit/bin/mcp-probe.py npx -y @upstash/context7-mcp
```

---

## 4. المهارات (26 مهارة)

مستودع `addyosmani/agent-skills` (MIT، 124k نجمة) — كل مهارة `SKILL.md` فيه workflow كامل. بيتنزل في `~/.agent-toolkit/skills/agent-skills/skills/`.

| المهارة | امتى تستخدمها |
|---|---|
| `code-review-and-quality` | قبل أي merge أو نشر |
| `debugging-and-error-recovery` | لما حاجة تفشل ومش عارفين ليه |
| `test-driven-development` | أي منطق جديد (حسابات، أسعار، قيود) |
| `performance-optimization` | صفحات بطيئة |
| `accessibility-engineering` | واجهات وتصميم |
| `security-and-hardening` | قبل أي نشر فيه بيانات |
| `browser-testing-with-devtools` | اختبار الويب بـ Chrome DevTools |
| `frontend-ui-engineering` | بناء واجهات |
| `spec-driven-development` · `planning-and-task-breakdown` | تخطيط شغل كبير |
| `documentation-and-adrs` · `git-workflow-and-versioning` | توثيق وسجلات قرارات |

الباقي (26 إجمالًا) في المجلد — منها `api-and-interface-design`، `ci-cd-and-automation`، `observability-and-instrumentation`، `deprecation-and-migration`، `code-simplification`، `incremental-implementation`، `constraint-driven-development`، `doubt-driven-development`، `source-driven-development`، `shipping-and-launch`، `idea-refine`، `interview-me`، `context-engineering`، `using-agent-skills`.

**إزاي تعلّمها لوكيل:** وجّه الوكيل يقرأ `SKILL.md` بتاع المهارة قبل ما يبدأ النوع ده من الشغل، ويطبّق خطواته. مش لازم تتحفظ — بتتقرأ وقت الحاجة.

---

## 5. المستودعات التسعة

بتتنزل بـ `Tools/clone-all.sh` في `~/.agent-toolkit/vendor`:

| المشروع | القسم |
|---|---|
| VoltAgent/awesome-design-md | تصميم |
| kajisho5/ffmpeg-skill | فيديو |
| arjun988/blender-skills | تصميم 3D |
| mvanhorn/last30days-skill | أفكار وسكريبت |
| obra/superpowers | وكلاء |
| backnotprop/Plannotator | وكلاء |
| HKUDS/CLI-Anything | وكلاء |
| stablyai/Orca | وكلاء |
| pingdotgg/t3code | وكلاء |

**مستبعدين بالقصد:** `mksglu/context-mode` (ترخيص Elastic، مش مفتوح) و`Rudrabha/Wav2Lip` (بحثي/أكاديمي بس وممنوع تجاريًا).

---

## 6. قواعد لكل وكيل

1. **متحطش أسرار في الشات ولا في ملف مرفوع.** المفاتيح مكانها الخزنة، وللأوامر اللي محتاجة توكن استخدم ملف مؤقت 0600 وامسحه بعد الشغل.
2. **مجاني الأول.** متعملش اشتراك ولا شراء من غير موافقة صريحة.
3. **أدوات الموديلات محتاجة رام.** على جهاز 1GB: `tiny`/`small` بس، ومن غير الأدوات التقيلة. لو المهمة محتاجة موديل كبير، قول كده بدل ما تعلق الجهاز.
4. **الأداة مش بديل عن الفحص.** أي حاجة بتقول "شغالة" لازم تيجي بناتج فعلي (نص، صورة، رقم).
5. **الترخيص قبل التنزيل.** أي أداة ترخيصها مش MIT/Apache/BSD/GPL تتراجع الأول — زي موديلات InsightFace (بحثية) وWav2Lip (ممنوع تجاريًا).

---

## 7. النسخة على جوجل درايف

الفولدر: **Instinct ← أدوات الوكلاء**

فيه: سكربت التنصيب، سكربت الفحص، `TOOLS.md`، وأرشيف zip لكل مستودع من التسعة.

**الأرشيفات الكبيرة مقسومة أجزاء 20 ميجا** (`name.zip.part-00`, `part-01`…) لأن درايف بيرفض أي ملف أكبر من 25 ميجا في الرفع البرمجي. سكربت `restore-vendor-archives.sh` بيجمّعها.

**إزاي وكيل ينصّب من الدرايف بدل النت:**

```bash
# ١. نزّل فولدر «أدوات الوكلاء» من درايف لمجلد واحد
# ٢. جمّع الأجزاء وفكها:
bash Tools/restore-vendor-archives.sh ~/Downloads/ادوات-الوكلاء
# ٣. نزّل الأدوات نفسها من الأرشيف المحلي:
bash Tools/install-agent-toolkit.sh --vendor-archives ~/.agent-toolkit/vendor-archives --verify
```

الفرق الوحيد إن المستودعات بتتفك من الـ zip بدل `git clone`. باقي الأدوات (بايثون ونود) لسه محتاجة شبكة أول مرة.

**ملفات الفولدر:** `install-agent-toolkit.sh` · `verify-toolkit.sh` · `mcp-probe.py` · `restore-vendor-archives.sh` · `TOOLS.md` · أرشيف zip لكل مستودع (بعضها مقسوم أجزاء).

---

## 8. إضافة أداة جديدة للقائمة

1. اتأكد من الترخيص (GitHub API: `license.spdx_id`) ومن إن المشروع مش مهجور (آخر push).
2. نزّلها وجرّبها على مدخل حقيقي — مش "اتنصبت".
3. ضيفها في `Tools/install-agent-toolkit.sh` في مجموعة `pip_group` مناسبة.
4. ضيف فحص ليها في `Tools/verify-toolkit.sh`.
5. ضيفها في الجدول فوق بقسمها.

آخر تحديث للقايمة: 14 ديسمبر 2026.
