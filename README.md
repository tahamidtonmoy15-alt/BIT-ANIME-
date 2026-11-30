# BitAnime Pro v85.0 — Safe Android Build Package

This package contains the v85.0 Android Gradle source only. Signing keystores, Base64 signing exports, and password files have been intentionally excluded because the target GitHub repository is public.

## App metadata
- Package: `com.bitanime.pro`
- Version: `85.0`
- Version code: `89`
- Compile / target SDK: `35`
- Minimum SDK: `23`
- Java: `17`
- Gradle: `8.11.1`

## Build
Upload this ZIP file to the root of the connected `BIT-ANIME-` repository. The repository workflow will extract the Android source and build a Debug APK artifact.

## Signing note
The Debug APK is not guaranteed to update an app installed with a different signing certificate. For in-place updates, configure the same permanent release key as GitHub Actions secrets in the repository settings. Do not upload the original signing files to a public repository.
