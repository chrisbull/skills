---
name: mobile-router
description: 'Use when the task involves a mobile app or mobile feel: iOS, iPhone, iPad, Swift, SwiftUI, Swift concurrency, Xcode, Expo, React Native, native feel, gestures, swipe, drag, bottom sheets, haptics, Liquid Glass, app icons, on-device Apple models, or making a web app feel native on a phone. Picks the right specialised mobile skill.'
---

# Mobile router

Routes iOS, Swift, Expo and React Native work, and native-feel polish, to one specialised skill.

## How to use

1. Pick the row that best fits the task. Prefer one skill; take a second only when the task clearly spans two jobs.
2. These member skills are hidden from the skill list, so the Skill tool can't load them. Read the chosen SKILL.md with the Read tool and follow it as if it were loaded; resolve relative references (references/, scripts/) against that skill's folder.
3. Paths containing `*` are globs. Resolve them with `ls -d <path> | sort -V | tail -1` and use the newest version. The user can also type `/ecc:<name>` (ecc paths) or `/oh-my-claudecode:<name>` (omc paths) to run those directly.
4. If no row fits, say so and carry on without a member skill.

## React Native & Expo

Default for app structure and data: ecc:react-native-patterns. For performance and native modules: react-native-skills. For animation: animate-expo.

| Skill | Use when | Path |
|---|---|---|
| RN patterns (`ecc:react-native-patterns`) | Expo Router navigation, state, TanStack Query, lists, styling | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/react-native-patterns/SKILL.md` |
| RN best practices (`react-native-skills`) | List performance, native modules, Expo performance work | `~/.config/skillshare/skills/_vercel-agent-skills/skills/react-native-skills/SKILL.md` |
| Animate Expo (`animate-expo`) | Building animations in React Native or Expo | `~/.config/skillshare/skills/_emilkowalski-skills/skills/animate-expo/SKILL.md` |

## Swift & SwiftUI

Default for SwiftUI views and state: ecc:swiftui-patterns. For general Swift style and Swift 6 safety: write-swift.

| Skill | Use when | Path |
|---|---|---|
| SwiftUI patterns (`ecc:swiftui-patterns`) | SwiftUI views, @Observable state, navigation, performance | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/swiftui-patterns/SKILL.md` |
| Write Swift (`write-swift`) | Writing modern Swift: value types, data-race safety, idioms | `~/.config/skillshare/skills/_emilkowalski-skills/skills/write-swift/SKILL.md` |
| Swift 6.2 concurrency (`ecc:swift-concurrency-6-2`) | Adopting Swift 6.2 approachable concurrency and @concurrent | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/swift-concurrency-6-2/SKILL.md` |
| Actor persistence (`ecc:swift-actor-persistence`) | Thread-safe cached persistence in Swift using actors | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/swift-actor-persistence/SKILL.md` |
| Swift DI testing (`ecc:swift-protocol-di-testing`) | Mocking file system or network in Swift tests via protocols | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/swift-protocol-di-testing/SKILL.md` |
| On-device models (`ecc:foundation-models-on-device`) | Apple FoundationModels on-device LLM features, iOS 26+ | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/foundation-models-on-device/SKILL.md` |

## Native feel, Apple design & gestures

Default for Apple-style design and motion: apple-design. For finger-tracking interactions: gestures.

| Skill | Use when | Path |
|---|---|---|
| Apple design (`apple-design`) | Apple's interface and fluid-motion approach, translated for the web | `~/.config/skillshare/skills/_emilkowalski-skills/skills/apple-design/SKILL.md` |
| Gestures (`gestures`) | Drag, swipe and sheet interactions that track the finger | `~/.config/skillshare/skills/_emilkowalski-skills/skills/gestures/SKILL.md` |
| Mobile native web (`mobile-native`) | Making a web app feel native on a phone (CSS, meta tags) | `~/.config/skillshare/skills/_emilkowalski-skills/skills/mobile-native/SKILL.md` |
| Responsive layout (`antislop-layoutmobile`) | Layouts that reflow from phone to desktop | `~/.config/skillshare/skills/_anti-slop/skills/antislop-layoutmobile/SKILL.md` |
| Liquid Glass (`ecc:liquid-glass-design`) | iOS 26 Liquid Glass UI in SwiftUI, UIKit or WidgetKit | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/liquid-glass-design/SKILL.md` |
| iOS icons (`ecc:ios-icon-gen`) | Generating icon imagesets for Xcode from SF Symbols or Iconify | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/ios-icon-gen/SKILL.md` |
