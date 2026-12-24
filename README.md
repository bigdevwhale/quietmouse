<div align="center">

<img src="docs/logo.png" width="96" alt="Quiet Mouse" />

# Quiet Mouse

### A mouse family lives in your phone. You can simply be near

[Website](https://bigdevwhale.github.io/stillcraft/apps/quietmouse/) · [Download APK](https://github.com/bigdevwhale/quietmouse/releases/latest/download/QuietMouse.apk) · [Русский](README.ru.md) · [Changelog](CHANGELOG.md)

</div>

Quiet Mouse is a painted doll's house. A mother, a father, two children, a grandmother and a grandfather live there, by the same clock as you. They cook, read, mend things, climb the ladder, meet on the way and go to bed. Leave the phone on its stand while you work, or look in for a minute.

Nobody asks you for anything. No points, streaks, notifications, ads or account.

<p align="center">
<img src="docs/screenshots/en/1-house.jpg" width="160" alt="The whole house">
<img src="docs/screenshots/en/2-living-room.jpg" width="160" alt="The living room">
<img src="docs/screenshots/en/3-kitchen.jpg" width="160" alt="The kitchen">
<img src="docs/screenshots/en/4-nursery.jpg" width="160" alt="The nursery">
<img src="docs/screenshots/en/5-street.jpg" width="160" alt="The street">
<img src="docs/screenshots/en/6-album.jpg" width="160" alt="The family album">
</p>

## What's inside

- **Eight places.** An attic, a nursery, a bedroom, a living room, a kitchen, a workshop, a pantry and the street. Swipe to go from room to room, pinch to see the whole house.
- **Real time.** Breakfast in the morning, a book by the lamp in the evening, everyone asleep at night. The seasons change too.
- **Your weather.** The rain, snow, sunrise and sunset can be the same as outside your window. Or choose them yourself.
- **Stories.** Six stories, each several days long. A new chapter waits for the next day you open the app, and nothing is missed if you stay away.
- **A sound for everything.** Touch the kettle, the cat's portrait or the woodpile, and it answers. There is no music.
- **Work.** Pick a job for the mice and a time for yours. They sew or saw while you are busy, and the finished thing stays in the house.
- **Breathe.** A 5-4-3-2-1 exercise with the things in the room, then slow breathing with the rocking chair.
- **Sleep.** The lamp, the candles and the fire go out one by one, and the sounds go with them.

The pictures are painted and the sounds are made by a neural network, from our descriptions.

## Install

Download [QuietMouse.apk](https://github.com/bigdevwhale/quietmouse/releases/latest/download/QuietMouse.apk) on a phone with Android 9 or newer, open it and allow installs from this source when Android asks. The pictures are large, so the app may be slow on weak phones.

## Build

JDK 17 or 21 (Android Studio's JBR works) and Android SDK 36.

```bash
git clone https://github.com/bigdevwhale/quietmouse.git
cd quietmouse
./gradlew assembleDebug
```

The app is a thin Kotlin shell over the page in `design/`. The page opens in a desktop browser too: run `python -m http.server` in `design` and open `prototype.html`. The browser checks are `tools/check*.py` (Python, Playwright, Chrome).

[Privacy](PRIVACY.md) · Bugs and ideas: [issues](https://github.com/bigdevwhale/quietmouse/issues). Quiet Mouse is part of [Stillcraft](https://bigdevwhale.github.io/stillcraft/). MIT licence. The fonts are under the SIL Open Font License, see `design/fonts`.
