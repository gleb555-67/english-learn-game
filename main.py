import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import asyncio
import random

words_by_level = {
    "easy": ["кот", "собака", "яблоко", "молоко", "солнце"],
    "medium": ["банан", "школа", "друг", "окно", "жёлтый"],
    "hard": ["технология", "университет", "информация", "произношение", "воображение"]
}

score = 0
error = 0

print('''
Приветсвуем в нашей игре, здесь нужно переводить случайное слово с русского на английский.
За каждый уровень вам даётся разное кол-во баллов.

Easy - 1 
Medium - 2
Hard - 3
''')

print('''
easy: [кот, собака, яблоко, молоко, солнце],
medium: [банан, школа, друг, окно, жёлтый],
hard: [технология, университет, информация, произношение, воображение]
''')

max_errors = 3
print('максимальное кол-во ошибок - 3')
max_score = 6
print('баллов до выигрыша - 6')
level = input("Выбери уровень - (easy, medium, hard)")

if level == "easy":
    current_word = random.choice(words_by_level["easy"])
    points = 1
elif level == "medium":
    current_word = random.choice(words_by_level["medium"])
    points = 2
elif level == "hard":
    current_word = random.choice(words_by_level["hard"])
    points = 3
else:
    print("Нет такого уровня!")
    exit()  

print(f"Переведи: {current_word}")

# Основной цикл
while score < max_score and error < max_errors:
    # Запись
    duration = 5
    sample_rate = 44100
    print("Говори...")
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    wav.write("output.wav", sample_rate, recording)
    print("Запись завершена, теперь распознаём...")
    print('''
    ┌───────────────────┐
    │  [1] [2] [3] [4]  │
    │  [5] [6] [7] [8]  │
    │  ◀◀  ■  ▶▶  ●●    │
    │  ───────────────  │
    │  VOL ────────┐    │
    │  TUN ████████│    │
    └───────────────────┘
''')
    recognizer = sr.Recognizer()
    with sr.AudioFile("output.wav") as source:
        audio = recognizer.record(source)
        
    try:
        text = recognizer.recognize_google(audio, language="en-US")
        print("Ты сказал:", text)

        async def translate_text():
            translator = Translator()
            return await translator.translate(text, dest="ru")

        translated = asyncio.run(translate_text())
        print("🌍 Перевод на русский язык:", translated.text)

        # Сравниваем
        if translated.text.lower() == current_word.lower():
            score += points
            print(f"Верно! +{points} балл(а)")
        else:
            error += 1
            print("Неправильно!")

        # Проверка окончания игры
        if error >= max_errors:
            print("Вы проиграли!")
            break
        if score >= max_score:
            print("Вы выиграли!")
            break

        # Новое слово того же уровня
        if level == "easy":
            current_word = random.choice(words_by_level["easy"])
        elif level == "medium":
            current_word = random.choice(words_by_level["medium"])
        else:
            current_word = random.choice(words_by_level["hard"])
        print(f"\nСледующее слово: {current_word}")

    except sr.UnknownValueError:
        print("Не удалось распознать речь.")
        error += 1
    except sr.RequestError as e:
        print(f"Ошибка сервиса: {e}")
        error += 1
