# OctoSplus compatibility: constructor sweep integration

Date: 2026-12-31. Base: OctoGram a21de1c9, TLRPC.java layer 181,
advertised as 182. SPlus schema: SPlusthon 1.1.4 generated types and
functions. Rule for this pass, in Yazdan words: fix first, alternative
route second, gate last.

## Counts

Requests, pinned TLRPC.java against SPlusthon functions:

| Class | Count |
|---|---:|
| identical | 270 |
| flags or fields differ | 24 |
| missing on SPlus | 254 |
| extra on SPlus | 69 |
| pinned total | 548 |
| SPlus total | 363 |

Of the 24 differing requests, 7 were already schema patched in the
workflow YAML: messages.editMessage, messages.forwardMessages,
messages.getMessages, messages.search, messages.sendMedia,
messages.sendMessage, updates.getDifference. This pass patched the
other 17, so no differing request is left unpatched.

Parser types, pinned TLRPC.java against SPlusthon types:

| Class | Count |
|---|---:|
| identical | 1033 |
| identical wire, bool bit or rename only | 32 |
| identical via layer variant already dispatched | 13 |
| real wire diffs | 22 |
| missing on SPlus | 510 |
| extra on SPlus | 229 |
| pinned total | 1610 |

Of the 22 real wire diffs, 9 were already patched in the workflow
YAML. This pass patched the other 13, so no real wire diff is left
unpatched in TLRPC.java.

Scope limit: only TLRPC.java was swept. Stories, chatlists, premium
and stats requests live in separate tl/TL_*.java files in the pinned
client. TL_stories.java exists in the pinned tree and the workflow
already patches it, but it was not fetched into the sparse checkout
for this pass, so story types from the extra list were not added
here. Sweep those files next before gating anything in them.

## Request fixes applied

All in the workflow YAML patch style: class scoped edits that must
match exactly once, or the build fails.

1. messages.deleteMessages: constructor 0xe58e95d2 to 0xe547869b,
   optional peer field at flag bit 1073741824 after the id vector,
   read and serialize.
2. messages.unpinAllMessages: constructor 0xf025bc8b to 0xee22b9a8,
   flags word added, optional top_msg_id at bit 1 after peer.
3. messages.sendInlineBotResult: constructor 0x3ebee86a to
   0xf7bc68ba, quick_reply_shortcut flag bit 131072 cleared and the
   field dropped from the wire.
4. messages.sendMultiMedia: constructor 0x37b74355 to 0x456e8987,
   quick reply and effect bits 131072 and 262144 cleared, both tail
   fields dropped, same shape as sendMessage and sendMedia.
5. messages.searchGlobal: same constructor 0x4bc6589a, broadcasts_only
   bit 2 cleared on the wire. The field stays on the class so callers
   can post-filter results to broadcasts locally.
6. messages.setChatAvailableReactions: constructor 0x5a150bd4 to
   0xfeb16771, flags word and reactions_limit dropped from the wire.
7. messages.getDocumentByHash: constructor 0x338e2464 to 0xb1f2061f,
   size written as int64 instead of int32.
8. channels.getMessages: constructor 0x93d7b347 to 0xad8c9a23, each
   id written as an InputMessageID object 0xa676a322, same as
   messages.getMessages.
9. account.uploadWallPaper: constructor 0xdd853661 to 0xe39a8f03,
   flags word with for_chat true-flag bit 1 before file. Chat
   wallpaper upload is covered by setting for_chat.
10. auth.resendCode: constructor 0xcae47523 to 0x3ef1a9bf, flags
    word and reason field dropped.
11. langpack.getLangPack: constructor 0x9ab5c58e to 0xf2f2330a,
    lang_pack string added before lang_code.
12. langpack.getLanguages: constructor 0x800fd57d to 0x42c6978f,
    lang_pack string added.
13. langpack.getStrings: constructor 0x2e1ee318 to 0xefea3803,
    lang_pack string added before lang_code. All three default
    lang_pack to the empty string, matching the empty lang_pack the
    workflow already sends in initConnection. Verify on device,
    bundled strings remain the offline fallback.
14. account.getNotifyExceptions: same constructor 0x53577479,
    compare_stories true-flag bit 4 added.
15. phone.createGroupCall: same constructor 0x48cdc6d8, rtmp_stream
    true-flag bit 4 added. Calls still route to conference plus the
    splus.ir/meet link, this only keeps the phone class correct.
16. messages.sendWebViewResultMessage: constructor 0xddcf50eb to
    0x0a4314f5 and the class adapted to the SPlus wire, bot_query_id
    string plus result object instead of query_id int64. The missing
    TL_inputBotInlineResult 0x88bf9319 and
    TL_inputBotInlineMessageText 0x3dcd7a87 types were added so a
    caller can supply a real result. With no result set, an empty
    text result goes out with bot_query_id taken from query_id,
    instead of a constructor SPlus does not know. Webview data return
    also completes through messages.sendWebViewData, which already
    matches SPlus.
17. channels.toggleViewForumAsMessages: rename only, pinned
    channel_id is SPlus channel, same constructor 0x9738bb15 and same
    wire order. Verified against SPlusthon, no patch needed and none
    applied, renaming the field would break callers for no wire gain.

## Alternative routes applied

Missing on SPlus, but the action completes through another SPlus
request. The pinned class keeps its fields and callers, serialize
writes the route request.

1. messages.forwardMessage routes to messages.forwardMessages
   0xc661bbc4 with a one element id and random_id list. A new
   from_peer field carries the source when the caller knows it,
   otherwise peer serves as both ends instead of an empty peer, which
   SPlus rejects for user and group sources.
2. messages.getScheduledMessages routes to
   messages.getScheduledHistory 0xf516760b with hash 0. Same peer,
   same messages response, the full scheduled queue comes back and
   the caller picks the ids it asked for.
3. channels.deleteHistory routes to messages.deleteHistory
   0xb08f922a with the channel as TL_inputPeerChannel and
   for_everyone mapped to revoke bit 2. The response type changes
   from Updates to affectedHistory, deserializeResponse updated to
   match, callers casting the response to Updates need a look.
4. channels.reportSpam routes to messages.reportSpam 0xcf1592db on
   the participant peer, falling back to the channel peer. The
   message id list has no equivalent and is dropped.
5. folders.deleteFolder routes to messages.updateDialogFilter
   0x1ad4a04a with flags 0 and no filter, which clears the folder.
   The response type changes from Updates to Bool,
   deserializeResponse updated to match.
6. Account deletion: auth.sendDeleteAccountCode 0x7fb3ddc0,
   auth.resendDeleteAccountCode 0x633a65a0, auth.deleteAccount
   0x441a1ec2 and auth.sentDeleteAccountCode 0x92eadf91 classes were
   added with the exact SPlus wire so the code flow can be wired.
   The pinned account.deleteAccount class was not rerouted on its
   own: it carries a reason string, SPlus wants a delete code, and
   sending the reason as the code would be wrong. The auto-delete UI
   was also removed by order, so there is no verified call site to
   wire yet. Next step is a delete account screen that runs send
   code, enter code, delete.

## Parser fixes applied

Same pattern as the existing User and chatFull patches: a _splus
subclass reads the SPlus wire, the pinned class stays for local DB
data, dispatch cases added at the abstract base.

1. SponsoredMessage 0xed5383f7: subclass TL_sponsoredMessage_splus.
   No url and title pair, instead from_id at bit 8, chat_invite and
   chat_invite_hash at bit 16, channel_post at bit 4, start_param at
   bit 1, webpage at bit 512, app at bit 1024, then message,
   entities at bit 2, button_text at bit 2048, sponsor_info at bit
   128, additional_info at bit 256. show_peer_photo surfaced from
   bit 64. New TL_sponsoredWebPage 0x3db8ec63 type, and url, title
   and photo are filled from the webpage so existing UI keeps
   working.
2. MessageActionRequestedPeer 0xfe77345d: subclass reads one peer
   object instead of a vector, peers list still filled for the UI.
3. MessageReplyStoryHeader 0x9c98bfc1: subclass reads user_id int64
   instead of a peer object, peer rebuilt as TL_peerUser.
4. KeyboardButtonRequestPeer 0x0d0b468c: subclass with no
   max_quantity tail, max_quantity defaults to 1.
5. MessageActionPaymentSentMe, same constructor 0x8f31b327: charge
   object appended after shipping_option_id, read and serialize in
   place. New TL_paymentCharge 0xea02c27e type.
6. AttachMenuBot, same constructor 0xd90d8dfe: peer_types vector
   only when flag bit 8 is set, read and serialize in place. Bit 8
   doubles as show_in_attach_menu on SPlus, so a non-empty list
   forces the bit on serialize.
7. help.TimezonesList, same constructor 0x7b74ed71: hash int32 read
   after the timezones vector. Serialize already wrote it.
8. InputMediaInvoice: constructor 0x405fef0d to 0x8eb5a6d5, provider
   string unconditional on read and serialize, flag bit 8 cleared,
   extended_media stays at bit 4.
9. InputStickerSetItem: constructor 0xffa0a496 to 0x32da9e9c,
   keywords string at flag bit 2 after mask_coords.
10. InputReplyToStory: constructor 0x5881323a to 0x15b0f283, carries
    an InputUser instead of an InputPeer, converted both ways so
    story replies keep working from the existing peer field.
11. InputStorePaymentPremiumGiveaway: constructor 0x160544ca to
    0x7c9375e6, prize_description dropped from read and serialize,
    winners_are_visible bit 8 and prize bit 16 cleared on serialize.
12. auth.SentCodeTypeFirebaseSms 0xe57b1432: subclass with no
    play_integrity_nonce at flag bit 4.
13. payments.CheckedGiftCode 0xb722f158: subclass reads from_id
    unconditionally, no flag bit 16.

Priority extra types added, exact recipes, can appear in updates and
messages:

14. MessageActionProtectedMessage 0xb8257746: id string, dispatch in
    MessageAction.
15. UserTypeBusiness 0xbb40bf2e, UserTypeNotify 0x3eab4210 and
    UserTypeUnknown 0xd4d0613d: empty types. User already reads the
    trailing user_type constructor as an int, these give the variants
    a real class as well.
16. bots.BotInfo 0xe8a775b0: name, about, description, dispatch in
    BotInfo, name and about fields added to the abstract class.

Not added here: story extra types such as StoryItem, PeerStories and
UpdateStory. TL_stories.java exists in the pinned tree and may
already dispatch some of them, and it was not fetched into the sparse
checkout for this pass. Adding duplicates in TLRPC.java risks a
double dispatch. Sweep TL_stories.java next and patch there.

## Remaining missing, grouped

254 pinned requests have no SPlus counterpart. Five routes above and
the delete account classes cover the cheap user facing ones. The
rest, grouped by reason, with the route or gate that applies:

- Secret chats, about 12 requests: sendEncrypted and friends,
  readEncryptedHistory, uploadEncryptedFile. No SPlus equivalent and
  no honest substitute. Route the conversation to a normal chat,
  gate secret chat creation, never present a normal chat as secret.
- Telegram Business, about 20 requests: chat links, greeting and
  away messages, intro, location, connected bots, quick replies
  server sync. Only account.updateBusinessWorkHours exists. Profile
  completes through updateProfile and friends, quick replies are
  local only and send through sendMessage, gate the business rows.
- Premium, Stars and Play payments, about 15 requests: purchase,
  gift and giveaway store flows, saved info clearing. Bot invoice
  payment itself completes through payments.getPaymentForm,
  sendPaymentForm, validateRequestedInfo, getSavedInfo and
  getPaymentReceipt, gift codes through applyGiftCode and
  checkGiftCode. Gate purchase rows.
- Sticker pack creation, 11 stickers requests: no SPlus request and
  no verified splus.ir web flow. Using stickers completes through
  getStickerSet, getAllStickers, searchStickerSets and sendMedia.
  Gate pack creation and editing only.
- Themes and ringtones store, about 14 requests: themes are local
  .attheme and .asptheme files, ringtones are local files. Gate the
  store lists, local application completes.
- Custom emoji groups and statuses, about 12 requests: no group
  browser fetch. Bundled and cached emoji render locally, documents
  already known complete through getCustomEmojiDocuments and
  getEmojiStickers. Gate the group browser only.
- Saved Messages topics, about 8 requests: no server topics. Local
  cache route is already in the workflow, reading and sending to self
  complete, topic UI stays hidden.
- History import, 5 requests: no SPlus import and no verified web
  import. Gate the import entry, normal sending completes.
- Disappearing message timers, 3 requests: no auto-delete timer on
  SPlus, account.setAuthorizationTTL is session TTL and must not be
  substituted. Deleting now completes through deleteHistory and
  deleteMessages, gate the timer setting.
- Passport, 3 requests: no SPlus request and no web flow. Gate
  Passport, login completes without it.
- Channel admin extras, about 12 requests: creator transfer,
  location, slow mode, gigagroup conversion, group sticker set,
  admin log, message link export, anti-spam toggle, emoji status and
  peer color set. Core admin completes through editTitle, editPhoto,
  updateUsername, editAdmin, editBanned, getParticipants,
  getFullChannel, invite, join, leave and deleteChannel. Forward the
  message instead of copying a link, gate the rest per action.
- Search extras, about 8 requests: counters, calendar, positions,
  channel post search, custom emoji search. Search completes through
  messages.search and searchGlobal, counters computed locally.
- Contacts extras, about 6 requests: deleteByPhones, nearby people,
  top peer rating reset. Core contacts complete through getContacts,
  importContacts, deleteContacts, addContact, block, unblock,
  resolvePhone and resolveUsername. Nearby stays hidden, rating
  reset is local.
- Phone and group call extras, about 10 requests: recording, RTMP,
  join-as, scheduled group call start. Calls route to conference
  plus the meet link, inviting completes by sending the link. Gate
  recording and stream settings only. The remaining conference
  moderation requests, ban, mute, remove, unban, getActive,
  getBanned, getConferenceCall and setConferenceRating, exist on
  SPlus and are the next cheap add, same pattern as the conference
  classes already inserted.
- Help and startup extras, about 12 requests: recent me urls, promo
  and suggestion dismissal, invite text, app update checks. Config
  completes through getConfig, getNearestDc, getAppConfig and
  getSupport, deep links parse locally, updates come from GitHub
  releases. Skip these reads at startup, never block login on them.
- Account extras, the largest group, about 50 requests: birthdays
  set, content settings set in pinned form, emoji status set, main
  profile tab, gender and location update in pinned form, secure
  values, wallpapers list management, and similar. Several exist on
  SPlus under another namespace or as extra types, account
  getContentSettings, setContentSettings, setMainProfileTab,
  updateGender, updateUserLocation, contacts editCloseFriends and
  getBirthdays, and are the next cheap adds. The rest gate per row,
  profile, privacy, sessions and notifications core already
  completes.
- Bots extras, about 6 requests: username reorder and toggle exist
  as account and channels variants on SPlus, route there next.
  Bot peer request sharing has no request, share the contact through
  sendMedia or the username as text, gate the automatic callback.
- Root namespace, 4 requests: fact check read, edit and delete, and
  close friends edit in pinned form. Reading the message completes
  without fact check, close friends route to contacts.editCloseFriends
  next. Gate the fact check entry only.
- Upload extras, 4 requests: big file and CDN reupload paths. Normal
  upload completes through upload.saveFilePart and
  saveBigFilePart on the media DC, gate the CDN path.

510 pinned parser types have no SPlus counterpart, mostly old layer
variants and newer Telegram features. No read risk, the server never
sends them, they stay for local DB data. 229 SPlus types have no
TLRPC.java class, many are MTProto core handled in native tgnet or
split-file types. The priority ones that can land in messages were
added above, the rest need the split-file sweep before adding.

## Verification done for this pass

- Every new edit pattern simulated against the pinned TLRPC.java,
  3212121 bytes at a21de1c9: each pattern matched exactly once, zero
  zero-matches, brace balance held at every step.
- Each request and type checked against its SPlusthon function or
  type file, constructor, flag bits and wire order, before patching.
- Workflow YAML parses, every embedded Python block compiles.
- Verify step assertions added for every new constructor and class,
  plus negative assertions that the replaced pinned constructors are
  gone.
- All four YAML copies kept identical by md5.
- Not done: device test. Lang pack empty string, forwardMessage
  source peer, deleteHistory and deleteFolder response casts, and
  the sponsored message UI fields need one device pass before this
  is called proven.

## Telegram-only entry point sweep, 2027-01-01

Yazdan order: find all similar things that do not exist in SPlus
and are still in the app, like 2FA, auto-delete, channel appearance
and People Nearby. Every reachable entry point below was deleted
in the workflow YAML, 85 anchor-audited patterns against pinned
files at a21de1c9, zero zero-matches, brace balance clean. Classes
and the central fragment gate stay as backstop.

Root bypass fixed: BaseFragment.showAsSheet never called
presentFragment, so gated pages opened as sheets. Same class list
now blocks in showAsSheet, except BoostsActivity and
PaymentFormActivity, whose requests exist on SPlus.

Deleted: settings search results for premium 800-813, payments
clear, secret map/webpage, VoIP data saver and quick replies,
proxy for calls, reset backgrounds, masks, archived masks, emoji
packs, animated emoji, featured emoji packs, delete account TTL,
link desktop device; privacy delete-account rows, suggest-contacts
row, last-seen premium rows, allow-premium privacy value forced
off; proxy-for-calls rows; emoji packs row; wallpaper reset rows;
QR link-desktop rows; drawer Calls and Telegram Features items and
toggles; registration date, IPv6, group-call experiment and Octo
update toggles; New Secret Chat row in new-message list, row
positions remapped so New Channel still works; MTProxy deep link;
premium multigift deep link; chat history import intent; slow
mode, anti-spam, gigagroup conversion, boosts-to-unblock slider,
admin event log, transfer ownership, group location, group sticker
set entry; channel monetization and giveaway purchase; Fragment
collectible username links; BotFather links; add-bot-to-group row;
message menu copy link, fact check, sponsored report, hide
sponsored, revenue sharing; saved view-as-chats item; similar
channels tab; pinned topic reorder; message effects fetch.

Linked discussion groups deleted 2027-01-01 by Yazdan order,
feature does not exist on Soroush Plus: ChatEdit linked cell,
channel profile discussion button and menu item, ChatLinkActivity
gated centrally. Comments thread reading kept if server sends
replies. Schema note: channels.setDiscussionGroup and
getGroupsForDiscussion exist identical in SPlusthon, user report
wins over schema lead.

Kept with SPlus evidence, not deleted: statistics, boosts and
giveaway viewing, payments and gift codes, stories, folders and
chatlists, topics core, transcription, user emoji status,
collectible username toggle and reorder, send-as, attach-menu
bots, mini apps, inline bots, search and contacts core, business
work hours, peer colors as Pro. Change phone number kept pending
probe, official app strings suggest an SPlus flow. Voices and
noncontacts privacy rows kept, global privacy settings exist.
