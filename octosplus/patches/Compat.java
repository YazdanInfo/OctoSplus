package org.telegram.messenger;

/**
 * OctoSplus compatibility feature flags.
 *
 * Server = Soroush Plus, TL layer 182. Rule (COMPATIBILITY.md):
 * flag off => UI entry point not rendered AND the code path that would
 * call the unsupported method is unreachable. Never probe unsupported
 * methods in release builds. Flip a flag only after a live check on a
 * real Splus account proves the server supports it, one at a time.
 *
 * Drop-in location: TMessagesProj/src/main/java/org/telegram/messenger/
 */
public final class Compat {

    private Compat() {}

    // ---- Hidden: not implemented server-side / out of v1 scope ----
    public static final boolean STARS = false;            // buy/send/gifts/balance
    public static final boolean GRAM_TON_WALLET = false;  // wallet/Fragment UI
    public static final boolean PREMIUM = false;          // upsell + premium-only sends
    public static final boolean BUSINESS = false;         // quick replies, greeting, chatbots
    public static final boolean BOOSTS_GIVEAWAYS = false;
    public static final boolean CALLS = false;            // Splus calls are LiveKit, not tgcalls
    public static final boolean FCM_PUSH = false;         // persistent connection instead
    public static final boolean PAYMENTS = false;         // invoices render as text
    public static final boolean SECRET_CHATS = false;     // until E2E support proven; never fake
    public static final boolean NEARBY_PEOPLE = false;
    public static final boolean PASSPORT = false;
    public static final boolean STORIES = false;          // until live-verified
    public static final boolean MESSAGE_EFFECTS = false;  // composer; received = plain
    public static final boolean PAID_MEDIA = false;       // received = locked placeholder
    public static final boolean MINI_APPS = false;        // web-view buttons -> browser/note
    public static final boolean TRANSCRIPTION = false;    // premium-gated in base
    public static final boolean MTPROXY = false;          // Telegram-DC proxies meaningless here

    // ---- Works / degraded-on (182 schema matches server era) ----
    public static final boolean REACTIONS = true;         // standard set; custom -> nearest/drop
    public static final boolean POLLS = true;
    public static final boolean STICKERS = true;          // server-served packs only
    public static final boolean CUSTOM_EMOJI_RENDER = true;  // render if doc resolves, else alt text
    public static final boolean CUSTOM_EMOJI_PICKER = false; // send-side until verified
    public static final boolean FORUM_TOPICS = true;     // degrade if server lacks them
    public static final boolean MULTI_ACCOUNT = true;
    public static final boolean TWO_FACTOR = true;        // SRP documented in SPlusthon
    public static final boolean LOCATION_SEND = true;     // geo point; external maps app
    public static final boolean MEDIA_DOWNLOAD = true;
    public static final boolean MEDIA_UPLOAD = true;      // honest error if server restricts

    /** Every account is non-premium on Splus. Kills upsell + premium sends. */
    public static boolean isPremium() {
        return false;
    }

    /** Stars/Gram balance surfaces must never render. */
    public static boolean showBalanceSurfaces() {
        return STARS || GRAM_TON_WALLET;
    }
}
