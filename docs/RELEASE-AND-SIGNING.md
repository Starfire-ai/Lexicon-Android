# Lexora direct APK release, updates and signing

Repository: `Starfire-ai/Lexicon-Android`  
Default branch: `main`  
Source input: `lexicon-playstore-1.zip`

## Distribution

Lexora is distributed as a direct Android APK only. The GitHub repository is the single source of truth. The app source, dictionary data, branding and update-check code are built together into each release APK.

The APK build:
- keeps the existing package/application ID `com.lexicon.wordgames`;
- changes the app name and launcher artwork to Lexora;
- preserves the existing app functionality and all 31 dictionary data files;
- includes a version check against the GitHub Releases API;
- publishes a release APK, a `latest.json` manifest and a SHA-256 digest.

The in-app check displays an update notice when a newer GitHub Release exists and opens the release page. The user downloads the APK and confirms installation through Android. Android does not allow an ordinary app to silently install an APK. The current in-app notice does not itself download the APK or verify the manifest digest; those are separate enhancements if required.

## Permanent signing identity

The direct-release workflow expects these GitHub Actions secrets:

- `ANDROID_KEYSTORE_BASE64`: Base64-encoded permanent Java keystore.
- `ANDROID_KEYSTORE_PASSWORD`: keystore password.
- `ANDROID_KEY_ALIAS`: signing-key alias.
- `ANDROID_KEY_PASSWORD`: private-key password.

A permanent release keystore has been generated for the first Lexora release. Its certificate fingerprint must be kept consistent for every future APK release. Do not generate a replacement key for later updates. Keep an encrypted offline backup of the keystore and passwords; never commit them to Git.

The original installed Lexicon APK was signed with an Android Debug certificate. The new Lexora release uses a different permanent signing identity, so the old installed app must be uninstalled before the first Lexora installation. The app's dictionary and functionality are preserved in the new APK, but local app data from the old installation is not migrated.

## Release procedure

1. Configure the four GitHub Actions secrets listed above using the permanent keystore.
2. Confirm the package ID remains `com.lexicon.wordgames`.
3. Push a semantic version tag such as `v1.1.1`.
4. The `Lexora signed release` workflow builds, signs, verifies and publishes the APK, update manifest and SHA-256 digest.
5. The installed Lexora app checks the latest GitHub Release and displays a notice when a newer version is available.

The workflow uses `versionCode = MAJOR * 1,000,000 + MINOR * 1,000 + PATCH`; minor and patch values must each remain below 1000, and every release must have a higher versionCode than the previous one.

## Verification before distribution

Before installing a release, verify the APK signature, package ID, versionCode, versionName, launcher icon, app label and dictionary assets. Compare all dictionary data files with the original APK to ensure they remain unchanged. Test the app on the target Android device before treating a release as production-ready.
