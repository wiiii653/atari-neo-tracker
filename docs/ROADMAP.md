# Atari Neo Tracker | From Beta 6 to a working musician's editor

## Where Beta 6 slows down a session

1. **Making a variation.** In Orbit, bars 1 and 3 share pattern 00. To change only bar 3 you must find a spare pattern, copy, paste and reassign it. Choosing a used destination overwrites another phrase. The browser has Clone, but this is where Atari users need it.
2. **Moving part of a groove.** The Atari clipboards handle a 16-row voice, a full bar or one instrument. Moving just a snare fill or copying a chord across three voices takes repeated edits. A normal paste also replaces every rest in the destination.
3. **Balancing a part.** U and F change entry volume. Adjusting the dynamics of an existing passage means picking and applying notes individually. A good edit should keep the relative accents, instruments and ties.
4. **Auditioning and finishing.** P loops one pattern. Listening to a transition still requires restarting playback. Export lives on the host. There is no automatic backup of unsaved edits after a crash. A desktop JSON song and an Atari ANT song have different instrument models.

## V042 development scope

Start with note entry, arrangement and a way to rehearse transitions. Keep the existing ANT bytes, PAL interrupt schedule and hardware requirements. The examples and released Beta 6 kit must remain playable.

| Task | Interaction | Acceptance test |
| --- | --- | --- |
| Make a bar independent | Q, Shift+D | Repoint only this position. Protect every stored assignment, including hidden ones, and all nonempty patterns. Undo restores the whole project in one step. |
| Select a passage | W, Shift+B, arrows | Mark an inclusive rectangle in either direction. Keep the cursor visible and hold the editor on the selected pattern. Esc cancels. |
| Move a passage | Ctrl+C or Ctrl+X, then Ctrl+V | Preserve ties and cuts. Reject an overrun without writing a partial phrase. Keep the clipboard across loads. |
| Layer a phrase | Ctrl+M | Skip source rests. Include ties and note settings. |
| Adjust a part | Shift+plus/minus or Shift+U/F | Change pitch or volume by one on the marked notes, or a full voice without a mark. Reject the entire edit at a limit. |
| Write a stereo echo | W, mark one voice, Shift+E | Send the selected phrase to the opposite POKEY after STEP rows. Preserve ties, reduce volume and reject collisions or overflow. Keep the notes fully editable. |
| Rehearse a transition | Q, Shift+L at each end | Repeat an inclusive range, show both bounds and release it with Space. Never write loop markers to disk. |
| Trust live edits | Ctrl+Z and Ctrl+Y | One history entry per change. No dirty flag or lost redo on refused edits. Exercise both XE banks and save a variation in Atari800. |

Use the same pattern clipboard for blocks and full patterns. Keep voice and instrument copies separate. A clone must leave all three intact. Respect the 800XL file size until a successful edit needs XE memory. Verify the result by reading saved bytes and comparing playback with the independent exporter.

## Development build results

The [native editor](GUIDE.md) implements these commands. The [manual](MANUAL.md)
includes two keyboard workshops. The [Orbit replay](../tools/tracker/check_orbit.py)
checks an independent third bar, its exact saved bytes and the rehearsal loop.
The [Echo replay](../tools/tracker/check_echo.py) writes a six-voice piece on
D1 and checks the delayed replies. See [verification](DEVELOPMENT.md) for
the tested configurations and timing limits.

## Later milestones

- **Project safety.** Explore optional rotating backups with a free-space check. Validate full disks, rename failures and recovery on real DOS media before relying on them.
- **Exchange.** Make it possible to inspect and audition ANT projects on a desktop with their native envelopes. Require a byte-preserving round trip before offering desktop ANT editing. Keep the browser's JSON format explicit.
- **Release confidence.** Record physical XL/XE results for stereo timing, keyboard shortcuts, D1 and extended banks. Test NTSC separately. Publish the exact XEX hash, OS, DOS and hardware configuration for each result.
