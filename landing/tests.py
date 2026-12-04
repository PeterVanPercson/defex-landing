import re
from datetime import date
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, override_settings

# The pages are fetched over plain http by the test client, and production now
# 301s that to https, so the redirect is disabled for the content tests and
# asserted on its own below.
@override_settings(SECURE_SSL_REDIRECT=False)
class SiteTests(SimpleTestCase):
    def test_pages_and_analyze(self):
        for path in ("/", "/careers/"):
            self.assertEqual(self.client.get(path).status_code, 200)
        home = self.client.get("/")
        # the headline and the three steps must match the deck, not the
        # superseded vision-inspection positioning they replaced
        self.assertContains(home, "AI-powered robots that plug&nbsp;in <br>and test your connectors.")
        self.assertNotContains(home, "self-teaching")
        # the case in the pitch's own words: what it does for a factory, as ruled rows
        for claim in ("The robot plugs it in.", "It tests every one.",
                      "It measures every unit.", "A new part is not a new project."):
            self.assertContains(home, f'class="feature__t engraved">{claim}</h3>')
        for slop in ("walk away from", "feel what", "A new way, not a new project", "harder to fixture",
                     "Bad parts never ship", "No one stands over it", "stand over it", "Self-teaching"):
            self.assertNotContains(home, slop)
        # the section is "Why us", not the old slogan
        self.assertContains(home, 'id="why-title" data-reveal>Robots are cheap.<br> Setting them up is <em>not</em>.</h2>')
        self.assertNotContains(home, "the test becomes the teacher")
        page = home.content.decode()
        # the old a16z-only "Backed by" credit stays gone; the corner credits YC alone (his calls, 2026-11-08 and 2026-11-24)
        for gone in ("lede__backed",):
            self.assertNotIn(gone, page)
        self.assertNotIn('class="marquee', page)
        self.assertNotIn("marquee__", page)
        self.assertNotIn('id="backed"', page)
        for gone in ("NVIDIA Inception Program", "Z Fellows", "Yandex Cloud"):
            self.assertNotIn(f'alt="{gone}"', page)
        # the hero has to say what the machine does and ask for something
        self.assertContains(home, 'href="#contact"')
        # the close is one email field (his call, 2026-10-05)
        self.assertContains(home, '<form class="ask" action="/contact/" method="post"')
        self.assertContains(home, 'name="contact"')
        # the hero is the headline and the film, nothing else competing with it
        self.assertNotContains(home, "lede__sub")
        # nothing promises monotonic improvement
        self.assertNotContains(home, "The next one is better")
        # the first application is named, not left abstract
        self.assertContains(home, "connector")
        # the robot is unbuilt, so its drawing on home keeps its Concept tag
        # (his call, 2026-10-04: no "we are building it" line on home)
        self.assertContains(home, '<span class="meet__tag">Concept</span>')
        self.assertNotContains(home, "We are building it now")
        # careers left the home page (his call, 2026-10-04); the nav and footer still link it
        self.assertNotContains(home, 'id="careers"')
        self.assertContains(home, 'href="/careers/"')
        # the careers page carries the posting and a working application form
        careers = self.client.get("/careers/")
        # no line under the title (his call, 2026-10-04)
        self.assertNotContains(careers, "building the robot now")
        for chunk in ("Content Producer", "To apply", "Build with us",
                      'id="content-producer"', 'id="application"', 'name="work"'):
            self.assertContains(careers, chunk)
        # the topbar carries the mark alone; the wordmark belongs to the
        # footer, so this has to look at the header and not the whole page
        header = home.content.decode().split("<header", 1)[1].split("</header>", 1)[0]
        self.assertNotIn(">defex<", header)
        self.assertIn(">defex<", home.content.decode())   # present in the footer
        self.assertContains(home, '<picture class="hero__photo">')
        # nothing plays before the hero: the starting page (the mark on black) is gone
        self.assertNotContains(home, 'id="intro"')
        self.assertNotContains(home, "is-intro")
        self.assertNotContains(home, "js/intro.js")
        # the "how we started" film is gone from home (his call, 2026-10-04), and
        # so are its label, its page and its player
        self.assertNotContains(home, "/where-it-started/")
        self.assertNotContains(home, "Where it started")
        self.assertNotContains(home, "where it started")
        for gone in ('id="origin"', 'id="origin-video"', "js/origin.js", "That is how we learned the camera is not enough"):
            self.assertNotContains(home, gone)
        # no example text in the part field
        self.assertNotContains(home, 'placeholder="e.g.')
        # it was indexed, so the old URL redirects home rather than 404ing
        origin = self.client.get("/where-it-started/")
        self.assertEqual(origin.status_code, 301)
        self.assertEqual(origin["Location"], "/")
        self.assertContains(home, "defex/cobot/still/server-cell-1664.avif")
        # his call, 2026-10-12: the connector cell replaced the humanoid film,
        # then one still picture replaced the cell's film
        self.assertContains(home, 'class="hero hero--card hero--still hero--photo"')
        # his call: no "Concept render" tag on the picture
        self.assertNotContains(home, "Concept render")
        # the partners sit in ink on a square block of the page's paper
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".hero--card .flick { padding: 11px 16px 12px; border-radius: 0; color: var(--ink); background: transparent; }", css)
        # every superseded hero asset, so a revert to one of them is caught
        for gone in ("defex-intro-scroll-v2.webm", "defex-intro-scroll.mp4",
                     "defex-intro-scroll-1080.mp4", "defex-first-frame.webp",
                     "defex-first-frame-v2.webp", "defex-final-frame.webp",
                     "defex-final-frame-v2.webp", "defex-intro-v3.mp4",
                     "defex-poster-v3.webp", "defex-intro-v4.mp4", "defex-poster-v4.webp",
                     "defex/frames/", "defex/cobot/frames/", "cobot-film.mp4",
                     "cobot-poster.webp", "has-scroll-film"):
            self.assertNotContains(home, gone)
        for asset in ("defex/cobot/still/server-cell-1664.avif",
                      "defex/cobot/still/server-cell-832.avif"):
            response = self.client.get(f"/static/{asset}?v=1")
            self.assertEqual(response.status_code, 200, asset)
            self.assertIn("s-maxage", response["Cache-Control"])
        for asset in ("js/hero-film.js", "js/origin.js", "js/reveal.js", "img/backers/nvidia-inception.png", "img/backers/zfellows.png", "img/backers/zfellows-collage.png", "img/backers/google-for-startups.png", "img/backers/google-for-startups-light.png", "img/backers/a16z-speedrun.png", "img/backers/yandex-cloud.png", "video/origin.mp4", "video/origin-poster.jpg"):
            self.assertEqual(self.client.get(f"/static/{asset}").status_code, 200, asset)

    def test_the_stylesheets_braces_balance(self):
        """One stray brace silently drops the rule after it: the phone lost its
        container and everything cut in cqw came out the size of the window."""
        for name in ("site.css", "meet.css"):
            css = (Path(settings.BASE_DIR) / "static/css" / name).read_text()
            css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
            css = re.sub(r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'", "", css)
            depth = 0
            for at, char in enumerate(css):
                depth += (char == "{") - (char == "}")
                self.assertGreaterEqual(depth, 0, f"{name}: a brace closes nothing near {css[max(0, at - 80):at + 1]!r}")
            self.assertEqual(depth, 0, f"{name}: {depth} brace(s) never close")

    def test_home_opens_on_the_case_then_the_robot(self):
        """His call, 2026-10-04: the "how we started" phone film is gone; the case
        ("Robots are cheap.") comes straight after the hero, then Meet the robot
        (the Partners row went on 2026-11-23, his call). Nothing links to the film any more."""
        home = self.client.get("/").content.decode()
        order = ['id="top"', 'id="why"', 'id="meet"', 'id="in-line"', 'id="contact"']
        for before, after in zip(order, order[1:]):
            self.assertLess(home.index(before), home.index(after), (before, after))
        self.assertNotIn("#origin-film", self.client.get("/why-us/").content.decode())
        self.assertNotIn("#origin", self.client.get("/company.json").content.decode())

    def test_the_logo_rows_pause_and_colour_but_never_drag(self):
        """His call, 2026-10-04: the rows cannot be dragged; a pointer or a
        finger on a row pauses it and shows that logo in its own colours."""
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".roll:hover .roll__track, .roll.is-paused .roll__track { animation-play-state: paused; }", css)
        self.assertIn(".roll__i.is-touched .roll__logo { filter: none;", css)
        script = (Path(settings.BASE_DIR) / "static/js/roll.js").read_text()
        for gone in ("pointermove", "setPointerCapture", "is-held"):
            self.assertNotIn(gone, script)

    def test_text_fields_get_the_smooth_caret(self):
        """Skiper UI's Smooth Input on every text field (his call, 2026-10-04):
        caret.js on every page; the browser's caret is hidden only through the
        class the script sets, so without it the caret is the browser's own."""
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".has-caret { caret-color: transparent; }", css)
        self.assertEqual(len(re.findall(r"caret-color:\s*transparent", css)), 1)
        for path in ("/", "/why-us/", "/careers/", "/blog/", "/privacy/"):
            self.assertIn("js/caret.js?v=", self.client.get(path).content.decode(), path)
        # browsers do not say where the caret is in an email field, so it is text with an email keyboard
        careers = self.client.get("/careers/").content.decode()
        self.assertIn('<input type="text" inputmode="email" name="email" autocomplete="email"', careers)
        self.assertNotIn('type="email"', careers)

    def test_works_with_us_is_black_on_home(self):
        """His call, 2026-10-04: between Meet the robot and the close, Works with
        us is black with white marks, not a strip of paper; the bar stays dark."""
        home = self.client.get("/").content.decode()
        self.assertIn('class="inline sheet inline--black" id="in-line" data-nav-dark', home)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".inline--black .roll__logo { filter: grayscale(1) invert(1) contrast(.9);", css)
        self.assertIn(".meet-sec.meet-sec--flow:has(+ .inline--black)::after { height: 0; }", css)
        self.assertIn(".inline--black + .contact.dark::before { height: 0; }", css)
        # /why-us/ keeps its own dark row
        self.assertNotIn("inline--black", self.client.get("/why-us/").content.decode())

    def test_cookie_policy_and_notice(self):
        """His call, 2026-10-04: a cookie policy page and a notice drawn as the
        shadcn cookie Alert he sent. The page lists the two cookies the site
        sets and says how to say no; the notice claims nothing the site does
        not do. The Cal.com calendar, and its cookies, left on 2026-10-05."""
        page = self.client.get("/cookies/")
        self.assertEqual(page.status_code, 200)
        body = page.content.decode()
        for fact in ("csrftoken", "messages", "data-cookie-reopen", "No advertising cookies", "privacy@defexrobotics.com"):
            self.assertIn(fact, body)
        self.assertNotIn("Cal.com", body)
        self.assertNotIn("Cal.com", self.client.get("/privacy/").content.decode())
        for path in ("/", "/careers/", "/privacy/", "/cookies/"):
            html = self.client.get(path).content.decode()
            self.assertIn('href="/cookies/">Cookies</a>', html, path)
            self.assertIn("js/cookies.js?v=", html, path)
        self.assertIn('href="/cookies/">cookie policy</a>', self.client.get("/privacy/").content.decode())
        self.assertIn("/cookies/", self.client.get("/sitemap.xml").content.decode())
        # his call, 2026-11-26: one slim pill at the bottom centre, off the hero's
        # YC mark and its button, in the site's paper and ink (the shadcn card went)
        script = (Path(settings.BASE_DIR) / "static/js/cookies.js").read_text()
        self.assertIn('We use <a href="/cookies/">cookies</a> to improve your experience.', script)
        for gone in ("We Value Your Privacy", "personalized content", "cookie__close"):
            self.assertNotIn(gone, script)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".cookie { position: fixed; left: 50%; bottom:", css)
        self.assertNotIn("#FFFFFF; color: #09090B", css)

    def test_logos_show_colour_on_black_and_azure_sits_level(self):
        """His calls, 2026-10-04: on the black Works with us rows a pointer or a
        tap shows a mark's own colours."""
        home = self.client.get("/").content.decode()
        works = home.split('id="in-line"', 1)[1].split("</ul>", 1)[0]
        self.assertIn('alt="NOVA Solutions"', works)
        self.assertIn('data-on-dark="flip"', works)
        self.assertIn('data-on-dark="mono"', works)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(":is(.inline--black, .inline--dark) .roll__i:is(:hover, .is-touched) .roll__logo { filter: none; opacity: 1; }", css)
        self.assertIn("max-height: calc(var(--roll-h) * var(--s, 1))", css)

    def test_past_its_edges_the_home_page_is_paper(self):
        """What shows when a page is pulled past its top is the root's colour.
        Since 2026-10-12 home opens on the paper (the card hero), so the root
        and the browser bar are paper; the closing block keeps the dark set."""
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertRegex(css, r"\.hero, \.dark \{\s*--bg: #020506;")
        self.assertIn("html:has(.hero--card) { background-color: var(--page); }", css)
        home = self.client.get("/")
        self.assertContains(home, '<meta name="theme-color" content="#F3EFE8">')
        self.assertContains(home, '<meta name="color-scheme" content="light">')

    def test_article_pictures_hold_their_place(self):
        """A picture that arrives without its size pushes the text under it down
        the page. Every one carries its width and height."""
        body = self.client.get("/blog/the-ai-inference-revolution-is-here/").content.decode()
        pictures = re.findall(r'article-image__panel"><img[^>]*>', body)
        self.assertGreaterEqual(len(pictures), 8)
        for picture in pictures:
            self.assertRegex(picture, r' width="\d+" height="\d+"')

    def test_scroll_videos_support_byte_ranges(self):
        """Scroll seeking needs partial responses at both ends of each film."""
        for path in ("why/story.mp4",):
            size = (Path(settings.BASE_DIR) / "static" / path).stat().st_size
            for start in (0, size - 1024):
                response = self.client.get(
                    f"/static/{path}", HTTP_RANGE=f"bytes={start}-{start + 1023}"
                )
                try:
                    self.assertEqual(response.status_code, 206)
                    self.assertEqual(response["Content-Type"], "video/mp4")
                    self.assertEqual(response["Content-Range"], f"bytes {start}-{start + 1023}/{size}")
                    self.assertEqual(len(b"".join(response.streaming_content)), 1024)
                finally:
                    response.close()

    def test_contact_never_reports_success_when_the_email_failed(self):
        """There is no database here, so a dropped notification is a lost
        enquiry. Telling the visitor it worked is the worst possible outcome:
        they stop chasing and nobody ever sees it."""
        from unittest.mock import patch
        payload = {"name": "A Buyer", "factory": "A Factory",
                   "contact": "buyer@example.com", "product": "12-pin connector"}
        with patch("landing.views.send", return_value=(False, "resend 500")) as sent:
            with self.assertLogs("landing.views", level="ERROR") as logged:
                response = self.client.post("/contact/", payload, follow=True)
            self.assertTrue(sent.called)
        body = response.content.decode()
        self.assertNotIn("We reply within one working day", body)
        self.assertIn("did not send", body)
        # the reply shows right under the field it came from
        self.assertIn('<p class="ask__flash ask__flash--error" role="status">', body.split('id="contact"', 1)[1])
        # and the submission itself is in the log, so it is recoverable by hand
        self.assertIn("A Factory", "".join(logged.output))

        with patch("landing.views.send", return_value=(True, "sent")):
            response = self.client.post("/contact/", payload, follow=True)
        self.assertIn("We reply within one working day", response.content.decode())

    def test_contact_drops_seo_pitches_without_telling_the_bot(self):
        from unittest.mock import patch
        spam = {"name": "Don Landale", "factory": "Web Search Index",
                "contact": "domains@search-defexrobotics.com",
                "product": "Greetings Feature defexrobotics.com in Google's Search Index "
                           "and have it show up in Google search results! searchindex.net"}
        real = {"name": "A Buyer", "factory": "Acme Wire", "contact": "buyer@acme.com",
                "product": "12-pin connector, see acme.com/parts; we emailed hello@defexrobotics.com"}
        with patch("landing.views.rate_limited", return_value=False), \
                patch("landing.views.send", return_value=(True, "sent")) as sent:
            response = self.client.post("/contact/", spam, follow=True)
            self.assertFalse(sent.called)
            self.assertIn("We reply within one working day", response.content.decode())
            spoof = dict(spam, factory="Acme", product="12-pin connector")
            self.client.post("/contact/", spoof, follow=True)
            self.assertFalse(sent.called)
            self.client.post("/contact/", real, follow=True)
            self.assertTrue(sent.called)

    def test_one_clear_way_in_for_a_factory(self):
        """Husan's call, 2026-09-20: a factory buyer gets one path. "Test our
        product" sits under the hero film and (his call, 2026-09-30) opens the
        prototype; Why us is in the nav. The pitch shows
        the options, each one carries to the sign-up at the end of the same
        page, and that sign-up is one email field (his call, 2026-10-05: no
        booking calendar). Nobody is sent back to the home page."""
        home = self.client.get("/").content.decode()
        actions = home.split('class="lede__actions"', 1)[1].split("</div>", 1)[0]
        self.assertIn('class="glass-button-wrap" href="/prototype/"', actions)
        self.assertIn("Test our product", actions)
        pitch = self.client.get("/why-us/").content.decode()
        main = pitch.split("<main", 1)[1]
        self.assertNotIn('href="/#contact"', main)
        self.assertIn('href="#pricing">See the options', main)
        for pick in ("part", "place", "bench"):
            self.assertIn(f'href="#talk" data-pick="{pick}"', main)
            self.assertIn(f'<option value="{pick}">', main)
        talk = main.split('id="talk"', 1)[1].split("</section>", 1)[0]
        for piece in ('id="contact"', 'action="/contact/"', 'name="contact"', 'inputmode="email"', '<select name="option" hidden'):
            self.assertIn(piece, talk)
        # one visible field: the email
        self.assertEqual(len(re.findall(r'<input class="ask__in"', talk)), 1)
        for gone in ("cal-inline", "data-cal=", "Book a call", "book.js", "<textarea"):
            self.assertNotIn(gone, pitch.split("<main", 1)[1].split("</main>", 1)[0] if gone != "book.js" else pitch)
        # the option they picked reaches the inbox
        from unittest.mock import patch
        payload = {"contact": "buyer@example.com", "option": "place"}
        with patch("landing.views.send", return_value=(True, "sent")) as sent:
            response = self.client.post("/contact/", payload, HTTP_REFERER="http://testserver/why-us/")
        self.assertEqual(response["Location"], "http://testserver/why-us/#contact")
        self.assertIn("Hold my place ($1,000)", sent.call_args[0][1])
        back = self.client.get("/why-us/").content.decode()
        self.assertIn("We reply within one working day", back)
        with patch("landing.views.send", return_value=(True, "sent")):
            bad = self.client.post("/contact/", dict(payload, option="free-robot"), follow=True)
        self.assertIn("what you want", bad.content.decode())

    def test_registered_companies_roll_by_name(self):
        """Husan's call: one list (discovery.IN_LINE) feeds a rolling row labelled
        "Works with us" (was "Registered"), after the case on the home page and after "Factories are
        already in line" on the pitch. Every mark is the company's own file,
        served as it was sent; the greyed look is CSS. The row is laid out four
        times so it never runs dry, and only the first set is read out."""
        from landing.discovery import IN_LINE
        self.assertGreaterEqual(len(IN_LINE), 6)
        home = self.client.get("/").content.decode()
        pitch = self.client.get("/why-us/").content.decode()
        self.assertLess(home.index('id="why"'), home.index('id="in-line"'))
        self.assertLess(home.index('id="in-line"'), home.index('id="contact"'))
        self.assertLess(pitch.index('id="proof"'), pitch.index('id="in-line"'))
        self.assertLess(pitch.index('id="in-line"'), pitch.index('id="pricing"'))
        for page in (home, pitch):
            row = page.split('id="in-line"', 1)[1].split("</ul>", 1)[0]
            # his words, 2026-10-04: the factories that paid "work with us", not "Registered"
            self.assertIn(">Works with us<", row)
            self.assertNotIn(">Registered<", row)
            for gone in ("Factories already in line", "Including"):
                self.assertNotIn(gone, row)
            self.assertEqual(row.count('class="roll__i"'), len(IN_LINE))
            self.assertEqual(row.count('class="roll__i roll__i--copy" aria-hidden="true"'), 3 * len(IN_LINE))
            for company in IN_LINE:
                self.assertEqual(row.count(f'alt="{company["name"]}"'), 1)
                self.assertEqual(row.count(f'/static/{company["logo"]}?v='), 4)
        for company in IN_LINE:
            self.assertTrue((Path(settings.BASE_DIR) / "static" / company["logo"]).exists(), company["logo"])
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertRegex(css, r"@keyframes roll \{ to \{ transform: translateX\(-25%\); \} \}")
        self.assertRegex(css, r"prefers-reduced-motion: reduce\) \{\s*\.roll__track \{ animation: none;")
        self.assertNotIn("in_line", self.client.get("/company.json").content.decode())

    def test_the_partners_row_is_gone(self):
        """His call, 2026-11-23: with Y Combinator behind us the Partners row
        is off the home page; the investors stand in their own block (2026-11-24)."""
        home = self.client.get("/").content.decode()
        self.assertNotIn('id="partners"', home)
        for gone in ("NVIDIA", "University of Michigan", "MathWorks", "Google"):
            self.assertNotIn(f'alt="{gone}"', home)
        self.assertEqual(home.count('id="roll-ink"'), 1)
        self.assertEqual(sorted(p.name for p in (Path(settings.BASE_DIR) / "static/img/partners").iterdir()), ["andreessen-horowitz.png", "ycombinator.svg"])

    def test_hero_corner_says_backed_by_yc(self):
        """His calls, 2026-11-08, 2026-11-24 and 2026-12-02: the hero's bottom-right says "Backed by" then Y Combinator in orange, no mark, no icon; since 2026-12-03 in the button's glass with an orange rim."""
        home = self.client.get("/").content.decode()
        corner = home.split('class="glass-button-wrap backed"', 1)[1].split("</a>", 1)[0]
        self.assertIn('<span class="backed__k">Backed by <span class="backed__yc">Y Combinator</span></span>', corner)
        self.assertNotIn("backed__bars", corner)
        self.assertNotIn("<img", corner)
        self.assertNotIn("Andreessen", corner)
        # his call, 2026-11-24: a press on the mark goes down to the investors
        self.assertIn('<a class="glass-button-wrap backed" href="#backers">', home)
        self.assertIn("glass-button-tilt", corner)
        self.assertNotIn("img/partners/a16z.png", home)

    def test_investors_stand_in_a_quiet_block_like_etched(self):
        """His call, 2026-11-24: after etched.com, one line and the investors'
        marks in one grey ink on a faint block, between the case and the robot."""
        home = self.client.get("/").content.decode()
        self.assertLess(home.index('id="why"'), home.index('id="backers"'))
        self.assertLess(home.index('id="backers"'), home.index('id="meet"'))
        block = home.split('id="backers"', 1)[1].split("</section>", 1)[0]
        self.assertIn("grateful for the support of our investors.</p>", block)
        self.assertNotIn("including", block)
        self.assertEqual(block.count('class="backers__logo"'), 2)
        self.assertLess(block.index('alt="Andreessen Horowitz"'), block.index('alt="Y Combinator"'))
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn("filter: url(#backers-ink); }", css)
        self.assertIn('<filter id="backers-ink"', block)
        self.assertNotIn('class="flick"', home)

    def test_the_home_page_ends_on_an_email_field(self):
        """His call, 2026-10-05: no booking calendar, anywhere. The close asks
        for an email and nothing else, at #contact, and sends to /contact/."""
        body = self.client.get("/").content.decode()
        close = body.split('id="contact"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Test our <em>product</em>", close)
        self.assertIn('action="/contact/"', close)
        self.assertEqual(re.findall(r'<input class="ask__in"[^>]*>', close),
                         ['<input class="ask__in" type="text" inputmode="email" name="contact" autocomplete="email" maxlength="200" placeholder="Your email" aria-label="Your email" required>'])
        self.assertNotIn("<textarea", close)
        for gone in ("cal-inline", "data-cal=", "book.js", "booker", "cal.com"):
            self.assertNotIn(gone, body)
        self.assertFalse((Path(settings.BASE_DIR) / "static/js/book.js").exists())
        self.assertFalse(hasattr(settings, "CAL_LINK"))
        # an email alone is a complete request; anything else is not an email
        from unittest.mock import patch
        with patch("landing.views.rate_limited", return_value=False), \
                patch("landing.views.send", return_value=(True, "sent")) as sent:
            done = self.client.post("/contact/", {"contact": "buyer@acme.com"}, follow=True)
        self.assertIn("We reply within one working day", done.content.decode())
        self.assertIn("buyer@acme.com", sent.call_args[0][0])
        with patch("landing.views.rate_limited", return_value=False), \
                patch("landing.views.send", return_value=(True, "sent")) as sent:
            bad = self.client.post("/contact/", {"contact": "my wechat is acme123"}, follow=True)
        self.assertFalse(sent.called)
        self.assertIn("your email", bad.content.decode())

        # /book/ was live and indexed, so it redirects rather than 404s
        moved = self.client.get("/book/")
        self.assertEqual(moved.status_code, 301)
        self.assertEqual(moved["Location"], "/#contact")
        self.assertNotIn("/book/", self.client.get("/sitemap.xml").content.decode())

    def test_no_founders_section(self):
        """Husan cut the founders sections (2026-10-02): no portraits or bios
        on the home page or /why-us/. The people stay in the structured data."""
        for url in ("/", "/why-us/"):
            page = self.client.get(url).content.decode()
            self.assertNotIn("img/team/", page)
            self.assertNotIn('id="team"', page)
            self.assertNotIn('id="founders"', page)

    def test_why_us_page(self):
        """The case for the robot, on its own dark page. It opens on WHY US
        (the Glyph Portal), speaks in short plain words, never says
        "assembly" or "A1", labels the render and the one target, asks
        factories to book a call, keeps the customer call to action at the end."""
        import re
        response = self.client.get("/why-us/")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn("<title>Why Defex | Robots that plug in and test every connector</title>", body)
        self.assertIn('data-word="WHY US"', body)
        # his call 2026-10-17: the page opens on WHY US alone; the line under it is for screen readers only
        self.assertIn('<h1 class="wy-sr" id="why-title">Why us: robots that plug in and test every connector.</h1>', body)
        self.assertNotIn("portal__title", body)
        for section in ("portal", "problem", "promise", "meet", "tests", "learns", "resets", "newpart", "proof", "pricing", "faq", "talk"):
            self.assertIn(f'id="{section}"', body)
        # his call, 2026-10-04: no "Watch it work" section and no link to it
        self.assertNotIn('id="watch"', body)
        self.assertNotIn("Watch it work", body)
        # the robot drawing is still marked as a concept
        for claim in ('<span class="meet__tag">Concept</span>', "Target</span>", "factories paid to be first in line.",
                      'href="#talk"', "Leave your email", "Robots are cheap."):
            self.assertIn(claim, body)
        # his call, 2026-10-05: no booking calendar
        self.assertNotIn("Book a call", body)
        # what it costs comes after the proof and before the questions, robot price first
        self.assertLess(body.index('id="proof"'), body.index('id="pricing"'))
        self.assertLess(body.index('id="pricing"'), body.index('id="faq"'))
        for claim in ("$65,000", "passes your test on your floor", "You only pay for a yes.", "Not a new project.", "Send us your part"):
            self.assertIn(claim, body)
        # Husan's call: no dated "As of ..." line under the count; it read as filler
        self.assertNotIn("As of", body)
        self.assertNotIn("proof__date", body)
        self.assertLess(body.index('id="talk"'), body.index("<footer"))
        self.assertEqual(body.count('class="arm__svg"'), 1)
        for word in ("Domino", "Khosla", "valuation"):
            self.assertNotIn(word, body)
        text = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S))
        self.assertIsNone(re.search(r"assembl", text, re.I), "the page says assembly")
        self.assertNotIn("A1", text)
        self.assertIsNone(re.search(r"\b0\d\b", text), "a numbered step")
        for gone in ("nobody else", "the only", "robot software and hardware integration"):
            self.assertNotIn(gone, text)
        # the portal keeps its licence notice
        root = Path(settings.BASE_DIR)
        self.assertIn("Glyph Portal \u00a9 2026 Christian Katzmann. MIT.", (root / "static/js/portal.js").read_text())
        # Meet the robot: six parts, each a pill that opens its own card,
        # after the promise and before the first feature
        self.assertLess(body.index('id="promise"'), body.index('id="meet"'))
        self.assertLess(body.index('id="meet"'), body.index('id="tests"'))
        for key in ("part", "vision", "touch", "tester", "brain", "reset"):
            self.assertIn(f'aria-controls="meet-{key}"', body)
            self.assertIn(f'id="meet-{key}"', body)
        self.assertEqual(body.count('class="rb"'), 1)
        # The shared explorer remains on home after the case.
        home = self.client.get("/").content.decode()
        self.assertLess(home.index('id="why"'), home.index('id="meet"'))
        # the bar turns dark over it, like over the hero (hero-film.js)
        self.assertIn('id="meet" data-nav-dark', home)
        proto = self.client.get("/prototype/").content.decode()
        self.assertLess(proto.index('class="process-guide"'), proto.index('class="tryit console"'))
        self.assertIn('The complete cycle is a scripted illustration.', proto)
        self.assertNotIn('aria-controls="meet-', proto)
        for page in (body, home):
            self.assertEqual(page.count('class="rb"'), 1)
            self.assertEqual(page.count('aria-controls="meet-'), 6)
            self.assertIn("js/meet.js?v=", page)
            self.assertIn("css/meet.css?v=", page)
        for page in (body, home):
            self.assertNotRegex(page, r'<link rel="stylesheet" href="[^"]*meet\.css[^"]*">(?!</noscript>)')
        for script in ("js/portal.js", "js/why.js", "js/meet.js"):
            self.assertIn(script, body)
            self.assertEqual(self.client.get(f"/static/{script}").status_code, 200)
        # Husan's call (2026-09-30): Why us is in the nav on every page, in the
        # prototype's old spot; the prototype is reached from under the robot
        for path in ("/", "/careers/", "/blog/", "/why-us/"):
            header = self.client.get(path).content.decode().split("<header", 1)[1].split("</header>", 1)[0]
            self.assertIn('href="/why-us/" class="glass-button-wrap glass-button-wrap--nav glass-button-wrap--why"', header, path)
            self.assertIn(">Why us<", header, path)
            self.assertIn('href="/blog/"', header, path)
            self.assertNotIn("/prototype/", header, path)
        home = self.client.get("/").content.decode()
        for page in (home, body):
            under = page.split('id="meet"', 1)[1]
            self.assertIn('<a class="meet-cta__btn" href="/prototype/">Test our prototype', under.split("</section>", 1)[0])
        self.assertRegex(home, r'class="features__more">\s*<a class="glass-button-wrap" href="/prototype/">')
        self.assertNotIn("See why it works", home)
        self.assertIn("Test our product", home.split('class="features__more"', 1)[1].split("</p>", 1)[0])
        # the three claims are not numbered
        self.assertNotIn("feature__n", home)

    def test_blog_robot_has_a_still_for_when_webgl_cannot_run(self):
        """A factory office PC with WebGL off saw an empty half page where the
        robot stands. It gets a still of the same robot instead."""
        still = Path(settings.BASE_DIR) / "static" / "img" / "robot-still.webp"
        self.assertLessEqual(still.stat().st_size, 80 * 1024)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertRegex(css, r'\.spline\.is-failed \{[^}]*robot-still\.webp')
        self.assertIn("is-failed", (Path(settings.BASE_DIR) / "static/js/spline.js").read_text())
        self.assertIn("robot-still.webp", self.client.get("/blog/").content.decode())
        self.assertNotContains(self.client.get("/blog/"), "min read")

    def test_hasan_leads_with_the_personality_layer(self):
        """Husan's call: Hasan is presented first for building a personality
        layer for AI, wherever he is described (the pages no longer carry
        founder bios, so that is the structured data)."""
        for path in ("/company.json",):
            body = self.client.get(path).content.decode()
            self.assertIn("personality layer for AI", body, path)
            self.assertNotIn("robot software and hardware integration", body, path)

    def test_hero_assets_stay_within_budget(self):
        """The hero shipped at 34.5MB once, on every device, with no narrow
        build and nothing in CI that noticed. A visitor on a phone pays for
        this before they read a word, so it gets a number and a guard. The
        hero is now one still (scripts/render/cobot_still.py), so the guard is
        per file, and the phone frame has to be lighter than the desk one."""
        budget = {
            "server-cell-832.avif": 200 * 1024,
            "server-cell-832.webp": 250 * 1024,
            "server-cell-1664.avif": 400 * 1024,
            "server-cell-1664.webp": 500 * 1024,
        }
        still = Path(settings.BASE_DIR) / "static" / "defex" / "cobot" / "still"
        for name, cap in budget.items():
            size = (still / name).stat().st_size
            self.assertLessEqual(size, cap, f"{name} is {size / 1024:.0f}KB")
        self.assertLess((still / "server-cell-832.avif").stat().st_size,
                        (still / "server-cell-1664.avif").stat().st_size)
        # the humanoid film and the cell's film are gone from the deployed tree
        for gone in ("assets", "frames", "cobot/frames"):
            self.assertFalse((Path(settings.BASE_DIR) / "static" / "defex" / gone).exists(), gone)
        self.assertEqual({p.name for p in (still.parent).iterdir()}, {"still"})
        # nothing superseded is still sitting in the deployed tree
        self.assertEqual({p.name for p in still.iterdir() if p.is_file()}, set(budget))

    def test_the_hero_is_one_still(self):
        """No film, no canvas, no pinned scroll: a <picture> with a wide frame
        for screens and a 4:5 frame for phones held upright, preloaded, with
        the bar still turning dark over the dark bands (hero-film.js)."""
        home = self.client.get("/").content.decode()
        for chunk in ('<picture class="hero__photo">',
                      'srcset="/static/defex/cobot/still/server-cell-832.avif',
                      'width="1664" height="1556" alt="Two collaborative robot arms plugging cables into an AI server tray',
                      'rel="preload" as="image" fetchpriority="high" imagesrcset="/static/defex/cobot/still/server-cell-832.avif',
                      "js/hero-film.js"):
            self.assertIn(chunk, home, chunk)
        for gone in ('id="film"', 'id="frames"', "data-frame-count", "<video"):
            self.assertNotIn(gone, home.split('id="why"')[0], gone)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        # his server-tray photo keeps its own shape, never cropped to the card
        self.assertIn("left: var(--side); right: var(--side);", css)
        js = (Path(settings.BASE_DIR) / "static/js/hero-film.js").read_text()
        self.assertIn("if (!film) {", js)
        # it opens out of a small square (fous.com's reveal), never under
        # Reduce Motion, and never stays shut if the picture fails to load
        self.assertIn("document.documentElement.classList.add('hero-opening')", home)
        self.assertIn("prefers-reduced-motion: reduce)').matches) document.documentElement.classList.add('hero-opening')", home)
        self.assertIn("setTimeout(open, 2500)", home)
        self.assertIn("from { clip-path: inset(calc(50% - 64px) round 8px); opacity: 0; filter: blur(10px); }", css)
        self.assertIn(".hero-opening .hero--still .hero__screen.is-open { animation: hero-open 1.8s cubic-bezier(.22, 1, .36, 1) backwards; }", css)
        image = self.client.get("/static/defex/cobot/still/server-cell-1664.avif?v=1")
        self.assertEqual(image.status_code, 200)
        self.assertEqual(image["Content-Type"], "image/avif")
        self.assertIn("s-maxage", image["Cache-Control"])

    def test_share_card_is_current(self):
        """Every page's og:image is the same file, it is what a link pastes
        into Telegram or LinkedIn, and it stayed on the superseded 'ultra
        inspection' positioning for months because nothing looked at it."""
        card = Path(settings.BASE_DIR) / "static" / "img" / "og.jpg"
        self.assertTrue(card.exists())
        self.assertLessEqual(card.stat().st_size, 300 * 1024)
        for path in ("/", "/careers/"):
            body = self.client.get(path).content.decode()
            self.assertIn('property="og:image" content="https://defexrobotics.com/static/img/og.jpg?v=', body)
            self.assertIn('name="twitter:image" content="https://defexrobotics.com/static/img/og.jpg?v=', body)

    def test_every_class_on_the_marketing_pages_is_styled(self):
        """A CSS edit that drops a rule block renders the section unstyled but
        still returns 200, so nothing else here catches it. This does."""
        import re
        root = Path(settings.BASE_DIR)
        css = (root / "static/css/site.css").read_text() + (root / "static/css/meet.css").read_text()
        # rules inside a media query do not style the default (desktop) case
        top = re.sub(r"@media[^{]*\{(?:[^{}]|\{[^{}]*\})*\}", "", css, flags=re.S)
        used = set()
        for name in ("home.html", "why_us.html", "_inline.html", "_arm.html", "_robot.html", "_meet.html", "_topbar.html", "_scan.html", "blog/index.html",
                     "blog/_article.html", "blog/the-cost-of-the-next-attempt.html",
                     "blog/the-ai-inference-revolution-is-here.html", "_footer.html", "legal/_page.html",
                     "legal/privacy.html", "legal/terms.html", "legal/security.html", "legal/cookies.html"):
            markup = (root / "templates/landing" / name).read_text()
            for attr in re.findall(r'class="([^"]*)"', markup):
                used |= {c for c in attr.split() if re.fullmatch(r"[a-z][a-z0-9_-]*", c)}
        # set by JS, by Django message tags, or intentionally unstyled wrappers
        dynamic = {"has-scroll-film", "form__flash--error", "contact__intro"}
        for name in sorted(used - dynamic):
            # a whole selector, so .kicker__dash cannot satisfy a check for .kicker
            token = re.compile(rf"\.{re.escape(name)}(?![\w-])")
            self.assertRegex(css, token, f".{name} has no rule at all")
            self.assertRegex(top, token, f".{name} is only styled inside a media query")

    def test_the_three_offices_are_named_across_the_site(self):
        """His three offices: San Francisco, Hong Kong, Shanghai. In the
        footer of every page, in the public facts, and as three
        live clocks at the end of Why us."""
        footer = 'class="footer__line">San Francisco &middot; Hong Kong &middot; Shanghai</span>'
        for path in ("/", "/why-us/", "/careers/", "/blog/",
                     "/blog/the-cost-of-the-next-attempt/"):
            self.assertIn(footer, self.client.get(path).content.decode(), path)
        why = self.client.get("/why-us/").content.decode()
        for city, zone in (("San Francisco", "America/Los_Angeles"), ("Hong Kong", "Asia/Hong_Kong"), ("Shanghai", "Asia/Shanghai")):
            self.assertIn(f'<span class="city__n">{city}</span><span class="city__t" data-tz="{zone}">', why)
        self.assertIn("offices in Hong Kong and Shanghai", self.client.get("/llms.txt").content.decode())

    def test_stylesheet_braces_balance(self):
        """A stray closing brace after the last media query made browsers
        drop the rule under it (.is-off, which pauses the blog's figures off
        screen), and every page still returned 200. Each closing brace has to
        close one that is open, and none is left open at the end."""
        import re
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        depth = 0
        for line, text in enumerate(re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), css, flags=re.S).splitlines(), 1):
            for char in text:
                depth += {"{": 1, "}": -1}.get(char, 0)
                self.assertGreaterEqual(depth, 0, f"a closing brace with nothing open on line {line}")
        self.assertEqual(depth, 0, "a brace left open")

    def test_blog(self):
        """The article is the first thing on the site meant to be read rather
        than skimmed. The page has to carry the whole text, the instruments
        the text leans on, and the honesty line under the numbers."""
        import re
        index = self.client.get("/blog/")
        self.assertEqual(index.status_code, 200)
        # unlisted with the self-teaching story (his call, 2026-10-13): off the
        # index, but the old URL still answers so links to it do not 404
        self.assertNotContains(index, "The Cost of the Next Attempt")
        self.assertNotContains(index, 'href="/blog/the-cost-of-the-next-attempt/"')
        post = self.client.get("/blog/the-cost-of-the-next-attempt/")
        self.assertEqual(post.status_code, 200)
        body = post.content.decode()
        for chunk in ('class="standfirst"', "Trials per hour", 'id="bench"', '<h1 class="post__title engraved">The Cost of the Next Attempt</h1>',
                      # the three worked examples from the text, as presets
                      'data-preset="20,10,90,0"', 'data-preset="10,10,90,0"', 'data-preset="20,10,10,0"',
                      "not Defex measurements",
                      "Evidence to collect",
                      'property="og:type" content="article"', '"@type": "BlogPosting"',
                      'rel="canonical" href="https://defexrobotics.com/blog/the-cost-of-the-next-attempt/"',
                      "js/post.js", "js/reveal.js", "data-copy-link",
                      # the scan mark on the way back, the byline
                      'class="scan"',
                      "By <a class=\"link\" href=\"https://husanmavlonov.com/\">Husan Mavlonov</a>",
                      '"@type": "Person", "@id": "https://husanmavlonov.com/#person"', 'class="author__bio"'):
            self.assertContains(post, chunk)
        # the feed: same registry as the index, so the unlisted post is not in it
        feed = self.client.get("/blog/feed.xml")
        self.assertEqual(feed.status_code, 200)
        self.assertIn("xml", feed["Content-Type"])
        self.assertNotIn("the-cost-of-the-next-attempt", feed.content.decode())
        self.assertContains(post, 'type="application/rss+xml"')
        # no chart before the first sentence, and no embossed headings in the article
        self.assertNotContains(post, 'id="loop"')
        self.assertContains(post, '<h2 class="engraved" id="ready-again"')
        self.assertNotContains(post, "min read")
        self.assertNotContains(post, "Tell us where we are wrong")
        self.assertContains(post, "August 30, 2026")
        self.assertContains(post, '"datePublished": "2026-08-30"')
        self.assertContains(post, '"dateModified": "2026-09-20"')
        self.assertNotIn("the-cost-of-the-next-attempt", self.client.get("/sitemap.xml").content.decode())
        self.assertNotContains(index, 'rel="modulepreload"')
        self.assertNotContains(index, 'rel="preload" as="fetch" href="https://prod.spline.design/')
        # analytics only when switched on, so the tag never 404s on every page
        self.assertNotIn("_vercel/insights", self.client.get("/").content.decode())
        with override_settings(WEB_ANALYTICS=True):
            self.assertIn("_vercel/insights/script.js", self.client.get("/").content.decode())
        # the index hero: the Spline robot on its vendored runtime, the title,
        # the mark on the eyebrow
        for chunk in ('class="spline" data-spline="https://prod.spline.design/', 'data-reveal>Blog.', "js/spline.js",
                      'data-runtime="/static/vendor/spline-2.0.46/runtime.standalone.webgl.js',
                      'class="eyebrow eyebrow--scan" data-reveal data-scan'):
            self.assertContains(index, chunk)
        for asset in ("/static/vendor/spline-2.0.46/runtime.standalone.webgl.js", "/static/vendor/spline-2.0.46/process.js"):
            self.assertEqual(self.client.get(asset).status_code, 200, asset)
        self.assertEqual(self.client.get("/static/js/spline.js").status_code, 200)
        # every label in the section strip points at a heading that exists
        hrefs = re.findall(r'class="sections__link" href="#([^"]+)"', body)
        self.assertGreaterEqual(len(hrefs), 5)
        for anchor in hrefs:
            self.assertIn(f'id="{anchor}"', body)
        # an unpublished slug is a 404, not a template error
        self.assertEqual(self.client.get("/blog/not-a-post/").status_code, 404)
        # the blog and the product swapped places: the blog is the pill in the
        # nav on every page, plus a footer link; the product is under the hero film
        for path in ("/", "/careers/", "/blog/"):
            page = self.client.get(path).content.decode()
            header = page.split("<header", 1)[1].split("</header>", 1)[0]
            self.assertIn('href="/blog/" class="glass-button-wrap glass-button-wrap--nav"', header, path)
            if path == "/blog/":
                self.assertNotIn('href="/company/"', page)
            else:
                self.assertIn('class="footer__blog link" href="/blog/"', page, path)
        home = self.client.get("/").content.decode()
        # the hero carries one button, the product; the blog's way in is the
        # pill in the nav, which replaced the square "Get in touch"
        self.assertNotIn('class="glass-button-wrap" href="/blog/"', home)
        self.assertNotIn('class="beam', home)
        home_header = home.split("<header", 1)[1].split("</header>", 1)[0]
        self.assertIn("glass-button-wrap--nav", home_header)
        self.assertIn(">Blog<svg", home_header)
        self.assertNotIn("Test our product", home_header)
        self.assertNotIn("Get in touch", home_header)
        sitemap = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("<loc>https://defexrobotics.com/blog/</loc>", sitemap)
        self.assertNotIn("the-cost-of-the-next-attempt", sitemap)
        self.assertEqual(self.client.get("/static/js/post.js").status_code, 200)

    def test_inference_article(self):
        from landing.views import POSTS

        article = next(post for post in POSTS if post["slug"] == "the-ai-inference-revolution-is-here")
        self.assertEqual(article["author"]["name"], "Matthew S. Smith")
        self.assertEqual(article["author"]["site"], "mattontech.me")
        self.assertNotIn("source", article)
        self.assertNotIn("canonical_url", article)

        index = self.client.get("/blog/")
        self.assertContains(index, "The AI Inference Revolution Is Here")
        self.assertContains(index, 'href="/blog/the-ai-inference-revolution-is-here/"')

        post = self.client.get("/blog/the-ai-inference-revolution-is-here/")
        self.assertEqual(post.status_code, 200)
        body = post.content.decode()
        for chunk in (
            '<h1 class="post__title engraved">The AI Inference Revolution Is Here</h1>',
            "Matthew S. Smith",
            'rel="canonical" href="https://defexrobotics.com/blog/the-ai-inference-revolution-is-here/"',
            "How does AI inference differ from AI training?", "Memory’s role in inferencing",
            "Combining chips for faster inference", "Learning to do more with less (bits)",
            "Inference is everyone’s game", "article-image__panel",
        ):
            self.assertContains(post, chunk)
        self.assertNotIn("Originally published by", body)
        self.assertNotIn("IEEE Spectrum", body)
        self.assertNotIn('"isBasedOn"', body)
        self.assertGreaterEqual(body.count('class="figure figure--wide article-image"'), 8)
        self.assertNotIn("**ince", body)
        self.assertNotIn(">audio player<", body)

        sitemap = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/blog/the-ai-inference-revolution-is-here/", sitemap)
        feed = self.client.get("/blog/feed.xml").content.decode()
        self.assertIn("The AI Inference Revolution Is Here", feed)
        self.assertIn("Matthew S. Smith", feed)

    def test_no_template_syntax_reaches_the_browser(self):
        """A multi-line {# #} comment is not a comment in Django: the whole
        thing rendered as text inside the nav on every page, live, and
        nothing here noticed. Now something does."""
        for path in ("/", "/careers/", "/blog/",
                     "/blog/the-cost-of-the-next-attempt/",
                     "/blog/the-ai-inference-revolution-is-here/"):
            body = self.client.get(path).content.decode()
            for leak in ("{#", "#}", "{%", "{{", "%}", "}}"):
                self.assertNotIn(leak, body, f"{leak!r} leaked into {path}")
            # the nav is one line of short labels, never a paragraph
            header = body.split("<header", 1)[1].split("</header>", 1)[0]
            import re
            words = re.sub(r"<[^>]+>", " ", header).split()
            self.assertLessEqual(len(words), 12, f"nav on {path} carries {len(words)} words: {' '.join(words)[:120]}")

    def test_no_page_says_the_robot_teaches_itself(self):
        """His call, 2026-10-13: a saved correction only fixes a constant bias,
        so nothing says the robot learns from its tests. It measures every
        unit, feels its way in and checks every connection."""
        for path in ("/", "/why-us/", "/company.json", "/llms.txt"):
            body = self.client.get(path).content.decode().lower()
            for claim in ("teaches it", "teaches the next try", "learns from each test",
                          "learn from each test", "learning from each test", "self-teaching",
                          "every miss makes it"):
                self.assertNotIn(claim, body, f"{claim!r} is back on {path}")
        self.assertIn("then test that each one is actually connected", self.client.get("/company.json").json()["description"])

    def test_emails_carry_the_current_positioning(self):
        """The auto-reply asked visitors for "photos of typical defects, the
        inspection role you want to replace" long after the company had moved
        to self-teaching robots. It signs off with the positioning instead."""
        from landing.notify import autoresponder_email
        subject, html = autoresponder_email("Ada Lovelace", "Analytical Engines")
        self.assertIn("Robots that plug in and test connectors", html)
        for stale in ("inspection", "defect", "vision"):
            self.assertNotIn(stale, html.lower())

    def test_crawl_surface(self):
        robots = self.client.get("/robots.txt")
        self.assertEqual(robots.status_code, 200)
        self.assertIn("text/plain", robots["Content-Type"])
        self.assertIn("Sitemap: https://defexrobotics.com/sitemap.xml", robots.content.decode())

        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("xml", sitemap["Content-Type"])
        body = sitemap.content.decode()
        for path in ("/", "/careers/"):
            self.assertIn(f"<loc>https://defexrobotics.com{path}</loc>", body)

        # the demo page was unreachable from the site for weeks; keep it linked
        home = self.client.get("/").content.decode()

        # the founder link must stay bidirectional with husanmavlonov.com
        self.assertIn("https://husanmavlonov.com/#person", home)
        self.assertIn("https://defexrobotics.com/#org", home)


# Copy his calls retired (story change 2026-10-13 and the overnight review,
# 2026-10-15). One list, checked on every public page below. A pattern that
# starts with ">" is markup (a label's whole text) and is matched against the
# page source; every other one against what a visitor or a crawler reads: the
# visible text, the meta/alt/aria text and the structured data.
BANNED_COPY = (
    r"assembl", r"self-teach", r"skill carries over", r"\baside\b",
    r">Connected<", r">Locked<", r"is it locked", r"try new things",
    # the "we will tell you straight" tic; "Straight in." on the prototype is a move, not the tic
    r"\bstraight\b(?! in\b)",
    r"as_of", r"the calendar", r"unit 0\d\d", r"inspection prototype",
    r"teach it what changed", r"one robot, taught",
)
# his call: the Robot Learning Engineer posting keeps its own words
BANNED_COPY_ALLOWED_PAGES = ("/careers/robot-learning-engineer/",)


def readable(body, content_type):
    """What a reader or a crawler takes from a response: for HTML the text,
    the meta/alt/aria/title/placeholder values and the JSON-LD; anything else whole."""
    import html as htmllib
    if "html" not in content_type:
        return body, body
    source = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    source = re.sub(r"<style\b.*?</style>", " ", source, flags=re.S)
    source = re.sub(r'<script\b(?![^>]*application/ld\+json)[^>]*>.*?</script>', " ", source, flags=re.S)
    attrs = re.findall(r'\b(?:content|alt|title|aria-label|placeholder)="([^"]*)"', source)
    text = re.sub(r"<[^>]+>", " ", source)
    return htmllib.unescape(text + " " + " ".join(attrs)), source


@override_settings(SECURE_SSL_REDIRECT=False)
class StoryCopyTests(SimpleTestCase):
    """The overnight review's content fixes (2026-10-15), one behaviour each."""

    def public_paths(self):
        from landing.jobs import JOBS, job_path
        from landing.views import POSTS
        paths = ["/", "/why-us/", "/prototype/", "/careers/", "/blog/", "/blog/feed.xml",
                 "/company.json", "/llms.txt", "/sitemap.xml",
                 "/privacy/", "/terms/", "/security/", "/cookies/"]
        paths += [job_path(job) for job in JOBS]
        paths += ["/blog/" + post["slug"] + "/" for post in POSTS]
        return paths

    def test_no_retired_copy_on_any_public_page(self):
        for path in self.public_paths():
            if path in BANNED_COPY_ALLOWED_PAGES:
                continue
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            text, source = readable(response.content.decode(), response.get("Content-Type", ""))
            for pattern in BANNED_COPY:
                haystack = source if pattern.startswith(">") else text
                found = re.search(pattern, haystack, re.I)
                self.assertIsNone(found, f"{pattern!r} on {path}: …{haystack[max(0, found.start() - 60):found.end() + 60] if found else ''}…")

    def test_the_line_drawing_is_the_current_line(self):
        """Pallet in, the robot plugs, the tester checks, a good unit into the
        tote; a reject held, then posted into the locked bin. No oval loop, no
        Aside tray, no upper-case station names."""
        body = self.client.get("/why-us/").content.decode()
        section = body.split('id="resets"', 1)[1].split("</section>", 1)[0]
        self.assertIn('id="resets-title" data-reveal>Next unit <span class="wy-hl">in</span>.</h2>', section)
        self.assertIn("Good ones to the tote. Rejects locked away.", section)
        labels = re.findall(r"<li style=[^>]*>([^<]+)</li>", section)
        self.assertEqual(labels, ["In", "Plug", "Test", "Tote", "Rejects"])
        for piece in ('id="loop-lid"', 'class="loop__lock"', 'class="loop__seal"', 'id="loop-tote"', 'id="loop-slots"', 'id="loop-tester"'):
            self.assertIn(piece, section)
        self.assertNotIn("A80 80", section)
        self.assertNotIn("loop__bin--aside", section)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".loop__lid.is-fail { fill: var(--fail); }", css)
        self.assertNotRegex(css, r"\.loop__lid \{[^}]*--fail")
        self.assertNotIn("ASIDE", (Path(settings.BASE_DIR) / "static/js/why.js").read_text())

    def test_a_new_part_keeps_the_pallet_and_the_three_checks(self):
        """The reused-skill drawings are gone from /why-us/ and the home card:
        a new fixture and part swap in on the same pallet and Seated, Held and
        Wires run again."""
        why = self.client.get("/why-us/").content.decode()
        newpart = why.split('id="newpart"', 1)[1].split("</section>", 1)[0]
        for gone in ("morph__skill", "morph__label", "morph__handles"):
            self.assertNotIn(gone, newpart)
        self.assertIn('class="morph__pallet"', newpart)
        self.assertIn('class="morph__fixture"', newpart)
        self.assertEqual(re.findall(r'<li class="morph__check" data-check="\d">([^<]+)</li>', newpart), ["Seated", "Held", "Wires"])
        home = self.client.get("/").content.decode()
        card = home.split('<li class="feature" style="--i: 3">', 1)[1].split("</li>", 1)[0]
        # his call 2026-10-17: the card keeps the original square-to-hexagon
        # drawing, its settings bars filling and the dots hopping across
        self.assertEqual(card.count("art__fillbar"), 4)
        self.assertEqual(card.count("art__hop"), 3)
        for page in (why, home):
            self.assertIn("No weeks of an engineer programming it. A new fixture and the same tests.", page)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertNotIn(".morph__skill", css)
        for kept in ("@keyframes art-hop", "@keyframes art-fill"):
            self.assertIn(kept, css)

    def test_the_checks_are_seated_held_wires(self):
        why = self.client.get("/why-us/").content.decode()
        gauge = why.split('id="gauge"', 1)[1].split("</figure>", 1)[0]
        self.assertEqual(re.findall(r'<li class="gauge__check" data-check="\d">([^<]+)</li>', gauge), ["Seated", "Held", "Wires"])
        line = "A connector can look seated without being latched. Nobody notices until final test."
        self.assertIn(line, why.split('id="tests"', 1)[1].split("</section>", 1)[0])
        self.assertIn("connector can look seated without being latched. Nobody notices until final test.", self.client.get("/").content.decode())
        self.assertIn("on.push('is-c3')", (Path(settings.BASE_DIR) / "static/js/why.js").read_text())
        self.assertIn('.gauge.is-c3 [data-check="3"]::before', (Path(settings.BASE_DIR) / "static/css/site.css").read_text())

    def test_the_questions_are_plain_and_the_options_lose_the_straight_tic(self):
        from landing.discovery import PRICING
        why = self.client.get("/why-us/").content.decode()
        self.assertIn('id="faq-title" data-reveal>Questions.</h2>', why)
        self.assertNotIn("Will it try new things", why)
        self.assertEqual(why.split('id="faq"', 1)[1].split("</section>", 1)[0].count('<details class="faq__i">'), 4)
        lines = " ".join(step["line"] for step in PRICING["steps"]) + PRICING["robot"]["what"]
        self.assertNotRegex(lines.lower(), r"straight|taught")
        self.assertIn("You only pay for a yes.", lines)

    def test_the_measure_card_names_both_cameras(self):
        home = self.client.get("/").content.decode()
        card = home.split('<li class="feature" style="--i: 2">', 1)[1].split("</li>", 1)[0]
        self.assertIn("Two cameras check the board and the grip before every press.", card)

    def test_the_footer_links_x_and_linkedin(self):
        """His call, 2026-11-27: the company's X and LinkedIn pages, as two
        round marks under the name in every page's footer."""
        for path in ("/", "/why-us/", "/careers/", "/blog/", "/privacy/"):
            footer = self.client.get(path).content.decode().split("<footer", 1)[1]
            self.assertIn('href="https://x.com/defexrobotics" target="_blank" rel="me noopener" aria-label="Defex on X, @defexrobotics"', footer, path)
            self.assertIn('href="https://www.linkedin.com/company/defexrobotics" target="_blank" rel="me noopener" aria-label="Defex Robotics on LinkedIn"', footer, path)
            self.assertEqual(footer.count('class="follow__a"'), 2, path)
            # the 21st.dev social tooltip he sent: a fill and a name under each mark
            self.assertEqual(footer.count('class="follow__fill"'), 2, path)
            self.assertIn('<span class="follow__tip" aria-hidden="true">LinkedIn</span>', footer, path)
            self.assertNotIn("Follow the build", footer, path)
            self.assertNotIn("X (@defexrobotics)", footer, path)

    def test_the_footer_contact_link_says_get_in_touch(self):
        for path in ("/", "/why-us/", "/careers/", "/blog/", "/privacy/"):
            footer = self.client.get(path).content.decode().split("<footer", 1)[1]
            self.assertRegex(footer, r'href="/?#contact">Get in touch</a>', path)
            self.assertNotIn("Test our product", footer, path)

    def test_proof_is_one_plain_line_and_labels_read_in_normal_case(self):
        why = self.client.get("/why-us/").content.decode()
        proof = why.split('id="proof"', 1)[1].split("</section>", 1)[0]
        self.assertIn('<span class="proof__t">factories paid to be first in line.</span>', proof)
        self.assertIn('<p class="proof__v" data-reveal>Building the robot, starting with connectors.</p>', proof)
        for gone in ("proof__now", "proof__i", "proof__k", "Built", "Next"):
            self.assertNotIn(gone, proof)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertNotIn(".proof__k", css)
        label_rule = re.search(r"\.wy :is\(\.tries__label, \.loop__labels li[^{]*\{([^}]*)\}", css)
        self.assertIsNotNone(label_rule)
        self.assertIn("text-transform: none", label_rule.group(1))
        # with the case left alone, the drawing labels are written in normal case
        for label in ("Nominal", "Board", "Grip", "Seated"):
            self.assertIn(f">{label}</text>", why)

    def test_crawl_files_tell_the_current_story(self):
        company = self.client.get("/company.json").json()
        self.assertEqual(company["product"]["approach"], "It measures every unit, feels its way in and checks every connection.")
        self.assertEqual(company["product"]["stage"], "Building the robot, starting with connectors.")
        self.assertEqual(company["paid_waitlist"]["definition"], "Factories that paid to be first in line.")
        self.assertEqual(company["paid_waitlist"]["factories"], 27)
        self.assertNotIn("technical_note", company["links"])

        def keys(node):
            if isinstance(node, dict):
                for k, v in node.items():
                    yield k
                    yield from keys(v)
            elif isinstance(node, list):
                for v in node:
                    yield from keys(v)
        self.assertNotIn("as_of", set(keys(company)))
        self.assertNotIn("connector cell", self.client.get("/company.json").content.decode().lower())
        llms = self.client.get("/llms.txt").content.decode()
        self.assertIn("- [Home](https://defexrobotics.com/): what the robot does\n", llms)
        self.assertIn("- [Prototype](https://defexrobotics.com/prototype/): the robot on an endless line, in simulation\n", llms)

    def test_the_self_teaching_post_is_unlisted_but_still_answers(self):
        from landing.views import POSTS, UNLISTED_POSTS
        slug = "the-cost-of-the-next-attempt"
        self.assertNotIn(slug, [post["slug"] for post in POSTS])
        self.assertIn(slug, [post["slug"] for post in UNLISTED_POSTS])
        for path in ("/blog/", "/blog/feed.xml", "/sitemap.xml", "/llms.txt", "/company.json"):
            self.assertNotIn(slug, self.client.get(path).content.decode(), path)
        post = self.client.get(f"/blog/{slug}/")
        self.assertEqual(post.status_code, 200)
        self.assertContains(post, '<meta name="robots" content="noindex">')
        self.assertContains(post, "Co-founder and CEO of Defex, building robots that plug in connectors and check every connection.")
        self.assertNotContains(self.client.get("/blog/the-ai-inference-revolution-is-here/"), 'name="robots" content="noindex"')
        for entry in POSTS + UNLISTED_POSTS:
            self.assertNotRegex(entry["keywords"].lower(), r"assembl|self-teach")
            self.assertNotIn("test their own work", entry["author"]["bio"])
        self.assertNotIn("connector assembly", (Path(settings.BASE_DIR) / "templates/landing/blog/index.html").read_text())

    def test_legal_pages_drop_the_calendar_and_keep_you_updated(self):
        self.assertNotContains(self.client.get("/terms/"), "calendar")
        security = self.client.get("/security/")
        self.assertContains(security, "keep you updated while we fix it")
        self.assertNotContains(security, "keep you told")

    def test_the_dead_practice_field_is_gone(self):
        import landing.discovery as discovery
        self.assertFalse(hasattr(discovery, "PRACTICE"))
        self.assertFalse(hasattr(discovery, "COMPANY_UPDATED"))
        context = self.client.get("/why-us/").context
        for gone in ("practice_marks", "trials", "updated"):
            self.assertNotIn(gone, context)

    def test_parts_world_keeps_out_of_the_copy(self):
        """A part whose drift reaches the words fades out as the words come in
        (why.js measures the words, the stylesheet fades on --gp-reveal). The
        behaviour itself is in scripts/test_frontend.cjs."""
        root = Path(settings.BASE_DIR)
        js = (root / "static/js/why.js").read_text()
        self.assertIn(".portal__content .beat > span", js)
        self.assertIn("part--clear", js)
        self.assertIn(".part--clear { opacity: calc(1 - var(--gp-reveal, 0)); }", (root / "static/css/site.css").read_text())




class SecurityTests(SimpleTestCase):
    """Guards the hardening itself. Each of these was a finding once."""

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_django_honours_the_ssl_redirect(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 301)
        self.assertTrue(response["Location"].startswith("https://"))

    def test_production_actually_turns_the_hardening_on(self):
        """The test above only proves Django obeys the flag. This proves the
        flag is set, which is the part that can regress. Evaluated the way a
        production process would: DEBUG off, key present."""
        import os, runpy
        env = dict(os.environ, DEBUG="False", SECRET_KEY="x" * 60)
        old, os.environ = os.environ, env
        try:
            ns = runpy.run_path(str(Path(settings.BASE_DIR) / "config" / "settings.py"))
        finally:
            os.environ = old
        self.assertFalse(ns["DEBUG"])
        for flag in ("SECURE_SSL_REDIRECT", "SESSION_COOKIE_SECURE",
                     "CSRF_COOKIE_SECURE", "SESSION_COOKIE_HTTPONLY",
                     "SECURE_HSTS_INCLUDE_SUBDOMAINS"):
            self.assertTrue(ns.get(flag), f"{flag} is not on in production")
        self.assertGreaterEqual(ns.get("SECURE_HSTS_SECONDS", 0), 86400)
        self.assertNotIn(".onrender.com", ns["ALLOWED_HOSTS"])
        self.assertIn("defexrobotics.com", ns["ALLOWED_HOSTS"])
        self.assertIn("https://defexrobotics.com", ns["CSRF_TRUSTED_ORIGINS"])

    def test_secret_key_has_no_committed_fallback(self):
        """The old default was a literal in a public repo. Serving without a
        key must raise rather than quietly sign with something readable."""
        source = (Path(settings.BASE_DIR) / "config" / "settings.py").read_text()
        self.assertNotIn("django-insecure-change-this-in-production", source)
        self.assertIn("ImproperlyConfigured", source)

    def test_autoresponder_is_off_unless_explicitly_enabled(self):
        """It mails an address the visitor supplies, from a Defex domain. It
        stays off until a captcha is on the form."""
        source = (Path(settings.BASE_DIR) / "config" / "settings.py").read_text()
        self.assertIn('os.getenv("AUTORESPONDER", "0") == "1"', source)

    def test_mail_endpoints_are_rate_limited(self):
        from landing.throttle import rate_limited
        ident = "203.0.113.7"
        allowed = sum(0 if rate_limited("t", ident, 3, 60) else 1 for _ in range(5))
        self.assertEqual(allowed, 3, "the 4th and 5th call should be limited")


@override_settings(SECURE_SSL_REDIRECT=False)
class OfficialPagesTests(SimpleTestCase):
    """The pages a buyer, a journalist or a lawyer looks for, and the footer
    that links them from every page."""

    PAGES = ("/privacy/", "/terms/", "/security/")

    def test_the_pages_render_with_the_legal_name(self):
        for path in self.PAGES:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn("Defex Robotics, Inc.", response.content.decode(), path)

    def test_every_page_has_the_full_footer(self):
        for path in ("/", "/why-us/", "/careers/", "/blog/", "/blog/the-cost-of-the-next-attempt/") + self.PAGES:
            page = self.client.get(path).content.decode()
            footer = page.split('<footer class="footer footer--full', 1)[1].split("</footer>", 1)[0]
            for href in ("/privacy/", "/terms/", "/security/", "/careers/",
                         "mailto:sales@defexrobotics.com", "mailto:support@defexrobotics.com"):
                self.assertIn(f'href="{href}"', footer, (path, href))
            self.assertIn("&copy; 2026 Defex Robotics, Inc.", footer.replace(str(date.today().year), "2026"), path)

    def test_press_and_the_contact_page_are_gone(self):
        self.assertEqual(self.client.get("/press/")["Location"], "/")
        self.assertEqual(self.client.get("/contact/")["Location"], "/#contact")
        page = self.client.get("/").content.decode()
        self.assertNotIn("All contacts", page)
        self.assertNotIn(">Press<", page)

    def test_security_txt(self):
        response = self.client.get("/.well-known/security.txt")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn("Contact: mailto:security@defexrobotics.com", body)
        self.assertRegex(body, r"Expires: \d{4}-\d\d-\d\dT")

    def test_structured_data_names_the_company_and_its_desks(self):
        page = self.client.get("/").content.decode()
        self.assertIn('"legalName": "Defex Robotics, Inc."', page)
        self.assertIn('"contactType": "customer support"', page)
        for path in self.PAGES:
            self.assertIn("https://defexrobotics.com" + path, self.client.get("/sitemap.xml").content.decode())

    def test_legal_pages_name_the_delaware_corporation_and_its_office(self):
        for path in ("/privacy/", "/terms/"):
            page = self.client.get(path).content.decode()
            self.assertIn("Defex Robotics, Inc.", page, path)
            self.assertIn("a Delaware corporation", page, path)
            self.assertIn("128 York Street, 2nd floor, San Francisco, CA 94110", page, path)
        home = self.client.get("/").content.decode()
        self.assertIn('"postalCode": "94110"', home)
        self.assertIn('"entity": "Delaware C corporation"', self.client.get("/company.json").content.decode())

    def test_legal_pages_list_their_sections_down_the_side(self):
        """Skiper's terms layout (his call, 2026-10-12): every legal page gets
        the sticky list of its sections, built by legal.js from the h2s."""
        for path in ("/privacy/", "/terms/", "/security/", "/cookies/"):
            page = self.client.get(path).content.decode()
            self.assertIn('<nav class="legal__toc" aria-label="On this page" hidden>', page, path)
            self.assertIn('<article class="prose prose--legal">', page, path)
            self.assertIn("js/legal.js?v=", page, path)
            self.assertGreaterEqual(page.count("<h2"), 3, path)
        css = (Path(settings.BASE_DIR) / "static/css/site.css").read_text()
        self.assertIn(".legal__toc { position: sticky;", css)
        self.assertEqual(self.client.get("/static/js/legal.js").status_code, 200)

    def test_no_personal_inbox_on_the_public_pages(self):
        for path in ("/", "/why-us/", "/careers/") + self.PAGES:
            self.assertNotIn("mailto:husan@", self.client.get(path).content.decode(), path)


@override_settings(SECURE_SSL_REDIRECT=False)
class PingTests(SimpleTestCase):
    # a reply to a Telegram request must reach the person who asked, not the sending address
    def test_telegram_request_replies_go_to_the_requester(self):
        from unittest import mock
        with mock.patch("landing.notify._post", return_value=(True, "ok")) as post, \
             mock.patch("landing.views.rate_limited", return_value=False):
            r = self.client.post("/ping/", data='{"name": "Radu", "email": "radu@example.com"}',
                                 content_type="application/json",
                                 HTTP_ORIGIN="https://husanmavlonov.com")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(post.call_args.args[0]["reply_to"], "radu@example.com")
