# الصوت

كل حاجة ليها علاقة بالصوت: تحويل النص لكلام، تنظيف التسجيل، فصل الموسيقى، وضبط المستوى.

## الأدوات

| الأداة | الترخيص | بتعمل إيه | محتاجة إيه |
|---|---|---|---|
| edge-tts | LGPL-3.0 | نص ← كلام بأصوات طبيعية | إنترنت، بدون API key |
| Piper | MIT | نص ← كلام على الجهاز | موديل صوت (بيتحمل مرة واحدة) |
| DeepFilterNet | Apache-2.0 / MIT | إزالة الدوشة | 48kHz mono |
| Demucs | MIT | فصل الكلام عن الموسيقى | ذاكرة ~1GB |
| ffmpeg-normalize | MIT | توحيد مستوى الصوت | FFmpeg |
| WhisperX | BSD-2-Clause | كلام ← نص بتوقيت كل كلمة | ذاكرة ~1.5GB للموديل الصغير |
| sherpa-onnx | Apache-2.0 | مين بيتكلم وإمتى | بدون token |

## الأصوات المصرية في edge-tts

```
ar-EG-SalmaNeural    بنت
ar-EG-ShakirNeural   ولد
```

اعرض كل الأصوات المتاحة:
```bash
edge-tts --list-voices | grep ar
```

## التعليق الصوتي

```bash
python voiceover.py --text "أهلاً بيك يا عبد الله" --out voice.mp3
python voiceover.py --file script.txt --out voice.mp3 --voice ar-EG-ShakirNeural
```

## تنظيف الصوت — بالترتيب ده

```bash
# ١. حوّل لـ 48kHz mono (DeepFilterNet بيطلب كده)
ffmpeg -y -i input.mp3 -ac 1 -ar 48000 clean_in.wav

# ٢. شيل الدوشة
df clean_in.wav -o outdir/
# الناتج: outdir/clean_in_DeepFilterNet3.wav

# ٣. ظبط المستوى على -16 LUFS
ffmpeg-normalize outdir/clean_in_DeepFilterNet3.wav -nt ebu -t -16 -c:a pcm_s16le -f -o final.wav
```

## لو فيه موسيقى خلفية وعايز تفصلها

```bash
python -m demucs --two-stems=vocals -n htdemucs -o stems/ input.wav
# stems/htdemucs/input/vocals.wav      ← الكلام
# stems/htdemucs/input/no_vocals.wav   ← الموسيقى
```

## الكابشن — على مرحلتين (مهم)

موديل `small` مع الـ alignment في نفس العملية بيستهلك ذاكرة أكتر من المتاح على الأجهزة الصغيرة وبيتقفل. الحل:

```bash
# المرحلة ١: النص
whisperx audio.wav --model small --language ar --no_align \
  --compute_type int8 --device cpu --vad_method silero \
  --output_dir tx/ --output_format json

# المرحلة ٢: توقيت كل كلمة
python ../Video_Automation/wx_align_pass2.py audio.wav tx/audio.json aligned.json
```

## تمييز المتحدثين — من غير أي token

```bash
python tools_diarize.py meeting.wav        # يكتشف عدد المتحدثين لوحده
python tools_diarize.py meeting.wav 2      # أو حدد العدد بنفسك
```

> **ليه مش pyannote؟** موديلات pyannote على Hugging Face محتاجة توافق على شروط + token. sherpa-onnx بيعمل نفس الشغل بموديلات مفتوحة على GitHub، بدون أي حساب.

## ملاحظات من التجربة

- **edge-tts** محتاج إنترنت، مفيش حل لده.
- **DeepFilterNet** أسرع من الوقت الحقيقي بحوالي 30 مرة على معالج واحد.
- **Demucs** بياخد حوالي 12 ثانية لكل 10 ثواني صوت على معالج واحد.
- **WhisperX** على العامية المصرية بيغلط أحيانًا. لو الدقة مهمة، اكتب النص بنفسك واستخدم `wx_align_pass2.py` للتوقيت بس — بياخد أي نص انت بتبعته.
