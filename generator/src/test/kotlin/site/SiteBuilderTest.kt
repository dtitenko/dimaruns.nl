package dimaruns.generator.site

import dimaruns.generator.TestContent
import dimaruns.generator.content.ContentException
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.assertions.withClue
import io.kotest.core.spec.style.FunSpec
import io.kotest.matchers.collections.shouldBeEmpty
import io.kotest.matchers.paths.shouldExist
import io.kotest.matchers.paths.shouldNotExist
import io.kotest.matchers.shouldBe
import io.kotest.matchers.string.shouldContain
import io.kotest.matchers.string.shouldNotContain
import org.apache.pdfbox.Loader
import org.apache.pdfbox.text.PDFTextStripper
import org.w3c.dom.Document
import org.w3c.dom.Element
import java.nio.file.Files
import java.nio.file.Path
import javax.xml.parsers.DocumentBuilderFactory
import kotlin.io.path.createDirectories
import kotlin.io.path.div
import kotlin.io.path.extension
import kotlin.io.path.isRegularFile
import kotlin.io.path.readBytes
import kotlin.io.path.readText
import kotlin.io.path.walk
import kotlin.io.path.writeText

class SiteBuilderTest :
    FunSpec({
        fun content() =
            TestContent()
                .site()
                .post("first.md", "title: First Post\ndate: 2026-01-01\ntags: [kotlin, edge]")
                .post("second.md", "title: Second <Post> & more\ndate: 2026-02-01\ntags: [kotlin]")
                .post("draft.md", "title: Secret Draft\ndate: 2026-03-01\ntags: [kotlin, hidden]\ndraft: true")

        // Mirrors the assets that the templates link to.
        fun staticFiles(): Path {
            val static = Files.createTempDirectory("static")
            (static / "assets").createDirectories()
            (static / "assets" / "style.css").writeText("body{}")
            (static / "favicon.svg").writeText("<svg/>")
            (static / "apple-touch-icon.png").writeText("")
            (static / "assets" / "views.js").writeText("")
            (static / "assets" / "post.js").writeText("")
            (static / "assets" / "icons.svg").writeText("<svg/>")
            (static / "assets" / "theme.js").writeText("")
            (static / "assets" / "avatar.jpg").writeText("")
            (static / "assets" / "fonts").createDirectories()
            (static / "assets" / "fonts" / "barlow-condensed-700-normal.woff2").writeText("")
            (static / "assets" / "fonts" / "source-serif-4-400-normal.woff2").writeText("")
            return static
        }

        fun build(
            content: TestContent,
            out: Path = Files.createTempDirectory("site") / "out",
            static: Path? = staticFiles(),
            drafts: Boolean = false,
            baseUrl: String? = null,
        ): Path {
            SiteBuilder().build(BuildOptions(content.root, static, out, drafts, baseUrl))
            return out
        }

        test("renders all pages, feeds and static files") {
            val out = build(content())

            listOf(
                "index.html",
                "posts/first-post/index.html",
                "posts/second-post-more/index.html",
                "tags/index.html",
                "about/index.html",
                "resume/index.html",
                "tags/kotlin/index.html",
                "tags/edge/index.html",
                "404.html",
                "feed.xml",
                "sitemap.xml",
                "robots.txt",
                "assets/style.css",
            ).forEach { (out / it).shouldExist() }
        }

        test("every internal link points to a generated file") {
            val out = build(content())
            val brokenLinks =
                out
                    .walk()
                    .filter { it.extension == "html" }
                    .flatMap { page -> internalLinks(page.readText()).map { page to it } }
                    .filterNot { (_, link) -> resolve(out, link).isRegularFile() }
                    .map { (page, link) -> "${out.relativize(page)} -> $link" }
                    .toList()

            brokenLinks.shouldBeEmpty()
        }

        test("the real icon sprite parses and defines every icon the pages use") {
            // Path passed in by generator/build.gradle.kts, which also declares it as a test input.
            val sprite = parseXml(Path.of(System.getProperty("iconSprite")))
            val symbols = sprite.getElementsByTagName("symbol")
            val defined = (0 until symbols.length).map { (symbols.item(it) as Element).getAttribute("id") }.toSet()
            val used =
                build(content())
                    .walk()
                    .filter { it.extension == "html" }
                    .flatMap { page -> ICON.findAll(page.readText()).map { it.groupValues[1] } }
                    .toSet()

            (used - defined).shouldBeEmpty()
        }

        test("escapes titles in HTML and produces well-formed feeds") {
            val out = build(content())

            (out / "index.html").readText() shouldContain "Second &lt;Post&gt; &amp; more"
            val feed = parseXml(out / "feed.xml")
            feed.getElementsByTagName("entry").length shouldBe 2
            feed.getElementsByTagName("title").item(1).textContent shouldBe "Second <Post> & more"
            parseXml(out / "sitemap.xml").getElementsByTagName("url").length shouldBe 8
        }

        test("the resume PDF is generated from resume.md") {
            val pdf = build(content()) / "assets/dmytro-titenko-cv.pdf"
            val text = Loader.loadPDF(pdf.readBytes()).use { PDFTextStripper().getText(it) }

            text shouldContain "Tester"
            text shouldContain "Test resume."
            text shouldContain "example.test/resume/"
        }

        test("base URL override is used for absolute URLs only") {
            val out = build(content(), baseUrl = "https://preview.example.dev")
            val html = (out / "posts/first-post/index.html").readText()

            html shouldContain "<link href=\"https://preview.example.dev/posts/first-post/\" rel=\"canonical\">"
            html shouldNotContain "example.test"
            (out / "robots.txt").readText() shouldContain "https://preview.example.dev/sitemap.xml"
        }

        test("posts carry share metadata, Article JSON-LD and neighbour links") {
            val html = build(content()).resolve("posts/first-post/index.html").readText()

            html shouldContain "<meta property=\"og:image\" content=\"https://example.test/assets/og-default.jpg\">"
            html shouldContain "<meta name=\"twitter:card\" content=\"summary_large_image\">"
            html shouldContain "<meta name=\"theme-color\" content=\"#161517\" media=\"(prefers-color-scheme: dark)\">"
            html shouldContain "\"@type\":\"Article\",\"headline\":\"First Post\""
            html shouldContain "Next post"
            html shouldNotContain "Previous post"
            html shouldContain "<a href=\"/\" aria-current=\"page\">Writing</a>"
        }

        test("a post image is the share image and the cover on the post and its card") {
            val content =
                TestContent().site().post(
                    "x.md",
                    "title: Pic\ndate: 2026-01-01\nimage: /assets/pic.png\nimageAlt: A chart",
                )
            val out = build(content)
            val img = "<img alt=\"A chart\" src=\"/assets/pic.png\" class=\"cover\""

            (out / "posts/pic/index.html").readText() shouldContain img
            (out / "posts/pic/index.html").readText() shouldContain "content=\"https://example.test/assets/pic.png\""
            (out / "index.html").readText() shouldContain img
        }

        test("JSON-LD escapes text so it cannot close the script element") {
            val content = TestContent().site().post("x.md", "title: 'Ends </script> here'\ndate: 2026-01-01")
            val html = build(content).resolve("posts/ends-script-here/index.html").readText()

            html shouldContain """"headline":"Ends \u003c/script> here""""
        }

        test("a draft is reachable by its URL, marked and not indexed, but listed nowhere") {
            val out = build(content())
            val draft = out / "posts/secret-draft/index.html"
            val html = draft.readText()

            html shouldContain "<strong>Draft</strong>"
            html shouldContain NO_INDEX
            html shouldContain "<a href=\"/tags/kotlin/\" class=\"tag\">kotlin</a>"
            html shouldContain "<span class=\"tag\">hidden</span>"
            (out / "tags/hidden").shouldNotExist()
            (out / "posts/second-post-more/index.html").readText() shouldNotContain NO_INDEX
            out
                .walk()
                .filter { it != draft && it.extension in setOf("html", "xml") }
                .filter { "secret-draft" in it.readText() }
                .toList()
                .shouldBeEmpty()
        }

        test("drafts are listed like published posts when requested") {
            val out = build(content(), drafts = true)

            (out / "index.html").readText() shouldContain "/posts/secret-draft/"
            (out / "tags/hidden/index.html").shouldExist()
            (out / "posts/secret-draft/index.html").readText() shouldContain NO_INDEX
        }

        test("asset URLs carry a content hash that changes with the file") {
            val static = staticFiles()

            fun styleHref(out: Path) =
                Regex("""href="(/assets/style\.css\?v=[0-9a-f]{10})"""")
                    .find((out / "index.html").readText())
                    ?.groupValues
                    ?.get(1)

            val before = styleHref(build(content(), static = static))
            (static / "assets" / "style.css").writeText("body{color:red}")
            val after = styleHref(build(content(), static = static))

            withClue("before=$before after=$after") {
                (before != null && after != null && before != after) shouldBe true
            }
        }

        test("stale files from a previous build are removed") {
            val out = Files.createTempDirectory("site") / "out"
            out.createDirectories()
            (out / "stale.html").writeText("old")

            build(content(), out = out)

            (out / "stale.html").shouldNotExist()
        }

        test("refuses to wipe an output directory that contains the content") {
            val content = content()
            shouldThrow<IllegalArgumentException> { build(content, out = content.root.parent) }
        }

        test("invalid site.yaml is reported as a content problem") {
            val content = TestContent().site(baseUrl = "not-a-url")
            val problem = shouldThrow<ContentException> { build(content) }.problems.single()

            withClue(problem) {
                problem.source shouldBe "site.yaml"
                problem.message shouldContain "baseUrl"
            }
        }
    })

private const val NO_INDEX = "<meta name=\"robots\" content=\"noindex\">"

private val HREF = Regex("""(?:href|src)="(/[^"#?]*)""")

private val ICON = Regex("""icons\.svg[^"#]*#([\w-]+)""")

private fun internalLinks(html: String): List<String> = HREF.findAll(html).map { it.groupValues[1] }.toList()

private fun resolve(
    root: Path,
    link: String,
): Path = root.resolve(link.removePrefix("/")).let { if (link.endsWith("/")) it / "index.html" else it }

private fun parseXml(file: Path): Document =
    DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(file.toFile())
