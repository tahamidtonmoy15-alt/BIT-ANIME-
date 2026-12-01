# BitAnime Pro v87.0 — Android APK Build

Upload **BitAnime_Pro_v87_0_GitHub_Build_Safe.zip** to the repository root on `main` without extracting it. The workflow starts automatically, including when GitHub appends a suffix such as `(1)`.

The workflow always builds and verifies a Debug APK. It also builds a signed Release APK only when all four Actions repository secrets are configured:
- `KEYSTORE_BASE64`
- `KEYSTORE_PASSWORD`
- `KEY_ALIAS`
- `KEY_PASSWORD`

For an in-place update of an already installed app, the Release APK must use the same permanent signing key as the installed app. Use the original private ZIP to populate the GitHub Actions secrets via **Settings → Secrets and variables → Actions**. Never commit or paste the keystore or passwords into a public repository or chat.

## v87.0
- Application ID: `com.bitanime.pro`
- Version name: `87.0`
- Version code: `91`
- Minimum SDK: `23`
- Compile / target SDK: `35`
- Java 17, Gradle 8.11.1, LibVLC 3.6.0, Media3 ExoPlayer 1.4.1

After the Actions run completes, download **BitAnime-Pro-v87.0-APKs** from Artifacts. Debug APKs may not update a differently signed existing install. Back up the in-app library before uninstalling anything.
