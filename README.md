# BitAnime Pro v85.0 — Android APK Build

The repository workflow is prepared for the v85.0 safe Android source package.

## Required upload
Upload **BitAnime_Pro_v85_0_GitHub_Build_Safe.zip** to the repository root on the `main` branch. A push of that ZIP automatically starts the v85.0 Android build.

## APK artifact
Open **Actions → Build BitAnime Pro v85.0 Android APK**, then open the completed run and download **BitAnime-Pro-v85.0-APK** from Artifacts.

## App metadata
- Application ID: `com.bitanime.pro`
- Version name: `85.0`
- Version code: `89`
- Compile / target SDK: `35`
- Minimum SDK: `23`
- Java 17, Gradle 8.11.1, LibVLC 3.6.0, Media3 ExoPlayer 1.4.1

## Signing and privacy
The safe ZIP intentionally excludes the release keystore and password files. This repository is public; never upload the original signing folder or plaintext signing credentials. The workflow creates a Debug APK. An in-place update of an existing installation requires an APK signed with the same certificate as the installed app.
