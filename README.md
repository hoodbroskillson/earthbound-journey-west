# Journey to the West inside EarthBound

The first seven chapters of *Journey to the West*, abridged to about 100 seconds, playing inside the unmodified US version of EarthBound (SNES). The paintings, the music, the voices and the program that shows them are **not in the game**. All 153,330 bytes go in as button presses on two controllers, starting from power-on.

![Thirteen moments of the show](images/show.png)

It uses arbitrary code execution (ACE): a glitch makes the SNES processor run controller input as a program. It is built on [the first ACE in EarthBound](https://github.com/hoodbroskillson/earthbound-ace), where buttons run directly on the SNES CPU.

**There is no ROM, save state or game data in this repo.** Bring your own.

## Check it yourself

### 1. The show really is in the buttons (seconds, no ROM needed)

```
python verify.py
```

Python 3.8 or newer, nothing to install. It decodes the button list and finds the whole show in it, byte for byte. It also checks that nothing is pressed after the last byte, so the show runs by itself.

### 2. The buttons really do it (about 15 minutes on our PC)

You need:

- EarthBound (US) without a header, SHA-1 `d67a8ef36ef616bc39306aa1b486e1bd3047815a`
- [SNESBreaker](https://github.com/hoodbroskillson/SNESBreaker), our SNES emulator, at commit `39f11fb` (`git checkout 39f11fb`). Its README says how to build it.

```
python verify.py --rom "EarthBound.sfc" --snesbreaker path/to/snesbreaker
```

It plays all 320,536 frames from power-on, writes no memory and loads no outside save state. Then it compares 13 pictures and the complete sound of the show with our run, and should end with `SHOW OK`. The pictures, `show.wav` and (if you have ffmpeg) `show.mp4` go to `out/`.

### 3. The bytes really come from this source (optional)

```
python src/build.py
```

It rebuilds both payload files from the paintings, voice recordings, music and code in `src/` and compares them. This needs numpy, Pillow and three Windows fonts (named in the file).

## What is here

- `inputs/journey.txt`: every button press from power-on. Each line is pad 1, pad 2 and a number of frames, in hexadecimal as the SNES reads the pads.
- `payload/`: the bytes that get typed, `program.bin` first and then `stream.bin`.
- `src/`: everything they are built from, including the assemblers, sound driver, picture packer and script.
- [HOW-IT-WORKS.md](HOW-IT-WORKS.md): the whole chain, step by step.

## Limits

- **Not tested on a real console.** It has been run in SNESBreaker only.
- Tool-assisted. Some inputs hold opposite directions (Left+Right or Up+Down), which a normal controller blocks.
- The button list is made for that emulator version. Other emulators lag on slightly different frames and would need their own list.
- We played it with our own Windows build. All of its emulation code is the same as in commit `39f11fb`; only its scripting interface, which `verify.py` does not use, is different.
- Our video shows an earlier take. After filming, the sound upload routine was rewritten, so the sparkles sit in other places. The scenes, captions, voices and timing are the same.

## Credits

- pirohiko and MUGG found the Check glitch that starts the chain ([TASVideos 3406S](https://tasvideos.org/3406S)).
- pirohiko's 2013 Mother 2 run ([TASVideos 4089S](https://tasvideos.org/4089S)) already fed controller bytes to the game's *text script* engine. Here they run on the SNES CPU itself.
- Routine names and addresses of the game come from the [ebsrc disassembly](https://github.com/Herringway/ebsrc).
- *Journey to the West* is a 16th-century novel, traditionally credited to Wu Cheng'en, and in the public domain. The captions are our own words.
- The paintings and voices are AI-generated (the voices with ElevenLabs). The music is original.
- Made by [hoodbroskillson](https://github.com/hoodbroskillson) with Claude Code.

The code, text, input list and media are under the [MIT license](LICENSE), as far as we hold rights in them. EarthBound belongs to Nintendo and its other rights holders. This is an unofficial fan project.
