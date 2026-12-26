# Changelog

## 0.4.0, 26 December 2026
- New first page in English and Polish: sharp footage from the glasses and of the arms, photos of the event, the team.
- `tools/measure.py` sorts random layouts in the simulation and measures the playback buffer for the hands. The numbers
  are in `results.json`, and a test checks that the code still gives the buffer numbers.
- Four errors in the simulated grasp corrected: the angle of an item, the wrist, the finger beside the item, the opening
  of the jaw. The code of the real arms is unchanged. `results.json` holds the numbers before and after.
- `tools/film_cell.py` films the simulated cell, `tools/make_media.py` draws the pictures of the README.
- The table of what went wrong and what the team changed, from the commit messages of September.
- Commands for the real arms, the cameras and the dataset moved to `docs/COMMANDS.md`.
- CI: a lint job, the reachability check, current versions of the actions. Unused imports removed.

## 0.3.0, 26 December 2026
- Footage from the event, `docs/DESIGN.md`, the test suite on every push, a Polish README.

## 19 to 27 September 2026
- The project as it was built for Alien Bazaar in Warsaw: the simulated cell, the sorting cell with two SO-101 arms, and
  the control of the arms through Snap Spectacles.
