# الصور

إزالة الخلفية، تكبير الصور الضعيفة، وترميم الوشوش.

## الأدوات

| الأداة | الترخيص | بتعمل إيه | الموديل |
|---|---|---|---|
| rembg | MIT | إزالة الخلفية → PNG مفرغة | u2net (176 MB) |
| Real-ESRGAN | BSD-3-Clause | تكبير 4x بجودة حقيقية | RealESRGAN_x4plus (64 MB) |
| GFPGAN | Apache-2.0 | ترميم الوشوش | GFPGANv1.4 (333 MB) |
| ComfyUI | GPL-3.0 | توليد صور بالذكاء الاصطناعي | حسب الموديل |

## إزالة الخلفية

```bash
python remove_bg.py photo.jpg                 # → photo_cutout.png
python remove_bg.py photo.jpg --out result.png
python remove_bg.py photo.jpg --model isnet-general-use   # جودة أعلى، أبطأ
```

الموديل بيتحمّل تلقائي أول مرة في `~/.u2net/`. الناتج PNG بخلفية شفافة.

> **ملحوظة:** استخدم السكربت ده أو الـ Python API. أوامر `rembg i` في الـ CLI محتاجة حزم إضافية (`filetype`, `watchdog`, `aiohttp`, `gradio`) مش ضرورية للشغل الأساسي.

## تكبير صورة

```bash
python upscale.py esrgan small.png big.png
```

128×128 → 512×512 في حوالي 6 ثواني على معالج واحد.

## ترميم وش

```bash
python upscale.py gfpgan old_photo.jpg restored.png
```

محتاج صورة فيها وش حقيقي. لو مفيش وش هيرجع `NO FACE DETECTED`.

## ملاحظات من التجربة

- **الذاكرة:** Real-ESRGAN و GFPGAN محتاجين حوالي 1 جيجا لكل واحد. متشغلهم مع بعض في نفس اللحظة على جهاز صغير.
- **numpy:** لو ظهرلك `RuntimeError: Numpy is not available`، ده معناه إن نسخة numpy أحدث من اللي الـ PyTorch بيتوقعه. الحل: `pip install "numpy<2"`.
- **torchvision:** لو ظهر `No module named 'torchvision.transforms.functional_tensor'`، ده معناه torchvision أحدث من 0.17. الحل: ثبّت torchvision 0.15.2 مع torch 2.0.1.
- **الصور المولّدة بالذكاء الاصطناعي:** لو عايز ComfyUI، محتاج جهاز فيه كارت شاشة قوي. على جهاز بدون GPU هيكون بطيء جدًا.

## إمتى تستخدم إيه

| عايز إيه | استخدم |
|---|---|
| أشيل خلفية صورة شخصية | rembg |
| صورة صغيرة عايزها تكبر للطباعة | Real-ESRGAN |
| صورة قديمة الوش فيها مشوّش | GFPGAN |
| الاثنين مع بعض | GFPGAN الأول، وبعدين Real-ESRGAN لو لسه محتاج تكبير |
