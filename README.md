# BitAnime Pro v82.0 — Android APK Build

This package contains the native Android/Gradle project for BitAnime Pro v82.0.

## Build on GitHub Actions

1. Extract this ZIP and upload its contents to the root of your GitHub repository (keep the `.github/workflows/build-apk.yml` file).
2. Open **Actions → Build BitAnime Pro v82.0 APK**. Pushes to `main`/`master` also start a build automatically.
3. Download the **BitAnime-Pro-v82.0-APKs** artifact from the completed workflow run.

The workflow always builds a Debug APK. It builds a signed Release APK only when all four GitHub Actions repository secrets below are configured.

## Configure stable Release signing (recommended)

The original source ZIP supplied with this project contains a permanent release keystore under `signing/`. Keep that original ZIP in a private place. Do **not** commit the `signing/` folder or the keystore to a public repository.

In GitHub, open **Settings → Secrets and variables → Actions → New repository secret** and add:

- `KEYSTORE_BASE64` — the full Base64 text from `signing/bitanime-release.keystore.base64.txt` in the original ZIP.
- `KEYSTORE_PASSWORD` — the keystore password recorded in the original `signing/SIGNING_INFO.txt`.
- `KEY_ALIAS` — the key alias recorded in the original `signing/SIGNING_INFO.txt`.
- `KEY_PASSWORD` — the key password recorded in the original `signing/SIGNING_INFO.txt`.

Once configured, the workflow restores the key only on the temporary GitHub runner, signs the Release APK, verifies it, and removes the temporary keystore before the job ends.

## Important install/update note

The previously available v12.2 GitHub APK was Debug-signed. A Debug APK from a different GitHub runner or the v82.0 Release APK may have a different signing certificate, so Android may refuse to install it as an in-place update. Back up the app's library from within the old app before uninstalling it. After the first install of the stable Release APK, keep using the same release keystore for every future update.

## Project details

- Application ID: `com.bitanime.pro`
- Version name: `82.0`
- Version code: `86`
- Compile SDK: `35`
- Minimum SDK: `23`
- Gradle: `8.11.1`
- Android Gradle Plugin: `8.7.3`
