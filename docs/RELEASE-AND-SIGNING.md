# Lexora release, updates and signing

Repository: `Starfire-ai/Lexicon-Android`  
Default branch: `main`  
Source input: `lexicon-playstore-1.zip`

## Distribution design

Lexora has two distribution channels, built from the same tagged source and signed with the same app-signing identity:

1. **Google Play:** the release workflow builds a signed Android App Bundle (AAB). Once the Play publishing credentials and package ID are configured, the workflow can upload it to the Play internal track. Play then delivers updates through its normal update mechanism.
2. **Direct APK:** the workflow signs a release APK and publishes it with `latest.json` and a SHA-256 digest on the matching GitHub Release. The Android app must still implement a version check against `latest.json`, present the update, download the APK, verify its SHA-256, and launch Android's package installer. Android requires the user's installation approval; an ordinary app cannot silently install APKs.

Both channels must use the same package/application ID. A Play installation and a direct APK installation can update one another only when their installed signing certificates are compatible and the versionCode increases.

## Permanent signing identity — do not rotate

The release workflow expects these repository Actions secrets:

- `ANDROID_KEYSTORE_BASE64`: Base64-encoded permanent Java keystore.
- `ANDROID_KEYSTORE_PASSWORD`: keystore password.
- `ANDROID_KEY_ALIAS`: signing-key alias.
- `ANDROID_KEY_PASSWORD`: private-key password.
- `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`: optional service-account JSON for Play publishing.

**Critical:** recover and use the exact keystore that signed the first Lexora APK intended for users. A newly generated key will not update installations signed by a different key. Compare the APK's signer SHA-256 certificate fingerprint with the keystore certificate before publishing. Keep an encrypted offline backup of the keystore and passwords in a separate secure location; never commit the keystore, passwords, service-account JSON, or private keys to Git.

For cross-channel updates, configure Play App Signing to use the same existing app-signing key when enrolling the app. Do not let Play generate a different app-signing key if direct APKs are expected to update Play-installed copies (and vice versa). The workflow's AAB must be signed with the key accepted by Play for the chosen enrollment configuration.

## Release procedure

1. Confirm the permanent signing key and all required Actions secrets are configured.
2. Confirm the application ID is unchanged and the app's versionCode/versionName can be safely patched by the workflow.
3. Push a semantic version tag such as `v1.0.1`.
4. The `Lexora signed release` workflow builds, signs, verifies, and publishes the APK, AAB, update manifest, and digest.
5. If the Play service-account secret is configured and the package ID is set in the workflow, the AAB is uploaded to the internal track.

The workflow uses `versionCode = MAJOR * 1,000,000 + MINOR * 1,000 + PATCH`; therefore every release must use increasing semantic versions and minor/patch values below 1000.

## Remaining app-side integration

Publishing `latest.json` is the server side of direct updates, not the in-app updater itself. The current repository stores the application source inside a ZIP archive. The app still needs a native Android update component that:

- checks the manifest on app launch or on a user-selected schedule;
- compares packageName and versionCode;
- shows release notes and asks before downloading;
- downloads over HTTPS and verifies the manifest SHA-256;
- invokes Android's Package Installer / PackageInstaller flow;
- handles install permission, cancellation, and failure cleanly.

Play's in-app update API should be integrated separately for Play-installed copies. The app should identify its install source and route Play installs through Play Core while direct installs use the GitHub manifest. No app-side updater is added by this repository configuration alone.

## Safety gates

Do not publish a public release until the current APK signer fingerprint, permanent keystore, application ID, Play App Signing enrollment, and versionCode have been verified. If the existing local signing key is lost, already-installed copies signed by it cannot be updated in place with a replacement key; users would need an uninstall/reinstall or a separately planned migration.
