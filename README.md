# BitAnime Pro v86.0 — Android APK Build

## App metadata
- Application ID: `com.bitanime.pro`
- Version name: `86.0`
- Version code: `90`
- Minimum SDK: `23`
- Compile / target SDK: `35`
- Java: `17`
- Gradle: `8.11.1`
- LibVLC: `3.6.0`
- Media3 ExoPlayer: `1.4.1`

## Build with GitHub Actions
1. Upload **BitAnime_Pro_v86_0_GitHub_Build_Safe.zip** without extracting it to the repository root on `main`.
2. The **Build BitAnime Pro v86.0 Android APK** workflow starts automatically when the ZIP is committed.
3. Open the completed run under **Actions** and download **BitAnime-Pro-v86.0-APKs** from Artifacts.

GitHub may add a suffix such as `(1)`; the workflow accepts renamed copies.

## APK signing
A Debug APK is always built. A signed Release APK is built only if all four Actions repository secrets are configured: `KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, and `KEY_PASSWORD`.

Keep your original release keystore and signing information private. Never commit the original `signing/` folder, keystore, Base64 keystore, or password files to a public repository.

For an in-place update, Android requires the same signing certificate as the installed app. A Debug APK may not update an existing Release-signed installation. Back up the in-app library before uninstalling the old app.
