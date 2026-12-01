# BitAnime Pro v88.0 — Android APK Build

The repository workflow automatically watches for **BitAnime_Pro_v88_0_GitHub_Build_Safe*.zip** uploaded to the repository root on `main`. Upload the ZIP intact; GitHub may append a suffix such as `(1)`.

## App metadata
- Application ID: `com.bitanime.pro`
- Version name: `88.0`
- Version code: `92`
- Minimum SDK: `23`
- Compile / target SDK: `35`
- Java 17, Gradle 8.11.1, LibVLC 3.6.0, Media3 ExoPlayer 1.4.1

## APK outputs
The workflow always builds and verifies a Debug APK. It also attempts a Release APK only when all four GitHub Actions secrets are valid: `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, and `KEY_PASSWORD`. Invalid or missing signing secrets do not block the verified Debug APK upload.

For an in-place update, Android requires the same signing certificate as the installed app. Keep your release keystore private; never commit it or its password to this public repository. A Debug-signed APK may not update a Release-signed installation.
