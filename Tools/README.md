# الأدوات — كل اللي نزلناه من GitHub

الإجمالي: **33** أداة، منها **29** شغالة أو شغالة بتحفظ. الحجم الكلي للمصادر: **4.1 GB**.

| # | الأداة | المستودع | الترخيص | الحجم | الحالة | بتعمل إيه |
|---|---|---|---|---|---|---|
| | **السكريبت والأفكار** | | | | | |
| 1 | Ollama | [ollama/ollama](https://github.com/ollama/ollama) | MIT | 99 MB | شغال | تشغيل موديل ذكاء اصطناعي على جهازك مجانًا، لتوليد الأفكار وكتابة السكريبت بدون API key |
| 2 | openai/whisper | [openai/whisper](https://github.com/openai/whisper) | MIT | 12 MB | شغال | تفريغ أي صوت أو فيديو لنص |
| 3 | last30days-skill | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | MIT | 59 MB | شغال | بحث اجتماعي للوكلاء: بيدور على اللي trending آخر ٣٠ يوم بأرقام حقيقية، عشان تجيب أفكار محتوى |
| | **الصوت** | | | | | |
| 4 | edge-tts | [rany2/edge-tts](https://github.com/rany2/edge-tts) | LGPL-3.0 | 3 MB | شغال | نص ← كلام بأصوات طبيعية، فيه صوت مصري (سلمى وشاكر)، بدون API key |
| 5 | WhisperX | [m-bain/whisperX](https://github.com/m-bain/whisperX) | BSD-2-Clause | 41 MB | شغال | تفريغ الكلام مع توقيت كل كلمة — ده اللي بيعمل الكابشن المتزامن |
| 6 | DeepFilterNet | [Rikorose/DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | Apache-2.0 / MIT | 175 MB | شغال | إزالة الدوشة وضوضاء الخلفية بالذكاء الاصطناعي |
| 7 | Demucs | [facebookresearch/demucs](https://github.com/facebookresearch/demucs) | MIT | 77 MB | شغال | فصل الصوت البشري عن الموسيقى والمؤثرات |
| 8 | ffmpeg-normalize | [slhck/ffmpeg-normalize](https://github.com/slhck/ffmpeg-normalize) | MIT | 4 MB | شغال | توحيد مستوى الصوت كله على -16 LUFS |
| 9 | sherpa-onnx | [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0 | 20 MB | شغال | تمييز المتحدثين — مين بيتكلم وإمتى، بدون أي token |
| 10 | Piper | [rhasspy/piper](https://github.com/rhasspy/piper) | MIT | 213 MB | شغال بتحفظ | تحويل نص لكلام على الجهاز بدون إنترنت (المشروع متوقف عن التطوير بس شغال) |
| 11 | pyannote | [pyannote/pyannote-audio](https://github.com/pyannote/pyannote-audio) | MIT | 271 MB | شغال بتحفظ | تمييز متحدثين — الكود MIT بس الموديلات محجوبة على Hugging Face ومحتاجة token |
| | **الصورة** | | | | | |
| 12 | rembg | [danielgatis/rembg](https://github.com/danielgatis/rembg) | MIT | 88 MB | شغال | إزالة خلفية أي صورة وإخراج PNG مفرغة |
| 13 | Real-ESRGAN | [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | BSD-3-Clause | 5 MB | شغال | تكبير الصور الضعيفة ٤ أضعاف بجودة حقيقية |
| 14 | GFPGAN | [TencentARC/GFPGAN](https://github.com/TencentARC/GFPGAN) | Apache-2.0 | 5 MB | شغال | ترميم وتحسين الوشوش في الصور القديمة أو المشوشة |
| 15 | ComfyUI | [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) | GPL-3.0 | 108 MB | شغال بتحفظ | توليد صور بالذكاء الاصطناعي على جهازك — محتاج كارت شاشة قوي |
| | **الفيديو والمونتاج** | | | | | |
| 16 | FFmpeg | [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL-2.1+ | 513 MB | شغال | المحرك الأساسي لأي عملية فيديو: قص، دمج، تحويل، ضغط |
| 17 | MoviePy | [Zulko/moviepy](https://github.com/Zulko/moviepy) | MIT | 166 MB | شغال | مونتاج كامل بالكود: نصوص، كابشن، انتقالات، تركيب صوت |
| 18 | auto-editor | [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | Unlicense | 119 MB | شغال | حذف لحظات السكوت والوقفات الميتة أوتوماتيك |
| 19 | Motion Canvas | [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas) | MIT | 11 MB | شغال بتحفظ | فيديوهات شرح وموشن جرافيك 2D بالكود (محتاج متصفح headless للرندر) |
| 20 | Practical-RIFE | [hzwer/Practical-RIFE](https://github.com/hzwer/Practical-RIFE) | MIT | 3 MB | شغال بتحفظ | رفع عدد الفريمات من ٣٠ لـ ٦٠ لحركة أنعم أو سلو موشن |
| 21 | yt-dlp | [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | 64 MB | شغال | تنزيل الفيديوهات والصوتيات والترجمات من يوتيوب ومنصات كتير |
| 22 | ffmpeg-skill | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | MIT | 132 MB | شغال | ٤١ أداة FFmpeg جاهزة لوكلاء البرمجة عن طريق MCP — الوكيل يعدّل الفيديو ويتأكد من الناتج |
| | **التصميم** | | | | | |
| 23 | awesome-design-md | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | MIT | 6 MB | شغال | ملفات DESIGN.md جاهزة من مواقع حقيقية، تحطها في المشروع والوكيل يبني UI بنفس الهوية |
| 24 | blender-skills | [arjun988/blender-skills](https://github.com/arjun988/blender-skills) | MIT | 6 MB | شغال | ٩٥ مهارة Blender للوكلاء — موديلينج وإضاءة وريندر بأوامر |
| | **الوكلاء** | | | | | |
| 25 | superpowers | [obra/superpowers](https://github.com/obra/superpowers) | MIT | 4 MB | شغال | إطار مهارات ومنهجية تطوير كاملة للوكلاء |
| 26 | Plannotator | [backnotprop/Plannotator](https://github.com/backnotprop/Plannotator) | Apache-2.0 OR MIT | 490 MB | شغال | تعليق ومراجعة الخطط والمواصفات والـ diffs مع الوكيل قبل التنفيذ |
| 27 | CLI-Anything | [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) | Apache-2.0 | 97 MB | شغال | تخلي أي برنامج قابل للاستخدام من الوكلاء عن طريق توليد CLI ليه |
| 28 | Orca | [stablyai/Orca](https://github.com/stablyai/Orca) | MIT | 542 MB | شغال | تشغيل بوتات على Claude Code أو Codex بتاعك من Slack أو الموبايل |
| 29 | t3code | [pingdotgg/t3code](https://github.com/pingdotgg/t3code) | MIT | 654 MB | شغال | لوحة تحكم مفتوحة المصدر لوكلاء البرمجة |
| | **أدوات مستبعدة أو مش قابلة للتشغيل** | | | | | |
| 30 | context-mode | [mksglu/context-mode](https://github.com/mksglu/context-mode) | Elastic-2.0 | 69 MB | مستبعد / مش شغال | مستبعد: ترخيصه Elastic License 2.0 مش مفتوح المصدر، وبيمنع تقديمه كخدمة |
| 31 | Wav2Lip | [Rudrabha/Wav2Lip](https://github.com/Rudrabha/Wav2Lip) | NONE | 550 KB | مستبعد / مش شغال | مستبعد: مفيش ترخيص مفتوح خالص، والـ README بيقول بحثي/أكاديمي بس وممنوع تجاريًا |
| 32 | Inochi2D | [Inochi2D/inochi-creator](https://github.com/Inochi2D/inochi-creator) | BSD-2-Clause | 30 MB | مستبعد / مش شغال | مش بيشتغل: تطبيق سطح مكتب بـ OpenGL، بيكراش بدون شاشة، مفيش وضع headless |
| 33 | AnimatedDrawings | [facebookresearch/AnimatedDrawings](https://github.com/facebookresearch/AnimatedDrawings) | MIT | 110 MB | مستبعد / مش شغال | المشروع متوقف (archived) ولسه مااتجربش — مش مثبت |

## ملاحظات

- التراخيص متأكدة من ملف LICENSE جوه كل مستودع، مش من وصف.
- **context-mode** و **Wav2Lip** مستبعدين: الأول Elastic-2.0 والتاني مفيش ترخيص مفتوح.
- **Inochi2D** مش بيشتغل على سيرفر بدون شاشة، و**AnimatedDrawings** متوقف ولسه مااتجربش.
- الأعمدة بالحجم الكلي للمستودع على GitHub، مش حجم التثبيت.
