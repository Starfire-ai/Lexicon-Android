#!/usr/bin/env python3
"""Configure Android versioning and the user-approved native APK updater."""
from pathlib import Path
import os, re

version = os.environ.get("LEXORA_VERSION", "1.3.0")
parts = version.split(".")
if len(parts) != 3 or not all(x.isdigit() for x in parts):
    raise SystemExit("Version must be MAJOR.MINOR.PATCH.")
major, minor, patch = map(int, parts)
if minor >= 1000 or patch >= 1000:
    raise SystemExit("MINOR and PATCH must be below 1000.")
version_code = major * 1_000_000 + minor * 1_000 + patch

gradle = Path("android/app/build.gradle")
s = gradle.read_text(encoding="utf-8")
s, a = re.subn(r"(?m)^(\s*versionCode\s+)\d+", lambda m: m.group(1) + str(version_code), s, count=1)
s, b = re.subn(r'(?m)^(\s*versionName\s+)"[^"]*"', lambda m: m.group(1) + '"' + version + '"', s, count=1)
if a != 1 or b != 1:
    raise SystemExit("Could not safely set Android versionCode/versionName.")
gradle.write_text(s, encoding="utf-8")

app_src = Path("android/app/src/main")
java_dir = app_src / "java/com/lexicon/wordgames"
java_dir.mkdir(parents=True, exist_ok=True)
plugin = r'''package com.lexicon.wordgames;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import androidx.core.content.FileProvider;
import com.getcapacitor.*;
import com.getcapacitor.annotation.*;
import java.io.*;
import java.net.*;
import java.security.MessageDigest;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
@CapacitorPlugin(name = "LexoraUpdater")
public class LexoraUpdaterPlugin extends Plugin {
  private final ExecutorService worker = Executors.newSingleThreadExecutor();
  @PluginMethod
  public void downloadAndInstall(PluginCall call) {
    String url = call.getString("url"), expected = call.getString("sha256");
    if (url == null || !url.startsWith("https://") || expected == null || !expected.matches("(?i)[a-f0-9]{64}")) { call.reject("Invalid update details."); return; }
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && !getContext().getPackageManager().canRequestPackageInstalls()) {
      Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getContext().getPackageName()));
      getActivity().startActivity(settings); call.reject("Allow Lexora to install updates, then tap Check for updates again."); return;
    }
    worker.execute(() -> {
      File apk = null;
      try {
        URLConnection connection = new URL(url).openConnection();
        connection.setConnectTimeout(20000); connection.setReadTimeout(60000);
        connection.setRequestProperty("User-Agent", "Lexora-Android-Updater");
        apk = new File(getContext().getFilesDir(), "updates/Lexora-update.apk");
        File parent = apk.getParentFile(); if (!parent.exists() && !parent.mkdirs()) throw new IOException("Cannot create update folder.");
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (InputStream in = connection.getInputStream(); FileOutputStream out = new FileOutputStream(apk)) {
          byte[] buffer = new byte[16384]; int n;
          while ((n = in.read(buffer)) != -1) { digest.update(buffer, 0, n); out.write(buffer, 0, n); }
          out.getFD().sync();
        }
        StringBuilder actual = new StringBuilder();
        for (byte value : digest.digest()) actual.append(String.format("%02x", value));
        if (!actual.toString().equalsIgnoreCase(expected)) throw new SecurityException("Downloaded update failed its SHA-256 check.");
        Uri uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", apk);
        Intent install = new Intent(Intent.ACTION_VIEW);
        install.setDataAndType(uri, "application/vnd.android.package-archive");
        install.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
        getContext().startActivity(install); call.resolve();
      } catch (Exception error) { if (apk != null) apk.delete(); call.reject("Update failed: " + error.getMessage(), error); }
    });
  }
}
'''
(java_dir / "LexoraUpdaterPlugin.java").write_text(plugin, encoding="utf-8")
xml_dir = app_src / "res/xml"
xml_dir.mkdir(parents=True, exist_ok=True)
(xml_dir / "lexora_file_paths.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<paths xmlns:android="http://schemas.android.com/apk/res/android"><files-path name="lexora_updates" path="updates/" /></paths>\n', encoding="utf-8")
manifest = app_src / "AndroidManifest.xml"
m = manifest.read_text(encoding="utf-8")
if "android.permission.REQUEST_INSTALL_PACKAGES" not in m:
    m = m.replace("<application", '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />\n    <application', 1)
provider = '''        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="com.lexicon.wordgames.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/lexora_file_paths" />
        </provider>'''
if "androidx.core.content.FileProvider" not in m:
    m = m.replace("</application>", provider + "\n    </application>", 1)
manifest.write_text(m, encoding="utf-8")
activities = list((app_src / "java").rglob("MainActivity.java"))
if len(activities) != 1:
    raise SystemExit("Could not uniquely locate MainActivity.java.")
main = activities[0]
code = main.read_text(encoding="utf-8")
if "LexoraUpdaterPlugin" not in code:
    if "import com.getcapacitor.BridgeActivity;" not in code:
        raise SystemExit("MainActivity does not match the expected Capacitor structure.")
    code = code.replace("import com.getcapacitor.BridgeActivity;", "import com.getcapacitor.BridgeActivity;\nimport com.lexicon.wordgames.LexoraUpdaterPlugin;", 1)
    code = code.replace("public class MainActivity extends BridgeActivity {", "public class MainActivity extends BridgeActivity {\n    @Override\n    public void onCreate(android.os.Bundle savedInstanceState) {\n        registerPlugin(LexoraUpdaterPlugin.class);\n        super.onCreate(savedInstanceState);\n    }", 1)
    main.write_text(code, encoding="utf-8")
print(f"Android package configured: {version} (versionCode {version_code}); native updater registered.")
