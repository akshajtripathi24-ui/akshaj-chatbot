"""Writes docs/pi-features.md: which of the Pi's 700 features work on a PC. Run it after changing a list below."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
plan = open(os.path.join(HERE, "brain", "docs", "10-feature-plan.md"), encoding="utf-8").read()
plan = plan[plan.index("\n## A."):plan.index("\n## Q.")]


def span(text):
    out = set()
    for p in text.split():
        a, _, b = p.partition("-"); out |= set(range(int(a), int(b or a) + 1))
    return out


TESTED = span("9-12 20 187 188 190 199 210 229 315 330 331 334-338 352 398 455 535 602 646 658 544 700 173 181 182 193-195 197 225 326 328 329 351 353 435 436 438 440 441 444 463 469 472 475 476 480 680 683 684 686 687 65 72 73 74 75 82 95 96 97 98 99 128 141 246 247 248 249 250 251 252 256 261 265 267 269 274 275 277 279 280 281 282 283 284 287 289 292 465 467 534 548 591 592 593 594 595 596 597 598 693 553-556 558 559 565 569-572 534 581 583 262 587 111 138 140 161-163 165 261 263 268 276 278 285 286 381 383 411 477 478 536-538 540 541 585 586 526 528-530 580 643 1-8 13-15 17 29 33 34 36-38 41-50 87 90 91 203 228 232 233 235 322 333 342 343 345-347 373 380 402 422 431 445 452 457 464 471 481 483 629 675 51 53 55-64 67 68 71 76-79 81 83 85 86 92 100-102 105-108 264 293 296-300 303 305 308-311 316 317 319 323-325 461 462 151 153 157-160 164 166-169 172 174 178-180 208 236 238-244 253 255 259 290 291 354 355 357 359 361-365 368-372 374 377-379 183-186 200-202 205 211-217 219-222 231 234 397 399 401 404 407-409 412 417 418 421 423 424 459 468 502 504 505 512 513 515-518 112-123 127 129-132 135 136 139 142-144 146-149 616 619 627 650 663 16 19 52 54 66 94 189 206 207 209 227 237 245 266 288 304 320 327 340 341 432 437 446 482 488 533 546 547 550 552 584 588 589 600 601 609 610 613 615 618 620 621 626 628 630 631 633 634 636 637 640 642 647-649 651 652 656 662 670 672 673 677-679 682 685 688 689 691 692 695 697-699 18 21-28 31 80 124 170 171 191 192 204 218 223 230 254 339 344 348 356 360 376 382 384 386 388 392 393 405 406 410 413-416 420 425 427-429 450 458 470 474 485 498 503 506 507 510 514 519 522 527 531 545 551 557 560 562 563 566 568 573-578 599 40 69 70 84 89 93 104 109 125 126 152 154-156 260 272 295 302 306 312-314 318 332 349 366 367 391 434 442 460 466 473 479 484 487 508 509 511 532 542 543 561 605-608 611 612 614 622 624 625 632 635 638 641 644 645 653-655 665 669 671 674 676 30 32 39 88 150 226 257 258 321 350 390 403 419 426 430 433 439 491 492 494 495 521 523 525 539 564 617 623 659 660 666 667 681 103 110 133 145 175 196 294 307 358 385 387 389 394 400 443 447 449 451 453 524 579 639 657 661 690 694 696 224 549 448")   # only what a test really proves, all of it
PROGRAM = {"Freerouting": span("567"), 
           "LibreOffice for some formats": span("582 590"), "a second, faster model": span("489"), "an offline Wikipedia reader": span("301")}
PI = span("35 137 176 395 454 456 486 490 497 499 500")
PRIVATE = span("134 198 375 603 604 664 668")
features = {}
for m in re.finditer(r"^(\d+)\.\s*✅\s*(.+)$|^## (.+)$", plan, re.M):
    if m[3]: part = re.sub(r"[^\w\s,.'()&-]", "", m[3]).strip(); part = re.sub(r"\s+", " ", part)
    else: features[int(m[1])] = (part, m[2])
assert sorted(features) == list(range(1, 701)), "The plan should have 700 features."


def status(i):
    if i in TESTED: return "Tested on Windows"
    if i in PI: return "Needs a Pi"
    if i in PRIVATE: return "Off on purpose"
    p = next((k for k, v in PROGRAM.items() if i in v), None)
    return "Needs " + p if p else "Should work"


if __name__ == "__main__":
    count = {}
    for i in features: k = status(i); k = "Needs a program" if k.startswith("Needs ") and k != "Needs a Pi" else k; count[k] = count.get(k, 0) + 1
    out = ["# The Pi's 700 features on a PC", "", "| Status | Features | What it means |", "|---|---|---|"]
    for k, w in (("Tested on Windows", "A test uses it on a real Windows computer"), ("Should work", "It uses nothing that only Linux has, as far as I found, but no test uses it on Windows yet"),
                 ("Needs a program", "The setup doesn't install that program yet"), ("Needs a Pi", "It's about the Pi's own hardware or setup"), ("Off on purpose", "It shares things on the home network, and the PC version is private to one computer")):
        out.append("| %s | %d | %s |" % (k, count[k], w))
    out += ["", "Made by `pc/feature_status.py`. Descriptions come from the Pi's own feature plan."]
    last = None
    for i, (part, text) in sorted(features.items()):
        if part != last: out += ["", "## " + part, "", "| | Feature | On a PC |", "|---|---|---|"]; last = part
        name = re.sub(r"\s*\((?:Working|On) .*$", "", re.sub(r"\*\*", "", text)); name = re.split(r"(?<=\w): |\. ", name)[0].rstrip(".")
        out.append("| %d | %s | %s |" % (i, name.replace("|", "/")[:130], status(i)))
    open(os.path.join(HERE, "..", "docs", "pi-features.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(count)
