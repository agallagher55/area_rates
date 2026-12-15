# Email Drafts

Running log of emails drafted for the area rates process, newest first.
Each entry notes who it's for, its status, and any figures to confirm before sending.

---

## 2026-12-11: GIS Authenticator Ticket, connectivity check (to Josh Ivey)

**To:** Josh Ivey (Finance)
**Cc:** Sarah Stahlhut, Anja Grauer, Adrian Vaughan (Gravity IT), Rob Farmer, Abiola Osibanjo, Sanjeev Sharma (all on Josh's original email), plus Lucie Kendell (leads the production plan for externalization)
**Status:** Draft, not sent. Rewritten 2026-12-15 after reading the "RE: Externalization - SAP update" thread
(Aug 25 to Nov 19, 2026). The first version said nothing had changed and that Live TRM already used a token;
that thread shows the token change has only been tested in QA and is not in SAP Production yet.
**Before sending:**
1. Check whether the **Prod** GIS service `Area_Rates/Area_Rate_Overlay_Result` is still public or now secured: open
   its `.../MapServer/1/query?where=1%3D0&f=pjson` URL in a private browser window (not signed in). Data or an empty
   result means public; "Token Required" (499) means secured. Fill in the bracketed line below.
2. Ask Lucie where the production plan for externalization stands (she said a concrete plan would come in early December).
**Send as:** a reply on Josh's Dec 10 "GIS Authenticator Ticket" email.

**Subject:** RE: GIS Authenticator Ticket

Hi Josh,

Here is where the token authentication ("GIS authenticator") stands for each environment.

**QA:** Gravity's token authentication was set up in the SAP quality system (SQ1) and tested against the secured QA area rate service on September 28. Sanjeev retrieved all five rates successfully. Nothing has changed on the GIS side since then, and QA now has the Winter data loaded, so a fresh test call from QA TRM should work without changes.

**Live:** As far as I know, Gravity's token changes are still sitting in SQ1 and have not been moved to SAP Production, so Live TRM still calls the Prod service the original way. [The Prod GIS service is still public, so Live TRM should connect as it does today. / The Prod GIS service is now secured, so Live TRM needs the token changes moved to Production before it can connect.] Moving the token changes to Production and securing the Prod service need to happen together. Lucie is preparing that plan, so I've copied her here.

Could Gravity run a test call from QA TRM, and from Live TRM, whenever convenient? If anything fails, send me the error message and the time of the attempt and I'll check it on our end.

Thanks,
Alex

---

## 2026-12-10: 2026 Local Transit boundary follow-up (to Tristan Marvin, Marcela)

**To:** Tristan Marvin
**Cc:** Marcela (surname TBC)
**Status:** Not sent, no longer needed. Tristan posted the 2026 Local Transit record to Prod on Dec 10 (Teams).
**Send as:** a reply on Tristan's Dec 9 "RE: Assessment Roll" message.

**Subject:** RE: Assessment Roll

Hi Tristan,

Thanks for checking with Marcela. Just following up on the 2026 transit area. Everything else for Josh's Dec 18 test is built in QA, so transit is the last piece.

A few details that would help:

- It needs to be a record in Prod `SDEADM.LND_area_rate_transit` with DESCRIP set to exactly **2026 Local Transit**, since that is what the area rate script selects on. If you'd prefer different wording, let me know and I'll match it.
- For reference, the July run used a "2026 Local Transit" boundary (SDATE 2026-07-07, source LIC-PROPMAP, about 353.4 km²) that never made it into Prod. I still have a copy if it's useful as a starting point, or if the boundary hasn't changed since July.
- If it can be in Prod by **Monday, Dec 15**, that leaves time to run transit, load QA and check it before the 18th.

Thanks,
Alex

---

## 2026-12-10: Winter 2026 area rates, QA status and changes (to Josh Ivey)

**To:** Josh Ivey (Finance)
**Cc:** Kevin Berrigan, Tristan Marvin (both on the original Assessment Roll thread)
**Status:** Draft, not sent
**Before sending:** all nine area rates are loaded in QA as of 2026-12-11 (post-load check passed); the spot checks are done (2026-12-11); ready to send; optionally spot check 41252198 in Pro against its private road polygon (40056350 checked 2026-12-11).
**Send as:** a reply on the "RE: Assessment Roll" thread.

**Subject:** Winter 2026 area rates: QA status ahead of Dec 18

Hi Josh,

A quick update on the Winter 2026 area rate run in QA, ahead of your test on the evening of December 18.

**Where things stand**

- All nine area rates are built and loaded in QA from the December parcel data: BID, ComFac, Active Transportation, Fire, Tax Designation, Commercial, Stormwater, Private Roads and Transit.
- Transit (M060) covers 105,776 properties and 104,851 accounts, compared with 105,675 and 104,754 in July (about +100 each, under 0.1%). It uses the same boundary as July.
- QA is ready for your test on the 18th.

**Changes you will notice**

While checking this run, I found that the Commercial and Private Roads results currently in the table (loaded July 2026) appear to have been built from 2023 working data rather than current data. This run corrects that, so both rates will show more change than usual compared with July:

| Area rate | July 2026 table | Winter 2026 (QA) | Change |
|---|---|---|---|
| Commercial (M100 to M140), properties | 166,240 | 170,977 | +4,737 (+2.8%) |
| Commercial, accounts | 164,014 | 168,710 | +4,696 |
| Private Roads (R000 to R210), properties | 959 | 969 | +10 |
| Private Roads, accounts | 947 | 960 | +13 |

The Commercial increase is mostly new and changed parcels since 2023. Private Roads gains are mainly new subdivision lots in R060 and R200.

**For your confirmation: properties dropping off Private Roads**

22 properties that are coded in the July table fall outside the private road boundaries in the current parcel data. Either they only touch the boundary by a sliver (under 2% of the lot) or they no longer touch it at all. The boundaries themselves haven't changed since 2014 to 2019, so this appears to come from parcel changes since 2023. All 22 are still active on the roll, so these owners would stop being charged the rate. Please let me know if any of them should keep their code.

| Area rate | PIDs |
|---|---|
| R120 (6) | 40846339, 41034018, 41034042, 41034059, 41034067, 41034075 |
| R140 (8) | 41219064, 41219072, 41222811, 41252065, 41252073, 41252107, 41252180, 41252198 |
| R180 (8) | 40044620, 40045429, 40056210, 40056285, 40056293, 40056335, 40056350, 40056376 |

I can send the full property and account lists for any of these if that helps your review.

Thanks,
Alex

---
