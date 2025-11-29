#!/bin/bash

# Setup script to integrate the Android native module into the React Native app

RN_DIR="cuddly-goggles"
MODULE_DIR="fluffy-parakeet"
ANDROID_DIR="$RN_DIR/android"

echo "=================================================="
echo "ClarifAI-Final: Android Integration Setup"
echo "=================================================="

# 1. Check if Android project exists
if [ ! -d "$ANDROID_DIR" ]; then
    echo "❌ Error: '$ANDROID_DIR' directory not found."
    echo "   The React Native Android project has not been generated yet."
    echo ""
    echo "   Please run the following commands to generate it:"
    echo "   1. cd $RN_DIR"
    echo "   2. npx react-native upgrade (or 'npx react-native init' in a new folder and copy src)"
    echo "   3. Return to the root and run this script again."
    exit 1
fi

echo "✅ Android project found."

# 2. Copy Native Java/Kotlin Files
DEST_JAVA="$ANDROID_DIR/app/src/main/java/com/misinfooverlay"
SRC_JAVA="$MODULE_DIR/android/app/src/main/java/com/misinfooverlay"

echo "📂 Copying native module source code..."
mkdir -p "$DEST_JAVA"
cp -r "$SRC_JAVA/"* "$DEST_JAVA/"
echo "   -> Copied files to $DEST_JAVA"

# 3. Copy Resources (Layouts)
DEST_RES="$ANDROID_DIR/app/src/main/res"
SRC_RES="$MODULE_DIR/android/app/src/main/res"

echo "📂 Copying resources..."
mkdir -p "$DEST_RES/layout"
cp "$SRC_RES/layout/floating_button.xml" "$DEST_RES/layout/"
echo "   -> Copied floating_button.xml"

mkdir -p "$DEST_RES/values"
cp "$SRC_RES/values/strings.xml" "$DEST_RES/values/overlay_strings.xml"
echo "   -> Copied strings.xml as overlay_strings.xml"
cp "$SRC_RES/values/styles.xml" "$DEST_RES/values/overlay_styles.xml"
echo "   -> Copied styles.xml as overlay_styles.xml"

# Note: We are not overwriting strings.xml to avoid breaking the main app.
# User needs to merge manually if needed, but the module might use hardcoded strings or we should append.
# For now, we'll skip strings.xml automated copy to be safe, or append if we were smarter.
# Let's just print instructions.

echo "=================================================="
echo "✅ File copy complete."
echo "=================================================="
echo "⚠️  MANUAL STEPS REQUIRED ⚠️"
echo ""
echo "You must edit the following files in '$ANDROID_DIR' to finish the integration:"
echo ""
echo "1. Edit 'android/app/src/main/AndroidManifest.xml':"
echo "   Add these permissions inside <manifest>:"
echo "     <uses-permission android:name=\"android.permission.SYSTEM_ALERT_WINDOW\" />"
echo "     <uses-permission android:name=\"android.permission.POST_NOTIFICATIONS\" />"
echo "     <uses-permission android:name=\"android.permission.FOREGROUND_SERVICE\" />"
echo "     <uses-permission android:name=\"android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION\" />"
echo ""
echo "   Add these entries inside <application>:"
echo "     <service android:name=\"com.misinfooverlay.OverlayService\""
echo "              android:enabled=\"true\""
echo "              android:exported=\"false\""
echo "              android:foregroundServiceType=\"mediaProjection\" />"
echo "     <activity android:name=\"com.misinfooverlay.ProjectionActivity\""
echo "               android:enabled=\"true\""
echo "               android:exported=\"false\""
echo "               android:excludeFromRecents=\"true\""
echo "               android:theme=\"@style/Theme.AppCompat.Transparent.NoActionBar\" />"
echo ""
echo "2. Edit 'android/app/build.gradle':"
echo "   Ensure these dependencies exist:"
echo "     implementation 'androidx.core:core-ktx:1.13.1'"
echo "     implementation 'androidx.appcompat:appcompat:1.7.0'"
echo "     implementation 'com.google.android.material:material:1.12.0'"
echo ""
echo "3. Register the Package in 'MainApplication.kt' (or .java):"
echo "   Import the package:"
echo "     import com.misinfooverlay.RNOverlayPackage"
echo ""
echo "   Add to getPackages():"
echo "     packages.add(RNOverlayPackage())"
echo "     // or in the list: RNOverlayPackage()"
echo ""
echo "=================================================="
echo "Done! After these steps, run 'yarn android' in '$RN_DIR'."
