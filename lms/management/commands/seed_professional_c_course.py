import json
import os
import re
from datetime import date
from pathlib import Path
from django.core.management.base import BaseCommand
from lms.models import (
    Course,
    Module,
    Lesson,
    CourseInstructor,
    Batch,
    BatchMaterial,
    Enrollment,
    LMSUser,
)

DEFAULT_SOURCE_DIR = "/Users/kamalmukiri/Documents/1.Git/codeSide/acl_codeside/private_books/c_programming_professional"
DEFAULT_JSON_PATH = Path(__file__).resolve().parents[2] / "fixtures" / "professional_c_programming.json"
DIAGRAMS_MANIFEST_PATH = Path(__file__).resolve().parents[2] / "fixtures" / "professional_c_diagrams.json"

COURSE_METADATA = {
    "code": "PRO-C-2026",
    "title": "Professional C Programming",
    "slug": "professional-c-programming",
    "short_description": (
        "Comprehensive 50-chapter engineering curriculum spanning ISO C11/C17/C23 foundations, pointers & custom allocators, "
        "GCC/GDB/Sanitizers, Linux POSIX concurrency & epoll, bare-metal firmware, MISRA/CERT C, and 8 production capstones."
    ),
    "description": (
        "An industry-grade, 50-chapter Professional C Programming curriculum engineered for systems and embedded software developers. "
        "Progress from ISO C foundations, compilation pipelines, ELF internals, pointer architecture, and custom memory allocators "
        "through GNU C extensions, LTO, Make/CMake, GDB core-dump analysis, Valgrind/ASan/UBSan, static analysis, perf profiling, "
        "Unity/CMock testing, Linux POSIX I/O, epoll multiplexing, pthreads, sockets, bare-metal MMIO/linker scripts/NVIC/RTOS, "
        "MISRA C:2012 & CERT C defensive coding, layered HAL/OOP/pub-sub architecture, and 8 hands-on production capstone projects."
    ),
    "category": "Systems & Embedded C",
    "difficulty_level": "Intermediate to Advanced",
    "status": "PUBLISHED",
    "thumbnail": "professional_c.svg",
    "is_active": True,
}

BATCH_METADATA = {
    "code": "PRO-C-2026-B1",
    "name": "Professional C Programming Cohort 2026",
    "status": "ONGOING",
    "schedule": "Mon, Wed, Fri @ 19:00 - 21:00 IST",
    "schedule_days": "Mon, Wed, Fri",
    "schedule_time": "19:00 - 21:00",
    "start_date": "2026-12-01",
    "end_date": "2027-03-31",
    "description": "Flagship cohort for Professional C Programming across Linux POSIX systems and bare-metal embedded targets.",
    "is_active": True,
}

MODULE_DEFINITIONS = [
    (
        1,
        "Part 1: C Programming Foundations",
        "ISO C standards evolution, compilation & linking pipeline, ELF binaries, data types, operators, control flow, state machines, and modular design.",
        [
            ("mod01-intro-to-c.html", "Mod 1: Intro to C & Software Dev", False, 45),
            ("mod02-compilation-and-build-process.html", "Mod 2: Compilation & Build Process", False, 60),
            ("mod03-data-types-and-variables.html", "Mod 3: C Data Types & Variables", False, 50),
            ("mod04-operators-and-expressions.html", "Mod 4: Operators & Expressions", False, 45),
            ("mod05-control-flow.html", "Mod 5: Control Flow & State Machines", False, 55),
            ("mod06-functions-and-modularity.html", "Mod 6: Functions & Modular Design", False, 50),
        ],
    ),
    (
        2,
        "Part 2: Memory & Data Structures",
        "Pointer memory architecture, pointer arithmetic, arrays, function pointers & callbacks, struct alignment/bitfields, and deterministic custom allocators.",
        [
            ("mod07-pointers-and-memory-fundamentals.html", "Mod 7: Pointers & Memory Architecture", False, 60),
            ("mod08-pointer-arithmetic-and-arrays.html", "Mod 8: Pointer Arithmetic & Arrays", False, 55),
            ("mod09-function-pointers-and-callbacks.html", "Mod 9: Function Pointers & Callbacks", False, 50),
            ("mod10-structures-unions-and-bitfields.html", "Mod 10: Structures, Alignment & Bitfields", False, 60),
            ("mod11-dynamic-memory-and-custom-allocators.html", "Mod 11: Dynamic Memory & Allocators", False, 65),
        ],
    ),
    (
        3,
        "Part 3: Advanced C Programming",
        "Preprocessor metaprogramming & X-Macros, const/volatile/restrict qualifiers & storage classes, inline assembly, GNU C extensions, and compiler LTO optimizations.",
        [
            ("mod12-preprocessor-metaprogramming.html", "Mod 12: Preprocessor Metaprogramming & X-Macros", False, 55),
            ("mod13-type-qualifiers-and-storage.html", "Mod 13: Type Qualifiers & Storage Classes", False, 50),
            ("mod14-inline-assembly-and-hardware.html", "Mod 14: Inline Assembly & Hardware Control", False, 60),
            ("mod15-gnu-c-extensions-and-attributes.html", "Mod 15: GNU C Extensions & Attributes", False, 50),
            ("mod16-compiler-optimizations-and-lto.html", "Mod 16: Compiler Optimizations & LTO", False, 55),
        ],
    ),
    (
        4,
        "Part 4: Linux & Engineering Tools",
        "Production build systems with Make & CMake, GDB debugging & core dump forensics, Valgrind/ASan/UBSan sanitizers, Cppcheck/Clang-Tidy static analysis, and Linux perf profiling.",
        [
            ("mod17-build-systems-make-and-cmake.html", "Mod 17: Build Systems (Make & CMake)", False, 60),
            ("mod18-gdb-debugging-and-core-dumps.html", "Mod 18: GDB Debugging & Core Dumps", False, 65),
            ("mod19-valgrind-and-sanitizers.html", "Mod 19: Valgrind & Sanitizers (ASan/UBSan)", False, 50),
            ("mod20-static-analysis-tools.html", "Mod 20: Static Analysis (Cppcheck & Clang-Tidy)", False, 45),
            ("mod21-linux-profiling-and-perf.html", "Mod 21: Linux Profiling & perf", False, 55),
        ],
    ),
    (
        5,
        "Part 5: Testing & QA Engineering",
        "Unit testing C modules with Unity & CMock, hardware & HAL mocking strategies, gcov/lcov coverage instrumentation, and automated CI/CD pipelines for embedded C.",
        [
            ("mod22-unit-testing-unity-cmock.html", "Mod 22: Unit Testing with Unity & CMock", False, 55),
            ("mod23-mocking-hardware-and-hal.html", "Mod 23: Mocking Hardware & HAL", False, 50),
            ("mod24-code-coverage-gcov-lcov.html", "Mod 24: Code Coverage (gcov & lcov)", False, 45),
            ("mod25-cicd-for-embedded-c.html", "Mod 25: CI/CD Pipelines for Embedded C", False, 50),
        ],
    ),
    (
        6,
        "Part 6: Linux System Programming",
        "POSIX file descriptors and low-level I/O, scalable event multiplexing with epoll, process lifecycle & IPC, POSIX threads, mutexes/synchronization, signals/timers, and binary network sockets.",
        [
            ("mod26-file-descriptors-and-posix-io.html", "Mod 26: File Descriptors & POSIX I/O", False, 55),
            ("mod27-scalable-io-multiplexing-epoll.html", "Mod 27: Scalable I/O with epoll", False, 60),
            ("mod28-process-lifecycle-and-ipc.html", "Mod 28: Process Lifecycle & IPC (Pipes, Shared Memory)", False, 60),
            ("mod29-posix-threads-and-concurrency.html", "Mod 29: POSIX Threads & Multithreading", False, 55),
            ("mod30-thread-synchronization-and-locks.html", "Mod 30: Thread Synchronization & Mutexes", False, 60),
            ("mod31-posix-signals-and-timers.html", "Mod 31: POSIX Signals & Real-Time Timers", False, 50),
            ("mod32-network-sockets-programming.html", "Mod 32: Sockets & Binary Protocols", False, 60),
        ],
    ),
    (
        7,
        "Part 7: Embedded C & Firmware",
        "Memory-mapped I/O & peripheral registers, GNU linker scripts & memory maps, startup code & reset sequences, ARM Cortex-M interrupts/NVIC concurrency, and FreeRTOS fundamentals.",
        [
            ("mod33-hardware-interfacing-and-mmio.html", "Mod 33: Memory-Mapped I/O & Registers", False, 65),
            ("mod34-linker-scripts-and-memory-maps.html", "Mod 34: Linker Scripts & Memory Maps", False, 60),
            ("mod35-startup-code-and-reset-sequence.html", "Mod 35: Startup Code & Reset Sequence", False, 55),
            ("mod36-interrupts-nvic-and-concurrency.html", "Mod 36: Interrupts, NVIC & Concurrency", False, 65),
            ("mod37-rtos-fundamentals-and-freertos.html", "Mod 37: RTOS Fundamentals & FreeRTOS", False, 70),
        ],
    ),
    (
        8,
        "Part 8: Secure C Programming",
        "Safety-critical MISRA C:2012 compliance, CERT C secure coding standards, integer/buffer hazard mitigation, and defensive firmware engineering.",
        [
            ("mod38-misra-c-compliance.html", "Mod 38: MISRA C:2012 Compliance", False, 60),
            ("mod39-cert-c-and-defensive-coding.html", "Mod 39: CERT C & Defensive Coding", False, 55),
        ],
    ),
    (
        9,
        "Part 9: Software Architecture",
        "Layered HAL & device driver separation, object-oriented interfaces & vtables in C, and decoupled publish-subscribe event-driven runtimes.",
        [
            ("mod40-layered-hal-and-driver-design.html", "Mod 40: Layered HAL & Device Driver Design", False, 60),
            ("mod41-oop-patterns-and-interfaces.html", "Mod 41: OOP Patterns & Interfaces in C", False, 55),
            ("mod42-publish-subscribe-event-runtimes.html", "Mod 42: Event-Driven & Pub/Sub Runtimes", False, 55),
        ],
    ),
    (
        10,
        "Part 10: Capstone Projects",
        "Eight end-to-end production engineering capstones: bare-metal CRC32 bootloader, deterministic memory pool, DMA serial engine, RTOS kernel, embedded CLI, MISRA sensor fusion, crash dump analyzer, and POSIX epoll daemon.",
        [
            ("capstone01-bare-metal-bootloader.html", "Project 1: Bare-Metal Bootloader (CRC32)", True, 90),
            ("capstone02-memory-pool-allocator.html", "Project 2: Deterministic Memory Pool Allocator", True, 90),
            ("capstone03-dma-serial-engine.html", "Project 3: DMA Serial Protocol Engine", True, 90),
            ("capstone04-preemptive-rtos-kernel.html", "Project 4: Preemptive Cooperative RTOS Kernel", True, 120),
            ("capstone05-embedded-cli-shell.html", "Project 5: Embedded CLI Shell with Tab Completion", True, 80),
            ("capstone06-misra-sensor-fusion.html", "Project 6: MISRA-Compliant Sensor Fusion Pipeline", True, 90),
            ("capstone07-crash-dump-analyzer.html", "Project 7: Post-Mortem Crash Dump Diagnostic Engine", True, 90),
            ("capstone08-posix-epoll-daemon.html", "Project 8: POSIX Non-Blocking epoll Network Daemon", True, 100),
        ],
    ),
]


def _strip_option_prefix(html_str: str) -> str:
    """Strip leading 'A) ', 'B. ', etc. and trailing '(Correct)' markers from option HTML."""
    cleaned = re.sub(r"^\s*[A-F]\s*[\)\.\:]\s*", "", html_str.strip(), flags=re.I)
    cleaned = re.sub(r"\s*\(\s*correct\s*\)\s*$", "", cleaned, flags=re.I)
    return cleaned.strip()


def _strip_question_prefix(html_str: str) -> str:
    """Strip leading 'Q1:', '1.', etc. because LMS MCQ UI prepends a Q# badge."""
    return re.sub(r"^\s*(?:Q\s*\d+\s*[:\.\)]\s*|\d+\s*[\.\)]\s*)", "", html_str.strip(), flags=re.I)


def _convert_quizzes_to_lms_mcqs(soup, article) -> int:
    """Convert .quiz-container blocks (both button and radio formats) into LMS .mcq-container elements."""
    from bs4 import BeautifulSoup

    converted = 0
    for quiz_box in list(article.find_all(class_="quiz-container")):
        questions = quiz_box.find_all(class_="quiz-question")
        if not questions:
            continue

        new_nodes = []
        for qq in questions:
            p_tag = qq.find("p")
            if not p_tag:
                continue
            q_html = _strip_question_prefix(p_tag.decode_contents())

            mcq_div = soup.new_tag("div", attrs={"class": "mcq-container"})
            q_div = soup.new_tag("div", attrs={"class": "mcq-question"})
            q_div.append(BeautifulSoup(q_html, "html.parser"))
            mcq_div.append(q_div)

            ul = soup.new_tag("ul", attrs={"class": "mcq-options"})

            # Format A: .quiz-option-btn buttons with data-correct & data-explanation
            btns = qq.find_all(class_="quiz-option-btn")
            if btns:
                for btn in btns:
                    is_correct = str(btn.get("data-correct", "false")).lower() == "true"
                    opt_html = _strip_option_prefix(btn.decode_contents())
                    attrs = {
                        "class": "mcq-option",
                        "data-correct": "true" if is_correct else "false",
                    }
                    if btn.get("data-explanation"):
                        attrs["data-explanation"] = btn.get("data-explanation").strip()
                    li = soup.new_tag("li", attrs=attrs)
                    li.append(BeautifulSoup(opt_html, "html.parser"))
                    ul.append(li)
            else:
                # Format B: radio inputs + labels with "(Correct)" marker + explanation div
                # Extract shared explanation text if present
                explanation_html = ""
                for child_div in qq.find_all("div"):
                    if "explanation:" in child_div.get_text(" ", strip=True).lower():
                        raw_exp = child_div.decode_contents().strip()
                        raw_exp = re.sub(
                            r"^\s*<strong>\s*Explanation\s*:?\s*</strong>\s*",
                            "",
                            raw_exp,
                            flags=re.I,
                        )
                        explanation_html = raw_exp.strip()
                        break
                if explanation_html:
                    mcq_div["data-explanation"] = explanation_html

                for src_li in qq.find_all("li"):
                    label = src_li.find("label")
                    source_el = label if label else src_li
                    plain_txt = source_el.get_text(" ", strip=True)
                    is_correct = bool(re.search(r"\(\s*correct\s*\)", plain_txt, re.I))

                    # Clone inner HTML without radio input
                    opt_html = source_el.decode_contents()
                    opt_html = re.sub(r"<input[^>]*>", "", opt_html, flags=re.I)
                    opt_html = _strip_option_prefix(opt_html)

                    li = soup.new_tag(
                        "li",
                        attrs={
                            "class": "mcq-option",
                            "data-correct": "true" if is_correct else "false",
                        },
                    )
                    li.append(BeautifulSoup(opt_html, "html.parser"))
                    ul.append(li)

            if len(ul.find_all("li")) >= 2:
                mcq_div.append(ul)
                new_nodes.append(mcq_div)
                converted += 1

        if new_nodes:
            for node in new_nodes:
                quiz_box.insert_before(node)
            quiz_box.decompose()

    return converted


def _normalize_code_and_diagrams(article):
    """Unwrap book .code-container wrappers so LMS CodeMirror renders cleanly, and tag ASCII diagrams."""
    lang_badge_map = {
        "c": "language-c",
        "c11": "language-c",
        "c17": "language-c",
        "c23": "language-c",
        "c++": "language-cpp",
        "bash": "language-bash",
        "sh": "language-bash",
        "shell": "language-bash",
        "terminal": "language-bash",
        "gdb": "language-gdb",
        "ld": "language-ld",
        "linker": "language-ld",
        "make": "language-makefile",
        "makefile": "language-makefile",
        "cmake": "language-cmake",
        "asm": "language-assembly",
        "assembly": "language-assembly",
        "yaml": "language-yaml",
        "docker": "language-dockerfile",
        "dockerfile": "language-dockerfile",
        "python": "language-python",
        "text": "language-text",
    }

    for container in list(article.find_all(class_="code-container")):
        pre = container.find("pre")
        if not pre:
            continue
        code = pre.find("code")
        if code and not any(c.startswith("language-") for c in code.get("class", [])):
            badge = container.find(class_="code-lang-badge")
            if badge:
                key = badge.get_text(strip=True).lower()
                inferred = lang_badge_map.get(key)
                if inferred:
                    code["class"] = list(code.get("class", [])) + [inferred]
        container.replace_with(pre)

    # Mark ASCII diagrams & bare non-code <pre> blocks so CodeMirror leaves them untouched
    for pre in article.find_all("pre"):
        if (
            pre.find_parent(class_="diagram-box")
            or pre.find_parent(class_="diagram-container")
            or "ascii-diagram" in pre.get("class", [])
            or pre.find("code") is None
        ):
            pre["data-no-sandbox"] = "true"


def _replace_ascii_diagrams_with_figures(soup, article, lesson_order: int, diagram_entries: list) -> int:
    """Replace ASCII-art diagram blocks with vector SVG <figure> + <img> + <figcaption> elements."""
    replaced = 0
    for entry in diagram_entries:
        match_text = entry["match_text"]
        target_pre = None
        for pre in article.find_all("pre"):
            if match_text in pre.get_text():
                target_pre = pre
                break
        if not target_pre:
            continue

        figure = soup.new_tag("figure", attrs={"class": "lesson-diagram-figure"})
        img = soup.new_tag(
            "img",
            attrs={
                "src": entry["image"],
                "alt": entry["title"],
                "loading": "lazy",
            },
        )
        caption = soup.new_tag("figcaption", attrs={"class": "lesson-diagram-caption"})
        strong = soup.new_tag("strong")
        strong.string = f"Figure: {entry['title']}. "
        caption.append(strong)
        caption.append(entry["description"])
        figure.append(img)
        figure.append(caption)

        parent = target_pre.parent
        parent_classes = set(parent.get("class", [])) if parent else set()
        if parent and (parent_classes & {"diagram-box", "diagram-container"}):
            parent.replace_with(figure)
        elif parent and parent.name == "div" and not parent_classes:
            grandparent = parent.parent
            gp_children = [c.name for c in grandparent.find_all(recursive=False)] if grandparent else []
            if grandparent and grandparent.name == "div" and gp_children == ["div"]:
                grandparent.replace_with(figure)
            else:
                parent.replace_with(figure)
        else:
            target_pre.replace_with(figure)
        replaced += 1

    return replaced


def parse_chapter_html(file_path: str, lesson_order: int = 0, diagram_entries: list | None = None) -> tuple[str, int, int]:
    """Parse a chapter HTML file into clean LMS lesson HTML and return (html, mcq_count, diagram_count)."""
    from bs4 import BeautifulSoup

    with open(file_path, "r", encoding="utf-8", errors="replace") as fp:
        raw_html = fp.read()

    soup = BeautifulSoup(raw_html, "html.parser")
    article = soup.find("article", class_="prose") or soup.find("article") or soup.find("main")
    if not article:
        return raw_html, 0, 0

    # Remove embedded book scripts/nav/noscript
    for bad in article.find_all(["script", "nav", "noscript"]):
        bad.decompose()

    # Remove static book bottom Prev/Next navigation divs (LMS provides real Django pagination)
    for div in list(article.find_all("div")):
        if not div.attrs:
            continue
        nav_links = div.find_all("a", class_=re.compile(r"\bbtn-(?:primary|secondary)\b"))
        if nav_links and all(a.get("href", "").endswith(".html") for a in nav_links):
            div.decompose()

    # Convert book quizzes to native LMS interactive MCQs
    mcq_count = _convert_quizzes_to_lms_mcqs(soup, article)

    # Replace ASCII-art diagrams with crisp vector SVG images + captions
    diagram_count = 0
    if diagram_entries:
        diagram_count = _replace_ascii_diagrams_with_figures(soup, article, lesson_order, diagram_entries)

    # Normalize code blocks & protect any remaining non-code preformatted blocks
    _normalize_code_and_diagrams(article)

    # Remove standalone .code-copy-btn buttons if any remain
    for btn in article.find_all("button", class_="code-copy-btn"):
        btn.decompose()

    # Add book-page class alongside prose for consistent LMS textbook typography
    existing_classes = list(article.get("class", []))
    if "book-page" not in existing_classes:
        article["class"] = existing_classes + ["book-page"]

    lesson_html = str(article)

    # Remap relative asset images to Django static folder
    lesson_html = re.sub(
        r'src=["\'](?:\.\./|\./)?assets/images/',
        'src="/static/img/courses/professional-c/',
        lesson_html,
    )

    return lesson_html, mcq_count, diagram_count


def build_bundle_from_directory(source_dir: str) -> dict:
    """Read all 50 chapters from source_dir and build a portable PK-free JSON bundle."""
    chapters_dir = os.path.join(source_dir, "chapters")
    if not os.path.isdir(chapters_dir):
        raise FileNotFoundError(f"Chapters directory not found: {chapters_dir}")

    diagrams_by_order = {}
    if DIAGRAMS_MANIFEST_PATH.exists():
        with open(DIAGRAMS_MANIFEST_PATH, "r", encoding="utf-8") as dfp:
            for item in json.load(dfp):
                diagrams_by_order.setdefault(item["order"], []).append(item)

    modules_payload = []
    global_order = 0
    total_mcqs = 0
    total_diagrams = 0

    for mod_order, mod_title, mod_desc, chapter_items in MODULE_DEFINITIONS:
        lessons_payload = []
        for fname, display_title, is_lab, duration_mins in chapter_items:
            global_order += 1
            file_path = os.path.join(chapters_dir, fname)
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Missing expected chapter file: {file_path}")

            content_html, mcq_count, diag_count = parse_chapter_html(
                file_path,
                lesson_order=global_order,
                diagram_entries=diagrams_by_order.get(global_order, []),
            )
            total_mcqs += mcq_count
            total_diagrams += diag_count

            lessons_payload.append(
                {
                    "order": global_order,
                    "filename": fname,
                    "title": display_title,
                    "lesson_type": "LAB" if is_lab else "ARTICLE",
                    "duration_minutes": duration_mins,
                    "is_required": True,
                    "mcq_count": mcq_count,
                    "diagram_count": diag_count,
                    "content": content_html,
                }
            )

        modules_payload.append(
            {
                "order": mod_order,
                "title": mod_title,
                "description": mod_desc,
                "lessons": lessons_payload,
            }
        )

    return {
        "schema_version": 1,
        "course": COURSE_METADATA,
        "batch": BATCH_METADATA,
        "stats": {
            "modules_count": len(modules_payload),
            "lessons_count": global_order,
            "total_mcqs": total_mcqs,
            "total_diagrams": total_diagrams,
        },
        "modules": modules_payload,
    }


class Command(BaseCommand):
    help = (
        "Safely seeds or updates the 50-chapter 'Professional C Programming' course without touching "
        "existing courses, users, or database primary keys. Reads from the portable JSON bundle by default "
        "(safe for PythonAnywhere), or from the local book directory via --from-dir."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--from-dir",
            type=str,
            default=None,
            help=f"Optional local source directory (e.g. {DEFAULT_SOURCE_DIR}) to parse HTML directly.",
        )
        parser.add_argument(
            "--json-file",
            type=str,
            default=str(DEFAULT_JSON_PATH),
            help="Path to the portable PK-free JSON course bundle.",
        )
        parser.add_argument(
            "--export-json",
            action="store_true",
            default=False,
            help="When used with --from-dir, writes the parsed portable JSON bundle to --json-file.",
        )
        parser.add_argument(
            "--enroll-all",
            action="store_true",
            default=False,
            help="Optionally enroll all active LMS users into the course and cohort batch (default: False).",
        )
        parser.add_argument(
            "--export-only",
            action="store_true",
            default=False,
            help="Only export the portable JSON bundle from --from-dir without modifying the database.",
        )

    def handle(self, *args, **options):
        from_dir = options["from_dir"]
        json_path = Path(options["json_file"])

        if from_dir:
            self.stdout.write(self.style.NOTICE(f"Parsing Professional C Programming chapters from: {from_dir}"))
            bundle = build_bundle_from_directory(from_dir)
            if options["export_json"] or options["export_only"]:
                json_path.parent.mkdir(parents=True, exist_ok=True)
                with open(json_path, "w", encoding="utf-8") as fp:
                    json.dump(bundle, fp, ensure_ascii=False, indent=2)
                size_mb = json_path.stat().st_size / (1024 * 1024)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Exported portable PK-free bundle to {json_path} ({size_mb:.2f} MB, "
                        f"{bundle['stats']['lessons_count']} lessons, {bundle['stats']['total_mcqs']} MCQs)."
                    )
                )
            if options["export_only"]:
                return
        else:
            if not json_path.exists():
                self.stderr.write(
                    self.style.ERROR(
                        f"Portable JSON bundle not found at '{json_path}'. "
                        f"Pass --from-dir '{DEFAULT_SOURCE_DIR}' --export-json to generate it."
                    )
                )
                return
            self.stdout.write(self.style.NOTICE(f"Loading Professional C Programming bundle from: {json_path}"))
            with open(json_path, "r", encoding="utf-8") as fp:
                bundle = json.load(fp)

        course_meta = bundle["course"]
        batch_meta = bundle["batch"]

        # 1. Upsert Course by slug/code (NO hardcoded PKs — completely safe on production DB)
        course, c_created = Course.objects.update_or_create(
            slug=course_meta["slug"],
            defaults={
                "code": course_meta["code"],
                "title": course_meta["title"],
                "short_description": course_meta["short_description"],
                "description": course_meta["description"],
                "category": course_meta["category"],
                "difficulty_level": course_meta["difficulty_level"],
                "status": course_meta["status"],
                "thumbnail": course_meta["thumbnail"],
                "is_active": course_meta.get("is_active", True),
            },
        )
        self.stdout.write(
            self.style.SUCCESS(f"{'Created' if c_created else 'Updated'} Course: [{course.code}] {course.title} (id={course.id})")
        )

        # 2. Assign Lead Instructor (matches existing LMS convention)
        lead_instructor = (
            LMSUser.objects.filter(email="kamal@aptcomputinglabs.com").first()
            or LMSUser.objects.filter(role__in=["ADMIN", "MANAGER", "MENTOR"]).first()
        )
        if lead_instructor:
            CourseInstructor.objects.update_or_create(
                course=course,
                instructor=lead_instructor,
                defaults={"role": "LEAD", "is_primary": True, "is_active": True},
            )
            self.stdout.write(
                self.style.SUCCESS(f"Assigned Lead Instructor: {lead_instructor.full_name} ({lead_instructor.email})")
            )

        # 3. Upsert Cohort Batch
        batch, b_created = Batch.objects.update_or_create(
            code=batch_meta["code"],
            defaults={
                "name": batch_meta["name"],
                "course": course,
                "status": batch_meta["status"],
                "schedule": batch_meta["schedule"],
                "schedule_days": batch_meta["schedule_days"],
                "schedule_time": batch_meta["schedule_time"],
                "start_date": date.fromisoformat(batch_meta["start_date"]),
                "end_date": date.fromisoformat(batch_meta["end_date"]),
                "description": batch_meta["description"],
                "is_active": batch_meta.get("is_active", True),
            },
        )
        if lead_instructor:
            batch.mentors.add(lead_instructor)
        self.stdout.write(
            self.style.SUCCESS(f"{'Created' if b_created else 'Updated'} Batch: [{batch.code}] {batch.name}")
        )

        # 4. Upsert Modules & Lessons
        lessons_created = 0
        lessons_updated = 0
        total_mcqs = 0

        for mod_data in bundle["modules"]:
            module, _ = Module.objects.update_or_create(
                course=course,
                order=mod_data["order"],
                defaults={
                    "title": mod_data["title"],
                    "description": mod_data["description"],
                    "is_active": True,
                },
            )
            self.stdout.write(f"\n  • {mod_data['title']} ({len(mod_data['lessons'])} lessons)")

            for l_data in mod_data["lessons"]:
                lesson, l_created = Lesson.objects.update_or_create(
                    module=module,
                    order=l_data["order"],
                    defaults={
                        "title": l_data["title"],
                        "lesson_type": l_data["lesson_type"],
                        "duration_minutes": l_data["duration_minutes"],
                        "content": l_data["content"],
                        "is_required": l_data.get("is_required", True),
                        "is_active": True,
                    },
                )
                if l_created:
                    lessons_created += 1
                else:
                    lessons_updated += 1

                mcq_count = l_data.get("mcq_count", l_data["content"].count('class="mcq-container"'))
                total_mcqs += mcq_count

                BatchMaterial.objects.update_or_create(
                    batch=batch,
                    title=f"{l_data['title']} (Course Material)",
                    defaults={
                        "material_type": "DOCUMENT",
                        "description": f"Official curriculum chapter & labs for {l_data['title']}.",
                        "is_active": True,
                    },
                )
                self.stdout.write(
                    f"    [{l_data['order']:02d}] {l_data['title']} "
                    f"({l_data['lesson_type']}, {l_data['duration_minutes']}m, {mcq_count} MCQs)"
                )

        # 5. Optional Enrollments (off by default to avoid disturbing production student enrollments)
        if options["enroll_all"]:
            users = LMSUser.objects.filter(is_active=True)
            enrolled_count = 0
            for u in users:
                if u.external_user_id:
                    Enrollment.objects.get_or_create(
                        external_user_id=u.external_user_id,
                        course=course,
                        defaults={"status": "ACTIVE", "progress_percent": 0},
                    )
                    batch.students.add(u)
                    enrolled_count += 1
            course.enrolled_count = Enrollment.objects.filter(course=course).count()
            course.save(update_fields=["enrolled_count"])
            self.stdout.write(self.style.SUCCESS(f"\nEnrolled {enrolled_count} active LMS users into the course & batch."))

        self.stdout.write(self.style.SUCCESS("\n" + "=" * 68))
        self.stdout.write(self.style.SUCCESS("Professional C Programming Course Successfully Seeded!"))
        self.stdout.write(self.style.SUCCESS(f"Course URL: /lms/courses/{course.slug}/"))
        self.stdout.write(self.style.SUCCESS(f"Modules: {course.modules.count()}"))
        self.stdout.write(
            self.style.SUCCESS(
                f"Lessons Created: {lessons_created}, Updated: {lessons_updated} "
                f"(Total: {Lesson.objects.filter(module__course=course).count()})"
            )
        )
        self.stdout.write(self.style.SUCCESS(f"Total Interactive MCQs: {total_mcqs}"))
        self.stdout.write(self.style.SUCCESS("=" * 68))
