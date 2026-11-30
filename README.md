# BitAnime Pro v84.0 — Android APK Build

This source package builds the Android app with Java 17, Gradle 8.11.1, and Android SDK 35.

## App details
- Application ID: `com.bitanime.pro`
- Version name: `84.0`
- Version code: `88`
- Minimum Android SDK: 23
- Target SDK: 35
- Native player dependencies: LibVLC 3.6.0 and Media3 ExoPlayer 1.4.1

## Build with GitHub Actions
1. Extract this ZIP and upload its contents to the root of your GitHub repository, keeping `.github/workflows/build-apk.yml`.
2. Make sure GitHub Actions is enabled for the repository.
3. Open **Actions → Build BitAnime Pro v84.0 APKs** and choose **Run workflow**. A push to `main` or `master` also starts a build.
4. Open the completed run and download **BitAnime-Pro-v84.0-APKs** under Artifacts.

A Debug APK is always built. A signed Release APK is built only when all four repository Actions secrets are configured: `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, and `KEY_PASSWORD`.

## Keep release signing private
The original ZIP supplied separately contains the permanent release keystore. Do not commit that keystore, its Base64 export, or its password information to a public repository. Keep the original signing files in a private backup and add the values as repository Actions secrets only through GitHub's **Settings → Secrets and variables → Actions** page. Never paste signing credentials into chat, source code, or a public commit.

## Installing / updating
For an in-place Android update, the new APK must be signed with the same signing key as the installed app. A Debug APK uses Android's debug signing key and may not update a previously installed Release APK. If Android reports a signature conflict, back up the app's in-app library first; uninstalling the old app may otherwise remove app data. The signed Release APK built with the same permanent release key is the preferred update path.

## Notes
The Gradle Wrapper script is included, but this archive does not include `gradle-wrapper.jar`; the supplied GitHub Actions workflow installs Gradle 8.11.1 directly and does not depend on the wrapper.
