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

## What this build does (interim, honest)

- TLRPC conference types and requests above are added, including the
  three conference updates in Update dispatch, so conference updates
  parse instead of breaking update processing.
- Call buttons (1:1 and group) show a dialog, then on Start call:
  createConferenceCall version "1.0.0" with the chat or user name,
  send "Soroush Plus call: https://splus.ir/meet/<slug>" to that chat,
  and open the meet link in a chooser so the user joins in the
  official app or browser. Server errors are shown as a toast.
- No fake ringing, no tgcalls, no pretend native call UI.

## Native LiveKit, remaining steps

Not safe in one pass without device proof: LiveKit Android SDK
dependency version compatible with compileSdk 34, Kotlin 1.9 and
Java 17, APK size and arm64 WebRTC libs, a call Activity with mic and
camera permission flow, foreground service and audio routing,
resolve plus join wiring to Room connect with the url and token,
participant rendering, mute and camera toggles, leave and discard,
and incoming-call detection from updates. The signaling half is now
in the app, so the native step is SDK plus UI only.

WebView route: web.splus.ir needs its own login session, the app
session does not transfer, so in-app WebView calling would ask for a
second login. The meet link chooser avoids that.
