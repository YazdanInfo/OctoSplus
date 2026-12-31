# OctoSplus

OctoSplus is an Android client for [Soroush Plus](https://soroushplus.com), built on [OctoGram](https://github.com/OctoGramApp/OctoGram) and retargeted to the Soroush Plus network.

Package: `io.github.yazdaninfo.octosplus`
License: GNU General Public License v2.0, same as OctoGram. See [LICENSE](LICENSE).

This is an unofficial client. It is not made by Soroush Plus or OctoGram.

## Download

Every build publishes direct files on the [Releases page](https://github.com/YazdanInfo/OctoSplus/releases):

- `OctoSplus.apk`: install directly.
- `OctoSplus.apkm`: install with APKMirror Installer or SAI.

Builds are arm64-v8a only. If Android refuses to install over an older build because the signature changed, uninstall the old build first. Uninstalling removes the saved login.

## What works

- Login with a Soroush Plus account, chats, groups and channels load
- Sending and receiving text, photos, files, voice and media
- Upload and download through the Soroush Plus media servers
- Bots, inline keyboards and mini apps with the Soroush webview bridge
- Reactions, polls, stickers, folders, topics and stories
- Up to 20 accounts, each with its own session
- Restricted groups: copy text, take screenshots and save GIFs on the client side
- Message translation through Google Translate
- Theme links: `splus.ir/addtheme`, `t.me/addtheme`, `tg://addtheme` and local `.attheme` files
- Soroush Plus Pro state, name and profile colors for Pro accounts
- Deep links on `splus.ir` open inside the app

## Known limits

- Voice and video calls use LiveKit on Soroush Plus, which is not implemented yet. Call buttons open Soroush Plus web instead of pretending to work.
- Some Soroush Plus services are not in yet: Vitrin, Postchin, wallet, bills, shop, Timeline and monetization.
- Profile color changes need a Pro account. The server rejects them for free accounts.
- Saved Messages topics are local cache only. The server has no saved-dialogs function.
- Premium and custom emoji packs are disabled. Soroush Plus does not have them.
- Notifications use a persistent connection. There is no FCM push.
- Secret chats, Nearby, Passport, boosts, gifts and Telegram payments are hidden. Soroush Plus does not support them.

## How it is built

There is one workflow: [.github/workflows/octosplus-build.yml](.github/workflows/octosplus-build.yml).

It pins OctoGram at a known commit, applies every OctoSplus change as patches inside the runner, verifies the patches, compiles the arm64 APK, wraps the same app as APKM, and publishes both files as a GitHub Release.

Modes:

- `build`: compile the debug APK and APKM, publish a release. Pushing a change to the workflow file starts this automatically.
- `inspect`: apply and verify patches only, no compile.
- `release`: compile a signed release build. Signing keys come only from GitHub secrets, never from the repo.

Research notes, feature matrix and patch history live in [octosplus/](octosplus/).

## Credits

- [OctoGram](https://github.com/OctoGramApp/OctoGram): the client this is based on.
- [SPlusthon](https://github.com/shayanheidari01/SPlusthon): protocol research for Soroush Plus, layer 182.
- Telegram Android: the original open-source client underneath both.
