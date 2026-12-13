/* NEBULA 9 · THE WALL OF HUMANS · where every guest's NOT RISING cover is kept (Kathi's "Nebula 9 Wall of Humans"
   Google Sheet).

   HOW IT WORKS (the bones)
   - This script sits behind the Sheet and has two doors, like the Word Jar's and the Dollar Bill Bar's:
       doGet   the way OUT: the Wall of Humans asks "which covers are up?" and gets every row ticked Show, newest first
       doPost  the way IN: a guest taps Hang it; their cover becomes a new row, already ticked Show (Kathi, Dec 12:
               covers go up straight away, and she takes one down by unticking Show)
   - Each cover arrives in two sizes, both as text (that's how a picture travels between a page and a script):
       the FULL cover (816 x 1056, about 270,000 characters) is saved as a picture in a Google Drive folder,
         "Nebula 9 · Wall of Humans covers", so Kathi can look at any cover full size
       the WALL COPY (480 wide, under 98,000 characters) is what the Wall shows. A Sheet cell holds at most 50,000
         characters, so it's kept in two cells side by side (columns F and G, hidden, since they're just long text)
     The Wall never uses Drive links, because Google doesn't officially support Drive files as website pictures.
   - The "Wall" tab has eleven columns:
       When | Name | Substack | Cover | Show | Wall copy 1 | Wall copy 2 | Words | Letting go | ...continued | Back on Wall
     Words = their top words, five to seven, in the order they picked them (they're on the cover). Letting go = what
     they're releasing (doubt, fear, guilt, regret, shame, disappointment, hurt or anger, or their own word from
     Other: ____), and ...continued =
     the rest of their sentence:
     together they're the back of the cover ("I let go of my fear of being seen." signed with their first name).
     The back is only a sentence here, never a picture: the Wall writes it out again. Back on Wall = they chose to show
     it (unticked, only they ever saw it, and the Wall doesn't show it).
     The tab and the Drive folder make themselves the first time the script runs, and the four newer headings
     (Words to Back on Wall) add themselves to a tab made before Dec 12.
   - TO TAKE ONE DOWN: untick its Show box (it leaves the Wall the next time anyone opens it). To take down only the
     back, untick Back on Wall. (To remove one for good, delete the row and the picture in the folder.)
   - Its address is not a key or a password. The website has to show it (a browser needs to know where to send a
     cover), so anyone who reads the site's code can see it. That's fine: the address can only do those two things.
     It can't read the rest of the Sheet or your Drive, change or delete anything, or touch your Google account.
   - FLOOD GUARD: because the address is public, someone could try to send covers straight to it, skipping the page.
     So the script takes at most HOURLY_MAX new covers an hour (all guests together), only takes JPEG pictures of
     the right sizes, and a bot that fills the page's hidden box gets a polite "OK" and nothing is saved.
*/
const TAB = "Wall";
const FOLDER = "Nebula 9 · Wall of Humans covers";
const HOURLY_MAX = 30;          // new covers per hour, everyone together (raise it if the Ball gets busy)
const CELL = 49000;             // characters per wall-copy cell (a cell holds at most 50,000)
const MAX_COVER = 1500000;      // the full cover's largest size, as text (a real one is about 270,000)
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

/* THE WAY OUT: every cover ticked Show, newest first */
function doGet() {
  const rows = sheet_().getDataRange().getValues().slice(1);   // (row 1 is the headings)
  const wall = rows
    .filter(r => r[4] === true)
    .reverse()
    .map(r => ({ name: unplain_(r[1]), substack: unplain_(r[2]), img: unplain_(r[5]) + unplain_(r[6]),
                 back: r[10] === true && heavyOK_(String(r[8])) ? { heavy: String(r[8]), more: unplain_(r[9]) } : null }))
    .filter(w => JPEG.test(w.img));
  return json_({ ok: true, wall: wall });
}

/* THE WAY IN: a guest hangs their cover */
function doPost(e) {
  let d = {};
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false }); }
  if (d.website) return json_({ ok: true });                   // the bot trap: a person never fills that box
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

  const lock = LockService.getScriptLock();                    // two guests hanging at once each get their own row
  if (!lock.tryLock(15000)) return json_({ ok: false, reason: "busy" });
  try {
    // the flood guard: how many covers this hour so far (kept for a little over an hour, then forgotten)
    const cache = CacheService.getScriptCache(), hour = "wall-" + Math.floor(Date.now() / 3600000);
    const thisHour = Number(cache.get(hour) || 0);
    if (thisHour >= HOURLY_MAX) return json_({ ok: false, reason: "busy" });
    const at = new Date();
    const stamp = Utilities.formatDate(at, Session.getScriptTimeZone(), "yyyy-MM-dd HH.mm");
    const file = folder_().createFile(Utilities.newBlob(
      Utilities.base64Decode(cover.slice(cover.indexOf(",") + 1)), "image/jpeg", "Winter Ball cover · " + name + " · " + stamp + ".jpg"));
    const sh = sheet_();
    sh.appendRow([at, plain_(name), plain_(link), file.getUrl(), true, plain_(copy.slice(0, CELL)), plain_(copy.slice(CELL)),
                  words.join(", "), heavy, plain_(more), show]);
    const row = sh.getLastRow();                                // (a new tick box starts unticked, so each is set after)
    sh.getRange(row, 5).insertCheckboxes().setValue(true);      // Show: up straight away
    sh.getRange(row, 11).insertCheckboxes().setValue(show);     // Back on Wall: as they chose
    cache.put(hour, String(thisHour + 1), 3700);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}
