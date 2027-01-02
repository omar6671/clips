# Arabic clipping — working notes for Claude

This repo hosts finished clips (public raw links for Buffer) and the tools used to make them.
Read this whole file before doing anything.

## How to work with the owner
- **Do only what is asked.** Don't start uploads, posting, scheduling or extra work unprompted. Don't give long plans.
- Answer the exact question, briefly. Long reports don't get read; short summaries do.
- Never post anything twice. Never upload/post without being told.
- Use Morocco time when the owner gives times. Buffer times have been written in UTC with Morocco = UTC (the owner's "10 AM" = 10:00Z).

## Getting source videos
- The owner shares Google Drive links ("Anyone with the link"). Download with:
  `curl -sS --fail -o src.mp4 "https://drive.usercontent.google.com/download?id=FILE_ID&export=download&confirm=t"`
  Drive supports byte ranges (`-r`), so for huge files you can fetch only the parts you need.
- "Quota exceeded" = file owned by another account is over its download limit: ask the owner to make a copy in their own Drive and share that.
- YouTube downloads from the cloud are blocked ("confirm you're not a bot"). The owner downloads on their laptop with yt-dlp
  (`--download-sections "*H:MM:SS-H:MM:SS"` for parts) and uploads to Drive.

## Picking moments (most important)
- Only real moments: people talking / reacting / something happening on screen. 15–60 s each.
- **Never** clip promo/intro/sponsor segments, a single person reading an announcement, map/loading screens, dark empty shots, dead air, end-of-stream thank-yous.
- Fewer good clips beats padding with weak ones. Snap starts/ends to sentence boundaries (word timestamps).
- Clips from one source must not overlap.

## Hooks
- Always write Abofalah as **أبو فله** (never ابو فلاح) in hooks, captions and posts.
- Black text on a white rounded box (single solid box — no "stairs" of per-line boxes). `tools/hookimg.py` with `single=True`, size 60.
- **Max 2 lines.** Write the best hook first, then fit it in ≤2 lines. Don't force 1 line. Break lines at natural phrase points: use `|` in the hook text to force the break.
- Khaliji/Saudi dialect, with contextual emojis. Every clip gets a different hook; vary the structure (not all "X ما توقع Y…").
- Style that works (owner's examples): names + reaction/surprise + game, e.g. "كانسل ما توقع شونق لعيب لذي الدرجة في كود مودرن وارفر ٤ 😳🔥", "باور يلعبون اول قيم في MW4 مع افضل لاعب كود كانسل 😂🔥🔥".
- Only name people you are sure about.
- Never on top of a face. Never touching the top of the screen (TikTok UI covers the top ~200 px).
- English words/numbers (GTA 6, MW4) must read in the right order — hookimg.py handles this.
- **Duration rule (updated 2026-11-22 from the top-30 study):** the hook stays for the **whole clip** in every layout, including the split-screen seam (top podcast clips keep the white box on the seam the whole time).

## Captions
- **Only add captions when the owner asks, and only on the clips he names.**
- Saudi/Khaliji dialect (translate English speech into Saudi dialect). Simple white Vazirmatn with thin black outline.
- Timing must match speech like CapCut: appear when the words start, disappear when they stop, nothing during silence.
  Whisper times are often early — use word timestamps (re-transcribe the clip with `vad_filter=False`) and `tools/capsnap.py` to snap to the voice.
- No gaps while someone is talking; correct garbled whisper text by hand, and drop words you can't verify.
- Placement: split-screen → on the seam line (below the hook during the first 4.5 s); single video → near the bottom of the video.

## Voiceover videos (gameplay/trailer + AI voice)
- Voice: ElevenLabs **Abdullah Saadoun** (`t9akNmCDhz230CEXOYmn`), model `eleven_v4`, stability 0.42, similarity 0.74, style 0, no speed change (owner approved — don't change settings unless asked). Key is injected by the proxy (header `xi-api-key: proxy-injected`).
- Topics: anything interesting about the game that can get views. Examples only (not a fixed list): hackers/anti-cheat news, new features, small details most players miss, game info/news, tips. Openers seen in top videos: "90% من اللعيبة…", "انتبه…", "عاجل ورسمياً…", "تخيّل…". Story-style is OK too, but keep it punchy, not a list of facts.
- Learn from the example videos but **NEVER copy their scripts or parts of them** — always write our own wording. Only state facts we can verify (trailers, official info).
- Footage: mix shots from at least 2 different trailers (Drive `Trailers (for voiceover)`), cut every ~2–3 s to match the words, mute trailer audio (voice only), crop out burned-in subtitles. Hook in white box above the video for the whole clip, big white captions synced to the voice.

## Layouts (all 1080×1920, 30 fps, H.264 CRF 18, AAC 192k, loudnorm −14 LUFS, +faststart)
- **Split screen (campaign / facecam streams):** facecam zoomed in on top (crop inside the cam border, no frame visible, sharpen with `cas`, don't overdo it), gameplay below (crop out burned-in subtitles), hook centred on the seam for 4.5 s. Crop must follow whoever is on cam. `render_cam.py`, `render_v6.py`, `render_split.py`.
- **Normal / warm-up:** video zoomed in on black (or square face-tracked crop), hook in the black space above, whole clip. `render_single.py`, `render_v6.py` (version `_b`).
- Warm-up batches are made in **both** versions per moment when asked (`_a` split, `_b` normal).
- Check every render: `tools/qa.py OUTDIR` (decode, A/V length, loudness, faststart) + look at frames. Fix loudness with a volume pass if outside −16.5…−11.5.

## Posting (Buffer API)
- `tools/buffer_post.py CHANNEL_ID tiktok|instagram VIDEO_URL DUE_ISO|now CAPTION_FILE`
  - TikTok channel: `6afac1e7ece6dfde5fe16b6a` — Instagram channel: `6afac0abece6dfde5fe1635f`
  - The Buffer API key is stored in the cloud environment (proxy injects it) — never put it in files.
- Video must be a public URL: commit the mp4 here and use `https://raw.githubusercontent.com/omar6671/clips/main/<path>`.
- Each video goes to TikTok and Instagram at the same time, with a different engaging Khaliji caption each time.
- Channels now (2026-12-02): TikTok **mo.gamer67** `6b0fef4b8541f09ecb1a5398` (old TikTok islam4udaily6 was suspended ~Nov 26) + Instagram success.mindset61 `6b05df788541f09ecb8f0853`. X is disconnected.
- **NEVER post on TikTok success.mindset266 (`6b0fee118541f09ecb1a43b4`) — it belongs to a different campaign.**
- Gulf targeting: every TikTok caption in Khaliji + Gulf hashtags `#السعودية #الخليج #اكسبلور_السعودية #fypksa #الرياض`; post at Saudi prime time 19:00–22:00 KSA (16:00 and 19:00 Morocco/UTC).
- Ban-safety: max 2–3 posts/day on a new account, never the same video twice, no real-world politics/war topics, no copied hooks/scripts.
- **Campaign (official) content:** tag `@callofdutyarabic` on TikTok, `@CallofDutyARA` on X, then hashtags with **#ad always first**: TikTok `#ad #كود #mw4 #callofduty #اكسبلور` (+ topic tag e.g. #اوسمز #تي_ام_فيصل #DMZ #وارزون), X `#ad #كود #MW4` (+ topic tag). Always, on every campaign post.
- **Schedule:** 4 posts/day at 13:00, 16:00, 19:00, 22:00 Morocco, alternating days: (campaign, campaign, warm-up, campaign) then (campaign, warm-up, campaign, warm-up).
- **Warm-up content:** NO #ad and NO tagging anyone — but DO add normal relevant hashtags (e.g. #gta6 #أبو_فله #العاب #اكسبلور).
- Space posts ~2+ hours; avoid 00:00–09:00 Morocco. Instagram flagged the account for **unoriginal content** after many near-identical clipped posts — prefer original/transformed content, fewer similar posts per day.

## Repo layout
- Branch `claude/affectionate-hawking-iom3sr` (raw links use this branch path until merged to main).
- `abofalah/` warm-up (horror reaction, facecam box): clip01–14. 10 split (cam top / film bottom), 4 wide (frame on black, hook above).
- `bandareta/` warm-up (Saudi horror-comedy film, no facecam): clip01–20, 4:5 face-tracked crop or wide frame, hook above the whole clip. No captions on warm-up.
- `ep2/` campaign (TM فيصل × فهد سال podcast): split, podcast top / Bashar gameplay bottom, hook 4.5 s, captions. clip01–27 (no 16).
- `ep3/` campaign (MW4 challenge, 4K): 01–03,08,09 facecam-top split; 04,05,10–13 podcast/studio top + EP3 gameplay bottom. Many EP3 moments were already posted earlier — check Buffer history before reusing.
- `ep1/` campaign (أوسمز podcast, 4K): split + Bashar gameplay + captions. Already-posted EP1 topics (skip): grocery street closed, London exam 20/20, mom & America, Joy Award, 8 months no income, university no friends, Saudi clubs goalkeeper offer, "people are مصالح", name meaning, closest YouTuber.
- `tools/`: `render_ep.py` (podcast + gameplay split, shot-aware, captions, `gright` = gameplay right edge), `render_box.py` (fixed facecam box layouts), `render_film.py` (film layouts, pre-roll trim for sources that show black after a seek), `clipcaps.py` (large-v3 word-timed captions per clip; fix text by hand after), `hookimg.py` (colours: bw/wb/by/yb).
- **Bottom gameplay: always zoom in (gzoom ~1.2, gright left of the cam box) so the streamer's face never shows** — a bit of the box edge is OK. Zoom only; never blur or cut.
- X-only clips (`xonly/`): top-X style = same podcast moment, different gameplay, often no hook (`hookstyle: none`) — the post text is the hook.
- Bottom gameplay for EP1/EP2: also use the Kaydra stream (Drive content folder) — not only Bashar — so clips don't repeat the same footage.
- Bashar gameplay is mostly dark in its campaign part; use bright windows only (brightness map) and vary zoom/crop per clip.
- Whisper model: faster-whisper large-v3 (captions) / large-v3-turbo (full-source scan), int8 CPU; set `HF_HUB_DISABLE_XET=1`.
  Fonts: Vazirmatn (install from npm `vazirmatn` if missing), NotoColorEmoji. Python: faster-whisper, pillow (raqm), opencv-python-headless<5, numpy.
- Buffer: list past posts with GraphQL `posts(input:{organizationId:"6afac0182fbcba384e4540d0", filter:{channelIds:[...], status:[sent]}})`; delete with `deletePost(input:{id})`.

## Posting history (as of 2026-11-20)
- Campaign EP1 (Osmz podcast) and EP3 challenge: many clips posted 2026-11-02…18 (see Buffer history). Old files deleted.
- Old warm-up (Shonq suite vlog): 01, 03, 05 posted. Warm-up batch 03 (GTA 6): clip09_a posted; folder deleted 2026-11-20.
- Scheduled 2026-11-20 (Morocco = UTC): 09:00 abofalah/clip07, 13:00 ep2/clip07, 18:00 bandareta/clip17 — each on TikTok + Instagram.

## Weekly workflow (from 2026-11-23)
- Mix (from 2026-11-24): ~75% voiceovers, ~25% podcast (No Scope) clips + warm-ups. Voiceover scripts must be built for retention: open-question first line, payoff held to the end, a new beat every 3-4 s, ~20 s, loop ending.
- Batch one week at a time: campaign for the whole week (voiceovers prioritised), warm-ups only 3 days ahead (remind owner for fresh warm-up content).
- Files: `weekN/` (vo_*, pod_*, wu_*), plan + captions + queue state in `weekN/post/`. Buffer allows only **10 scheduled posts per channel** → `tools/topup.py weekN/post/plan.json` fills the queue in date order; a daily scheduled task (10:37 Morocco) runs it and checks analytics.
- Week 1 (Nov 23–29): 11 voiceovers + 7 podcast clips (Kaydra part2 gameplay, box hook) + 4 أبو فله GTA 6 warm-ups (Mon–Wed; wide full-frame layout because he switches between cam box and full-screen face).
- Week 3 (Dec 10–13): 3 posts/day (2 voiceovers + 1 podcast) at 13:00/16:00/19:00 UTC on mo.gamer67. Owner asked for **different hook looks** each clip: `tools/hookstyles.py` (yb, wb, outline, youtline, gold) — `HOOKSTYLE=<style>` for render_vo.py, `"hookstyle": "s:<style>"` for render_ep.py. No Saudi/Khaliji-themed hooks (owner rejected). Avoid trailer shots with North Korean leader portraits/flags. Kaydra stream has dark death-fades: pick gameplay with the brightness scan (`work/w3/scan_*.json`, `kfix.py`, `build_game.py`).

- **Hook colours (owner, 2026-12-14): ONLY white, black, yellow** (text and box). Allowed: black on white box, white on black box, yellow on black, or plain white/yellow text with outline (no box). NEVER red, never tilted/rotated boxes (no `sticker`, `red`, `news`). On a black background never add a dark/grey box — use black text on a white box, or plain white text with no box.

## TWO HARD RULES (owner, 2026-12-17)
1. **Post ONLY on TikTok mo.gamer67 (`6b0fef4b8541f09ecb1a5398`).** No Instagram (success.mindset61 stopped), no other account.
2. **Use ONLY the normal Buffer** (the connector named just "Buffer" / api.buffer.com with the proxy key, org `6afac0182fbcba384e4540d0`).
   NEVER use the "Buffer tatakaaay06" or "Buffer mod" connectors (`mcp__Buffer_tatakaaay06__*`, `mcp__Buffer_mod__*`).

## Week 5 (from 2026-12-19): 5 TikTok posts/day
- Times 10:00, 12:30, 15:00, 17:00, 19:00 UTC (Morocco). Daily mix: 1 voiceover, 1 podcast (EP1/EP2), 1 Cambotar, 2 Fahd Sal gameplay.
- Plan `week5/post/plan.json` (Dec 19–22). Routine runs topup at 10:37 and 19:37 (queue limit 10 = 2 days).

## Week 6 (from 2026-12-23): 6 TikTok posts/day, NO regular voiceovers (owner, 2026-12-22)
- Stop the ElevenLabs voiceover videos. Content = Fahd Sal gameplay + Cambotar PC settings (~40% based on the owner's example clips, ~60% new/bold; strong hooks) + No Scope podcast EP1/EP2/EP3.
- 6 posts/day for 7 days at 09:00, 11:00, 13:00, 15:00, 17:00, 19:00 UTC (daily: 3 Fahd, 1 Cambotar, 2 podcast). Plan `week6/post/plan.json` (Dec 23–29).
- Queue limit 10: no daily routine any more — set a ONE-SHOT reminder (send_later) before the queue runs out, then run topup again.
- Fahd Sal speaks English; the story scenes carry burned-in Arabic subtitles with speaker labels — captions are rewritten from those (yellow labels `<y>…</y>` in render6). Avoid scenes with North Korean leader portraits/flags.
- EP3 is a challenge video with frequent studio cutaways: for gameplay under podcast clips use `work/w6/e3reel.mp4` (clean EP3 gameplay runs only, cam-box detection) — never raw EP3 time ranges.

## ONLY TWO SOURCES (owner, 2026-12-25)
- From now on use **ONLY the Fahd Sal gameplay video and the Cambotar video** (both for the main picture and for gameplay underneath). No podcast EP1/EP2/EP3, no Bashar, no Kaydra, no EP3 reel.
- The podcast clips and cambo_c03/c05 (EP3 gameplay underneath) that were not in Buffer yet were taken out of `week6/post/plan.json`.
- Owner wants quality over quantity: "hero" clips, chosen from scratch, every detail polished.

## Hero clips (`hero/`, scripts in `tools/hero/`, 2026-12-25)
- `hero/fahd_makarov.mp4` (26 s): Price vs Makarov, black-and-white flashback to Soap's death, beating, Fahd's reaction. `hero/cambo_90vs780.mp4` (28 s): "which one is 780 FPS, 1 or 2?" split picture, 4 numbered settings, counter 90 -> 780, reveal, list to save. Captions in `hero/post/`.
- Scheduled on TikTok mo.gamer67: Fahd 2026-12-25 17:00, Cambotar 2026-12-26 11:00 (UTC). Old-source posts (podcast p10/p14, cambo c04/c07) were cancelled in Buffer; `week6/cambo_c06.mp4` (same moment as the hero) is out of the plan: never post it.
- 780 FPS is WITH DLSS 6X frame generation (the benchmark's own bar shows ~120-140): always mention the frame generation.
- What made them good: facecam sharpened with an upscaler (`srcam.py`), voice separated from game sound (`sep.py`), separate voice/game/effects levels with ducking, zooms that follow the action, 50% slow motion from the 60 fps source, stray frames checked at every cut, swear words muted, captions transcribed back from the final mix.
- English inside Arabic lines: join words with `_` (`Ray_Tracing`) so the order stays correct.

## AI label + next batch (owner, 2026-12-27)
- **Every TikTok post gets the AI-generated label** through Buffer (`metadata.tiktok.isAiGenerated: true`; `tools/buffer_post.py` sets it by default).
- **Next batch (only when the owner says start):** mix two styles: split screen AND the normal horizontal one (`viral/fahd_korea.mp4` style: 16:9 video on black, 2-line hook in a yellow box with black text above it for the whole clip; scripts `tools/hero/fahd_korea.py`, `fahd_korea2.py`).

## Week 7 (from 2026-12-27): both styles mixed, 3 TikTok posts/day (09:00, 13:00, 19:00 UTC)
- Horizontal style: `tools/hero/horiz.py CONFIG.json OUT.mp4`. Split-screen style: `tools/hero/split.py` (camera follows the face, same sound chain). Configs used are in `week7/cfg/`.
- `week7/horiz_h1..h5` (Fahd story scenes) and `week7/split_s1..s4` (s1 Fahd elevator, s2-s4 Cambotar). Plan `week7/post/plan.json`; older week 6 Fahd clips were moved to the 09:00 slots up to Jan 3.
- Queue limit is 10, so `tools/topup.py week7/post/plan.json` runs again from one-shot reminders.
- Story scenes with dialogue hold viewers best (about 10 s average against 4-5 s for pure shooting). Hooks: no Gulf words that other Arabs may not understand.
- Fahd source ranges used here: 116-122, 149-175, 1525-1562, 2732-2748, 2789-2859, 3678-3723, 3946-4024, 5055-5134 (4252-4300 as footage underneath). Cambotar: 191-211, 458-498, 853-870.

## Week 8 (from 2026-12-29): 5 TikTok posts/day (09:00, 11:30, 14:00, 16:30, 19:00 UTC; Dec 29: 04:50, 09:00, 13:00, 16:00, 19:00)
- Owner's example: @gamirssaudi video 7724310475550264615, ~240k views: Fahd story scene, funeral + paper (source 2618-2712), hook on the seam between camera and game. Our version `week8/split_v1.mp4` (posted Dec 29) in OUR split-screen style; variation `horiz_h11` (same paper, other hook and format) on Jan 1. Do not make many versions of the same scene (flag risk).
- `week8/horiz_h6..h13`: story scenes with dialogue (horizontal, because the burned-in subtitles get cut off in split screen). Split screen fits scenes without dialogue.
- Plan `week8/post/plan.json` (Dec 29 - Jan 2 09:00); week 7's last clips moved into it. New clips are needed from Jan 2.
- New tool options: horiz.py `xf` (crossfade game sound at cuts), `mb` (background level during mutes), `bg` (background gain over time); split.py `up` (lift the hook box, px).
- Fahd ranges used: 44-84, 203-249, 2392-2457, 2492-2539, 2557-2607, 2627-2731, 3246-3304.

## Week 9 (Jan 2 - Jan 3, made 2026-12-30): 5 TikTok posts/day (09:00, 11:30, 14:00, 16:30, 19:00 UTC)
- Best clip so far: `week8/split_v1` (funeral scene, split screen): 1,144 views and 16.7 s average watch on day 2, against 200-450 views for the others. Recipe: story scene with dialogue + split screen + hook on the seam.
- Story scenes DO fit split screen (crop width 794 px around x=960) when the burned-in subtitle line is under ~850 px wide in the source; check with a preview first. Wider lines: use the horizontal style.
- `week9/split_s1..s5` (Fahd story scenes), `split_s6` (Cambotar), `horiz_h14..h16`. Configs `week9/cfg/`, plan `week9/post/plan.json` (also holds week 6 f21).
- Fahd ranges used here: 84-116.5, 249-272.7, 338.7-363, 2313.7-2321, 2340-2392, 2467-2490, 3351-3363, 3415-3440, 3853-3884, 3917-3941. Cambotar: 1341-1359.
- The two source videos are nearly used up: no strong unused moments left. A new source video from the owner is needed for Jan 4 onwards. Never fill days with weak clips.

## Week 10 (Jan 1 - Jan 7 2027): copy the viral North Korea clips (owner, 2027-01-01)
- Owner sent 7 TikTok examples (60k-670k views; gamirssaudi, fjdkvdgfhbi). All are Fahd Sal's **North Korea story scenes**. ~80% of the week must be clips from 3 categories: **cat 1** same hook as the example, other colour, other first/last seconds (once per example: a1-a6); **cat 2** rephrased hook + small changes (b1-b6); **cat 3** new clips inspired by them (c1-c10, d1, d3, e1, e2; the most). The other ~20%: week 8/9 clips.
- What they share: hook names "زعيم كوريا الشمالية" + 🇰🇵💀, the **whole 16:9 game picture with its burned-in subtitles**, 38-82 s, almost no cuts. Our own best clips are the same scenes.
- Tool `tools/hero/boxcam.py CONFIG.json OUT.mp4`: square camera box on top, hook on the seam, full game picture below, dim blurred background (`flip` = hook on top, game, camera below). Configs `week10/cfg/`, plan `week10/post/plan.json` (35 slots incl. Jan 1 09:00, 5/day).
- Keep versions of the same scene days apart (a second version 2 h later got 3 views). Example 7725131076993109287 is age-restricted by TikTok: not viewable. Avoid the hanging scene (3590-3676), blood (3304-3322) and the line at 3784-3792 (real politics).
- **Don't send finished clips in the chat: just schedule them** (owner, 2027-01-01), unless he asks to see them.

## Week 11 (from 2027-01-02): Cambotar + Fahd gameplay split style (owner, 2027-01-02)
- **Mix per 5 posts/day: 60% this new style, 30% Korea style (week 10 clips), 10% other strong clips.**
- New style: split screen, hook on the seam for the whole clip, sound = Cambotar only (gameplay silent), hook is about what Cambotar says. Two versions, alternated: **A** Cambotar on top / Fahd gameplay below; **B** (`"flip": true`) Fahd gameplay on top / Cambotar below.
- **Fahd's camera must never be visible:** gameplay crop x0 >= 366 always (used: x0 482, y0 10, w 956, which also cuts the subtitles).
- Tool `tools/hero/split.py` (new: `flip`, black hook, `"ui"` = fixed crop for settings screens). `bot` times are SOURCE times of the Cambotar clip. Configs `week11/cfg/`, plan `week11/post/plan.json` (Jan 2 14:00 - Jan 7 19:00).
- Cambotar ranges used (m1-m18): 55-68, 157-181, 270-290, 344-358, 371-397, 406-418, 513-530, 554-564, 655-668, 683-700, 736-746, 759-770, 790-794, 799-826, 952-965, 1013-1027, 1141-1152, 1174-1181, 1234-1259, 1317-1339. Little unused Cambotar material is left: a new source is needed for this style after Jan 7.
- Bright Fahd action for gameplay halves: 744-804 (gamma 1.35), 1784-1794, 2130-2160, 4806-4853, 4914-4934, 4952-5003, 5007-5030. Avoid red damage screens and the objective text (786-788, 4948-4953, 4866-4868, 5031+).
- Week 10 clips not used in this plan stay in reserve: a5, a6, b2-b6, c7, c10, d1, d3, e1, e2.
- Run only ONE `sep.py` at a time (two run out of memory).
