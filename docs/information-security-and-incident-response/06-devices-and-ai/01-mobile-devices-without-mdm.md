---
title: "Field phones and tablets: baselining, vetting apps and responding without MDM"
course: information-security-and-incident-response
topic: devices-and-ai
order: 1
video: {type: mixed, youtube: null}
sources:
  - ProSit 06 brief, items 2 and 3 and part 1 tasks P1 to P5 (checking only, not quoted; scenario, devices, incidents and numbers not reused)
  - ProSit 06 lab guide, Parts 1 to 4 (adb logical collection without root, USB debugging changes the device, signer check with apksigner, MobSF and OWASP MASVS, mobile playbooks in PICERL form); scripts, rules, drills, playbook outlines and worked playbook not reused
  - nvlpubs.nist.gov NIST.SP.800-124r2.pdf (May 2023; section 4.2.1 EMM capabilities incl. detect changes to the approved configuration baseline, disable debugging or developer mode, remote lock and wipe, and most organisations will not need all of them; 4.2.2 restrict app stores and sideloading, keep an inventory of installed apps)
  - nvlpubs.nist.gov NIST.SP.800-101r1.pdf (May 2014; logical extraction over USB may modify data; section 4.3 isolation, remote wipe by command, airplane mode and power off each with drawbacks)
  - nvlpubs.nist.gov NIST.SP.800-61r3.pdf (April 2025; RS.AN-07 collect incident data and preserve integrity and provenance; RS.AN-08 look for signs on other potential targets; RC.RP-05 check restored assets before production use)
  - attack.mitre.org T1660 Phishing (smishing, small screens, mitigations M1058 and M1011), T1453, T1626.001, T1517; content v20.2
  - source.android.com asb-overview (monthly, first Monday; November 2026 bulletin published 2 November 2026, patch levels 2026-11-01 and 2026-11-05) and security/features/apksigning (self-signed certificates, no CA verification)
  - developer.android.com tools/adb (pm list packages -3 third-party, -i installer; RSA key prompt), tools/dumpsys, tools/apksigner (build tools 24.0.3 and higher), studio/debug/dev-options (tap Build number seven times)
  - support.google.com/android/answer/6160491 Find Hub (to secure or erase, the device needs power, mobile data or Wi-Fi, a Google Account, Find Hub on, visible on Google Play; after a factory reset it is no longer in Find Hub)
  - support.google.com/googleplay/android-developer/answer/9842756 Play App Signing (Google manages the app signing key and signs the APKs delivered to users)
  - stopstalkerware.org home page (definition quoted) and stalkerware-detection-removal-and-prevention (removal may be detected by the abuser, safety plan with a survivor assistance programme on a safer device, deleting it deletes evidence)
  - docs.mvt.re (Further reading only); mas.owasp.org MASVS (eight control groups)
  - f-droid.org Binary Eye 1.77.4 (versionCode 189) APK and index-v1 signer field, downloaded 30 December 2026; openssl fallback run on it (subject and SHA-256 fingerprint in the lesson are real output); androguard digest matched the index; apksigner not run (no Java), adb not run (no phone), so those outputs are illustrative
  - Cyber 02-03, 06-01, 08-02; this course's 01-03, 02-02 (linked, not repeated)
---

# Field phones and tablets: baselining, vetting apps and responding without MDM

## What you'll learn

What mobile device management would do, and how to do the useful parts by hand: record a device's known-good state, vet apps, and plan for a device that is tricked, lost or watched. The lab reads your own Android phone with `adb`.

## Before you start

[Baselines and logging](../02-knowing-what-you-have/02-baselines-and-logging.md) does the baseline idea on a laptop. [Incident response plans, playbooks and severity scales](../01-managing-security/03-plans-playbooks-and-severity.md) covers playbooks and Ghana's reporting rules.

## Nine tablets in Teteman

Adwenpa Learning Centre runs after-school classes in Teteman. Gameli Dogbatse owns it; Mensimah Obuobi and Korsi Awudi are the tutors. Pupils share nine Android tablets, swapping every afternoon. The tutors take the register on them, so the attendance app holds every parent's name and number. Over the holidays, games appeared that nobody remembers installing.

At the start of term a parent asks Gameli what is on the tablets her daughter uses, and what happens if one goes missing. He has no software to manage them. Can he answer honestly?

## What MDM would give you

**Mobile device management (MDM)** is software that enrols each device so an administrator can set its rules from one console. NIST's mobile guide, SP 800-124 Rev. 2 (May 2023), lists what management suites (EMM, which include MDM) can do. Across its sections 4.2.1 and 4.2.2,

they can detect changes to the approved baseline, restrict app stores and block sideloading (installing an app from a file), keep an inventory of apps, disable developer mode, and lock or wipe a lost device. Section 4.2.1 adds that most organisations won't need all of its list.

Remote lock and erase come without MDM: Google's Find Hub (formerly Find My Device) does both for a device with a Google account, if it's set up and tested, and the device is powered, online and has Find Hub on. Whoever holds the account can erase it, and after a reset it no longer shows in Find Hub.

By hand, Gameli can check the baseline and the app list at set times, and switch developer options off himself, but he can't enforce any of it between checks.

## A baseline by hand

A **baseline** is a saved record of a device's known-good state, so you can tell later what changed. Gameli's first idea, a photo of each home screen, shows neither where an app came from nor what access it holds. So he listed what to record:

| What | Why |
|---|---|
| Device administrator apps | Can lock or wipe the device and resist removal |
| Accessibility services and notification access | Can read the screen, press buttons and read one-time codes |
| Each app added after the factory, with its installer | A file installer instead of a store means sideloaded |
| Model, Android version, security patch level | Shows which fixes are missing |

MITRE ATT&CK, a public catalogue of attacker techniques, lists the abuse of each kind of special access: Abuse Accessibility Features (T1453), Device Administrator Permissions (T1626.001) and Access Notifications (T1517). A maths game needs none of them.

The **security patch level** is a date. Google publishes an Android Security Bulletin on the first Monday of each month; the November 2026 one came out on 2 November with patch levels 2026-11-01 and 2026-11-05. A tablet showing 2025-06-01 is over a year behind.

Gameli collects and hashes a baseline at set-up, each half-term and whenever something looks wrong; [Logs, evidence, backups and getting back to normal](../../cyber-security-essentials/08-incident-response-and-governance/02-evidence-backups-and-recovery.md) explains how a hash proves a file hasn't changed.

## Vetting an app

Mensimah wants a spelling game; Gameli checks three things.

The permissions. A spelling game might need the microphone, never contacts, SMS or accessibility access.

The source. Google Play, an open-source store such as F-Droid and an APK (the Android app file) from a free-games website are different risks.

The signer. Every Android app is signed with a key, usually the developer's, sometimes the store's. Android accepts self-signed certificates, so a signature proves only that the app came from whoever holds that key. A certificate's **fingerprint** (tools also say digest) is its hash; compare it with one from a source you trust, such as a copy you vetted before.

For deeper questions, the OWASP Mobile Application Security Verification Standard (MASVS) sorts what a secure app should do into eight areas, from MASVS-STORAGE to MASVS-PRIVACY.

## Lab: reading your own phone

Use only your own Android phone. Every command here only reads: don't install, remove or change anything, and don't root the phone (break its built-in limits). Never touch someone else's device; doing so without authority can cross the line in Ghana's [Electronic Transactions Act 2008 (Act 772)](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf), section 130; [Networks and reconnaissance](../../cyber-security-essentials/06-network-security/01-networks-and-reconnaissance.md) explains that and what the [Cybersecurity Act 2020 (Act 1038)](https://csa.gov.gh/resources/cybersecurity_Act_2020%28Act_1038%29.pdf) adds.

Turning on USB debugging changes the device, and NIST lists disabling it as a management control. Note when you turn it on. When you finish, turn it off and revoke USB debugging authorisations in Developer options. Your files list every app you use, so keep them private.

1. Install Google's [Platform Tools](https://developer.android.com/studio/releases/platform-tools) for `adb` (Android Debug Bridge).
2. Tap Build number (often under Settings, About phone) seven times to show Developer options, then turn on USB debugging.
3. Connect by USB and accept the prompt to trust this computer's key, only if it's yours.

```sh
adb devices -l
# getprop reads system properties
adb shell getprop ro.product.model > phone.txt
adb shell getprop ro.build.version.release >> phone.txt
adb shell getprop ro.build.version.security_patch >> phone.txt
# apps and their installers
adb shell pm list packages -3 -i > packages.txt
# dumpsys prints a service's state: here, admin apps
adb shell dumpsys device_policy > admins.txt
# settings get secure reads one protected setting
adb shell settings get secure enabled_accessibility_services > access.txt
adb shell settings get secure enabled_notification_listeners >> access.txt
shasum -a 256 phone.txt packages.txt admins.txt access.txt > SHA256SUMS
```

On Linux use `sha256sum`; on Windows, `certutil -hashfile packages.txt SHA256` for each file.

Illustrative output only (no phone was available to test on):

```text
package:com.example.reader  installer=com.android.vending
package:com.example.mathsgame  installer=com.google.android.packageinstaller
```

`-3` lists third-party (non-system) packages, including some preloads. `com.android.vending` is Google Play; the package installer (names vary) means someone opened an APK file; `installer=null` usually means installed over `adb` or preloaded. Look for admin apps you don't recognise. Notification listeners usually include system apps; look for the others.

Next time, collect into a new folder, check the old files haven't changed with `shasum -a 256 -c SHA256SUMS`, then compare with `diff`. Every new line needs an explanation.

Then check one APK. Download Binary Eye, an open-source barcode scanner, from its [F-Droid page](https://f-droid.org/en/packages/de.markusfisch.android.binaryeye/) to your computer; don't install it on the phone. Run `apksigner verify --print-certs` on it (build tools 24.0.3 or later, which need Java), or without Java read the older v1 signature block with `openssl`:

```sh
unzip -p de.markusfisch.android.binaryeye_189.apk 'META-INF/*.RSA' \
  | openssl pkcs7 -inform DER -print_certs \
  | openssl x509 -noout -subject -fingerprint -sha256
```

Run on 30 December 2026 on version 1.77.4, it gave:

```text
subject=C=UK, ST=ORG, L=ORG, O=fdroid.org, OU=FDroid, CN=FDroid
sha256 Fingerprint=9E:CD:BF:06:77:DD:50:60:9C:76:C2:BA:05:DB:E3:62:23:23:27:B1:0A:1C:37:CD:58:72:29:93:D9:FE:5D:57
```

Use whichever Binary Eye build you get; the signer stays the same. The subject is the certificate's DN (distinguished name): CN is the common name, O the organisation, C the country. F-Droid signed this build itself, and the fingerprint matched the signer in F-Droid's index. An APK signed only with the newer v2 or v3 schemes has no block in `META-INF`, so needs `apksigner`.

## Smishing on staff phones

**Smishing** is phishing by text message; [Phishing and social engineering](../../cyber-security-essentials/02-threats-and-attacks/03-phishing-and-social-engineering.md) covers reading one. MITRE ATT&CK files it under Phishing (T1660). At Adwenpa the prize is the tablets' Google account: whoever has it can erase all nine through Find Hub. A text saying the account will close unless a tutor signs in at a link is aimed at that.

## Responding: three cases

[01-03](../01-managing-security/03-plans-playbooks-and-severity.md) sets out PICERL (Preparation, Identification, Containment, Eradication, Recovery, Lessons learned) and who must be told. NIST's SP 800-61 Rev. 3 adds three points that matter on a device: preserve the integrity of incident data (RS.AN-07), look for signs on other possible targets (RS.AN-08), and check a restored device before use (RC.RP-05).

Preparation for all three: a baseline per tablet, a laptop with `adb`, Find Hub checked as on and tested by locating one tablet, and the Google account protected by more than a password.

A tutor typed the password into a smishing page. Change it from a trusted device and sign out other sessions first. Then save each tablet's state and compare with its baseline, since the account reaches all nine.

A tablet is missing. Lock it through Find Hub at once. Erasing protects the parents' numbers but destroys evidence (NIST SP 800-101 Rev. 1 notes a wipe can be sent by command). If it comes back, isolate it, note what you touched, and collect before looking around.

Korsi messages parents from his own phone, and thinks someone at home is tracking it. Stalkerware, in the Coalition Against Stalkerware's words, can "run hidden in the background, without the affected person knowing or giving their consent". The Coalition warns that removing it may be detected by the abuser and could increase the abuse, that deleting it deletes evidence, and that a safety plan is best made on a safer device with a survivor support service. So Korsi's safety leads: Gameli moves parent messages off that phone and helps him get support, rather than examining it.

Eradication and Recovery end the same way each time: reset or reinstall, take a new baseline and compare before pupils get the device back. If parents' details may have leaked, 01-03's reporting duties apply.

## Back in Teteman

Gameli shows the parent the baselines, approved apps and these three cases, and tells her what he can't do: enforce settings between checks, or see a tablet in a pupil's bag.

## In the course

This came from Information Security Management and Incident Response, the cyber track's course, which the author didn't take. It's written from the course's briefs and lab guides, so it says what students were asked to do, not how it went. Classmates who took it are welcome to correct it.

Students played the security team at a small fictional Ghanaian lender going digital, with no MDM. A late lab asked them to connect an Android test device over `adb` without rooting it, record a hashed baseline and note that USB debugging changes the device, check a requested app's signer with `apksigner` and map findings to OWASP MASVS, and write a mobile playbook in PICERL form.

## Revision

**Key points**

- Management suites enforce baselines and control installs (NIST SP 800-124 Rev. 2). Find Hub can lock or erase a device with a Google account, if set up, online and tested. By hand you can check, but not enforce between checks.
- A baseline records special access, each added app with its installer, and the patch level. Hash every collection.
- Vet an app on its permissions, source and signer. A signature shows which key signed it, not that the signer is trustworthy.
- Save the device's state before touching anything: you can't collect it again after a reset. Check other devices too. With stalkerware, the person's safety leads.

**Definitions**

- **MDM (mobile device management)**: software that enrols devices so an administrator can set rules, see their state and lock or wipe them from one place.
- **Baseline**: a saved, hashed record of a device's known-good state, used to spot changes.
- **Sideloading**: installing an app from a file instead of an app store.
- **Security patch level**: the date on an Android device that says which monthly bulletin's fixes it has.

**Practice questions**

1. A perfume shop in Likpe has two tablets shared by its three counter staff. The owner says baselines are too much work; she'll look when something seems wrong. Argue both sides.

    ??? note "Answer"
        For her: the tablets never leave the shop. Against: with no baseline there's nothing to compare with, and a sideloaded app with accessibility access may never look wrong. A middle way: a baseline at set-up and after any new app.

2. One of the Likpe shop's staff wants a photo-editing app from a website offering a "lite" APK. Its signing fingerprint differs from the same app installed from Google Play. What do you decide?

    ??? note "Answer"
        A mismatch isn't proof of malware: with Play App Signing, Google holds the key that signs what Play delivers, so a developer's own APK can carry a different key and be genuine. But you can't easily tell that from a repackaged copy, and the store copy exists. Use the store, or ask the developer about their keys.

3. One of the shop's tablets comes back from a screen-repair kiosk in Likpe with a device-admin app nobody recognises. The owner wants to reset it at once. Argue both sides and suggest an order of steps.

    ??? note "Answer"
        A reset is quick, likely removes the app, and nobody there can examine it. But it destroys the only record, and the app may already have sent data out. Keep it in airplane mode, save its state and compare with the baseline, change the passwords of accounts on it, then reset and take a new baseline before use.

## Further reading

- NIST, [SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) (May 2023), section 4.2 on management tools
- NIST, [SP 800-101 Rev. 1](https://csrc.nist.gov/pubs/sp/800/101/r1/final), section 4.3 on isolation, and [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- MITRE, [ATT&CK for Mobile](https://attack.mitre.org/matrices/mobile/)
- Google, [Android Security Bulletins](https://source.android.com/docs/security/bulletin/asb-overview), [Find Hub](https://support.google.com/android/answer/6160491), [adb](https://developer.android.com/tools/adb) and [apksigner](https://developer.android.com/tools/apksigner)
- OWASP, [Mobile Application Security Verification Standard](https://mas.owasp.org/MASVS/)
- Coalition Against Stalkerware, [detection, removal and prevention](https://stopstalkerware.org/stalkerware-detection-removal-and-prevention/)
- Amnesty International Security Lab, [Mobile Verification Toolkit](https://docs.mvt.re/en/latest/), for consensual forensic checks
