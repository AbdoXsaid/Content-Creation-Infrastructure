# المصادر المنزّلة (vendored)

الـ١٠ مشاريع اللي نزلناها موجودة في `../vendor` — **بره المستودع بالقصد**.

| # | المشروع | آخر commit | الحجم | القسم |
|---|---|---|---|---|
| 1 | VoltAgent/awesome-design-md | f263c87 | 6.4 MB | Design |
| 2 | kajisho5/ffmpeg-skill | 041d3f3 | 120 MB | Video_Automation |
| 3 | arjun988/blender-skills | 7b6c2b1 | 5.9 MB | Design |
| 4 | mvanhorn/last30days-skill | 2f6d243 | 76 MB | Scripts |
| 5 | obra/superpowers | 522986d | 3.5 MB | Agents |
| 6 | backnotprop/Plannotator | 8a1767b | 273 MB | Agents |
| 7 | HKUDS/CLI-Anything | 34f5195 | 97 MB | Agents |
| 8 | stablyai/Orca | a9439a1e | 542 MB | Agents |
| 9 | pingdotgg/t3code | ffc7dcab | 654 MB | Agents |

**ليه مش جوه المستودع؟** مجموعهم حوالي 1.8 جيجا. جيت هاب بيرفض أي ملف أكبر من 100 ميجا،
والمستودع نفسه بيبقى بطيء جدًا في النسخ والتحميل لو حطينا فيه كود مش بتاعنا.
الطريقة الصح إنك تنزلهم بأمر واحد:

```bash
bash Tools/clone-all.sh          # ينزلهم في ../vendor
bash Tools/clone-all.sh ~/tools  # أو في مكان تختاره
```

لو عايزهم مربوطين بالمستودع كـ submodules (يتحدّثوا مع المستودع تلقائيًا):

```bash
git submodule add https://github.com/VoltAgent/awesome-design-md Tools/vendor/awesome-design-md
```

**مستبعدين ومش منزّلين خالص:**
- `mksglu/context-mode` — ترخيص Elastic License 2.0، مش مفتوح المصدر.
- `Rudrabha/Wav2Lip` — مفيش ترخيص مفتوح، وبحثي/أكاديمي بس وممنوع تجاريًا.

الجدول الكامل بكل الأدوات والتراخيص في [`README.md`](README.md).
