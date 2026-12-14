#!/usr/bin/env python3
"""Build a short-form script skeleton (hook / body / CTA) and estimate its length.

No AI, no API, no cost — this only lays out the structure so the writing is fast.
For generated prose, use Ollama with the templates in prompts/.

    python script_builder.py --topic "إزاي تنضف الصوت" --out script.txt
    python script_builder.py --topic "٣ أخطاء في المونتاج" --seconds 45
"""
import argparse
import sys

# Egyptian Arabic narration runs about 2.5 words per second at a natural pace.
WORDS_PER_SECOND = 2.5

TEMPLATE = """# {topic}

## الخطاف (٠-٣ ثواني)
[جملة واحدة تخلي المتابع يقف. سؤال، أو رقم مفاجئ، أو وعد واضح.]
(~{hook} كلمة)

## المتن
[الفكرة الأولى — جملتين]
[الفكرة الثانية — جملتين]
[الفكرة الثالثة — جملتين]
(~{body} كلمة)

## الخاتمة (آخر ٣ ثواني)
[اطلب حاجة واحدة واضحة: متابعة، تعليق، أو حفظ الفيديو.]
(~{cta} كلمة)

---
المدة المستهدفة: {seconds} ثانية
عدد الكلمات المستهدف: {total} كلمة تقريبًا
"""


def main():
    p = argparse.ArgumentParser(description="Short-form script skeleton")
    p.add_argument("--topic", required=True)
    p.add_argument("--seconds", type=int, default=30, help="target duration (default 30)")
    p.add_argument("--out", help="write to this file instead of stdout")
    a = p.parse_args()

    if a.seconds < 10 or a.seconds > 180:
        sys.exit("--seconds must be between 10 and 180 for short form")

    total = int(a.seconds * WORDS_PER_SECOND)
    hook = max(6, int(total * 0.10))
    cta = max(6, int(total * 0.10))
    body = total - hook - cta

    text = TEMPLATE.format(topic=a.topic, hook=hook, body=body, cta=cta,
                           seconds=a.seconds, total=total)

    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"wrote {a.out}  ({a.seconds}s target, ~{total} words)")
    else:
        print(text)


if __name__ == "__main__":
    main()
