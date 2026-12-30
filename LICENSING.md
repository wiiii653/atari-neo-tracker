# Atari Neo Tracker licensing

The [MIT licence](LICENSE) covers the original Atari Neo Tracker code. This includes the native editor, browser editor, and original tracker build and test code. It covers those components in source and compiled form, including the tracker code in TRACKER.XEX and export.html.

## v035 demo player

Ognjen wrote the v035 stereo player for the demo “The Less I Know The Better”. The same [MIT licence](LICENSE) covers the player. This includes the copy the browser exporter embeds in export.html and writes into exported XEX files, such as ORBIT.XEX. You may distribute the song XEX files you export.

The grant covers the player only. The music in an exported XEX belongs to its composer. The demo’s original music banks in `assets/player/less-i-know-release-v035.xex` are part of the arrangement below and stay outside the grant. The exporter leaves them out.

## Music

Music, arrangements, project data, and recordings are outside the MIT grant. The names below refer to the examples shipped with Atari Neo Tracker. Consult their respective rights holders for permissions to reuse or redistribute these materials.

- **The Less I Know The Better** includes LESSIKNO.ANT, TRACKER.ANT, TRACKER1.ANT and the browser JSON. The credits identify the original composition, the Atari arrangement and the source MIDI. [Song credits](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/the-less-i-know-the-better#music-credits)
- **Echo** includes the original stereo lesson score in ECHO.ANT and its recording in Echo.mp3.
- **Tideline**, **Lowlight** and **Longwave** include the original compositions in TIDELINE.ANT, LOWLIGHT.ANT and LONGWAVE.ANT, their recordings, and the same scores written as note data in `tools/tracker/example_songs.py`. The MIT grant covers the code in that file that turns the note data into project files. [Tideline](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/tideline) · [Lowlight](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/lowlight) · [Longwave](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/longwave)
- **Orbit** includes the lesson composition and arrangement in ORBIT.ANT, ORBIT.XEX, Orbit.mp3 and the tracker’s built-in example. The MIT grant covers the tracker and player code that loads or plays the example. [Orbit example](https://github.com/wiiii653/atari-neo-tracker/tree/main/examples/orbit)
