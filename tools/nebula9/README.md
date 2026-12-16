# THE WALL OF HUMANS (Nebula 9, Winter Ball 2026)

Guests make their NOT RISING Winter Ball cover in the Photobooth and tap **Hang on the Wall**. They pick their top five
(up to seven) words for "Who do you want to be when things get difficult?" (they go on the front, like rave reviews;
or they tap **Skip**, Dec 14, and their cover has no words), may write what
they're letting go of on the back ("I let go of my fear of being seen." in felt-tip, signed), and hang it. It goes up
on the Wall of Humans straight away (Kathi's "Nebula 9 Wall of Humans" Google Sheet keeps it, ticked **Show**). On the
Wall, a cover opens up close: front, back (if they chose to show it) and their Substack. The Polaroid is for sharing
on socials; only the colour cover hangs.

## Where things are

- `index.html` (site root): the Photobooth (`#pop-booth`), the hang form (`#wallform`), the Wall (`#pop-wall`), and the
  script's address (`NEBULA9_URL`). Search for HANG IT, THE WALL COPY, THE WALL OF HUMANS, OPENING DAY and BACKSTAGE:
  each has a comment explaining its bones.
- `tools/nebula9/nebula9.gs`: the script behind the Sheet. Its first comment explains how it works.

## Setting it up (once, on a computer)

1. In Google Drive, make a new Google Sheet called **Nebula 9 Wall of Humans**.
2. In the Sheet: **Extensions > Apps Script**. Delete what's there, paste all of `nebula9.gs`, and press Save.
3. Next to the Run button, pick **setUp**, then press **Run**. Google asks for your OK: choose your account; if it says
   "Google hasn't verified this app", tap **Advanced**, then **Go to … (unsafe)** (it's your own script), then **Allow**.
   It asks for your Sheets and your Drive, because it saves each full cover to a Drive folder. It makes the **Wall**
   tab and the **Nebula 9 · Wall of Humans covers** folder, and touches nothing else.
4. **Deploy > New deployment**, gear icon > **Web app**. Execute as: **Me**. Who has access: **Anyone**. Deploy.
5. Copy the **Web app URL** (it ends in `/exec`) and send it to Claude, who puts it in `NEBULA9_URL`.

## Every day

- **Covers go up on their own**, ticked **Show**. Tap a row's **Cover** link to see the full picture.
- **To take one down:** untick **Show**. To take down only its back cover, untick **Back on Wall**. To remove it for
  good, delete the row and its picture in the Drive folder.
- The script takes at most 300 new covers an hour (all guests together; it was 30 until Dec 16): change `HOURLY_MAX` to
  raise or lower it, then put the script in as a new version (see Changing the script later).
- **Guests can change or take down their own cover** (Dec 14), from the phone or computer they hung it from. Their
  cover on the Wall says "Yours", and its card has **Change it** and **Take it down**. The Sheet shows what happened
  in **Guest's changes** ("Changed Dec 21, 3:04 PM", "Taken down Dec 22, 9:15 AM"). A taken-down row keeps its When,
  Name and Substack; its picture goes to Drive's bin. Guests on another phone or computer message you, and you untick
  **Show** as before.
- The **Id** column is each cover's name tag. The **Key** column is hidden: it's each guest's private key for changing
  their own cover. Never share or edit it.

## Testing before Dec 20 (BACKSTAGE)

Open **nebularising.media/?backstage**. For that visit (that browser tab), the Photobooth makes covers and the Wall of
Humans is open, as if it were Dec 20. A **Backstage** switch at the top flips between "Before Dec 20" and "From Dec 20".
Covers hung from backstage really go to the Sheet: delete test rows (and their pictures) when you're done.

## Changing the script later

Paste the new version into Apps Script, Save, then **Deploy > Manage deployments >** pencil **> Version: New version >
Deploy**. The address stays the same.

### The Dec 14 update (Change it and Take it down)

1. On GitHub, open `tools/nebula9/nebula9.gs` and press **Copy raw file** (the two-squares button above the code).
2. In the Sheet: **Extensions > Apps Script**. Select everything in the editor, paste, and press **Save**.
3. **Deploy > Manage deployments >** pencil **> Version: New version > Deploy**.

Done Dec 14, 2:28 PM: the Wall's deployment is now **Version 4** ("Wall of Humans v4: Change it, Take it down, Skip
words"), at the same address.

The Wall tab gets three new headings (Id, Key, Guest's changes) the next time anyone opens the Wall. Covers hung
before the update keep working; they just can't be changed by their guest (you can still untick Show).


### The Dec 15 update (version 5: the count, and Read first)

Version 5 changes nothing about hanging, changing or taking down covers. It adds:

- **The count.** The sign hanging from the moon shows how many covers are up ("1,247 / Now Soaring / on the / Photo
  Wall"), from Dec 20, once there's at least one. The hall asks the script `?count=1`; the script counts the ticked
  Show boxes (only that column, not the pictures) and remembers the answer for 30 seconds.
- **Read first.** The Photobooth now asks for "the article you want people to read first" instead of a Substack
  address, and the Wall tab's third heading becomes **Read first** (old rows keep the address they gave). Every cover
  hung is in the running: on Jan 4 you choose three humans to feature in NOT RISING Vol. 2, from these articles.

To install it: the same three steps as above (Copy raw file, paste and Save, Deploy a New version).


### The later Dec 15 change (version 6: Substack again)

The Photobooth asks for the guest's **Substack link** again, not an article to read first (Kathi: "Let's just ask them
for their substack link instead of what article to read first"). Nothing about how covers travel changes: the link was
always sent as "substack". Version 6 only puts the Wall tab's third heading back to **Substack** (a tab still headed
Read first is renamed the next time anyone opens the Wall). It's optional: without it, the column keeps the heading
Read first and holds the same links. To install it: the same three steps as above.


### The Dec 16 update (version 7: a light guestbook)

The script used to send every cover at once: 9 MB at 100 guests, 28 MB at 300. Version 7 sends them a page at
a time, newest first (`?from=0&n=24`), and the page asks for more as guests scroll. It also answers `?names=1` with only
the names (for the closing credits), and hangs a cover once even if a slow phone sends it twice. Each picture is saved to
Drive before its guest joins the line, so the line moves faster, and the limit is 300 new covers an hour (it was 30: in
the Dec 16 traffic simulation, 1,000 guests in two hours wanted to hang about 240). Nothing in the Sheet changes. The page works with older versions too, only heavier.

Done Dec 16, 4:34 PM: installed at the same address (Google counts it as "Version 6", because our version 6 was never
installed; its one change, the Substack heading, is in this one).
