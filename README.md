# Slapshot Pines Next 4.6.0-next

Build 114. This QA build uses the same application ID and test key as 4.4.1 QA. Export your save before updating. A separately signed build needs a separate installation or its own signing key. Keep the original installed until your backup is safe.

## Living Rink

See GOOGLE_HELIUM.md for the implementation map, testing instructions and roadmap. The QA signing key is excluded.

## 4.5.7 replay playback

Both replay modes interpolate motion between recorded samples. Post-match highlights retain each goal’s own camera path, net impact and keeper reactions. Drag the timeline to pause and inspect a play, then tap play to resume. The QA contact overlay also works here. Run highlights.py with Python Playwright and CHROME_BIN pointing to Chromium to check both ends and all three playback speeds.

## Goalkeeper collision update

The game sweeps the puck against six moving equipment regions and checks contact order against posts and the goal line. The glove and blocker use approximate ice-level footprints derived from the animation. Partial splits can leave room under the chest. There is no puck height simulation. A light touch can carry into goal. Reaction timing and skating speed remain unchanged.

Tap Show contacts during a goal replay in QA. Teal marks equipment, grey indicates a raised torso, gold shows the blade and recent path, and pink dots show puck centres at contact. The circles are interpolated from replay samples. This is a visual aid. The physics engine checks shorter intervals. Release builds default to the main qa.js with the overlay disabled.

Run python contacts.py and python keepers.py with Playwright and Chromium. The comparison in lanes.py uses scripted horizontal shots at 47 offsets at each of two speeds, with other skaters moved away. It is not a match save percentage. The local comparison produced 48 goals in 4.5.5 and 37 in 4.5.6 from 94 shots.

## Previous gameplay changes

- Assisted passes consider moving markers and distance. Turn the stick during a pass to take over from the receiver assist. Manual aiming stays free. Bank assists require clearer board aim.
- During a pass tap Pass for a return or Shoot for a one-timer. The last choice takes priority. Hold Pass to see a target marker. Try the assisted Give-and-go drill in Pond school.
- Teammates look for trailing outlets, far-post runs and rebounds. Posture adjustments now reach the AI and survive face-offs.
- Goalkeepers consider far-post threats, lateral momentum and outlet safety. A keeper can wait for a lane or clear to the boards.
- Test on Casual and Normal first. Compare cross-ice feeds while holding the original stick direction and while turning. Check whether the keeper can be wrong-footed and whether passes remain interceptable. Match balance still needs human testing.

## Build and checks

Open this directory in Android Studio with SDK 36 and JDK 17 or 21. On Linux or macOS run ./gradlew :app:assembleDebug. For an unsigned release bundle use ./gradlew :app:bundleRelease.

The supplied QA APK reuses the unchanged 4.4.1 native code compiled directly using Kotlin 2.1.20, SDK 36, AAPT2, D8, zipalign and apksigner. The Gradle wrapper could not download its distribution in the build environment. Android package signing and alignment were verified, and the packaged assets were compared byte for byte with this source.

For the browser checks, install Python Playwright and its Chromium browser and run python check454.py and python combinations.py. CHROME_BIN can point to a local Chromium executable. Tests use a simulated native bridge and simulated match outcome. Check Android file handling, gamepad input, backgrounding, sustained temperature and frame pacing on a phone before release.
