# BitAnime Pro v89.0 — Android APK Build

Upload **BitAnime_Pro_v89_0_GitHub_Build_Safe_Fixed.zip** intact to the repository root on `main`. GitHub may append a suffix such as `(1)`; the workflow accepts renamed copies.

## App metadata
- Application ID: `com.bitanime.pro`
- Version name: `89.0`
- Version code: `93`
- Minimum SDK: `23`
- Compile / target SDK: `35`
- Java 17, Gradle 8.11.1, LibVLC 3.6.0, Media3 ExoPlayer 1.4.1

## APK outputs
The workflow always builds and verifies a Debug APK. It also attempts a Release APK if all four Actions secrets are valid: `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, and `KEY_PASSWORD`. Invalid/missing signing secrets do not block Debug artifact upload.

For in-place updates, Android requires the same signing certificate as the installed app. Keep the release keystore private; never commit it or passwords to this public repository. A Debug APK may not update a Release-signed installation.
