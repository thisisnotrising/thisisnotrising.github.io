/* NEBULA 9 · THE WALL OF HUMANS · where every guest's NOT RISING cover is kept (Kathi's "Nebula 9 Wall of Humans"
   Google Sheet).

   HOW IT WORKS (the bones)
   - This script sits behind the Sheet and has two doors, like the Word Jar's and the Dollar Bill Bar's:
       doGet   the way OUT: the Wall of Humans asks "which covers are up?" and gets every row ticked Show, newest first.
               Or (v5, Dec 15) the hall's sign asks only "how many?" (?count=1) for its "Now Soaring on the Photo Wall"
               (v7, Dec 16: the covers go out a page at a time, see doGet)
       doPost  the way IN: a guest taps Hang it; their cover becomes a new row, already ticked Show (Kathi, Dec 12:
               covers go up straight away, and she takes one down by unticking Show)
   - Each cover arrives in two sizes, both as text (that's how a picture travels between a page and a script):
       the FULL cover (816 x 1056, about 270,000 characters) is saved as a picture in a Google Drive folder,
         "Nebula 9 · Wall of Humans covers", so Kathi can look at any cover full size
       the WALL COPY (480 wide, under 98,000 characters) is what the Wall shows. A Sheet cell holds at most 50,000
         characters, so it's kept in two cells side by side (columns F and G, hidden, since they're just long text)
     The Wall never uses Drive links, because Google doesn't officially support Drive files as website pictures.
   - The "Wall" tab has fourteen columns:
       When | Name | Substack | Cover | Show | Wall copy 1 | Wall copy 2 | Words | Letting go | ...continued | Back on Wall
       | Id | Key | Guest's changes      (Id, Key and Guest's changes: see YOURS below; Key is hidden)
     Words = their top words, five to seven, in the order they picked them (they're on the cover), or empty if they
     skipped them (Dec 14: the Photobooth's Skip). Letting go = what they're releasing (doubt, fear, guilt, regret,
     shame, disappointment, hurt or anger, or their own word from Other: ____), and ...continued =
     the rest of their sentence:
     together they're the back of the cover ("I let go of my fear of being seen." signed with their first name).
     The back is only a sentence here, never a picture: the Wall writes it out again. Back on Wall = they chose to show
     it (unticked, only they ever saw it, and the Wall doesn't show it).
     The tab and the Drive folder make themselves the first time the script runs, and the newer headings (Words to
     Back on Wall, Dec 12; Id to Guest's changes, Dec 14) add themselves to an older tab.
   - TO TAKE ONE DOWN: untick its Show box (it leaves the Wall the next time anyone opens it). To take down only the
     back, untick Back on Wall. (To remove one for good, delete the row and the picture in the folder.)
   - Its address is not a key or a password. The website has to show it (a browser needs to know where to send a
     cover), so anyone who reads the site's code can see it. That's fine: the address can only do those two things.
     It can't read the rest of the Sheet or your Drive, change or delete anything, or touch your Google account.
   - YOURS (Kathi, Dec 14: guests can change or take down their own cover). Each new cover gets an Id (shown to the
     Wall) and a Key (secret, kept in a hidden column). The script sends both back to the guest's own phone or computer,
     which keeps them. With both, that phone or computer can:
       change it   (Hang it, with "replace"): the new cover takes the old one's row; the old picture goes to Drive's bin
       take it down ("remove"): Show unticked, the picture goes to Drive's bin, the wall copies, words and back are
                   cleared, the Key is cleared (so it can't be used again), and "Guest's changes" says when
     "Guest's changes" notes every change, so Kathi can see what happened. From any other phone or computer, guests
     message Kathi, and she unticks Show as before.
   - FLOOD GUARD: because the address is public, someone could try to send covers straight to it, skipping the page.
     So the script takes at most HOURLY_MAX new covers an hour (all guests together), only takes JPEG pictures of
     the right sizes, and a bot that fills the page's hidden box gets a polite "OK" and nothing is saved.
*/
const TAB = "Wall";
const FOLDER = "Nebula 9 · Wall of Humans covers";
const HOURLY_MAX = 300;         // new covers per hour, everyone together (Kathi, Dec 16: 300, up from 30, for opening day; lower it if someone floods the Wall)
const CELL = 49000;             // characters per wall-copy cell (a cell holds at most 50,000)
const MAX_COVER = 1500000;      // the full cover's largest size, as text (a real one is about 270,000)
const PAGE_MAX = 48;            // the most covers in one answer (see A PAGE AT A TIME)
const MAX_NAME = 60, MAX_LINK = 200;
const JPEG = /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/;
const HEAVY = ["doubt", "fear", "guilt", "regret", "shame", "disappointment", "hurt", "anger"];   // the back cover's words (Dec 12: hurt took grudge's place, shame took expectation's)
const OWN_WORD = /^[\p{L}][\p{L}' -]{0,15}$/u;   // their own word (front, or Other on the back): letters (any language), 16 at most
const heavyOK_ = w => HEAVY.indexOf(w) >= 0 || OWN_WORD.test(w);   // one of HEAVY, or their own word
const MAX_MORE = 80;                             // the rest of the back cover's sentence, in characters

/* RUN THIS ONCE from the editor (pick setUp next to the Run button, then Run): Google asks for your OK, and it makes
   the Wall tab and the Drive folder. */
function setUp() {
  sheet_();
  folder_();
}

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(TAB);
  if (!sh) {
    sh = ss.insertSheet(TAB);
    sh.appendRow(["When", "Name", "Substack", "Cover", "Show", "Wall copy 1", "Wall copy 2"]);
    sh.setFrozenRows(1);
    sh.getRange("A1:G1").setFontWeight("bold");
    sh.setColumnWidth(2, 180); sh.setColumnWidth(3, 260); sh.setColumnWidth(4, 260);
    sh.hideColumns(6, 2);                                      // the wall copies: long text, nothing to read
  }
  if (sh.getRange(1, 8).getValue() !== "Words") {              // (a tab made before Dec 12 gets the four newer headings)
    sh.getRange(1, 8, 1, 4).setValues([["Words", "Letting go", "...continued", "Back on Wall"]]).setFontWeight("bold");
  }
  if (sh.getRange(1, 3).getValue() === "Read first") sh.getRange(1, 3).setValue("Substack");   // (v6, Dec 15: back to their
                                                                 // Substack link, not an article to read first; Kathi reads
                                                                 // their Substacks to choose the three for Vol. 2 on Jan 4)
  if (sh.getRange(1, 12).getValue() !== "Id") {                 // (and before Dec 14, the three for YOURS)
    sh.getRange(1, 12, 1, 3).setValues([["Id", "Key", "Guest's changes"]]).setFontWeight("bold");
    sh.hideColumns(13);                                          // the Keys: secret, nothing to read
  }
  return sh;
}

/* the Drive folder for the full covers: made once, then found again by its id (kept in Script Properties) */
function folder_() {
  const props = PropertiesService.getScriptProperties(), id = props.getProperty("FOLDER_ID");
  if (id) { try { return DriveApp.getFolderById(id); } catch (e) {} }
  const f = DriveApp.createFolder(FOLDER);
  props.setProperty("FOLDER_ID", f.getId());
  return f;
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// text that starts with = + - or @ would turn into a spreadsheet formula; a leading apostrophe keeps it plain text
function plain_(s) {
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}
function unplain_(v) {
  return String(v).replace(/^'/, "");
}

/* THE WAY OUT: every cover ticked Show, newest first.
   THE COUNT (v5, Dec 15): with ?count=1, only how many covers are ticked Show, for the sign hanging from the moon
   ("1,247 / Now Soaring / on the / Photo Wall"). The hall asks on every visit, so it reads only the Show column (not
   the pictures) and remembers the answer for 30 seconds: a busy Ball costs the script one look every 30 seconds,
   not one per visitor.
   A PAGE AT A TIME (v7, Dec 16: "make sure nothing else freezes or crashes"): every cover is about 94,000 letters, so
   sending all of them was 9 MB at 100 guests and 28 MB at 300. Now the page asks for some at a time:
       ?from=0&n=24   24 covers, starting from the newest; the answer also says how many there are in all (total) and
                      where the next page starts (next: 24; null = that's everyone)
       ?names=1       only the names, newest first, for the theater's closing credits
   Never more than PAGE_MAX covers in one answer, even for an older copy of the page that doesn't ask for a page. */
function doGet(e) {
  const q = (e && e.parameter) || {};
  if (q.count) return json_({ ok: true, count: count_() });
  const sh = sheet_(), last = sh.getLastRow();
  // the rows ticked Show, newest first (only the Show column is read, so this is quick however many guests there are)
  const shown = last < 2 ? [] : sh.getRange(2, 5, last - 1, 1).getValues().map((r, i) => r[0] === true ? i + 2 : 0).filter(Boolean).reverse();
  if (q.names) {
    const names = last < 2 ? [] : sh.getRange(2, 2, last - 1, 1).getValues();
    return json_({ ok: true, names: shown.map(r => unplain_(names[r - 2][0])) });
  }
  const from = Math.max(0, Math.floor(Number(q.from)) || 0), n = Math.min(PAGE_MAX, Math.max(1, Math.floor(Number(q.n)) || PAGE_MAX));
  const page = shown.slice(from, from + n);
  let wall = [];
  if (page.length) {
    const top = page[page.length - 1], rows = sh.getRange(top, 1, page[0] - top + 1, 12).getValues();   // (one read, from this page's oldest row to its newest)
    wall = page.map(r => rows[r - top])
      .map(r => ({ name: unplain_(r[1]), substack: unplain_(r[2]), img: unplain_(r[5]) + unplain_(r[6]),
                   back: r[10] === true && heavyOK_(String(r[8])) ? { heavy: String(r[8]), more: unplain_(r[9]) } : null,
                   id: String(r[11] || "") }))
      .filter(w => JPEG.test(w.img));
  }
  return json_({ ok: true, wall: wall, total: shown.length, next: from + n < shown.length ? from + n : null });
}

function count_() {
  const cache = CacheService.getScriptCache(), was = cache.get("count");
  if (was !== null) return Number(was);
  const sh = sheet_(), last = sh.getLastRow();
  const n = last < 2 ? 0 : sh.getRange(2, 5, last - 1, 1).getValues().filter(r => r[0] === true).length;
  cache.put("count", String(n), 30);
  return n;
}

/* YOURS: the row whose Id and Key both match (row numbers count from 1, with the headings in row 1), or 0 */
const ID = /^[0-9a-f-]{36}$/;
function rowOf_(sh, id, key) {
  if (!ID.test(String(id || "")) || !ID.test(String(key || ""))) return 0;
  const last = sh.getLastRow(); if (last < 2) return 0;
  const ids = sh.getRange(2, 12, last - 1, 2).getValues();
  for (let i = 0; i < ids.length; i++) if (ids[i][0] === id && ids[i][1] === key) return i + 2;
  return 0;
}
// the full cover's picture in Drive, to the bin (its address is in the Cover column)
function binCover_(url) {
  const m = /\/d\/([\w-]+)/.exec(String(url || ""));
  if (m) { try { DriveApp.getFileById(m[1]).setTrashed(true); } catch (e) {} }
}
function when_() {
  return Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "MMM d, h:mm a");
}

/* THE WAY IN: a guest hangs their cover (or, with their Id and Key, changes it or takes it down) */
function doPost(e) {
  let d = {};
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false }); }
  if (d.website) return json_({ ok: true });                   // the bot trap: a person never fills that box
  if (d.kind === "remove") return remove_(d);
  if (d.kind !== "wall") return json_({ ok: false });
  const name = String(d.name || "").replace(/\s+/g, " ").trim().slice(0, MAX_NAME);
  let link = String(d.substack || "").trim().slice(0, MAX_LINK);
  if (!/^https:\/\/[^\s"'<>]+$/.test(link)) link = "";          // only a plain https:// address, or nothing
  const cover = String(d.cover || ""), copy = String(d.wall || "");
  const words = (Array.isArray(d.words) ? d.words : []).slice(0, 7).map(w => String(w).replace(/\s+/g, " ").trim()).filter(w => OWN_WORD.test(w));
  const said = String(d.heavy || "").replace(/\s+/g, " ").trim().toLowerCase();
  const heavy = heavyOK_(said) ? said : "";                    // (their own word starts with a letter, so it's never a formula)
  const more = heavy ? String(d.more || "").replace(/\s+/g, " ").trim().slice(0, MAX_MORE) : "";
  const show = !!heavy && d.show === true;
  if (!name || cover.length > MAX_COVER || copy.length > 2 * CELL || !JPEG.test(cover) || !JPEG.test(copy)) return json_({ ok: false });

  // the flood guard: how many covers this hour so far (kept for a little over an hour, then forgotten)
  const cache = CacheService.getScriptCache(), hour = "wall-" + Math.floor(Date.now() / 3600000);
  if (Number(cache.get(hour) || 0) >= HOURLY_MAX) return json_({ ok: false, reason: "busy" });   // (a first look, so a full hour answers at once)
  /* A QUICK QUEUE (v7, Dec 16: the traffic simulation). Covers are hung one at a time (the lock below), and saving the
     picture to Drive is the slow part, so it's done before joining the queue, not while everyone else waits. If the cover
     isn't hung after all, `finally` puts the picture in Drive's bin. */
  const at = new Date(), stamp = Utilities.formatDate(at, Session.getScriptTimeZone(), "yyyy-MM-dd HH.mm");
  const file = folder_().createFile(Utilities.newBlob(
    Utilities.base64Decode(cover.slice(cover.indexOf(",") + 1)), "image/jpeg", "Winter Ball cover · " + name + " · " + stamp + ".jpg"));
  let hung = false;
  const lock = LockService.getScriptLock();                    // two guests hanging at once each get their own row
  if (!lock.tryLock(25000)) { file.setTrashed(true); return json_({ ok: false, reason: "busy" }); }
  try {
    /* HUNG ONCE (v7, Dec 16): if a slow phone gives up waiting and the guest taps Hang it again, the same cover comes twice.
       The script remembers each full cover it hung for 6 hours by its fingerprint (a short code worked out from the
       picture, name and link), and answers the second one "yes, it's up", with the same Id and Key. The full cover is
       never shown on the Wall, only the small copy, so nobody else can send it to get someone's Key. */
    const mark = "hung-" + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, name + "|" + link + "|" + cover));
    const before = d.replace ? null : cache.get(mark);
    if (before) { const b = JSON.parse(before); if (rowOf_(sheet_(), b.id, b.key)) return json_(b); }   // (unless they've taken it down since: then it's hung afresh)
    const thisHour = Number(cache.get(hour) || 0);
    if (thisHour >= HOURLY_MAX) return json_({ ok: false, reason: "busy" });
    const sh = sheet_();
    // CHANGE IT: their Id and Key must match a row that's still theirs, or nothing changes
    const swap = d.replace && typeof d.replace === "object" ? d.replace : null;
    const old = swap ? rowOf_(sh, swap.id, swap.key) : 0;
    if (swap && !old) return json_({ ok: false, reason: "gone" });
    const fields = [plain_(name), plain_(link), file.getUrl(), true, plain_(copy.slice(0, CELL)), plain_(copy.slice(CELL)),
                    words.join(", "), heavy, plain_(more), show];
    let row, id, key;
    if (old) {
      binCover_(sh.getRange(old, 4).getValue());                 // the old picture to the bin
      sh.getRange(old, 2, 1, 10).setValues([fields]);            // (When stays: the night they first hung)
      row = old; id = swap.id; key = swap.key;
      const was = String(sh.getRange(row, 14).getValue() || "");
      sh.getRange(row, 14).setValue((was ? was + "; " : "") + "Changed " + when_());
    } else {
      id = Utilities.getUuid(); key = Utilities.getUuid();
      sh.appendRow([at].concat(fields, [id, key, ""]));
      row = sh.getLastRow();
    }
    sh.getRange(row, 5).insertCheckboxes().setValue(true);      // Show: up straight away (a new tick box starts unticked)
    sh.getRange(row, 11).insertCheckboxes().setValue(show);     // Back on Wall: as they chose
    hung = true;
    cache.put(hour, String(thisHour + 1), 3700);
    cache.put(mark, JSON.stringify({ ok: true, id: id, key: key }), 21600);   // (21600 seconds = 6 hours)
    return json_({ ok: true, id: id, key: key });
  } finally {
    SpreadsheetApp.flush();                                     // (everything written before the next guest's turn)
    lock.releaseLock();
    if (!hung) { try { file.setTrashed(true); } catch (e) {} }  // (not hung: its picture goes to the bin)
  }
}

/* TAKE IT DOWN: with their Id and Key, the cover leaves the Wall and its picture goes to Drive's bin. The row stays
   (When, Name, Substack and "Taken down" in Guest's changes) so Kathi can see what happened; everything else is cleared,
   the Key too, so it can't be used again. */
function remove_(d) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(15000)) return json_({ ok: false, reason: "busy" });
  try {
    const sh = sheet_(), row = rowOf_(sh, d.id, d.key);
    if (!row) return json_({ ok: false, reason: "gone" });
    binCover_(sh.getRange(row, 4).getValue());
    sh.getRange(row, 5).setValue(false); sh.getRange(row, 11).setValue(false);   // Show and Back on Wall, unticked
    sh.getRange(row, 4).setValue("");
    sh.getRange(row, 6, 1, 5).setValues([["", "", "", "", ""]]);                // the wall copies, words and back
    sh.getRange(row, 13).setValue("");                                            // the Key
    const was = String(sh.getRange(row, 14).getValue() || "");
    sh.getRange(row, 14).setValue((was ? was + "; " : "") + "Taken down " + when_());
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}
