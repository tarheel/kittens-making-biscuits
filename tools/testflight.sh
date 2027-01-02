#!/usr/bin/env bash
# Builds the iPhone and iPad app for TestFlight, on a Mac with Xcode, and checks the package.
#
#   tools/testflight.sh             build and check only: nothing goes to Apple
#   tools/testflight.sh --upload    then send it to App Store Connect, where TestFlight picks it up
#
# APPLE_TEAM_ID is needed for --upload. Without it a build is not signed, which is enough for the checks.
set -euo pipefail
cd "$(dirname "$0")/.."

die() { echo "error: $*" >&2; exit 1; }
upload=
case "${1:-}" in
  "") ;;
  --upload) upload=1 ;;
  *) die "usage: tools/testflight.sh [--upload]" ;;
esac
[[ -z $upload || -n ${APPLE_TEAM_ID:-} ]] || die "set APPLE_TEAM_ID to upload"
[[ -z $upload || -z $(git status --porcelain) ]] || die "commit your changes first, so that the build can be traced to them"

# Two numbers, day and time of day in UTC: each build's has to be higher than the last's.
build="$(date -u +%Y%m%d).$((10#$(date -u +%H%M)))"
out=$(mktemp -d "${TMPDIR:-/tmp}/biscuits.XXXXXX")
archive=$out/Biscuits.xcarchive

npm ci
npm run app

if [[ -n ${APPLE_TEAM_ID:-} ]]; then
  signing=(DEVELOPMENT_TEAM="$APPLE_TEAM_ID")
  [[ -z $upload ]] || signing+=(-allowProvisioningUpdates)
else
  signing=(CODE_SIGNING_ALLOWED=NO)
fi
xcodebuild archive -quiet -project ios/App/App.xcodeproj -scheme App -configuration Release \
  -destination "generic/platform=iOS" -archivePath "$archive" CURRENT_PROJECT_VERSION="$build" "${signing[@]}"

# What App Store Connect turns away or asks about, looked at here first.
app=$(find "$archive/Products/Applications" -maxdepth 1 -name '*.app')
plist=$app/Info.plist
get() { /usr/libexec/PlistBuddy -c "Print :$1" "$plist" 2>/dev/null; }
problems=0
problem() { echo "  problem: $*"; problems=$((problems + 1)); }

echo "$(get CFBundleDisplayName) $(get CFBundleShortVersionString) ($(get CFBundleVersion)), $(get CFBundleIdentifier), $(du -sh "$app" | cut -f1)"
[[ $(get CFBundleVersion) == "$build" ]] || problem "the build number is not $build"
[[ $(get ITSAppUsesNonExemptEncryption) == false ]] || problem "no answer about encryption (ITSAppUsesNonExemptEncryption)"
[[ -n $(find "$app" -name PrivacyInfo.xcprivacy) ]] || problem "no privacy manifest"
[[ -f $app/Assets.car ]] || problem "no asset catalog, so no icon"
[[ -n $(get CFBundleIcons:CFBundlePrimaryIcon:CFBundleIconName) ]] || problem "no app icon"
[[ -s $app/public/index.html ]] || problem "the page is missing"
[[ -s $app/public/snd/tap.mp3 ]] || problem "the sounds are missing"
echo "archive: $archive"
((problems == 0)) || die "$problems to fix before this can go to TestFlight"

if [[ -z $upload ]]; then
  echo "ready; nothing was sent to Apple"
  exit 0
fi

cat > "$out/export.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>method</key><string>app-store-connect</string>
	<key>destination</key><string>upload</string>
	<key>signingStyle</key><string>automatic</string>
	<key>teamID</key><string>$APPLE_TEAM_ID</string>
	<key>manageAppVersionAndBuildNumber</key><false/>
	<key>uploadSymbols</key><true/>
</dict>
</plist>
PLIST
xcodebuild -exportArchive -archivePath "$archive" -exportOptionsPlist "$out/export.plist" \
  -exportPath "$out/export" -allowProvisioningUpdates
echo "sent; Apple takes a few minutes to process it before TestFlight shows it"
