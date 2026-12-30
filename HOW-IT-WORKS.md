# How it works

## 1. Getting the CPU

The first part is ordinary play up to Onett, the first town.

1. **Skip Sandwich clip.** Its speed boost gets Ness through the cliff by his house and up to the top edge of the map.
2. **Check glitch.** Pressing Check at the edge finds nothing sensible to talk to, and the game starts reading its own memory as dialogue. (Found by pirohiko and MUGG.)
3. **Buttons become script.** The text runs into the bytes where the game keeps the controller inputs. The buttons held there act as script commands and jump to a chosen place.
4. **Buttons become code.** That leads the game to call an address inside its copy of the controller inputs, `$08:0078`. The CPU now runs the buttons.

## 2. Loaders

Only a few bytes fit on the pads at a time, so bigger loaders are built in steps:

| Step | Size | Speed |
| --- | --- | --- |
| Instructions held on the pads | 4 bytes | |
| First loader, written by repeating the trick | 16 bytes | 1 byte a frame |
| Second loader, typed through the first | 85 bytes | 3 bytes a frame |
| `program.bin`: engine, font, script, sound, title picture | 65,520 bytes | |
| `stream.bin`: the other pictures and voices | 87,810 bytes | 3 bytes a frame |

Three bytes a frame is all 24 buttons and directions of two controllers: 12 on each pad. `program.bin` keeps reading the pads by itself, and shows the title and a byte counter while `stream.bin` comes in. The two files take 51,111 frames, about 14 minutes.

The game misses one frame of input while a picture unpacks. The button list sends that frame twice.

## 3. The show

- **Pictures.** 11 scenes and a sprite sheet, 15 colours for each background. They are packed with a pixel-by-pixel prediction model and a range coder (`src/cm.py`). A 65816 routine unpacks the next one, in about 4 seconds, while the current scene plays.
- **Sound.** The program takes the sound chip over from the game and starts its own 771-byte driver: six music channels, one for effects and one for speech, with echo. The instruments are 8,388 bytes and the notes 6,108.
- **Voices.** 11 lines, about 12 seconds, stored as ordinary SNES samples (BRR) at 8 to 9 kHz: 60,894 bytes, 40% of everything. The late ones are sent to the sound chip during the show.
- **Effects.** Mode 7 for the Monkey King's close-up and for Buddha's hand, light beams from windowed colour math, waves from per-line scrolling.
- **Script.** Every caption, movement and sound is an entry in a timed script written by `src/showj.py`.

## 4. What `verify.py` compares

Playing the list from power-on gives one emulator state. The show then runs from that state with no buttons held. Thirteen screenshots and the whole sound track must match ours exactly (SHA-1).
