# Slapshot Pines 4.6.0 Living Rink

Build 114, QA. Continue from this tree. Tom wants one combined build per milestone. Keep the existing WebView, saves, music, controls, collision order and replay tools intact. No new native libraries or persistent data keys in 4.6.0.

## Implementation map

All gameplay files live in app/src/main/assets. Load living.js after audio.js and before goalie.js as in index.html. It owns temporary crowd state, keeper profiles, the board contest and a rolling seven-action team history. game.js resets it at match start and retains tendencies across faceoffs. Training bypasses the history and duels. Replay frames carry crowd values and individual reaction timers.

* squad.js labels playmakers, snipers, defenders and enforcers using the original four skill slots. ai.js weights passing, shooting, checking and off-puck runs. After three releases, opponent defenders start adjusting the gap, passing lane coverage and wing bias. No speed bonus. Observe the trade-off when switching wings.
* goalie.js changes positioning depth and willingness to dive by keeper club. All three styles share the existing equipment sweep and crease limits. Check both corners and cross-crease feeds before tuning.
* passing.js tests the puck path against three points along the stick blade and the skater body. game.js checks poke direction and obstructions. Slow loose or deflected pucks near the boards allow up to 0.20 seconds of contention. Distance, angle, closing speed, stamina and enforcer preference influence the outcome. Use transferPossession for all awards. Preserve immediate body check transfers.
* renderer.js draws reactions, stick reaches and stand movement. audio.js adds brief filtered crowd sounds through the existing effects mix. v4.js supplies rivalry pairings to v43.js and distinguishes finals from earlier rounds.

## Verification

See README.md for Android Studio setup. Run sh gradlew :app:assembleDebug from this directory with Android SDK 36. A local debug key will differ from the supplied QA APK. Keep save backups before changing signatures.

For browser tests install Python Playwright and Chromium. Optionally set CHROME_BIN to a Chromium executable. Run python living_test.py, python contacts.py, python keepers.py, python highlights.py, python combinations.py, python lanes.py and python check454.py from this directory. The lanes script reports sample scoring counts. These are diagnostic scenarios, not balance targets. The 30 Hz and 60 Hz scripted simulations exercise physics and do not measure device frame rate.

Physical Android QA remains outstanding. Try Casual and Normal, use both wings, chase a loose puck down the boards, land a clean check, test each keeper and watch multiple highlights after a rivalry game. Check reduced motion, sound levels, Battery Saver and temperature during sustained play.

## Proposed milestones after feedback

1. 4.7.0 highlights. Extend the existing replay sampler with bounded clips for saves, hits, assists and near misses. Rank and deduplicate them. Assess video export separately for storage, audio rights and device cost.
2. 4.8.0 cosmetics. Check existing entitlement and save code before restoring test ads or Play Billing. Keep purchases cosmetic and test cancellation, offline restore and ad resume.
3. 4.9.0 polish. Profile on real Android devices, review touch accessibility and verify backup migration, lifecycle handling and production removal of QA controls.
4. 5.0.0 Play beta. Confirm production identity and signing, privacy disclosures, billing and ad configuration. Build a signed release bundle for internal testing only after approval.
