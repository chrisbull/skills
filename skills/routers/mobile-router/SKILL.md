---
name: mobile-router
description: Use when requested by name, for a mobile specialist gap, or for mobile without Mega Pack.
---

# Mobile router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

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
