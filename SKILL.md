---
name: "learn-wrapped-card"
description: Build year-in-review images from a Microsoft Learn transcript, in two kinds. "Certification Wrapped" covers the year's Applied Skills and certifications with study time by category. "Learn Wrapped" covers every module and learning path, including those that never led to a credential.
---

# Microsoft Learn Wrapped cards

Turn a Microsoft Learn transcript into shareable images. There are two kinds, and they are different things, so name them differently:

- **Microsoft Learn Certification Wrapped** (credentials only): a blue banner, a credentials-per-category chart, a study-hours-per-category chart, and a list of every Applied Skill and certification earned in the year. Built with `scripts/generate_card.py`.
- **Microsoft Learn Wrapped** (all learning): modules and learning paths completed in the year, whether or not they led to a credential. Totals, study hours by category, modules per month, longest modules. Built with `scripts/generate_learn_card.py`.

Ask which the person wants, or offer both. Many people did a lot of learning that never produced a credential, so when they say "wrapped" with no qualifier, build both.

## What you need

- The person's Microsoft Learn transcript as a PDF. They must download it themselves from the Learn portal: sign in at learn.microsoft.com, open their profile, choose Transcript, then download or print it to PDF. Ask for it before starting if it is not attached.
- A browser that can open learn.microsoft.com pages, or the Microsoft Learn MCP server, to read study times.
- Python 3 with `pillow` and `numpy`. `pdftotext` (poppler) for the transcript.

## Steps

1. **Read the transcript.** Run `scripts/extract_transcript.sh transcript.pdf`. Keep only credentials earned in the target year. Applied Skills and certifications are listed separately. Check the totals against the count shown on the transcript's first page before going on.
2. **Find each credential's study time.** Open the credential page and read the learning path duration under "Prepare for the assessment". Add up the paths if there are several (certifications often have several). Pages render in the browser, so read them from a loaded page, not from a plain download. Do not use the assessment time; it is not study time.
3. **Handle retired or missing study times.** A retired Applied Skill or certification page may have no learning path ("No training available", a 404, or no Prepare section). Fall back to the transcript: find the modules completed shortly before the credential date that belong to its prep (same topic or learning path), and add up their durations. Say in the reply which modules you counted and that the figure is an estimate; leave out modules shared with another credential's prep if you cannot tell which one they counted for. A newer version of the same skill with a live learning path can also be used, if the person agrees. If nothing in the transcript fits, leave the time empty; the card shows "no study time listed". Never invent a number.
   Tip: the Learn catalog at `https://learn.microsoft.com/api/catalog/?type=appliedSkills,learningPaths,modules,certifications&locale=en-us` (fetched from a loaded Learn page in the browser) lists each Applied Skill's learning path id under `study_guide` and every path and module with `duration_in_minutes`. Certification pages need to be read in the browser: look for the text after the last "Prepare for the exam".
4. **Sort into categories and show the sorting first.** Default categories are Developer, AI, Data, Security, Infra and Business ops. Use the credential's product page when unsure. Rules this person confirmed: Copilot Studio and Power Platform go under Business ops; Secure AI goes under Security; Azure Container Apps goes under Infra; Foundry agent and chat-app skills go under AI; AI research agents reports go under Business ops. Show the sorting to the person and let them move items before building.
5. **Write the data file.** Copy `examples/example-data.json`. Each item has `title`, `type` (`skill` or `cert`) and `minutes`. Add the exam code to certifications, for example `(DP-700)`. Confirm the code on the certification page, not from memory.
6. **Generate the credentials card.** `python3 scripts/generate_card.py data.json card.png`. The title defaults to "Microsoft Learn Certification Wrapped"; set `"title"` in the data file to change it.
7. **Generate the all-learning card (Learn Wrapped).** Build a `learn-data.json` like `examples/example-learn-data.json` from the transcript's module and learning path lists for the target year: one entry per module with `date`, `minutes`, `theme`, `passed` (true when the assessment shows a pass) and `title`, plus `learning_paths`, `credentials`, `certs` and `skills` counts. Use the same six categories as the credentials card (Developer, AI, Data, Security, Infra, Business ops), not new themes. Map each module by topic: GitHub and app development to Developer; AI, agents, Foundry and machine learning to AI; Fabric, Power BI and data to Data; security to Security; Azure administration and infrastructure to Infra; Power Platform, Copilot Studio, Microsoft 365 and Dynamics to Business ops. Tell the person the mapping. Then run `python3 scripts/generate_learn_card.py learn-data.json learn.png`.
8. **Check the pictures.** Open each PNG and look at it. Nothing should be cut off. Check the banner and tile totals against your own sums (for example, modules and hours against the transcript's lists, credentials against the first page).
9. **Make the LinkedIn versions (default for posting).** Wide posters shrink badly in the LinkedIn feed, so for sharing build 4:5 two-image sets with large text: `python3 scripts/generate_cert_slides.py data.json cert1.png cert2.png` and `python3 scripts/generate_learn_slides.py learn-data.json learn1.png learn2.png`. Slide 1 is the headline numbers and category bars; slide 2 is the detail (every credential, or modules per month and longest modules). Suggest posting each pair as a carousel. Keep numbers in the post text out of anything already shown on the images.
10. **Flag bulk completions.** If many modules are logged on one day, especially long ones with no assessment record, tell the person: it can inflate a month or a theme. Offer the total without that batch.

## Rules the card follows

- Categories run from most study hours to least, in the list and in the hours chart. The credentials chart runs from most credentials to least.
- Inside a category, the certification comes first, then skills from longest to shortest study time.
- Every credential uses its category colour. A filled dot is an Applied Skill and a ring is a certification.
- The banner shows total credentials, certifications, Applied Skills and rounded study hours.
- Study hours on the credentials card are the learning paths on the credential pages. On the Learn Wrapped card they are the modules' listed durations. Neither is the time the person actually spent; say so.

## Privacy and sharing

- The card has no personal name by default. Put a handle or hashtag in the `footer` field only if the person wants it.
- Do not paste the transcript or its sharing link into a public repo. The example data in this repo has no personal details.
- If posting to social media, follow the program's link and post rules; the image itself contains no links.
