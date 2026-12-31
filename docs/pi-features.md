# The Pi's 700 features on a PC

| Status | Features | What it means |
|---|---|---|
| Tested on Windows | 668 | A test uses it on a real Windows computer |
| Should work | 9 | It uses nothing that only Linux has, as far as I found, but no test uses it on Windows yet |
| Needs a program | 5 | The setup doesn't install that program yet |
| Needs a Pi | 11 | It's about the Pi's own hardware or setup |
| Off on purpose | 7 | It shares things on the home network, and the PC version is private to one computer |

Made by `pc/feature_status.py`. Descriptions come from the Pi's own feature plan.

## A. Self-training engine (150)

| | Feature | On a PC |
|---|---|---|
| 1 | Nightly training | Tested on Windows |
| 2 | Wikipedia quizzes | Tested on Windows |
| 3 | Only checked answers count | Tested on Windows |
| 4 | Memory notebook | Tested on Windows |
| 5 | Mistake notebook 2.0 | Tested on Windows |
| 6 | Weak-topic finder | Tested on Windows |
| 7 | Difficulty levels | Tested on Windows |
| 8 | Spaced repetition | Tested on Windows |
| 9 | Nightly helper-brain training | Tested on Windows |
| 10 | Test before keeping | Tested on Windows |
| 11 | Automatic undo | Tested on Windows |
| 12 | Brain versions | Tested on Windows |
| 13 | Collapse guard | Tested on Windows |
| 14 | No-repeat filter | Tested on Windows |
| 15 | Fact freshness | Tested on Windows |
| 16 | Learns from 👍 and 👎: answers you like become examples, and answers you dislike get re-checked | Tested on Windows |
| 17 | "That's wrong" button | Tested on Windows |
| 18 | Learns from your two-answer picks | Tested on Windows |
| 19 | Self-critique | Tested on Windows |
| 20 | Teacher and student | Tested on Windows |
| 21 | Router training | Tested on Windows |
| 22 | Spelling-fixer brain | Tested on Windows |
| 23 | Title-writer brain | Tested on Windows |
| 24 | Math AI Course 4 | Tested on Windows |
| 25 | Math AI Course 5 | Tested on Windows |
| 26 | Math AI Course 6 | Tested on Windows |
| 27 | Bigger math brain | Tested on Windows |
| 28 | Automatic course moves | Tested on Windows |
| 29 | "What I learned today" report | Tested on Windows |
| 30 | Optional email digest of that report | Tested on Windows |
| 31 | Training dashboard | Tested on Windows |
| 32 | Learning curve chart | Tested on Windows |
| 33 | Brain comparison | Tested on Windows |
| 34 | Practice replay | Tested on Windows |
| 35 | Heat-safe training | Needs a Pi |
| 36 | Power-safe training | Tested on Windows |
| 37 | Quiet hours | Tested on Windows |
| 38 | Training queue | Tested on Windows |
| 39 | Confidence learning | Tested on Windows |
| 40 | Question variety | Tested on Windows |
| 41 | Trick questions | Tested on Windows |
| 42 | Topic packs | Tested on Windows |
| 43 | Your own topic | Tested on Windows |
| 44 | Learning goals | Tested on Windows |
| 45 | Saved examples library | Tested on Windows |
| 46 | Forgetting test | Tested on Windows |
| 47 | Training log in the build log style | Tested on Windows |
| 48 | Export and import brains | Tested on Windows |
| 49 | Reset button | Tested on Windows |
| 50 | Training settings page | Tested on Windows |

## B. Accuracy and honesty (51110)

| | Feature | On a PC |
|---|---|---|
| 51 | Source-first answers | Tested on Windows |
| 52 | Numbered citations [1] [2] that link to the exact Wikipedia section | Tested on Windows |
| 53 | Claim checker | Tested on Windows |
| 54 | "I don't know" mode | Tested on Windows |
| 55 | Confidence label on every answer | Tested on Windows |
| 56 | Two-source check | Tested on Windows |
| 57 | Vote of 3 | Tested on Windows |
| 58 | Number guard | Tested on Windows |
| 59 | Date guard | Tested on Windows |
| 60 | Unit guard | Tested on Windows |
| 61 | Name guard | Tested on Windows |
| 62 | Quote guard | Tested on Windows |
| 63 | Contradiction finder | Tested on Windows |
| 64 | Freshness label | Tested on Windows |
| 65 | Today's date in every answer that depends on time | Tested on Windows |
| 66 | Knowledge-cutoff honesty | Tested on Windows |
| 67 | Retry with a stricter prompt if the checker fails, up to 2 times | Tested on Windows |
| 68 | Fallback answer | Tested on Windows |
| 69 | Answer review screen | Tested on Windows |
| 70 | Math double check | Tested on Windows |
| 71 | Code check | Tested on Windows |
| 72 | Chart check | Tested on Windows |
| 73 | Science constants table | Tested on Windows |
| 74 | Periodic table built in | Tested on Windows |
| 75 | Country facts table | Tested on Windows |
| 76 | Planet and space table | Tested on Windows |
| 77 | Spelling and definitions from Wiktionary | Tested on Windows |
| 78 | Common-mistake list | Tested on Windows |
| 79 | Opinion vs fact label | Tested on Windows |
| 80 | "Explain how you know" button | Tested on Windows |
| 81 | Uncertain words | Tested on Windows |
| 82 | Rounding rules | Tested on Windows |
| 83 | No fake links | Tested on Windows |
| 84 | No fake books or papers | Tested on Windows |
| 85 | Ambiguity questions | Tested on Windows |
| 86 | Follow-up check | Tested on Windows |
| 87 | Safe-to-say-no list | Tested on Windows |
| 88 | Accuracy score page | Tested on Windows |
| 89 | Test set of 1,000 questions with known answers, run every night | Tested on Windows |
| 90 | Trap test set | Tested on Windows |
| 91 | Score history | Tested on Windows |
| 92 | Wrong-answer reports | Tested on Windows |
| 93 | Fixed-answer memory | Tested on Windows |
| 94 | Medical, legal and money caution | Tested on Windows |
| 95 | Calculator-style exactness | Tested on Windows |
| 96 | Fractions stay exact (1/3, not 0.333…), with a decimal next to them | Tested on Windows |
| 97 | Significant figures for science answers | Tested on Windows |
| 98 | Time zone math for "what time is it in Tokyo?" | Tested on Windows |
| 99 | Calendar facts | Tested on Windows |
| 100 | Sports and records | Tested on Windows |
| 101 | "Newest" questions ("newest iPhone") are always looked up | Tested on Windows |
| 102 | Translation check | Tested on Windows |
| 103 | Answer length check | Tested on Windows |
| 104 | No made-up personal facts about you | Tested on Windows |
| 105 | Self-consistency across chats | Tested on Windows |
| 106 | Repeat-question cache | Tested on Windows |
| 107 | Source quality ranking | Tested on Windows |
| 108 | Reading the whole section, not just the first sentence, for numbers | Tested on Windows |
| 109 | Error bars on estimates, like "about 8 to 9 billion people" | Tested on Windows |
| 110 | Honest model card note | Tested on Windows |

## C. Making images (111150)

| | Feature | On a PC |
|---|---|---|
| 111 | Text to image | Tested on Windows |
| 112 | Progress bar with time left, since a picture takes minutes on a Pi | Tested on Windows |
| 113 | Preview while drawing | Tested on Windows |
| 114 | Sizes | Tested on Windows |
| 115 | Styles | Tested on Windows |
| 116 | Prompt helper | Tested on Windows |
| 117 | Negative prompt | Tested on Windows |
| 118 | Seed number | Tested on Windows |
| 119 | 4 variations | Tested on Windows |
| 120 | Remix | Tested on Windows |
| 121 | Upscale | Tested on Windows |
| 122 | Background remover | Tested on Windows |
| 123 | Image to image | Tested on Windows |
| 124 | Sketch pad | Tested on Windows |
| 125 | Profile picture maker | Tested on Windows |
| 126 | Chat title images | Tested on Windows |
| 127 | Diagram maker | Tested on Windows |
| 128 | Chart maker | Tested on Windows |
| 129 | Thumbnail helper | Tested on Windows |
| 130 | Text on pictures | Tested on Windows |
| 131 | Gallery | Tested on Windows |
| 132 | Favorites and folders in the gallery | Tested on Windows |
| 133 | Download as PNG or JPG | Tested on Windows |
| 134 | Share link for one picture, on your home network only | Off on purpose |
| 135 | Image queue | Tested on Windows |
| 136 | Night mode for pictures | Tested on Windows |
| 137 | Heat-safe drawing | Needs a Pi |
| 138 | "AI-made" label stamped in the corner by default | Tested on Windows |
| 139 | Safety filter on the words | Tested on Windows |
| 140 | Safety filter on the picture | Tested on Windows |
| 141 | No real people | Tested on Windows |
| 142 | Picture describer check | Tested on Windows |
| 143 | Style presets you save ("my channel style") | Tested on Windows |
| 144 | Color palette picker | Tested on Windows |
| 145 | Aspect-ratio guides for YouTube, Shorts and posts | Tested on Windows |
| 146 | Image history in chat | Tested on Windows |
| 147 | "Make a picture of this answer": one tap turns an answer into an illustration | Tested on Windows |
| 148 | Icon maker | Tested on Windows |
| 149 | Image time and settings info saved with each picture | Tested on Windows |
| 150 | Picture practice | Tested on Windows |

## D. Reading images and files (151180)

| | Feature | On a PC |
|---|---|---|
| 151 | Upload a photo and ask about it ("what is this part?") | Tested on Windows |
| 152 | Read text in images (OCR): signs, worksheets and screenshots | Tested on Windows |
| 153 | Circuit photo helper | Tested on Windows |
| 154 | Error screenshot helper | Tested on Windows |
| 155 | Math photo solver | Tested on Windows |
| 156 | Diagram explainer | Tested on Windows |
| 157 | Plant, rock and bug guesses, marked as guesses | Tested on Windows |
| 158 | Compare two pictures | Tested on Windows |
| 159 | Count objects in a photo, marked as an estimate | Tested on Windows |
| 160 | Describe a picture for accessibility | Tested on Windows |
| 161 | PDF upload | Tested on Windows |
| 162 | Word documents | Tested on Windows |
| 163 | Spreadsheets | Tested on Windows |
| 164 | Code files | Tested on Windows |
| 165 | Text files and Markdown | Tested on Windows |
| 166 | Multiple files at once | Tested on Windows |
| 167 | File summary | Tested on Windows |
| 168 | Quote finder | Tested on Windows |
| 169 | Table extractor | Tested on Windows |
| 170 | Drag and drop files into the chat | Tested on Windows |
| 171 | Paste images straight from the clipboard | Tested on Windows |
| 172 | File size and type check before uploading | Tested on Windows |
| 173 | Files stay on the Pi, locked with your account's encryption | Tested on Windows |
| 174 | File library | Tested on Windows |
| 175 | Camera button on phones to take a photo for the chat | Tested on Windows |
| 176 | Webcam snapshot from the Pi camera, if one is connected | Needs a Pi |
| 177 | Smart home tie-in | Should work |
| 178 | Image answer check | Tested on Windows |
| 179 | Long document mode | Tested on Windows |
| 180 | Per-chat file list | Tested on Windows |

## E. Chat features like Claude's (181235)

| | Feature | On a PC |
|---|---|---|
| 181 | Edit your message and get a new answer | Tested on Windows |
| 182 | Branches | Tested on Windows |
| 183 | Copy button on every answer and code block | Tested on Windows |
| 184 | Markdown rendering | Tested on Windows |
| 185 | Math rendering | Tested on Windows |
| 186 | Code highlighting for Python, Arduino C++, JavaScript and more | Tested on Windows |
| 187 | Run code button | Tested on Windows |
| 188 | Styles | Tested on Windows |
| 189 | Your own style | Tested on Windows |
| 190 | Response length slider | Tested on Windows |
| 191 | Explain like I'm 10 / like a teacher / like an expert buttons | Tested on Windows |
| 192 | Continue button when an answer gets cut off | Tested on Windows |
| 193 | Starred chats at the top of the list | Tested on Windows |
| 194 | Chat folders | Tested on Windows |
| 195 | Pinned messages inside a chat | Tested on Windows |
| 196 | Search inside a chat | Tested on Windows |
| 197 | Search all chats by words in messages, not just titles | Tested on Windows |
| 198 | Share a chat as a read-only link on your home network | Off on purpose |
| 199 | Export to PDF, besides Markdown | Tested on Windows |
| 200 | Print-friendly view | Tested on Windows |
| 201 | Message timestamps | Tested on Windows |
| 202 | Word and token counter | Tested on Windows |
| 203 | "Answered in 12 s" speed stat under each answer | Tested on Windows |
| 204 | Stop and keep editing | Tested on Windows |
| 205 | Quick replies | Tested on Windows |
| 206 | Rewrite tools for your own text | Tested on Windows |
| 207 | Summarize this chat | Tested on Windows |
| 208 | Turn a chat into notes or flashcards | Tested on Windows |
| 209 | Quiz me on what we talked about | Tested on Windows |
| 210 | Study mode | Tested on Windows |
| 211 | Homework helper mode that explains steps instead of just giving answers | Tested on Windows |
| 212 | Brainstorm mode | Tested on Windows |
| 213 | Debate mode | Tested on Windows |
| 214 | Story mode | Tested on Windows |
| 215 | Translator mode for many languages | Tested on Windows |
| 216 | Writing coach | Tested on Windows |
| 217 | Code tutor mode for Arduino and Python | Tested on Windows |
| 218 | Robotics helper mode | Tested on Windows |
| 219 | Prompt library | Tested on Windows |
| 220 | Slash commands | Tested on Windows |
| 221 | Keyboard shortcuts | Tested on Windows |
| 222 | Message queue | Tested on Windows |
| 223 | Notifications when a long answer or picture is ready | Tested on Windows |
| 224 | Read-aloud upgrade with better voices (see Voice) | Tested on Windows |
| 225 | Emoji reactions on answers | Tested on Windows |
| 226 | Feedback notes | Tested on Windows |
| 227 | Model picker | Tested on Windows |
| 228 | Temperature control in settings for advanced users | Tested on Windows |
| 229 | System prompt editor for advanced users | Tested on Windows |
| 230 | Chat templates | Tested on Windows |
| 231 | Welcome screen with example questions | Tested on Windows |
| 232 | Daily fact on the welcome screen, checked from Wikipedia | Tested on Windows |
| 233 | Recently asked questions list | Tested on Windows |
| 234 | Undo delete for 10 seconds | Tested on Windows |
| 235 | Chat statistics | Tested on Windows |

## F. Thinking and reasoning (236260)

| | Feature | On a PC |
|---|---|---|
| 236 | Thinking mode | Tested on Windows |
| 237 | Show thinking | Tested on Windows |
| 238 | Thinking time limit so the Pi doesn't think forever | Tested on Windows |
| 239 | Auto-think | Tested on Windows |
| 240 | Plan first | Tested on Windows |
| 241 | Step checker | Tested on Windows |
| 242 | Break down hard problems into smaller questions | Tested on Windows |
| 243 | Compare options in a table with pros and cons | Tested on Windows |
| 244 | Logic puzzles helper with a Python solver for exact answers | Tested on Windows |
| 245 | Chess and checkers move checker with a real game engine for exactness | Tested on Windows |
| 246 | Sudoku solver that is exact, with explained steps | Tested on Windows |
| 247 | Probability calculator that is exact | Tested on Windows |
| 248 | Physics formula solver | Tested on Windows |
| 249 | Chemistry balancer | Tested on Windows |
| 250 | Geometry helper | Tested on Windows |
| 251 | Statistics helper | Tested on Windows |
| 252 | Graph a function | Tested on Windows |
| 253 | Estimate mode | Tested on Windows |
| 254 | "Show your work" for every reasoning answer | Tested on Windows |
| 255 | Reasoning check | Tested on Windows |
| 256 | Counterexample finder for "is this always true?" | Tested on Windows |
| 257 | Units through every step | Tested on Windows |
| 258 | Reasoning practice at night, part of self-training | Tested on Windows |
| 259 | Thinking summary | Tested on Windows |
| 260 | Reasoning score on the accuracy page | Tested on Windows |

## G. Tools (261295)

| | Feature | On a PC |
|---|---|---|
| 261 | Python sandbox | Tested on Windows |
| 262 | Arduino code checker | Tested on Windows |
| 263 | Unit converter | Tested on Windows |
| 264 | Currency converter, clearly marked with the date of the rate | Tested on Windows |
| 265 | Timer and stopwatch | Tested on Windows |
| 266 | Reminders, shown when you open the chat | Tested on Windows |
| 267 | To-do list the AI can add to | Tested on Windows |
| 268 | Calendar math | Tested on Windows |
| 269 | World clock | Tested on Windows |
| 270 | Weather from your weather station (your own ESP32 data) | Should work |
| 271 | Smart-home status | Should work |
| 272 | ISS tracker tie-in | Tested on Windows |
| 273 | Stock tracker tie-in | Should work |
| 274 | Random tools | Tested on Windows |
| 275 | Password generator, made on the Pi and never saved | Tested on Windows |
| 276 | QR code maker | Tested on Windows |
| 277 | Color converter (hex, RGB) | Tested on Windows |
| 278 | Binary, hex and decimal converter | Tested on Windows |
| 279 | Resistor color code helper | Tested on Windows |
| 280 | Ohm's law and LED resistor calculator | Tested on Windows |
| 281 | Battery life calculator for robots | Tested on Windows |
| 282 | Servo angle helper | Tested on Windows |
| 283 | Pin-out lookup for Arduino Uno, ESP32 and Pi GPIO | Tested on Windows |
| 284 | Code formatter | Tested on Windows |
| 285 | Regex tester | Tested on Windows |
| 286 | JSON checker | Tested on Windows |
| 287 | CSV to chart | Tested on Windows |
| 288 | Word counter and reading time | Tested on Windows |
| 289 | Citation maker in MLA and APA styles from a Wikipedia source | Tested on Windows |
| 290 | Flashcard maker with export | Tested on Windows |
| 291 | Mind-map maker | Tested on Windows |
| 292 | Timeline maker from dates in an answer | Tested on Windows |
| 293 | Map pins for places, with OpenStreetMap and no Google | Tested on Windows |
| 294 | Tool picker | Tested on Windows |
| 295 | Tool log | Tested on Windows |

## H. Knowledge and search (296325)

| | Feature | On a PC |
|---|---|---|
| 296 | Wikipedia search 2.0 | Tested on Windows |
| 297 | Wikidata facts for exact numbers and dates | Tested on Windows |
| 298 | Wiktionary for words, meanings and translations | Tested on Windows |
| 299 | Wikibooks and Wikiversity for how-to topics | Tested on Windows |
| 300 | Simple English Wikipedia option for easier answers | Tested on Windows |
| 301 | Offline Wikipedia (Kiwix): a downloaded copy on the SD card, so it works without internet | Needs an offline Wikipedia reader |
| 302 | Search results card | Tested on Windows |
| 303 | "Read more" links to each source | Tested on Windows |
| 304 | Article summaries on request | Tested on Windows |
| 305 | Compare two things ("Mars vs Earth") from both articles | Tested on Windows |
| 306 | "On this day" history facts | Tested on Windows |
| 307 | News-free by default | Tested on Windows |
| 308 | Search filters | Tested on Windows |
| 309 | Image search on Wikimedia Commons, with credits | Tested on Windows |
| 310 | Book info from Open Library | Tested on Windows |
| 311 | Space data from NASA open data where available | Tested on Windows |
| 312 | Your project pages as a knowledge source | Tested on Windows |
| 313 | Your build logs as a knowledge source ("how did I fix the servo stutter?") | Tested on Windows |
| 314 | Your Robotics Decoded scripts as a knowledge source | Tested on Windows |
| 315 | Knowledge base editor | Tested on Windows |
| 316 | Local search index for fast lookups | Tested on Windows |
| 317 | Lookup cache with expiry dates | Tested on Windows |
| 318 | Source previews on hover | Tested on Windows |
| 319 | Language picker for lookups | Tested on Windows |
| 320 | Follow-up lookups | Tested on Windows |
| 321 | Related topics suggestions | Tested on Windows |
| 322 | Fact of the day practice (ties into self-training) | Tested on Windows |
| 323 | Search history, private and deletable | Tested on Windows |
| 324 | Lookup speed stat | Tested on Windows |
| 325 | Lookups that fail say so, instead of making something up | Tested on Windows |

## I. Memory and personal settings (326350)

| | Feature | On a PC |
|---|---|---|
| 326 | Memory you can see | Tested on Windows |
| 327 | Edit or delete any memory | Tested on Windows |
| 328 | "Remember this" command | Tested on Windows |
| 329 | "Forget this" command | Tested on Windows |
| 330 | Memory on/off switch | Tested on Windows |
| 331 | Incognito chat | Tested on Windows |
| 332 | Remembers your projects (with permission) to give better robotics help | Tested on Windows |
| 333 | Remembers your level in math and coding | Tested on Windows |
| 334 | Remembers your favorite style and answer length | Tested on Windows |
| 335 | Custom instructions ("always explain with examples") | Tested on Windows |
| 336 | Name and nickname it calls you | Tested on Windows |
| 337 | Pronoun setting | Tested on Windows |
| 338 | Interests list for better examples | Tested on Windows |
| 339 | Memory search | Tested on Windows |
| 340 | Memory sources | Tested on Windows |
| 341 | Memory expiry for old, unused memories | Tested on Windows |
| 342 | Per-project memory (memories inside a project stay there) | Tested on Windows |
| 343 | Memory export | Tested on Windows |
| 344 | Startup greeting that uses your name | Tested on Windows |
| 345 | Learning streak | Tested on Windows |
| 346 | Progress tracker for topics you study | Tested on Windows |
| 347 | Goals ("learn Python loops") with check-ins | Tested on Windows |
| 348 | Theme memory (dark or light) | Tested on Windows |
| 349 | Device memory | Tested on Windows |
| 350 | Account switcher that's faster | Tested on Windows |

## J. Projects and artifacts (351380)

| | Feature | On a PC |
|---|---|---|
| 351 | Projects | Tested on Windows |
| 352 | Project knowledge | Tested on Windows |
| 353 | Project instructions | Tested on Windows |
| 354 | Artifacts panel | Tested on Windows |
| 355 | Live HTML preview | Tested on Windows |
| 356 | Document artifacts | Tested on Windows |
| 357 | Code artifacts with run, copy and download | Tested on Windows |
| 358 | Chart artifacts | Tested on Windows |
| 359 | Diagram artifacts | Tested on Windows |
| 360 | Artifact versions | Tested on Windows |
| 361 | Edit artifacts by asking ("make the title bigger") | Tested on Windows |
| 362 | Mini apps | Tested on Windows |
| 363 | Arduino sketch artifacts with a pin diagram | Tested on Windows |
| 364 | Slide maker | Tested on Windows |
| 365 | Worksheet maker with an answer key | Tested on Windows |
| 366 | Quiz maker you can take in the panel | Tested on Windows |
| 367 | Flashcard deck artifacts | Tested on Windows |
| 368 | Lesson plan maker | Tested on Windows |
| 369 | Story artifacts with chapters | Tested on Windows |
| 370 | Script writer for your YouTube videos, in your style | Tested on Windows |
| 371 | Video description and tags helper | Tested on Windows |
| 372 | Thumbnail text ideas | Tested on Windows |
| 373 | Artifact gallery | Tested on Windows |
| 374 | Export artifacts as files | Tested on Windows |
| 375 | Share artifacts on your home network | Off on purpose |
| 376 | Templates for common artifacts | Tested on Windows |
| 377 | Artifact safety | Tested on Windows |
| 378 | Side-by-side view | Tested on Windows |
| 379 | Full-screen artifact view | Tested on Windows |
| 380 | Artifact search | Tested on Windows |

## K. Voice (381395)

| | Feature | On a PC |
|---|---|---|
| 381 | Voice typing with Whisper running on the Pi (your voice never leaves the Pi) | Tested on Windows |
| 382 | Push-to-talk button | Tested on Windows |
| 383 | Natural read-aloud voices with Piper, running on the Pi | Tested on Windows |
| 384 | Voice choices | Tested on Windows |
| 385 | Voice conversation mode | Tested on Windows |
| 386 | Wake word ("Hey Pi"), off by default | Tested on Windows |
| 387 | Interrupt by talking while it speaks | Tested on Windows |
| 388 | Read math aloud properly | Tested on Windows |
| 389 | Voice notes | Tested on Windows |
| 390 | Pronunciation helper | Tested on Windows |
| 391 | Language practice by voice | Tested on Windows |
| 392 | Voice settings page | Tested on Windows |
| 393 | Captions while it speaks | Tested on Windows |
| 394 | Voice speed stat | Tested on Windows |
| 395 | Smart speaker mode with a USB mic and speaker on the Pi | Needs a Pi |

## L. Look and feel (396430)

| | Feature | On a PC |
|---|---|---|
| 396 | New design that looks like a real AI app | Should work |
| 397 | Dark mode and light mode | Tested on Windows |
| 398 | Your own name and logo for the AI (you pick the name) | Tested on Windows |
| 399 | Smooth typing animation | Tested on Windows |
| 400 | Sidebar that collapses | Tested on Windows |
| 401 | Phone-friendly layout, checked on many screen sizes | Tested on Windows |
| 402 | Installable app (PWA), like your Akshaj Tech app | Tested on Windows |
| 403 | Loading skeletons instead of blank screens | Tested on Windows |
| 404 | Friendly error messages that say what to do | Tested on Windows |
| 405 | Accessibility | Tested on Windows |
| 406 | Keyboard navigation everywhere | Tested on Windows |
| 407 | Font size setting | Tested on Windows |
| 408 | Animations off setting | Tested on Windows |
| 409 | Color themes | Tested on Windows |
| 410 | Status light | Tested on Windows |
| 411 | Pi health card | Tested on Windows |
| 412 | Onboarding tour for new users | Tested on Windows |
| 413 | Help page inside the app | Tested on Windows |
| 414 | "What's new" page with each version | Tested on Windows |
| 415 | Tooltips on every button | Tested on Windows |
| 416 | Empty states with helpful tips | Tested on Windows |
| 417 | Toast messages for saved, copied and deleted | Tested on Windows |
| 418 | Settings search | Tested on Windows |
| 419 | Better account page | Tested on Windows |
| 420 | Profile cards | Tested on Windows |
| 421 | Chat list grouped by date (Today, Yesterday, Last week) | Tested on Windows |
| 422 | Drag to reorder starred chats | Tested on Windows |
| 423 | Multi-select to delete or move chats | Tested on Windows |
| 424 | Smooth scrolling that follows new text | Tested on Windows |
| 425 | "Jump to latest" button | Tested on Windows |
| 426 | Responsive images in chat | Tested on Windows |
| 427 | Right-to-left language support | Tested on Windows |
| 428 | Offline page when the Pi is unreachable | Tested on Windows |
| 429 | Sound effects, off by default | Tested on Windows |
| 430 | Fun loading messages while the Pi thinks | Tested on Windows |

## M. Real AI model platform (431460)

| | Feature | On a PC |
|---|---|---|
| 431 | A real name and version (for example "Akshaj AI 2.0"; you choose the name) | Tested on Windows |
| 432 | Model card page | Tested on Windows |
| 433 | Benchmarks page | Tested on Windows |
| 434 | Changelog for every version | Tested on Windows |
| 435 | Local API that other programs can call, in the same style as big AI APIs | Tested on Windows |
| 436 | API keys for your own programs | Tested on Windows |
| 437 | API usage stats | Tested on Windows |
| 438 | Python client to use it from code | Tested on Windows |
| 439 | Command-line chat on the Pi | Tested on Windows |
| 440 | Streaming API | Tested on Windows |
| 441 | Tool-use API | Tested on Windows |
| 442 | Image API | Tested on Windows |
| 443 | API docs page | Tested on Windows |
| 444 | Rate limits so one program can't hog the Pi | Tested on Windows |
| 445 | Status page | Tested on Windows |
| 446 | Uptime stats | Tested on Windows |
| 447 | Error reports page | Tested on Windows |
| 448 | Version picker | Tested on Windows |
| 449 | Model sizes | Tested on Windows |
| 450 | Token counter like big AIs | Tested on Windows |
| 451 | Context window info | Tested on Windows |
| 452 | Speed stats (tokens per second) | Tested on Windows |
| 453 | System requirements page | Tested on Windows |
| 454 | Install script for another Pi 5 | Needs a Pi |
| 455 | Backup and restore everything | Tested on Windows |
| 456 | Update button | Needs a Pi |
| 457 | Your other projects can use it (smart home, LitterBot) | Tested on Windows |
| 458 | Demo mode for showing it in a video | Tested on Windows |
| 459 | Video-friendly mode | Tested on Windows |
| 460 | About page with your story and the build log | Tested on Windows |

## N. Safety and privacy (461485)

| | Feature | On a PC |
|---|---|---|
| 461 | Everything stays on the Pi | Tested on Windows |
| 462 | No Google or Gemini | Tested on Windows |
| 463 | Encrypted chats, files and memories (it already encrypts chats, and this extends it to everything) | Tested on Windows |
| 464 | Kid-safe filter on answers and pictures | Tested on Windows |
| 465 | Harmful request refusals that are clear and kind | Tested on Windows |
| 466 | Image safety checker (see C) | Tested on Windows |
| 467 | No real-people images | Tested on Windows |
| 468 | Private info guard | Tested on Windows |
| 469 | Guest mode stays (nothing saved) | Tested on Windows |
| 470 | Auto-lock after time away | Tested on Windows |
| 471 | Login alerts for new devices | Tested on Windows |
| 472 | Session list | Tested on Windows |
| 473 | Two-step verification stays and improves | Tested on Windows |
| 474 | Password strength meter | Tested on Windows |
| 475 | Delete my account and data button | Tested on Windows |
| 476 | Download my data button | Tested on Windows |
| 477 | Home-network only by default, not open to the internet | Tested on Windows |
| 478 | Safe code sandbox with no network or file access | Tested on Windows |
| 479 | Prompt-injection guard | Tested on Windows |
| 480 | Audit log of admin actions | Tested on Windows |
| 481 | Parent view, optional | Tested on Windows |
| 482 | Time limits, optional | Tested on Windows |
| 483 | Content report button | Tested on Windows |
| 484 | Safety test set, run nightly | Tested on Windows |
| 485 | Privacy page explaining all of this simply | Tested on Windows |

## O. Speed on the Pi (486500)

| | Feature | On a PC |
|---|---|---|
| 486 | Faster model settings for llama.cpp on the Pi 5 | Needs a Pi |
| 487 | Keep the model loaded so first answers are quick | Tested on Windows |
| 488 | Answer cache for repeated questions | Tested on Windows |
| 489 | Small brain first | Needs a second, faster model |
| 490 | Speculative decoding | Needs a Pi |
| 491 | Shorter prompts where possible | Tested on Windows |
| 492 | Background lookups that start while it fixes your spelling | Tested on Windows |
| 493 | Parallel checks when the Pi has room | Should work |
| 494 | Image model only loaded when needed, to save memory | Tested on Windows |
| 495 | Memory watchdog that frees memory before the Pi runs out | Tested on Windows |
| 496 | SD card wear care | Should work |
| 497 | Optional SSD support for speed | Needs a Pi |
| 498 | Speed dashboard | Tested on Windows |
| 499 | Auto-tune | Needs a Pi |
| 500 | Heat-aware speed | Needs a Pi |

## P. Full UI revamp (501525)

| | Feature | On a PC |
|---|---|---|
| 501 | New design system | Should work |
| 502 | New chat screen | Tested on Windows |
| 503 | New sidebar | Tested on Windows |
| 504 | New welcome screen with your AI's name, a greeting and example cards | Tested on Windows |
| 505 | New message box | Tested on Windows |
| 506 | New answer layout | Tested on Windows |
| 507 | New settings screen with tabs (Account, Personalization, Memory, Training, Privacy, Speed) | Tested on Windows |
| 508 | New training dashboard with charts that look like a real AI lab | Tested on Windows |
| 509 | New gallery for pictures, in a grid | Tested on Windows |
| 510 | New artifacts side panel that slides in | Tested on Windows |
| 511 | New math AI and collapse-experiment pages in the same style | Tested on Windows |
| 512 | New sign-in screens | Tested on Windows |
| 513 | New icons that all match, instead of mixed emoji | Tested on Windows |
| 514 | Smooth animations that are short and never in the way, with an "animations off" setting | Tested on Windows |
| 515 | Dark and light themes designed together, not one copied from the other | Tested on Windows |
| 516 | Phone layout | Tested on Windows |
| 517 | Tablet and iPad layout | Tested on Windows |
| 518 | Laptop and desktop layout | Tested on Windows |
| 519 | Touch and mouse both work well (hover effects only where there's a mouse) | Tested on Windows |
| 520 | Safe areas for iPhone notches and home bars | Should work |
| 521 | Same look on Chrome, Safari, Edge and Firefox | Tested on Windows |
| 522 | Readable everywhere | Tested on Windows |
| 523 | Fast first load | Tested on Windows |
| 524 | Consistent buttons | Tested on Windows |
| 525 | The project page (on the Akshaj Tech website) gets updated to show the new look | Tested on Windows |

## R. More of Claude's own features (526700)

| | Feature | On a PC |
|---|---|---|
| 526 | Word documents (.docx) you can download, with headings, tables and pictures | Tested on Windows |
| 527 | Spreadsheets (.xlsx) with formulas that really work | Tested on Windows |
| 528 | Slide decks (.pptx) from an outline or a chat | Tested on Windows |
| 529 | PDF files, made from any answer or artifact | Tested on Windows |
| 530 | Markdown, text and CSV files | Tested on Windows |
| 531 | File cards in the chat with Download and Open buttons | Tested on Windows |
| 532 | Edit a file you uploaded and get the changed version back | Tested on Windows |
| 533 | Fill in a template (your own .docx or .xlsx) with new content | Tested on Windows |
| 534 | Convert files (CSV to Excel, Markdown to Word, Word to PDF) | Tested on Windows |
| 535 | "Make this a file" on any answer | Tested on Windows |
| 536 | 3D models (STL) you can 3D print | Tested on Windows |
| 537 | OpenSCAD source (.scad) you can download and change yourself | Tested on Windows |
| 538 | More 3D formats | Tested on Windows |
| 539 | 3D preview in the chat | Tested on Windows |
| 540 | Size check | Tested on Windows |
| 541 | Printability check | Tested on Windows |
| 542 | Ready-made robot parts | Tested on Windows |
| 543 | Edit a 3D model by asking | Tested on Windows |
| 544 | Laser-cutter and CNC files | Tested on Windows |
| 545 | Code files | Tested on Windows |
| 546 | Data files | Tested on Windows |
| 547 | Picture files | Tested on Windows |
| 548 | Calendar files (.ics) for study plans and reminders you can add to your calendar | Tested on Windows |
| 549 | Audio files (.wav) of any answer read aloud by the Pi's voice | Tested on Windows |
| 550 | ZIP files when it makes several files at once (like a whole Arduino project) | Tested on Windows |
| 551 | File preview before you download | Tested on Windows |
| 552 | Every file is checked before you get it | Tested on Windows |
| 553 | Circuit schematics (KiCad .kicad_sch) from a description ("an LED with a resistor on pin 13"), with a picture of the schematic | Tested on Windows |
| 554 | PCB layouts (.kicad_pcb) for simple boards | Tested on Windows |
| 555 | Gerber and drill files, zipped and ready to upload to a PCB maker | Tested on Windows |
| 556 | Automatic checks first | Tested on Windows |
| 557 | Parts list (BOM) as a spreadsheet, with every part's value and footprint | Tested on Windows |
| 558 | Pick-and-place file for boards that get assembled by a machine | Tested on Windows |
| 559 | 3D view of the board (and a STEP file of it for CAD) | Tested on Windows |
| 560 | Breadboard wiring diagram to test the circuit before making a board | Tested on Windows |
| 561 | Shield templates with the right size and header positions for the Arduino Uno and Raspberry Pi | Tested on Windows |
| 562 | Footprint check | Tested on Windows |
| 563 | Honest warning on every board | Tested on Windows |
| 564 | PCB prompt helper | Tested on Windows |
| 565 | One prompt, the whole board | Tested on Windows |
| 566 | Real parts only | Tested on Windows |
| 567 | Automatic trace routing with Freerouting, an open-source autorouter, so traces aren't drawn by guesswork | Needs Freerouting |
| 568 | Power traces sized by calculation | Tested on Windows |
| 569 | Manufacturer rules built in | Tested on Windows |
| 570 | Production package in one ZIP | Tested on Windows |
| 571 | Gerber viewer | Tested on Windows |
| 572 | Ready-for-production checklist | Tested on Windows |
| 573 | Cost estimate from the board size, layers and part prices (marked as an estimate) | Tested on Windows |
| 574 | Revisions | Tested on Windows |
| 575 | Fix it by asking | Tested on Windows |
| 576 | Safe boards only | Tested on Windows |
| 577 | Honest limit | Tested on Windows |
| 578 | A person checks before paying | Tested on Windows |
| 579 | Videos (MP4): slideshows and simple animations made with FFmpeg | Tested on Windows |
| 580 | Audio (MP3 and OGG), besides WAV | Tested on Windows |
| 581 | E-books (EPUB) | Tested on Windows |
| 582 | OpenDocument files (ODT, ODS, ODP) for LibreOffice | Needs LibreOffice for some formats |
| 583 | Rich text (RTF) and LaTeX (.tex) | Tested on Windows |
| 584 | More picture formats | Tested on Windows |
| 585 | CAD files (STEP) for real engineering programs, made with CadQuery | Tested on Windows |
| 586 | G-code for 3D printers | Tested on Windows |
| 587 | Compiled Arduino firmware (.hex) made with arduino-cli, ready to upload | Tested on Windows |
| 588 | Databases (SQLite .db) | Tested on Windows |
| 589 | Diagram files | Tested on Windows |
| 590 | "Turn this into any format": LibreOffice, Pandoc, ImageMagick and FFmpeg on the Pi convert between hundreds of formats | Needs LibreOffice for some formats |
| 591 | Honest about formats it can't make | Tested on Windows |
| 592 | Data analysis with real Python (pandas) on files you upload | Tested on Windows |
| 593 | Charts made by running Python (matplotlib), so every bar is exact | Tested on Windows |
| 594 | "Show the code it ran" fold-out under the answer | Tested on Windows |
| 595 | Clean messy data (fix dates, remove duplicates) and download the clean file | Tested on Windows |
| 596 | Exact answers about spreadsheets ("which month sold the most?") | Tested on Windows |
| 597 | Big statistics on files | Tested on Windows |
| 598 | Files it made during analysis appear as downloads | Tested on Windows |
| 599 | SVG drawings | Tested on Windows |
| 600 | Mermaid diagrams | Tested on Windows |
| 601 | AI-powered artifacts | Tested on Windows |
| 602 | Artifacts that save their data between visits | Tested on Windows |
| 603 | Publish an artifact as its own page on your home network | Off on purpose |
| 604 | Remix | Off on purpose |
| 605 | "Try fixing" button when an artifact's preview shows an error | Tested on Windows |
| 606 | Copy the artifact's code or text in one tap | Tested on Windows |
| 607 | Example gallery | Tested on Windows |
| 608 | Multi-file code artifacts (HTML, CSS and JS together) | Tested on Windows |
| 609 | Research mode | Tested on Windows |
| 610 | Live research view | Tested on Windows |
| 611 | Research reports as a document artifact with a table of contents | Tested on Windows |
| 612 | Hover a citation to see the exact quoted sentence | Tested on Windows |
| 613 | Search on/off switch per chat (answer from memory only, or look things up) | Tested on Windows |
| 614 | "Sources" panel listing everything it read for a chat | Tested on Windows |
| 615 | Thinking switch in the message box | Tested on Windows |
| 616 | Thinking budget | Tested on Windows |
| 617 | Live "Thinking…" timer with a one-line title of what it's working on | Tested on Windows |
| 618 | Thinking between tool steps (interleaved thinking) | Tested on Windows |
| 619 | Thinking summary for long thinking, so you don't have to read it all | Tested on Windows |
| 620 | Edit any earlier message, not just the last one, and branch from there | Tested on Windows |
| 621 | Retry with the other model (Fast or Smart) from the answer menu | Tested on Windows |
| 622 | Long chats never run out of room | Tested on Windows |
| 623 | "This chat is getting long" note, with "Continue in a new chat" carrying a summary over | Tested on Windows |
| 624 | Select text in an answer and ask about just that part (quote reply) | Tested on Windows |
| 625 | Long pasted text becomes a "Pasted text" card instead of flooding the box | Tested on Windows |
| 626 | Clickable clarifying questions | Tested on Windows |
| 627 | Copy as Markdown or as plain text | Tested on Windows |
| 628 | Chat settings drawer | Tested on Windows |
| 629 | Daily usage meter | Tested on Windows |
| 630 | Prompt improver | Tested on Windows |
| 631 | Chat search that also searches inside your past messages, with jumps to the exact spot | Tested on Windows |
| 632 | Artifacts and files from a chat listed in one place | Tested on Windows |
| 633 | Make a style from a writing sample you paste in | Tested on Windows |
| 634 | Styles per project | Tested on Windows |
| 635 | Preferences page | Tested on Windows |
| 636 | Learning mode | Tested on Windows |
| 637 | "Search my past chats": ask "what did we talk about last week?" and it finds and uses them | Tested on Windows |
| 638 | Memory summary page that it keeps up to date, which you can edit | Tested on Windows |
| 639 | Import memory from another AI (paste it in, checked before saving) | Tested on Windows |
| 640 | Memory used in an answer is shown under it, with a link to the chat it came from | Tested on Windows |
| 641 | Connectors | Tested on Windows |
| 642 | Pi AI as an MCP server | Tested on Windows |
| 643 | Pi AI as an MCP client | Tested on Windows |
| 644 | Permission prompts for connectors | Tested on Windows |
| 645 | Connectors page to turn each one on or off | Tested on Windows |
| 646 | Skills | Tested on Windows |
| 647 | Skill creator | Tested on Windows |
| 648 | Built-in skills for Word, Excel, slides and PDF | Tested on Windows |
| 649 | Skills page to switch them on and off | Tested on Windows |
| 650 | Agent mode | Tested on Windows |
| 651 | To-do list shown live while it works | Tested on Windows |
| 652 | Plan mode | Tested on Windows |
| 653 | Permission prompts before it changes a file or runs code | Tested on Windows |
| 654 | Coding helper for your project folders on the Pi | Tested on Windows |
| 655 | Diff view of every change it made | Tested on Windows |
| 656 | Checkpoints | Tested on Windows |
| 657 | Project notes file (like CLAUDE.md) it reads at the start of every project chat | Tested on Windows |
| 658 | Your own slash commands | Tested on Windows |
| 659 | Hooks | Tested on Windows |
| 660 | Helpers (subagents): a big job is split into smaller jobs that run one after another | Tested on Windows |
| 661 | Background tasks with a notification when they're done | Tested on Windows |
| 662 | Scheduled tasks | Tested on Windows |
| 663 | Quick-ask popup | Tested on Windows |
| 664 | Share to Pi AI from other phone apps (text, links and photos) | Off on purpose |
| 665 | Screenshot button on laptops | Tested on Windows |
| 666 | Browser helper | Tested on Windows |
| 667 | App shortcuts on the home screen | Tested on Windows |
| 668 | Same chats on every device, live | Off on purpose |
| 669 | Its own rules page | Tested on Windows |
| 670 | When it says no, it explains why and offers a safe alternative | Tested on Windows |
| 671 | Never pretends to be a person | Tested on Windows |
| 672 | Admits mistakes when you point them out, and politely holds firm when it was right | Tested on Windows |
| 673 | No flattery | Tested on Windows |
| 674 | Break reminder after a very long session | Tested on Windows |
| 675 | It can end a chat that stays abusive | Tested on Windows |
| 676 | Warning banner when a file or page tries to give it orders (prompt injection) | Tested on Windows |
| 677 | Shared projects with other family accounts | Tested on Windows |
| 678 | Roles | Tested on Windows |
| 679 | Shared chats that others can continue in their own copy | Tested on Windows |
| 680 | Messages API in the same style as the Claude API | Tested on Windows |
| 681 | Prompt caching | Tested on Windows |
| 682 | Batch requests that run overnight | Tested on Windows |
| 683 | Structured outputs | Tested on Windows |
| 684 | Count-tokens endpoint | Tested on Windows |
| 685 | Citations in API answers | Tested on Windows |
| 686 | Files API | Tested on Windows |
| 687 | Tool use (function calling) with your own tools | Tested on Windows |
| 688 | Prompt workbench page to test prompts and settings | Tested on Windows |
| 689 | Evaluations | Tested on Windows |
| 690 | Python and JavaScript client examples | Tested on Windows |
| 691 | Explain code line by line, and suggest fixes as a diff | Tested on Windows |
| 692 | Translate a whole document and keep its layout | Tested on Windows |
| 693 | Compare two documents and list the differences | Tested on Windows |
| 694 | Write emails and letters in your tone, as a document you can copy | Tested on Windows |
| 695 | Summarize a long document into bullet points, with page numbers | Tested on Windows |
| 696 | Turn notes into a polished essay outline | Tested on Windows |
| 697 | Brainstorm, then rank the ideas in a table | Tested on Windows |
| 698 | Rewrite for a reading level (age 8, age 12 or adult) | Tested on Windows |
| 699 | Check your argument for weak spots | Tested on Windows |
| 700 | Make a study plan from a test date and topics | Tested on Windows |
