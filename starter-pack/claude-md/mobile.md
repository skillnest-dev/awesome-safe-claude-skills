# CLAUDE.md — mobile app (React Native + Expo)
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Written for Expo + TypeScript; for native iOS or Android, see the Mobile section in SKILLS.md. -->

## Project
- <What the app does, for whom.> Targets iOS <min version> and Android <min SDK>.
- Expo SDK <version>, TypeScript strict, Expo Router, <state library>, <API client>.

## Commands
- Start: `npx expo start` (uses the dev build if `expo-dev-client` is installed; press `i` for iOS, `a` for Android)
- Type check: `npx tsc --noEmit`
- Lint: `npm run lint`
- Tests: `npm test` · one file: `npm test -- <path>`
- Native build: `eas build --profile <development|preview> --platform <ios|android>` (ask before starting a cloud build)

## Where things live
- `app/`: screens and navigation (Expo Router file-based routes).
- `components/`: shared UI · `hooks/`: shared hooks · `lib/api/`: all network calls.
- `assets/`: images and fonts. Add new images at @1x/@2x/@3x.

## How to work here
- Every screen handles loading, empty and error states.
- Test layout on a small phone (iPhone SE size) and a large one; respect safe areas with `useSafeAreaInsets` / `SafeAreaView` from `react-native-safe-area-context` (not the one from `react-native`).
- Network calls go through `lib/api/`; screens never call `fetch` directly.
- Add packages with `npx expo install <pkg>` (never plain `npm install`) so versions match the Expo SDK; run `npx expo install --check` after upgrades.
- Run `npx tsc --noEmit && npm run lint` and `npm test -- <path>` for the files you changed before saying a task is done.

## Code style
- Functional components and hooks only. `StyleSheet.create` for styles, no inline style objects in lists.
- Lists use `FlatList`/`FlashList` with a stable `keyExtractor`, never `map` inside a `ScrollView` for long data.
- Touch targets at least 44×44 pt on iOS / 48×48 dp on Android (use `hitSlop` for small icons); every touchable has an `accessibilityLabel` and `accessibilityRole`.

## Never
- Never store tokens in AsyncStorage; use `expo-secure-store`.
- Never add a library with native code without saying so: it won't run in Expo Go and needs a new dev build (`eas build --profile development`).
- Never change `app.json` bundle IDs or signing settings without asking.
