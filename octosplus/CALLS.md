# OctoSplus calls research

Date: 2026-12-31. Sources: spluslib 3.0.1 from PyPI (generated TL plus
client code, read in full for call methods), SPlusthon 1.1.4, official
Soroush Plus APK 8.3.0.0 decompile in ~/workspace/splus-decompile,
pinned OctoGram a21de1c9 TLRPC.java and VoIPHelper.java.

## How Soroush Plus calls actually work

Calls are LiveKit conferences, not tgcalls and not Telegram phone.*
signaling. The official APK bundles the LiveKit Android SDK
(io.livekit.android, livekit.org.webrtc) and the signaling is a custom
MTProto namespace: conference.*. The phone.* constructors in SPlusthon
(requestCall 0x42ff96ed, acceptCall 0x3bd2b4a0, discardCall 0xb2cbc1c0)
are inherited Telegram schema; no evidence the SPlus server or official
app uses them for calls. Do not send them.

Flow, from spluslib client code that joins real calls:

1. conference.createConferenceCall 0x350ba3bd
   flags, version string (web client sends "1.0.0"), random_id long,
   name string flag 1. Returns conferenceCreated 0x4c403063 with slug.
   Meet link is https://splus.ir/meet/<slug>.
2. conference.resolveConferenceCall 0x3af930b4, slug string.
   Returns conference.ConferenceCall 0x278e3ae9: conference object,
   participants vector, participants_next_offset, chats, users.
   Conference object is conferenceCall 0xf36441d5: flags, id long,
   access_hash long, seq, start_time, version, name flag 1, slug,
   owner peer.
3. conference.joinConferenceCall 0x2b04c211, version string,
   inputConferenceCall 0xb2264016 (id, access_hash). Returns Updates
   containing updateConferenceCall 0xa7ff4ab2 (conference) and
   updateConferenceCallConnection 0x9addabd6 (url string, token
   string). The url and token are the LiveKit server URL and access
   token. Scan all updates, order varies, connection update can come
   second.
4. Connect LiveKit Room with url and token, publish mic and camera.
5. conference.leaveConferenceCall 0xe5f83a5e and
   conference.discardConferenceCall 0x51620842, inputConferenceCall.
   Participant updates: updateConferenceCallParticipant 0x925fec07
   (inputConferenceCall, participants vector of conferenceParticipant
   0x814ba431 peer plus id string, seq).
   Moderation: mute 0xd9a6240f, remove 0x2d3e2518, ban 0x799a53fc,
   unban 0xadd30f09, getActive 0xc3f93e37, getConferenceCall
   0x78ba8198, setRating 0xc695c533.

There is no separate 1:1 ringing request in evidence. A 1:1 call is a
conference whose meet link is sent to the other person; the official
app presumably also surfaces incoming conferences through updates or
push, which is not mapped yet. Incoming-call ringing inside OctoSplus
needs a live capture: start a call to the account from the official
app and read the updates in logs.

## What this build does (native, device proof pending)

- TLRPC conference types and requests above are added, including the
  three conference updates in Update dispatch, so conference updates
  parse instead of breaking update processing.
- Call buttons (1:1 and group) show a confirm dialog, then on Start
  call: createConferenceCall version "1.0.0" with the chat or user
  name, send "Soroush Plus call: https://splus.ir/meet/<slug>" to
  that chat, resolve the slug, joinConferenceCall, scan the returned
  Updates for updateConferenceCallConnection url and token, and open
  the native call screen. The meet link is only the invitation
  transport for the other side.
- Meet links opened in OctoSplus (deep link, and in-chat tap if it
  routes through LaunchActivity) resolve and join natively the same
  way. Logged-out taps get a toast and the login flow continues.
- Native call screen: SplusCallActivity plus SplusCallService
  foreground service, LiveKit Room connect with the url and token,
  mic and camera publish, one remote video tile plus local preview,
  mute, camera, speaker and leave controls, runtime permission flow
  (mic required, camera optional), leaveConferenceCall on leave.
  The url and token are never logged.
- Meet link fallback stays: if resolve, join, the connection update
  or Room connect fails, a dialog offers opening the meet link in
  the official app or browser instead. It is a fallback, not the
  call flow.
- No fake ringing, no tgcalls. Incoming-call ringing is still not
  mapped: no ringing update is in evidence, so nothing rings until
  a live capture from an official-app call shows how incoming
  conferences surface.

## Native LiveKit SDK choice

LiveKit Android 2.10.0 plus explicit kotlinx-coroutines-android
1.6.0. 2.10.0 is the newest release that fits the pinned build
(compileSdk 34, Kotlin 1.9, Java 17, minSdk 21); 2.11.0 and newer
need compileSdk 35 by AAR metadata. The official APK bundles
2.22.0, and both default to LiveKit protocol v13, so the older
client should speak to the same server. If 2.10.0 joins but media
misbehaves, fallback is compileSdk 35 plus 2.22.0. Expect the arm64
APK to grow roughly 6 to 10 MB; the build log lists the APK size
and greps the APK for liblkjingle to prove the native lib shipped.

Known v1 limits: one remote video renderer (last subscribed wins in
group calls), no incoming ringing, no screen share, no
discard-for-everyone button, no PiP, no participant list UI.

Remaining proof is device only: build green, 1:1 voice and video
against the official app both directions, meet link tap in chat
and from outside, group call, permission denied paths, background
during call, release (R8) smoke, and a log check that no url or
token appears. Join version string "1.0.0" comes from the web
client; if join errors, the official app version string is next.

WebView route: web.splus.ir needs its own login session, the app
session does not transfer, so in-app WebView calling would ask for a
second login. Native join avoids that.

## Direct ringing, no meet link (2027-01-01)

Yazdan order: no meet link creation or message, fully direct call
plus ringing. Evidence check first: the conference namespace in
spluslib 3.0.1 has exactly 13 functions (create, resolve, join,
leave, discard, getActive, getConferenceCall, mute, remove, ban,
unban, getBanned, setRating). There is no invite, ring or
add-participant function. phone.* requestCall and friends exist in
schema as inherited Telegram types with no evidence the SPlus
server or official app uses them, and the official APK decompile
shows LiveKit GroupCallService plus legacy VoIPService, with no
conference constructor ids in plain Java. Device logs show only
createConferenceCall sent, no incoming conference update yet.

Closest real route implemented, no meet link text anywhere:
- Caller: call button starts immediately, no confirm dialog, no
  message sent to the chat. Create conference, resolve, join,
  native call screen with url and token from the connection
  update.
- Callee ringing: updateConferenceCall updates are hooked in
  MessagesController and ring with Accept and Decline, and
  conference.getActiveConferenceCalls 0xc3f93e37 (limit, offset,
  returns activeConferenceCalls 0x98ec9d82) is checked on every
  LaunchActivity resume. Own conferences and conferences owned by
  self never ring. Accept joins by slug natively, Decline sends
  leaveConferenceCall.
- Meet deep links opened from outside still join natively. The
  meet link fallback dialog is removed, failures toast only.

Unproven until device test: whether the server pushes
updateConferenceCall to the callee or lists the call in
getActiveConferenceCalls for the callee, since no server invite
primitive exists in evidence. If neither surfaces, the next route
is a live capture of an official-app incoming call to map the
real ringing update or push payload.
